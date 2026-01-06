"""
Task Generator
==============
Generates realistic tasks with subtasks, comments, attachments, and dependencies.

Distribution Research:
- Task completion rates: 60-85% depending on project type (Asana benchmarks)
- Overdue rate: ~5% of total tasks (industry standard)
- Unassigned rate: ~15% (Asana Anatomy of Work)
- Comment frequency: 60% of tasks have at least one comment
- Subtask rate: ~25% of tasks have subtasks

Sources:
- Asana "Anatomy of Work" Index 2023
- Agile/Scrum cycle time benchmarks
- GitHub issue tracker patterns
"""

import uuid
import random
import json
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any, Optional
from faker import Faker
from tqdm import tqdm

from src.utils.db import get_db_connection, Config, batch_insert
from src.utils.helpers import (
    generate_uuid, random_date, adjust_to_weekday,
    weighted_choice, workday_weighted_date,
    generate_due_date_distribution, generate_completion_time,
    get_completion_rate, should_be_overdue,
    ensure_temporal_consistency, generate_description_type,
    log_normal_int
)
from src.scrapers.seed_data import (
    TASK_TEMPLATES, TASK_COMPONENTS, COMMENT_TEMPLATES,
    ATTACHMENT_TEMPLATES, get_task_template, fill_task_template,
    get_random_comment_template, get_random_attachment_template
)

import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

fake = Faker()


def determine_project_category(project_name: str) -> str:
    """
    Determine project category from project name.
    
    Args:
        project_name: Name of the project
        
    Returns:
        Category string
    """
    name_lower = project_name.lower()
    
    if any(kw in name_lower for kw in ['sprint', 'bug', 'api', 'refactor', 'infrastructure', 'security']):
        return 'Engineering'
    elif any(kw in name_lower for kw in ['campaign', 'seo', 'content', 'social', 'brand']):
        return 'Marketing'
    elif any(kw in name_lower for kw in ['pipeline', 'deal', 'sales', 'territory']):
        return 'Sales'
    elif any(kw in name_lower for kw in ['design', 'ux', 'ui', 'mockup']):
        return 'Design'
    elif any(kw in name_lower for kw in ['research', 'roadmap', 'feature', 'beta']):
        return 'Product'
    elif any(kw in name_lower for kw in ['hiring', 'onboarding', 'review', 'training']):
        return 'HR'
    elif any(kw in name_lower for kw in ['budget', 'audit', 'finance', 'expense']):
        return 'Finance'
    
    return 'Operations'


def generate_task_name(category: str) -> str:
    """
    Generate a realistic task name based on category.
    
    Args:
        category: Project/task category
        
    Returns:
        Formatted task name
    """
    template = get_task_template(category)
    return fill_task_template(template)


def generate_task_description(desc_type: str, task_name: str) -> str:
    """
    Generate task description based on type.
    
    Args:
        desc_type: "empty", "short", or "detailed"
        task_name: Task name for context
        
    Returns:
        Description text
    """
    if desc_type == "empty":
        return ""
    
    if desc_type == "short":
        return fake.paragraph(nb_sentences=random.randint(1, 3))
    
    # Detailed description with structure
    intro = fake.paragraph(nb_sentences=2)
    bullets = "\n".join([f"• {fake.sentence()}" for _ in range(random.randint(2, 4))])
    
    return f"{intro}\n\n**Objectives:**\n{bullets}"


def generate_comment(
    task_id: str,
    author_id: str,
    task_created: datetime,
    task_completed: Optional[datetime],
    task_name: str
) -> Tuple:
    """
    Generate a single comment for a task.
    
    Args:
        task_id: Task ID
        author_id: Comment author ID
        task_created: Task creation timestamp
        task_completed: Task completion timestamp (if any)
        task_name: Task name for context
        
    Returns:
        Comment tuple for insertion
    """
    comment_id = generate_uuid()
    
    # Generate comment content
    template = get_random_comment_template()
    
    # Fill in template placeholders
    content = template.replace("{status}", random.choice(["In Progress", "Review", "Done"]))
    content = content.replace("{blocker}", random.choice(["design review", "API dependency", "stakeholder feedback"]))
    content = content.replace("{person}", fake.first_name())
    content = content.replace("{date}", (datetime.now() + timedelta(days=random.randint(1, 14))).strftime("%b %d"))
    content = content.replace("{task_id}", str(random.randint(1000, 9999)))
    
    # Comment timestamp (between task creation and completion/now)
    end_time = task_completed if task_completed else datetime.now()
    created_at = random_date(task_created, end_time)
    
    # 10% of comments are edited
    is_edited = random.random() < 0.10
    modified_at = random_date(created_at, end_time) if is_edited else None
    
    return (comment_id, task_id, author_id, content, is_edited, created_at, modified_at)


