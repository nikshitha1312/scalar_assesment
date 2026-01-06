"""
Project Generator
=================
Generates realistic projects with sections, status updates, and goals.

Project Distribution Research:
- Average team has 5-15 active projects
- Project status: 60% On Track, 15% At Risk, 5% Off Track, 10% On Hold, 10% Complete
- Section types vary by project methodology (Kanban, Scrum, Simple)

Sources:
- Asana project template analysis
- Industry project management benchmarks
"""

import uuid
import random
import json
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any, Optional

from src.utils.db import get_db_connection, Config, batch_insert
from src.utils.helpers import (
    generate_uuid, random_date, adjust_to_weekday,
    weighted_choice, random_business_datetime
)
from src.scrapers.seed_data import (
    PROJECT_TEMPLATES, SECTION_TEMPLATES, GOAL_TEMPLATES,
    get_projects_for_category, get_sections_for_type
)

import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Mapping of team name keywords to project categories
TEAM_CATEGORY_MAPPING = {
    "Engineering": ["Platform", "Backend", "Frontend", "Mobile", "Infrastructure", 
                    "SRE", "Security", "QA", "Machine Learning", "Developer"],
    "Product": ["Product", "Growth", "Enterprise"],
    "Design": ["Design", "Brand", "UX", "UI"],
    "Marketing": ["Marketing", "Content", "Demand", "Creative", "Events"],
    "Sales": ["Sales", "Enterprise Sales", "SMB", "Revenue", "Success"],
    "Operations": ["Operations", "IT", "Facilities", "Business"],
    "HR": ["Talent", "People", "HR", "Learning"],
    "Finance": ["Finance", "Accounting", "Treasury", "FP&A"],
    "Legal": ["Legal", "Compliance", "Corporate"],
}


# Project colors (Asana color palette)
PROJECT_COLORS = [
    "#FF5263", "#FF7A59", "#FFAA00", "#7AC86C", "#5DA283",
    "#4ECBC4", "#4573D2", "#B36BD4", "#F26FB2", "#8D8D8D"
]


def determine_category(team_name: str) -> str:
    """
    Determine project category based on team name.
    
    Args:
        team_name: Name of the team
        
    Returns:
        Category string
    """
    team_lower = team_name.lower()
    
    for category, keywords in TEAM_CATEGORY_MAPPING.items():
        for keyword in keywords:
            if keyword.lower() in team_lower:
                return category
    
    return "Operations"  # Default fallback


def get_section_style(category: str) -> str:
    """
    Determine section style based on project category.
    
    Args:
        category: Project category
        
    Returns:
        Section style key
    """
    style_mapping = {
        "Engineering": ["kanban", "sprint", "bug_tracking"],
        "Product": ["kanban", "simple"],
        "Design": ["kanban", "simple"],
        "Marketing": ["marketing", "simple"],
        "Sales": ["sales", "simple"],
        "HR": ["hiring", "simple"],
        "default": ["default", "simple"]
    }
    
    styles = style_mapping.get(category, style_mapping["default"])
    return random.choice(styles)


def format_project_name(template: str, category: str) -> str:
    """
    Format project name template with dynamic values.
    
    Args:
        template: Project name template
        category: Project category
        
    Returns:
        Formatted project name
    """
    now = datetime.now()
    current_quarter = (now.month - 1) // 3 + 1
    
    replacements = {
        "{quarter}": str(current_quarter),
        "{year}": str(now.year),
        "{version}": f"{random.randint(1, 5)}.{random.randint(0, 9)}",
        "{product}": random.choice(["Core Platform", "Mobile App", "API", "Dashboard", "Analytics"]),
        "{event}": random.choice(["AWS re:Invent", "Dreamforce", "SaaStr Annual", "Web Summit"]),
    }
    
    result = template
    for placeholder, value in replacements.items():
        result = result.replace(placeholder, value)
    
    return result


def generate_projects_for_team(
    team_id: str,
    team_name: str,
    user_ids: List[str],
    org_created_at: datetime,
    custom_field_ids: List[str]
) -> Tuple[List[Tuple], List[Tuple], List[Tuple], List[Tuple]]:
    """
    Generate projects for a single team.
    
    Args:
        team_id: Team ID
        team_name: Team name
        user_ids: List of user IDs (potential owners)
        org_created_at: Organization creation timestamp
        custom_field_ids: List of custom field definition IDs
        
    Returns:
        Tuple of (projects_data, sections_data, project_members_data, project_custom_fields_data)
    """
    projects_data = []
    sections_data = []
    project_members_data = []
    project_custom_fields_data = []
    
    category = determine_category(team_name)
    templates = get_projects_for_category(category)
    
    now = datetime.now()
    
    # Generate 3-10 projects per team
    num_projects = random.randint(
        Config.MIN_PROJECTS_PER_TEAM,
        Config.MAX_PROJECTS_PER_TEAM
    )
    
    for _ in range(num_projects):
        project_id = generate_uuid()
        
        # Select and format project name
        template = random.choice(templates)
        name = format_project_name(template, category)
        
        # Owner (70% have explicit owner)
        owner_id = random.choice(user_ids) if user_ids and random.random() < 0.70 else None
        
        # Description (60% have descriptions)
        description = None
        if random.random() < 0.60:
            description = f"Project to {name.lower()}. Track progress and deliverables here."
        
        # Notes (30% have notes)
        notes = None
        if random.random() < 0.30:
            notes = "Key resources and links will be added here."
        
        # Color
        color = random.choice(PROJECT_COLORS)
        
        # Status distribution based on research
        status = weighted_choice(
            ['On Track', 'At Risk', 'Off Track', 'On Hold', 'Complete'],
            [0.55, 0.15, 0.05, 0.10, 0.15]
        )
        
        # Privacy: 80% public, 20% private
        privacy = 'public' if random.random() < 0.80 else 'private'
        
        # Dates
        created_at = random_date(org_created_at, now - timedelta(days=30))
        
        # Start date (90% have start date, typically at or after creation)
        start_date = None
        if random.random() < 0.90:
            start_date = random_date(created_at, created_at + timedelta(days=7))
            start_date = adjust_to_weekday(start_date)
        
        # Due date (85% have due date)
        due_date = None
        if random.random() < 0.85:
            # Due 30-180 days after creation
            due_date = random_date(
                created_at + timedelta(days=30),
                created_at + timedelta(days=180)
            )
            due_date = adjust_to_weekday(due_date)
        
        # Modified at (after creation)
        modified_at = random_date(created_at, now)
        
        # Archived status (10% archived if Complete)
        archived = status == 'Complete' and random.random() < 0.50
        archived_at = modified_at if archived else None
        
        projects_data.append((
            project_id, team_id, owner_id, name, description, notes,
            color, status, privacy, start_date, due_date,
            created_at, modified_at, archived, archived_at
        ))
        
        # Generate Sections
        section_style = get_section_style(category)
        section_names = get_sections_for_type(section_style)
        
        for idx, section_name in enumerate(section_names):
            section_id = generate_uuid()
            section_created = random_date(created_at, created_at + timedelta(days=1))
            
            sections_data.append((
                section_id, project_id, section_name, idx, section_created
            ))
        
        # Add project members (besides owner)
        if user_ids:
            # 3-8 additional members per project
            num_members = random.randint(3, min(8, len(user_ids)))
            member_candidates = [u for u in user_ids if u != owner_id]
            random.shuffle(member_candidates)
            
            for member_id in member_candidates[:num_members]:
                # Role: 70% editor, 25% viewer, 5% owner
                member_role = weighted_choice(
                    ['editor', 'viewer', 'owner'],
                    [0.70, 0.25, 0.05]
                )
                joined_at = random_date(created_at, now)
                
                project_members_data.append((
                    project_id, member_id, member_role, joined_at
                ))
        
        # Assign 2-4 custom fields to project (50% of projects)
        if custom_field_ids and random.random() < 0.50:
            num_fields = random.randint(2, min(4, len(custom_field_ids)))
            selected_fields = random.sample(custom_field_ids, num_fields)
            
            for idx, field_id in enumerate(selected_fields):
                is_required = random.random() < 0.20  # 20% required
                project_custom_fields_data.append((
                    project_id, field_id, is_required, idx
                ))
    
    return projects_data, sections_data, project_members_data, project_custom_fields_data