def generate_attachment(
    task_id: str,
    uploader_id: str,
    task_created: datetime
) -> Tuple:
    """
    Generate an attachment for a task.
    
    Args:
        task_id: Task ID
        uploader_id: User who uploaded
        task_created: Task creation timestamp
        
    Returns:
        Attachment tuple for insertion
    """
    attachment_id = generate_uuid()
    template = get_random_attachment_template()
    
    # Generate file name
    name = f"{template['prefix']}_{fake.word()}_{random.randint(1, 999)}{template['extension']}"
    
    # File size within range
    size_range = template['size_range']
    file_size = random.randint(size_range[0], size_range[1])
    
    # Source distribution
    source = weighted_choice(
        ['upload', 'google_drive', 'dropbox', 'box', 'onedrive'],
        [0.60, 0.20, 0.10, 0.05, 0.05]
    )
    
    # Simulated URL
    download_url = f"https://storage.example.com/attachments/{attachment_id}/{name}"
    
    created_at = random_date(task_created, datetime.now())
    
    return (attachment_id, task_id, uploader_id, name, template['type'], 
            file_size, download_url, source, created_at)


def generate_custom_field_value(
    task_id: str,
    field_def: Dict[str, Any],
    project_custom_fields: Dict[str, List[str]]
) -> Optional[Tuple]:
    """
    Generate a custom field value for a task.
    
    Args:
        task_id: Task ID
        field_def: Field definition dictionary
        project_custom_fields: Mapping of project to enabled field IDs
        
    Returns:
        Custom field value tuple or None
    """
    value_id = generate_uuid()
    field_type = field_def['field_type']
    
    value_text = None
    value_number = None
    value_date = None
    value_enum = None
    value_people = None
    
    if field_type == 'text':
        value_text = fake.sentence(nb_words=random.randint(3, 10))
    
    elif field_type == 'number':
        # Story points, hours, etc.
        if 'points' in field_def['name'].lower():
            value_number = float(random.choice([1, 2, 3, 5, 8, 13, 21]))
        else:
            value_number = round(random.uniform(0.5, 40), 1)
    
    elif field_type == 'enum':
        enum_options = json.loads(field_def.get('enum_options', '[]'))
        if enum_options:
            value_enum = random.choice(enum_options)
    
    elif field_type == 'date':
        value_date = (datetime.now() + timedelta(days=random.randint(-30, 90))).date()
    
    elif field_type == 'currency':
        value_number = round(random.uniform(1000, 100000), 2)
    
    now = datetime.now()
    
    return (value_id, task_id, field_def['id'], value_text, value_number, 
            value_date, value_enum, value_people, now, None)


def generate_tasks_for_project(
    project: Dict[str, Any],
    sections: List[Dict[str, Any]],
    project_users: List[str],
    all_users: List[str],
    custom_field_defs: List[Dict[str, Any]],
    project_enabled_fields: List[str]
) -> Tuple[List, List, List, List, List, List, List]:
    """
    Generate all tasks and related data for a single project.
    
    Args:
        project: Project dictionary
        sections: List of section dictionaries
        project_users: User IDs associated with this project
        all_users: All user IDs in the organization
        custom_field_defs: Custom field definitions
        project_enabled_fields: Field IDs enabled for this project
        
    Returns:
        Tuple of (tasks, comments, attachments, task_tags, custom_values, followers, dependencies)
    """
    tasks_data = []
    comments_data = []
    attachments_data = []
    task_tags_data = []
    custom_values_data = []
    followers_data = []
    dependencies_data = []
    
    proj_id = project['id']
    proj_name = project['name']
    category = determine_project_category(proj_name)
    
    # Parse project created_at
    proj_created = project['created_at']
    if isinstance(proj_created, str):
        proj_created = datetime.fromisoformat(proj_created)
    
    now = datetime.now()
    
    # Number of tasks per project
    num_tasks = random.randint(
        Config.MIN_TASKS_PER_PROJECT,
        Config.MAX_TASKS_PER_PROJECT
    )
    
    # Track parent tasks for subtasks
    parent_task_ids = []
    
    # Available users for assignment
    available_users = project_users if project_users else all_users
    
    for _ in range(num_tasks):
        task_id = generate_uuid()
        
        # Section assignment (90% are in a section)
        section_id = None
        if sections and random.random() < 0.90:
            section = random.choice(sections)
            section_id = section['id']
        
        # Task name
        name = generate_task_name(category)
        
        # Description
        desc_type = generate_description_type()
        description = generate_task_description(desc_type, name)
        
        # Priority (50% have explicit priority)
        priority = None
        if random.random() < 0.50:
            priority = weighted_choice(
                ['Low', 'Medium', 'High', 'Urgent'],
                [0.30, 0.40, 0.20, 0.10]
            )
        
        # Assignee (85% assigned per Asana benchmarks)
        assignee_id = None
        if random.random() < (1 - Config.TARGET_UNASSIGNED_RATE) and available_users:
            assignee_id = random.choice(available_users)
        
        # Created timestamp (weighted towards early week)
        created_at = workday_weighted_date(proj_created, now - timedelta(days=1))
        
        # Age for completion rate calculation
        age_days = (now - created_at).days
        
        # Completion status
        completion_rate = get_completion_rate(category, age_days)
        completed = random.random() < completion_rate
        completed_at = None
        
        # Status
        if completed:
            status = 'Complete'
            # For completed tasks, generate due date relative to created_at
            due_date = generate_due_date_distribution(created_at, category)
            completed_at = generate_completion_time(created_at, due_date)
        else:
            # For incomplete tasks, handle due dates more carefully
            # Only ~5% of incomplete tasks should be overdue
            if should_be_overdue(completed):
                # This task should be overdue - set due date in the past
                if age_days > 3:
                    due_date = random_date(created_at, now - timedelta(days=1))
                    due_date = adjust_to_weekday(due_date)
                else:
                    due_date = created_at + timedelta(days=random.randint(1, 7))
                    due_date = adjust_to_weekday(due_date)
            else:
                # Not overdue - due date should be in the future or None
                if random.random() < 0.15:  # 15% of non-overdue incomplete have no due date
                    due_date = None
                else:
                    # Due date in the future
                    days_ahead = random.randint(1, 60)  # 1-60 days in future
                    due_date = now + timedelta(days=days_ahead)
                    due_date = adjust_to_weekday(due_date)
            
            status = weighted_choice(
                ['To Do', 'In Progress', 'Blocked', 'In Review'],
                [0.35, 0.40, 0.10, 0.15]
            )
            # Ensure completed_at is None for incomplete tasks
            completed_at = None
        
        # Ensure temporal consistency
        created_at, due_date, completed_at = ensure_temporal_consistency(
            created_at, due_date, completed_at, now
        )
        
        # Final safety check for constraint: completed_at IS NULL OR (completed = 1 AND completed_at >= created_at)
        if completed_at is not None:
            if not completed:
                completed_at = None  # Incomplete tasks must not have completed_at
            elif completed_at < created_at:
                completed_at = created_at + timedelta(hours=random.randint(1, 48))
        
        # Start date (30% have explicit start date)
        start_date = None
        if random.random() < 0.30:
            start_date = random_date(created_at, created_at + timedelta(days=7))
            if due_date and start_date > due_date:
                start_date = created_at
        
        # Modified at
        modified_at = random_date(created_at, completed_at if completed_at else now)
        
        # Milestone (5% are milestones)
        is_milestone = random.random() < 0.05
        
        # Likes count
        likes_count = 0
        if random.random() < 0.20:  # 20% have likes
            likes_count = log_normal_int(2, 0.8, 1, 20)
        
        tasks_data.append((
            task_id, proj_id, section_id, assignee_id, None,  # parent_task_id = None
            name, description, priority, status, due_date, start_date,
            created_at, modified_at, completed, completed_at,
            likes_count, 0, is_milestone  # num_subtasks = 0 initially
        ))
        
        parent_task_ids.append((task_id, created_at, completed_at, section_id, assignee_id, status))
        
        # Comments (60% of tasks)
        if random.random() < Config.COMMENT_PROBABILITY and available_users:
            num_comments = log_normal_int(2, 0.7, 1, 8)
            for _ in range(num_comments):
                author = random.choice(available_users)
                comment = generate_comment(task_id, author, created_at, completed_at, name)
                comments_data.append(comment)
        
        # Attachments (15% of tasks)
        if random.random() < Config.ATTACHMENT_PROBABILITY and available_users:
            num_attachments = log_normal_int(1.5, 0.5, 1, 4)
            for _ in range(num_attachments):
                uploader = assignee_id if assignee_id else random.choice(available_users)
                attachment = generate_attachment(task_id, uploader, created_at)
                attachments_data.append(attachment)
        
        # Custom field values (50% of tasks, for enabled fields)
        if random.random() < Config.CUSTOM_FIELD_PROBABILITY:
            enabled_defs = [d for d in custom_field_defs if d['id'] in project_enabled_fields]
            for field_def in enabled_defs:
                if random.random() < 0.70:  # 70% chance per field
                    cf_value = generate_custom_field_value(task_id, field_def, {})
                    if cf_value:
                        custom_values_data.append(cf_value)
        
        # Followers (30% of tasks have followers beyond assignee)
        if random.random() < 0.30 and available_users:
            num_followers = random.randint(1, min(3, len(available_users)))
            follower_candidates = [u for u in available_users if u != assignee_id]
            for follower_id in random.sample(follower_candidates, min(num_followers, len(follower_candidates))):
                followed_at = random_date(created_at, now)
                followers_data.append((task_id, follower_id, followed_at))
    
    # Generate subtasks (25% of parent tasks have subtasks)
    # Target: subtasks / (total_tasks + subtasks) = 25%
    # To achieve this: if 25% of parents get 1.3 subtasks avg -> ~8% of total are subtasks
    # We need: subtasks = 0.33 * parent_count
    # With 25% probability and avg 1.3 per parent: 0.25 * 1.3 * parent_count = 0.33 * parent_count ✓
    subtask_parent_ids = random.sample(
        parent_task_ids,
        int(len(parent_task_ids) * Config.SUBTASK_PROBABILITY)
    )
    
    for parent_info in subtask_parent_ids:
        parent_id, parent_created, parent_completed, parent_section, parent_assignee, parent_status = parent_info
        
        # Reduced to 1-2 subtasks (avg ~1.5) to hit target rate
        num_subtasks = random.randint(1, 2)
        
        for sub_idx in range(num_subtasks):
            subtask_id = generate_uuid()
            subtask_name = f"Subtask: {fake.word().title()} {fake.word()}"
            
            # Subtask inherits from parent but created after parent
            end_time = parent_completed if parent_completed else now
            if parent_created >= end_time:
                # Edge case: parent_created is same or after end_time
                sub_created = parent_created + timedelta(hours=random.randint(1, 24))
            else:
                sub_created = random_date(parent_created, end_time)
            
            # Subtask completion matches parent
            sub_completed = parent_completed is not None
            sub_status = parent_status
            
            sub_due_date = None
            if random.random() < 0.70:
                sub_due_date = sub_created + timedelta(days=random.randint(1, 7))
            
            sub_completed_at = None
            if sub_completed and parent_completed:
                # Subtask completed between creation and parent completion
                if sub_created < parent_completed:
                    sub_completed_at = random_date(sub_created, parent_completed)
                else:
                    # Edge case: ensure completed_at is after created
                    sub_completed_at = sub_created + timedelta(hours=random.randint(1, 24))
            
            # Ensure temporal consistency for subtasks
            sub_created, sub_due_date, sub_completed_at = ensure_temporal_consistency(
                sub_created, sub_due_date, sub_completed_at, now
            )
            
            # Extra safety: ensure sub_completed_at is not in the future
            if sub_completed_at and sub_completed_at > now:
                sub_completed_at = random_date(sub_created, now)
                if sub_completed_at <= sub_created:
                    sub_completed_at = sub_created + timedelta(hours=random.randint(1, 24))
                # Final check: must not exceed now
                if sub_completed_at > now:
                    sub_completed_at = now - timedelta(minutes=random.randint(5, 60))
            
            # Extra safety: if completed, must have completed_at
            if sub_completed and not sub_completed_at:
                # Set to between sub_created and now
                time_avail = (now - sub_created).total_seconds()
                if time_avail > 3600:
                    sub_completed_at = sub_created + timedelta(seconds=random.randint(1, int(time_avail) - 1))
                else:
                    sub_completed_at = sub_created + timedelta(hours=random.randint(1, 48))
                # Ensure not future
                if sub_completed_at > now:
                    sub_completed_at = now - timedelta(minutes=random.randint(5, 60))
            
            # Extra safety: if not completed, completed_at must be None
            if not sub_completed:
                sub_completed_at = None
            
            tasks_data.append((
                subtask_id, proj_id, parent_section, parent_assignee, parent_id,
                subtask_name, "", None, sub_status, sub_due_date, None,
                sub_created, sub_created, sub_completed, sub_completed_at,
                0, 0, False
            ))
    
    # Generate dependencies (10% of tasks have dependencies)
    if len(parent_task_ids) > 2:
        num_dependencies = int(len(parent_task_ids) * 0.10)
        for _ in range(num_dependencies):
            if len(parent_task_ids) < 2:
                break
            
            # Pick two different tasks
            task1, task2 = random.sample(parent_task_ids, 2)
            dep_created = random_date(max(task1[1], task2[1]), now)
            
            # task1 depends on task2 (task1 is blocked by task2)
            dependencies_data.append((task1[0], task2[0], dep_created))
    
    return (tasks_data, comments_data, attachments_data, task_tags_data,
            custom_values_data, followers_data, dependencies_data)