def generate_goals(conn, org_id: str, team_ids: List[str], user_ids: List[str]) -> List[str]:
    """
    Generate organizational and team goals.
    
    Args:
        conn: Database connection
        org_id: Organization ID
        team_ids: List of team IDs
        user_ids: List of user IDs
        
    Returns:
        List of goal IDs
    """
    goals_data = []
    goal_ids = []
    now = datetime.now()
    
    # Company-level goals (5-10)
    num_company_goals = random.randint(5, 10)
    for _ in range(num_company_goals):
        goal_id = generate_uuid()
        goal_ids.append(goal_id)
        
        template = random.choice(GOAL_TEMPLATES.get('company', ["Achieve growth target"]))
        name = template.replace("{amount}", str(random.randint(50, 500)))
        name = name.replace("{count}", str(random.randint(100, 10000)))
        name = name.replace("{percent}", str(random.randint(10, 50)))
        name = name.replace("{score}", str(random.randint(40, 80)))
        name = name.replace("{date}", f"Q{random.randint(1,4)} {now.year + 1}")
        name = name.replace("{ms}", str(random.randint(50, 200)))
        name = name.replace("{app_store}", random.choice(["App Store", "Google Play"]))
        name = name.replace("{technology}", random.choice(["Kubernetes", "React", "GraphQL"]))
        
        # Goal status
        status = weighted_choice(
            ['On Track', 'At Risk', 'Off Track', 'Achieved', 'Missed', 'Dropped'],
            [0.50, 0.20, 0.10, 0.10, 0.05, 0.05]
        )
        
        # Progress
        if status == 'Achieved':
            progress = 100
        elif status in ['Missed', 'Dropped']:
            progress = random.randint(10, 70)
        else:
            progress = random.randint(20, 90)
        
        owner_id = random.choice(user_ids) if user_ids else None
        start_date = now - timedelta(days=random.randint(30, 180))
        due_date = now + timedelta(days=random.randint(90, 365))
        created_at = start_date - timedelta(days=random.randint(1, 30))
        
        goals_data.append((
            goal_id, org_id, None, owner_id, name, 
            f"Company-wide goal: {name}",
            status, progress, start_date, due_date, created_at
        ))
    
    # Team-level goals (2-4 per team, for 50% of teams)
    for team_id in random.sample(team_ids, len(team_ids) // 2):
        num_team_goals = random.randint(2, 4)
        
        for _ in range(num_team_goals):
            goal_id = generate_uuid()
            goal_ids.append(goal_id)
            
            # Pick random department goal template
            dept = random.choice(list(GOAL_TEMPLATES.keys()))
            if dept != 'company':
                template = random.choice(GOAL_TEMPLATES.get(dept, ["Improve team metrics"]))
            else:
                template = "Improve team efficiency"
            
            name = template.replace("{count}", str(random.randint(5, 50)))
            name = name.replace("{percent}", str(random.randint(10, 50)))
            name = name.replace("{industry}", random.choice(["Healthcare", "Finance", "Retail"]))
            
            status = weighted_choice(
                ['On Track', 'At Risk', 'Off Track', 'Achieved'],
                [0.60, 0.20, 0.10, 0.10]
            )
            
            progress = random.randint(10, 100) if status == 'Achieved' else random.randint(10, 90)
            
            owner_id = random.choice(user_ids) if user_ids else None
            start_date = now - timedelta(days=random.randint(30, 120))
            due_date = now + timedelta(days=random.randint(60, 180))
            created_at = start_date - timedelta(days=random.randint(1, 14))
            
            goals_data.append((
                goal_id, org_id, team_id, owner_id, name,
                f"Team goal: {name}",
                status, progress, start_date, due_date, created_at
            ))
    
    batch_insert(
        conn, 'goals',
        ['id', 'organization_id', 'team_id', 'owner_id', 'name', 'description',
         'status', 'progress_percent', 'start_date', 'due_date', 'created_at'],
        goals_data
    )
    
    logger.info(f"Created {len(goal_ids)} goals")
    return goal_ids


def generate_project_goals(
    conn, goal_ids: List[str], project_ids: List[str]
) -> int:
    """
    Link projects to goals.
    
    Args:
        conn: Database connection
        goal_ids: List of goal IDs
        project_ids: List of project IDs
        
    Returns:
        Number of project-goal links created
    """
    if not goal_ids or not project_ids:
        return 0
    
    project_goals_data = []
    
    # Each goal gets 2-5 linked projects
    for goal_id in goal_ids:
        num_projects = random.randint(2, min(5, len(project_ids)))
        selected_projects = random.sample(project_ids, num_projects)
        
        for proj_id in selected_projects:
            project_goals_data.append((proj_id, goal_id))
    
    # Remove duplicates (same project can't link to same goal twice)
    project_goals_data = list(set(project_goals_data))
    
    batch_insert(
        conn, 'project_goals',
        ['project_id', 'goal_id'],
        project_goals_data
    )
    
    logger.info(f"Created {len(project_goals_data)} project-goal links")
    return len(project_goals_data)


def generate_status_updates(
    conn, project_ids: List[str], user_ids: List[str]
) -> int:
    """
    Generate status updates for projects.
    
    Args:
        conn: Database connection
        project_ids: List of project IDs
        user_ids: List of user IDs
        
    Returns:
        Number of status updates created
    """
    status_updates_data = []
    now = datetime.now()
    
    update_titles = [
        "Weekly Status Update",
        "Sprint Review",
        "Milestone Check-in",
        "Project Update",
        "Progress Report",
        "Team Sync Summary",
        "End of Week Review"
    ]
    
    update_templates = [
        "## Summary\nThis week we made solid progress on our key objectives.\n\n## Completed\n- Finished primary deliverables\n- Addressed stakeholder feedback\n\n## Next Steps\n- Continue with phase 2\n- Prepare for review meeting",
        "## Status: {status}\n\nWe're on track to meet our deadline. The team has been working efficiently.\n\n### Blockers\n- None currently\n\n### Highlights\n- Great collaboration across teams",
        "## Quick Update\nMaking good progress. Will have more details by end of week.",
        "## Weekly Recap\n\n**Progress:** 75% complete\n**Timeline:** On schedule\n**Risks:** Low\n\nTeam morale is high and we're executing well."
    ]
    
    # 60% of projects get status updates (active projects)
    projects_with_updates = random.sample(
        project_ids, 
        int(len(project_ids) * 0.60)
    )
    
    for proj_id in projects_with_updates:
        # Each project gets 2-6 status updates (weekly over 2-6 weeks)
        num_updates = random.randint(2, 6)
        author_id = random.choice(user_ids) if user_ids else None
        
        for i in range(num_updates):
            update_id = generate_uuid()
            title = random.choice(update_titles)
            status = weighted_choice(
                ['On Track', 'At Risk', 'Off Track', 'On Hold'],
                [0.65, 0.20, 0.10, 0.05]
            )
            
            text_template = random.choice(update_templates)
            text_content = text_template.replace("{status}", status)
            
            # Status updates are weekly, going back in time
            created_at = now - timedelta(days=(i * 7) + random.randint(0, 2))
            
            status_updates_data.append((
                update_id, proj_id, author_id, title, status, text_content, created_at
            ))
    
    batch_insert(
        conn, 'status_updates',
        ['id', 'project_id', 'author_id', 'title', 'status', 'text_content', 'created_at'],
        status_updates_data
    )
    
    logger.info(f"Created {len(status_updates_data)} status updates")
    return len(status_updates_data)


def generate_portfolios(
    conn, org_id: str, project_ids: List[str], user_ids: List[str]
) -> List[str]:
    """
    Generate portfolios grouping projects.
    
    Args:
        conn: Database connection
        org_id: Organization ID
        project_ids: List of project IDs
        user_ids: List of user IDs
        
    Returns:
        List of portfolio IDs
    """
    portfolios_data = []
    portfolio_projects_data = []
    portfolio_ids = []
    now = datetime.now()
    
    portfolio_names = [
        "Q1 Initiatives", "Q2 Initiatives", "Q3 Initiatives", "Q4 Initiatives",
        "Engineering Roadmap", "Product Launches", "Marketing Campaigns",
        "Strategic Initiatives", "Customer Projects", "Internal Tools"
    ]
    
    # Create 5-8 portfolios
    num_portfolios = min(random.randint(5, 8), len(portfolio_names))
    selected_names = random.sample(portfolio_names, num_portfolios)
    
    for name in selected_names:
        portfolio_id = generate_uuid()
        portfolio_ids.append(portfolio_id)
        
        owner_id = random.choice(user_ids) if user_ids else None
        color = random.choice(PROJECT_COLORS)
        created_at = now - timedelta(days=random.randint(30, 365))
        
        portfolios_data.append((
            portfolio_id, org_id, owner_id, name,
            f"Portfolio tracking {name.lower()}",
            color, created_at
        ))
        
        # Add 3-10 projects to each portfolio
        if project_ids:
            num_projects = random.randint(3, min(10, len(project_ids)))
            selected_projects = random.sample(project_ids, num_projects)
            
            for idx, proj_id in enumerate(selected_projects):
                portfolio_projects_data.append((
                    portfolio_id, proj_id, idx
                ))
    
    batch_insert(
        conn, 'portfolios',
        ['id', 'organization_id', 'owner_id', 'name', 'description', 'color', 'created_at'],
        portfolios_data
    )
    
    batch_insert(
        conn, 'portfolio_projects',
        ['portfolio_id', 'project_id', 'position_order'],
        portfolio_projects_data
    )
    
    logger.info(f"Created {len(portfolio_ids)} portfolios with {len(portfolio_projects_data)} project assignments")
    return portfolio_ids


def generate_projects(org_id: str) -> Dict[str, Any]:
    """
    Main function to generate all projects, sections, goals, and portfolios.
    
    Args:
        org_id: Organization ID
        
    Returns:
        Dictionary with generation statistics
    """
    logger.info("Starting project generation...")
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Get organization creation date
        cursor.execute("SELECT created_at FROM organizations WHERE id = ?", (org_id,))
        org_row = cursor.fetchone()
        org_created_at = datetime.fromisoformat(org_row['created_at']) if org_row else datetime.now() - timedelta(days=730)
        
        # Fetch all teams
        cursor.execute("SELECT id, name FROM teams WHERE organization_id = ?", (org_id,))
        teams = [dict(row) for row in cursor.fetchall()]
        
        # Fetch all users
        cursor.execute("SELECT id FROM users WHERE organization_id = ?", (org_id,))
        user_ids = [row['id'] for row in cursor.fetchall()]
        
        # Fetch users by team (for project assignment)
        cursor.execute("""
            SELECT tm.team_id, u.id as user_id
            FROM team_memberships tm
            JOIN users u ON tm.user_id = u.id
            WHERE u.organization_id = ?
        """, (org_id,))
        users_by_team = {}
        for row in cursor.fetchall():
            users_by_team.setdefault(row['team_id'], []).append(row['user_id'])
        
        # Fetch custom field definitions
        cursor.execute("SELECT id FROM custom_field_definitions WHERE organization_id = ?", (org_id,))
        custom_field_ids = [row['id'] for row in cursor.fetchall()]
        
        # Generate projects for each team
        all_projects = []
        all_sections = []
        all_members = []
        all_custom_fields = []
        
        logger.info(f"Generating projects for {len(teams)} teams...")
        for team in teams:
            team_users = users_by_team.get(team['id'], user_ids[:10])
            
            projects, sections, members, cf = generate_projects_for_team(
                team['id'], team['name'], team_users, org_created_at, custom_field_ids
            )
            
            all_projects.extend(projects)
            all_sections.extend(sections)
            all_members.extend(members)
            all_custom_fields.extend(cf)
        
        # Batch insert all data
        batch_insert(
            conn, 'projects',
            ['id', 'team_id', 'owner_id', 'name', 'description', 'notes',
             'color', 'status', 'privacy_setting', 'start_date', 'due_date',
             'created_at', 'modified_at', 'archived', 'archived_at'],
            all_projects
        )
        logger.info(f"Inserted {len(all_projects)} projects")
        
        batch_insert(
            conn, 'sections',
            ['id', 'project_id', 'name', 'position_order', 'created_at'],
            all_sections
        )
        logger.info(f"Inserted {len(all_sections)} sections")
        
        batch_insert(
            conn, 'project_members',
            ['project_id', 'user_id', 'role', 'joined_at'],
            all_members
        )
        logger.info(f"Inserted {len(all_members)} project memberships")
        
        batch_insert(
            conn, 'project_custom_fields',
            ['project_id', 'field_definition_id', 'is_required', 'position_order'],
            all_custom_fields
        )
        logger.info(f"Inserted {len(all_custom_fields)} project custom field assignments")
        
        conn.commit()
        
        # Get project IDs for goals and portfolios
        project_ids = [p[0] for p in all_projects]
        team_ids = [t['id'] for t in teams]
        
        # Generate Goals
        goal_ids = generate_goals(conn, org_id, team_ids, user_ids)
        conn.commit()
        
        # Generate Project-Goal links
        generate_project_goals(conn, goal_ids, project_ids)
        conn.commit()
        
        # Generate Status Updates
        generate_status_updates(conn, project_ids, user_ids)
        conn.commit()
        
        # Generate Portfolios
        generate_portfolios(conn, org_id, project_ids, user_ids)
        conn.commit()
    
    stats = {
        "projects": len(all_projects),
        "sections": len(all_sections),
        "project_members": len(all_members),
        "project_custom_fields": len(all_custom_fields)
    }
    
    logger.info(f"Project generation complete: {stats}")
    return stats