def generate_all_tasks() -> Dict[str, int]:
    """
    Generate all tasks for all projects.
    
    Returns:
        Dictionary with generation statistics
    """
    logger.info("Starting task generation...")
    
    stats = {
        'tasks': 0,
        'subtasks': 0,
        'comments': 0,
        'attachments': 0,
        'custom_field_values': 0,
        'task_followers': 0,
        'task_dependencies': 0
    }
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Fetch all projects
        cursor.execute("SELECT * FROM projects")
        projects = [dict(row) for row in cursor.fetchall()]
        
        # Fetch all sections
        cursor.execute("SELECT * FROM sections")
        all_sections = [dict(row) for row in cursor.fetchall()]
        sections_by_project = {}
        for s in all_sections:
            sections_by_project.setdefault(s['project_id'], []).append(s)
        
        # Fetch project members
        cursor.execute("SELECT project_id, user_id FROM project_members")
        project_members = {}
        for row in cursor.fetchall():
            project_members.setdefault(row['project_id'], []).append(row['user_id'])
        
        # Fetch team memberships as fallback
        cursor.execute("""
            SELECT p.id as project_id, tm.user_id
            FROM projects p
            JOIN team_memberships tm ON p.team_id = tm.team_id
        """)
        for row in cursor.fetchall():
            if row['project_id'] not in project_members:
                project_members.setdefault(row['project_id'], []).append(row['user_id'])
        
        # Fetch all users as ultimate fallback
        cursor.execute("SELECT id FROM users")
        all_user_ids = [row['id'] for row in cursor.fetchall()]
        
        # Fetch custom field definitions
        cursor.execute("SELECT * FROM custom_field_definitions")
        custom_field_defs = [dict(row) for row in cursor.fetchall()]
        
        # Fetch project custom field assignments
        cursor.execute("SELECT project_id, field_definition_id FROM project_custom_fields")
        project_custom_fields = {}
        for row in cursor.fetchall():
            project_custom_fields.setdefault(row['project_id'], []).append(row['field_definition_id'])
        
        # Fetch tags
        cursor.execute("SELECT id FROM tags")
        tag_ids = [row['id'] for row in cursor.fetchall()]
        
        # Process projects in batches
        all_tasks = []
        all_comments = []
        all_attachments = []
        all_task_tags = []
        all_custom_values = []
        all_followers = []
        all_dependencies = []
        
        logger.info(f"Processing {len(projects)} projects...")
        
        for project in tqdm(projects, desc="Generating tasks"):
            sections = sections_by_project.get(project['id'], [])
            users = project_members.get(project['id'], all_user_ids[:50])
            enabled_fields = project_custom_fields.get(project['id'], [])
            
            results = generate_tasks_for_project(
                project, sections, users, all_user_ids,
                custom_field_defs, enabled_fields
            )
            
            tasks, comments, attachments, task_tags, custom_vals, followers, deps = results
            
            all_tasks.extend(tasks)
            all_comments.extend(comments)
            all_attachments.extend(attachments)
            all_task_tags.extend(task_tags)
            all_custom_values.extend(custom_vals)
            all_followers.extend(followers)
            all_dependencies.extend(deps)
            
            # Tag assignment (40% of tasks)
            if tag_ids:
                for task in tasks:
                    if task[4] is None and random.random() < Config.TAG_PROBABILITY:  # Only parent tasks
                        num_tags = random.randint(1, 3)
                        for tag_id in random.sample(tag_ids, min(num_tags, len(tag_ids))):
                            all_task_tags.append((task[0], tag_id, datetime.now()))
            
            # Batch insert periodically
            if len(all_tasks) >= Config.BATCH_SIZE:
                _batch_insert_all(
                    conn, all_tasks, all_comments, all_attachments,
                    all_task_tags, all_custom_values, all_followers, all_dependencies
                )
                
                stats['tasks'] += len([t for t in all_tasks if t[4] is None])
                stats['subtasks'] += len([t for t in all_tasks if t[4] is not None])
                stats['comments'] += len(all_comments)
                stats['attachments'] += len(all_attachments)
                stats['custom_field_values'] += len(all_custom_values)
                stats['task_followers'] += len(all_followers)
                stats['task_dependencies'] += len(all_dependencies)
                
                all_tasks = []
                all_comments = []
                all_attachments = []
                all_task_tags = []
                all_custom_values = []
                all_followers = []
                all_dependencies = []
                
                conn.commit()
        
        # Final batch
        if all_tasks:
            _batch_insert_all(
                conn, all_tasks, all_comments, all_attachments,
                all_task_tags, all_custom_values, all_followers, all_dependencies
            )
            
            stats['tasks'] += len([t for t in all_tasks if t[4] is None])
            stats['subtasks'] += len([t for t in all_tasks if t[4] is not None])
            stats['comments'] += len(all_comments)
            stats['attachments'] += len(all_attachments)
            stats['custom_field_values'] += len(all_custom_values)
            stats['task_followers'] += len(all_followers)
            stats['task_dependencies'] += len(all_dependencies)
            
            conn.commit()
    
    logger.info(f"Task generation complete: {stats}")
    return stats


def _batch_insert_all(
    conn,
    tasks: List,
    comments: List,
    attachments: List,
    task_tags: List,
    custom_values: List,
    followers: List,
    dependencies: List
) -> None:
    """
    Batch insert all task-related data.
    """
    batch_insert(
        conn, 'tasks',
        ['id', 'project_id', 'section_id', 'assignee_id', 'parent_task_id',
         'name', 'description', 'priority', 'status', 'due_date', 'start_date',
         'created_at', 'modified_at', 'completed', 'completed_at',
         'likes_count', 'num_subtasks', 'is_milestone'],
        tasks
    )
    
    batch_insert(
        conn, 'comments',
        ['id', 'task_id', 'author_id', 'content', 'is_edited', 'created_at', 'modified_at'],
        comments
    )
    
    batch_insert(
        conn, 'attachments',
        ['id', 'task_id', 'uploader_id', 'name', 'file_type', 'file_size',
         'download_url', 'source', 'created_at'],
        attachments
    )
    
    # Use INSERT OR IGNORE for task_tags to avoid duplicates
    from src.utils.db import batch_insert_ignore
    batch_insert_ignore(
        conn, 'task_tags',
        ['task_id', 'tag_id', 'created_at'],
        task_tags
    )
    
    batch_insert(
        conn, 'custom_field_values',
        ['id', 'task_id', 'field_definition_id', 'value_text', 'value_number',
         'value_date', 'value_enum', 'value_people', 'created_at', 'modified_at'],
        custom_values
    )
    
    batch_insert_ignore(
        conn, 'task_followers',
        ['task_id', 'user_id', 'followed_at'],
        followers
    )
    
    batch_insert_ignore(
        conn, 'task_dependencies',
        ['dependent_task_id', 'prerequisite_task_id', 'created_at'],
        dependencies
    )
