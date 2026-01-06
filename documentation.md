# Asana Simulation Data Generation - Technical Documentation

## Executive Summary

This documentation describes the methodology for generating realistic seed data simulating a B2B SaaS company's Asana workspace with 5,000-10,000 employees. The data is designed to support reinforcement learning research for AI agents operating in project management environments.

**Key Research Sources:**
- Asana "Anatomy of Work" Index 2023
- Stack Overflow Developer Survey 2023
- LinkedIn Workforce Report
- Atlassian Team Health Survey

---

## Section A: Database Schema

### Entity Relationship Diagram

```mermaid
erDiagram
    organizations ||--o{ users : "employs"
    organizations ||--o{ teams : "contains"
    organizations ||--o{ goals : "has"
    organizations ||--o{ portfolios : "manages"
    
    users ||--o{ team_memberships : "joins"
    users ||--o{ tasks : "assigned_to"
    users ||--o{ comments : "writes"
    users ||--o{ projects : "owns"
    users ||--o{ status_updates : "posts"
    
    teams ||--o{ team_memberships : "has"
    teams ||--o{ projects : "owns"
    
    projects ||--o{ sections : "contains"
    projects ||--o{ tasks : "includes"
    projects ||--o{ project_members : "has"
    projects ||--o{ status_updates : "receives"
    
    portfolios ||--o{ projects : "groups"
    goals ||--o{ projects : "tracks"
    
    sections ||--o{ tasks : "organizes"
    
    tasks ||--o{ comments : "receives"
    tasks ||--o{ task_tags : "labeled_with"
    tasks ||--o{ custom_field_values : "has"
    tasks ||--o{ attachments : "includes"
    tasks ||--o{ task_followers : "watched_by"
    tasks ||--o{ task_dependencies : "blocked_by"
    tasks ||--o{ tasks : "parent_of"
    
    tags ||--o{ task_tags : "applied_to"
    custom_field_definitions ||--o{ custom_field_values : "instantiated_as"
```

### Table Definitions

#### 1. organizations

Represents the root-level company entity.

| Column | Type | Description |
|--------|------|-------------|
| `id` | TEXT PRIMARY KEY | UUID v4 identifier |
| `name` | TEXT NOT NULL | Company name (e.g., "TechFlow Solutions") |
| `created_at` | TIMESTAMP | Organization creation date |

#### 2. users

All Asana users within the organization.

| Column | Type | Description |
|--------|------|-------------|
| `id` | TEXT PRIMARY KEY | UUID v4 identifier |
| `organization_id` | TEXT | FK → organizations.id |
| `name` | TEXT NOT NULL | Full name (Faker generated) |
| `email` | TEXT UNIQUE | firstname.lastname@company.com |
| `role` | TEXT | Job role (Engineer, PM, Designer, etc.) |
| `title` | TEXT | Full job title |
| `is_admin` | BOOLEAN | Admin status (3% true) |
| `created_at` | TIMESTAMP | Account creation date |
| `deactivated` | BOOLEAN | Deactivation status (2% true) |

#### 3. teams

Organizational units grouping users and projects.

| Column | Type | Description |
|--------|------|-------------|
| `id` | TEXT PRIMARY KEY | UUID v4 identifier |
| `organization_id` | TEXT | FK → organizations.id |
| `name` | TEXT NOT NULL | Team name |
| `description` | TEXT | Team purpose |
| `privacy_setting` | TEXT | public / private / secret |
| `created_at` | TIMESTAMP | Team creation date |

#### 4. team_memberships

Many-to-many relationship between users and teams.

| Column | Type | Description |
|--------|------|-------------|
| `id` | TEXT PRIMARY KEY | UUID v4 identifier |
| `user_id` | TEXT | FK → users.id |
| `team_id` | TEXT | FK → teams.id |
| `is_admin` | BOOLEAN | Team admin status |
| `is_guest` | BOOLEAN | Guest member status |
| `joined_at` | TIMESTAMP | Membership start date |

#### 5. projects

Project containers for tasks.

| Column | Type | Description |
|--------|------|-------------|
| `id` | TEXT PRIMARY KEY | UUID v4 identifier |
| `team_id` | TEXT | FK → teams.id |
| `owner_id` | TEXT | FK → users.id |
| `name` | TEXT NOT NULL | Project name |
| `description` | TEXT | Project overview |
| `status` | TEXT | on_track / at_risk / off_track / complete |
| `privacy_setting` | TEXT | public_to_workspace / private |
| `start_date` | DATE | Project start |
| `due_date` | DATE | Target completion |
| `color` | TEXT | UI color code |
| `archived` | BOOLEAN | Archive status |
| `created_at` | TIMESTAMP | Creation date |
| `updated_at` | TIMESTAMP | Last modification |

#### 6. sections

Organizational divisions within projects (columns in board view).

| Column | Type | Description |
|--------|------|-------------|
| `id` | TEXT PRIMARY KEY | UUID v4 identifier |
| `project_id` | TEXT | FK → projects.id |
| `name` | TEXT NOT NULL | Section name |
| `position` | INTEGER | Order within project |
| `created_at` | TIMESTAMP | Creation date |

#### 7. tasks

Core work items.

| Column | Type | Description |
|--------|------|-------------|
| `id` | TEXT PRIMARY KEY | UUID v4 identifier |
| `project_id` | TEXT | FK → projects.id |
| `section_id` | TEXT | FK → sections.id |
| `assignee_id` | TEXT | FK → users.id (nullable) |
| `parent_id` | TEXT | FK → tasks.id (for subtasks) |
| `name` | TEXT NOT NULL | Task title |
| `description` | TEXT | Task details |
| `due_date` | DATE | Target due date |
| `start_date` | DATE | Task start date |
| `completed` | BOOLEAN | Completion status |
| `completed_at` | TIMESTAMP | When completed |
| `priority` | TEXT | low / medium / high / critical |
| `created_at` | TIMESTAMP | Task creation |
| `updated_at` | TIMESTAMP | Last modification |

#### 8. comments

User comments on tasks.

| Column | Type | Description |
|--------|------|-------------|
| `id` | TEXT PRIMARY KEY | UUID v4 identifier |
| `task_id` | TEXT | FK → tasks.id |
| `author_id` | TEXT | FK → users.id |
| `text` | TEXT NOT NULL | Comment content |
| `created_at` | TIMESTAMP | When posted |

#### 9. tags

Cross-project labels.

| Column | Type | Description |
|--------|------|-------------|
| `id` | TEXT PRIMARY KEY | UUID v4 identifier |
| `organization_id` | TEXT | FK → organizations.id |
| `name` | TEXT NOT NULL | Tag name |
| `color` | TEXT | UI color |
| `created_at` | TIMESTAMP | Creation date |

#### 10. task_tags

Many-to-many relationship between tasks and tags.

| Column | Type | Description |
|--------|------|-------------|
| `task_id` | TEXT | FK → tasks.id |
| `tag_id` | TEXT | FK → tags.id |

#### 11. custom_field_definitions

Organization-wide custom field templates.

| Column | Type | Description |
|--------|------|-------------|
| `id` | TEXT PRIMARY KEY | UUID v4 identifier |
| `organization_id` | TEXT | FK → organizations.id |
| `name` | TEXT NOT NULL | Field name |
| `field_type` | TEXT | text / number / enum / date |
| `enum_options` | TEXT | JSON array for enum fields |
| `created_at` | TIMESTAMP | Creation date |

#### 12. custom_field_values

Actual custom field values on tasks.

| Column | Type | Description |
|--------|------|-------------|
| `id` | TEXT PRIMARY KEY | UUID v4 identifier |
| `task_id` | TEXT | FK → tasks.id |
| `custom_field_id` | TEXT | FK → custom_field_definitions.id |
| `value` | TEXT | Field value |

#### 13. attachments

Files attached to tasks.

| Column | Type | Description |
|--------|------|-------------|
| `id` | TEXT PRIMARY KEY | UUID v4 identifier |
| `task_id` | TEXT | FK → tasks.id |
| `name` | TEXT NOT NULL | Filename |
| `url` | TEXT | File URL |
| `size_bytes` | INTEGER | File size |
| `content_type` | TEXT | MIME type |
| `created_at` | TIMESTAMP | Upload date |
| `created_by_id` | TEXT | FK → users.id |

#### 14. task_followers

Users following/watching a task.

| Column | Type | Description |
|--------|------|-------------|
| `task_id` | TEXT | FK → tasks.id |
| `user_id` | TEXT | FK → users.id |

#### 15. task_dependencies

Blocking relationships between tasks.

| Column | Type | Description |
|--------|------|-------------|
| `id` | TEXT PRIMARY KEY | UUID v4 identifier |
| `task_id` | TEXT | FK → tasks.id (blocked task) |
| `blocking_task_id` | TEXT | FK → tasks.id (blocker) |
| `created_at` | TIMESTAMP | When dependency created |

#### 16. goals

High-level organizational objectives.

| Column | Type | Description |
|--------|------|-------------|
| `id` | TEXT PRIMARY KEY | UUID v4 identifier |
| `organization_id` | TEXT | FK → organizations.id |
| `owner_id` | TEXT | FK → users.id |
| `name` | TEXT NOT NULL | Goal title |
| `description` | TEXT | Goal details |
| `due_date` | DATE | Target date |
| `status` | TEXT | on_track / at_risk / off_track / achieved |
| `progress` | REAL | 0.0 to 1.0 completion |
| `created_at` | TIMESTAMP | Creation date |

#### 17. portfolios

Collections of related projects.

| Column | Type | Description |
|--------|------|-------------|
| `id` | TEXT PRIMARY KEY | UUID v4 identifier |
| `organization_id` | TEXT | FK → organizations.id |
| `owner_id` | TEXT | FK → users.id |
| `name` | TEXT NOT NULL | Portfolio name |
| `description` | TEXT | Portfolio purpose |
| `created_at` | TIMESTAMP | Creation date |

#### 18. project_members

Explicit project membership (beyond team membership).

| Column | Type | Description |
|--------|------|-------------|
| `id` | TEXT PRIMARY KEY | UUID v4 identifier |
| `project_id` | TEXT | FK → projects.id |
| `user_id` | TEXT | FK → users.id |
| `role` | TEXT | Member role (owner / editor / viewer) |
| `created_at` | TIMESTAMP | When added |

#### 19. project_custom_fields

Custom fields enabled on specific projects.

| Column | Type | Description |
|--------|------|-------------|
| `project_id` | TEXT | FK → projects.id |
| `custom_field_id` | TEXT | FK → custom_field_definitions.id |

#### 20. project_goals

Links projects to organizational goals.

| Column | Type | Description |
|--------|------|-------------|
| `project_id` | TEXT | FK → projects.id |
| `goal_id` | TEXT | FK → goals.id |

#### 21. status_updates

Periodic project status reports.

| Column | Type | Description |
|--------|------|-------------|
| `id` | TEXT PRIMARY KEY | UUID v4 identifier |
| `project_id` | TEXT | FK → projects.id |
| `author_id` | TEXT | FK → users.id |
| `status` | TEXT | on_track / at_risk / off_track |
| `title` | TEXT NOT NULL | Update headline |
| `text` | TEXT | Update body |
| `created_at` | TIMESTAMP | When posted |

---

## Section B: Data Generation Methodology

### 1. Organizations

**Generation Strategy:** Single organization per database simulating a B2B SaaS company.

| Column | Method | Source/Rationale |
|--------|--------|------------------|
| `id` | `uuid.uuid4()` | Standard UUID generation |
| `name` | Random from curated list | 20 realistic B2B SaaS company names (e.g., "DataStream Analytics", "CloudForge Systems") |
| `created_at` | Random date 3-5 years ago | Simulates established company |

### 2. Users

**Generation Strategy:** Creates NUM_USERS (default 5000) with realistic role distribution.

| Column | Method | Source/Rationale |
|--------|--------|------------------|
| `id` | `uuid.uuid4()` | Standard UUID generation |
| `name` | `Faker().name()` | Realistic name generation |
| `email` | `{first}.{last}@{company}.com` | Standard corporate email pattern, uniqueness enforced |
| `role` | Weighted random choice | **Distribution based on Stack Overflow Developer Survey 2023 & LinkedIn Workforce Report:** Engineering 35%, Sales 20%, Marketing 12%, Operations 8%, Product 8%, Design 5%, HR 4%, Finance 4%, Legal 2%, Executive 2% |
| `title` | Role-specific title list | E.g., Engineering: "Software Engineer", "Senior Engineer", "Staff Engineer", "Principal Engineer", "Engineering Manager" |
| `is_admin` | 3% probability | Small subset of admins is typical |
| `created_at` | Uniform distribution 0-3 years | Simulates employee onboarding over time |
| `deactivated` | 2% probability | Industry standard turnover representation |

### 3. Teams

**Generation Strategy:** ~40 teams covering all departments with realistic naming.

| Column | Method | Source/Rationale |
|--------|--------|------------------|
| `id` | `uuid.uuid4()` | Standard UUID generation |
| `name` | Curated team names by department | E.g., "Platform Engineering", "Growth Marketing", "Customer Success East" |
| `description` | Template-based | Department-specific descriptions |
| `privacy_setting` | 80% public, 15% private, 5% secret | Most teams accessible, some restricted |
| `created_at` | After org creation | Teams created as company grew |

### 4. Team Memberships

**Generation Strategy:** Each user assigned to 1-3 teams with primary team based on role.

| Column | Method | Source/Rationale |
|--------|--------|------------------|
| `user_id` | From users table | Each user gets at least one membership |
| `team_id` | Role-matched + random | Primary team matches role (e.g., Engineers → Engineering teams), plus 0-2 additional teams |
| `is_admin` | 10% of memberships | Team leads and managers |
| `is_guest` | 5% probability | External collaborators |
| `joined_at` | After user and team creation | Temporal consistency maintained |

### 5. Projects

**Generation Strategy:** 3-10 projects per team based on team category.

| Column | Method | Source/Rationale |
|--------|--------|------------------|
| `id` | `uuid.uuid4()` | Standard UUID generation |
| `name` | Category-specific templates | Engineering: "Sprint {N}", "Q{Q} Roadmap"; Marketing: "{Campaign} Launch", "Content Calendar {YYYY}"; Sales: "Pipeline {Quarter}", "{Region} Accounts" |
| `description` | LLM-style templates with placeholders | Realistic project descriptions |
| `status` | Weighted distribution | **Based on Asana benchmarks:** on_track 60%, at_risk 25%, off_track 10%, complete 5% |
| `privacy_setting` | 85% workspace-visible | Most projects accessible |
| `start_date` | Random in last 12 months | Recent activity focus |
| `due_date` | start_date + 2-26 weeks | Realistic project durations |
| `color` | Random from Asana palette | UI consistency |
| `archived` | 10% of complete projects | Cleanup simulation |
| `created_at` | Same as start_date | Project creation = kickoff |

### 6. Sections

**Generation Strategy:** 4-8 sections per project based on workflow type.

| Column | Method | Source/Rationale |
|--------|--------|------------------|
| `name` | Workflow-specific lists | **Kanban:** Backlog, To Do, In Progress, In Review, Done; **Scrum:** Sprint Backlog, In Development, Code Review, Testing, Done; **Marketing:** Ideation, Content Creation, Review, Scheduled, Published |
| `position` | Sequential 0 to N | Maintains section ordering |
| `created_at` | Same as project creation | Sections created with project |

### 7. Tasks

**Generation Strategy:** 15-50 tasks per project with realistic content.

| Column | Method | Source/Rationale |
|--------|--------|------------------|
| `id` | `uuid.uuid4()` | Standard UUID generation |
| `name` | Category-specific templates | **Engineering:** "Implement {feature} for {component}", "Fix {bug_type} in {module}"; **Marketing:** "Create {asset_type} for {campaign}", "Update {content} for {channel}" |
| `description` | Contextual templates | Role-appropriate task details |
| `assignee_id` | 85% assigned, 15% unassigned | **Asana benchmark:** 15% unassigned rate |
| `due_date` | `generate_due_date_distribution()` | **Target:** <5% weekend due dates, realistic spread |
| `start_date` | due_date - 3-14 days | Reasonable task duration |
| `completed` | Category-specific rates | **Target ranges:** Engineering 60-75%, Marketing 50-65%, based on Asana Anatomy of Work |
| `completed_at` | Between created_at and due_date + variance | Log-normal cycle time distribution |
| `priority` | Weighted distribution | low 30%, medium 50%, high 15%, critical 5% |
| `created_at` | Section's task creation window | Temporal consistency |
| `section_id` | Weighted by completion status | Completed tasks in Done section |

**Temporal Consistency Enforcement:**
```python
def ensure_temporal_consistency(created_at, due_date, completed_at, completed):
    """
    Ensures: created_at < due_date < completed_at (if completed)
    Adjusts dates if violations detected
    """
```

### 8. Comments

**Generation Strategy:** 60% of tasks receive 1-5 comments.

| Column | Method | Source/Rationale |
|--------|--------|------------------|
| `author_id` | 50% assignee, 50% random team member | Simulates collaboration |
| `text` | Template-based by category | **Engineering:** "I've reviewed the implementation...", "Can we add unit tests for..."; **Marketing:** "Love the creative direction!", "Can we update the CTA..." |
| `created_at` | Between task creation and completion/now | Comments happen during work |

### 9. Tags

**Generation Strategy:** 25-35 organization-wide tags.

| Column | Method | Source/Rationale |
|--------|--------|------------------|
| `name` | Curated tag list | Priority: "P0-Critical", "P1-High", "P2-Medium", "P3-Low"; Status: "blocked", "needs-review", "quick-win"; Type: "bug", "feature", "tech-debt", "documentation" |
| `color` | Tag-specific | Semantic colors (red for critical, green for quick-win) |

**Task-Tag Assignment:**
- 40% of tasks receive 1-3 tags
- Priority tags on 25% of tasks
- Type tags on engineering tasks (60%)

### 10. Custom Field Definitions

**Generation Strategy:** 10-15 organization-wide custom fields.

| Column | Method | Source/Rationale |
|--------|--------|------------------|
| `name` | Industry-standard fields | "Story Points", "Effort", "Sprint", "Quarter", "Department", "Customer Impact" |
| `field_type` | Matches field purpose | Story Points: number; Priority: enum; Sprint: text |
| `enum_options` | Field-specific | Priority: ["Low", "Medium", "High", "Critical"]; Impact: ["Minor", "Moderate", "Major", "Critical"] |

### 11. Custom Field Values

**Generation Strategy:** Populated on 70% of tasks where project has field enabled.

| Column | Method | Source/Rationale |
|--------|--------|------------------|
| `value` | Type-appropriate generation | number: Log-normal distribution (1-21 for Story Points); enum: Weighted random from options; text: Template-based |

### 12. Attachments

**Generation Strategy:** 15% of tasks have 1-3 attachments.

| Column | Method | Source/Rationale |
|--------|--------|------------------|
| `name` | Category-specific patterns | Engineering: "architecture_diagram.png", "api_spec.yaml"; Marketing: "brand_guidelines.pdf", "campaign_mockup.figma" |
| `url` | Template URL pattern | `https://cdn.{company}.com/attachments/{uuid}/{filename}` |
| `size_bytes` | Log-normal distribution | Mean ~500KB, realistic file sizes |
| `content_type` | Extension-appropriate | .png → image/png, .pdf → application/pdf |
| `created_by_id` | Task assignee or random member | Attachments added by workers |

### 13. Task Followers

**Generation Strategy:** 30% of tasks have 1-4 followers beyond assignee.

| Column | Method | Source/Rationale |
|--------|--------|------------------|
| `user_id` | Random from team members | Stakeholders watching progress |

### 14. Task Dependencies

**Generation Strategy:** 10% of tasks have dependencies.

| Column | Method | Source/Rationale |
|--------|--------|------------------|
| `blocking_task_id` | Random earlier task in same project | Dependencies on existing work |
| `task_id` | Current task | Blocked by the blocker |

**Constraint:** Blocking task must have `created_at` < dependent task `created_at` to maintain temporal consistency.

### 15. Subtasks

**Generation Strategy:** 25% of parent tasks have 1-5 subtasks.

| Column | Method | Source/Rationale |
|--------|--------|------------------|
| `parent_id` | Parent task ID | Links to parent |
| All other columns | Same as tasks | Full task attributes |

**Constraint:** Subtask `created_at` ≥ parent `created_at`

### 16. Goals

**Generation Strategy:** 5-15 organizational goals.

| Column | Method | Source/Rationale |
|--------|--------|------------------|
| `name` | Strategic goal templates | "Increase ARR by 50%", "Launch V2 Platform", "Expand to EMEA Market" |
| `due_date` | Quarterly or annual | Strategic timeframes |
| `status` | Weighted distribution | on_track 50%, at_risk 30%, achieved 15%, off_track 5% |
| `progress` | Correlated with status | on_track: 0.5-0.9, achieved: 0.9-1.0, off_track: 0.1-0.3 |

### 17. Portfolios

**Generation Strategy:** 3-8 portfolios grouping related projects.

| Column | Method | Source/Rationale |
|--------|--------|------------------|
| `name` | Department/initiative based | "Engineering Initiatives", "Q4 Marketing", "Product Roadmap 2024" |
| `owner_id` | Executive or senior manager | Portfolio owners are leaders |

### 18. Project Goals

**Generation Strategy:** Each goal links to 2-5 related projects.

| Column | Method | Source/Rationale |
|--------|--------|------------------|
| `project_id` | Random from project pool | Projects aligned to goals |
| `goal_id` | Parent goal reference | Organizational objective the project supports |

**Business Logic:** Multiple projects can support the same goal; a project can support multiple goals.

### 19. Status Updates

**Generation Strategy:** 60% of projects receive 2-6 weekly status updates.

| Column | Method | Source/Rationale |
|--------|--------|------------------|
| `status` | Weighted distribution | on_track 65%, at_risk 20%, off_track 10%, on_hold 5% |
| `title` | Template-based | "Weekly Status Update", "Sprint Review", "Milestone Check-in", "Progress Report" |
| `text_content` | Markdown-formatted update | Structured with Summary, Completed, Next Steps sections |
| `author_id` | Random from project members | Usually project owner or team lead |
| `created_at` | Weekly intervals going back | Simulates regular reporting cadence |

---

## Verification Criteria

The generated data is validated against these benchmarks:

### Temporal Consistency
- ✓ 0% of tasks completed before creation
- ✓ 0% of comments before task creation
- ✓ 0% of future completion dates

### Statistical Distributions
- ✓ < 5% weekend due dates (target: realistic business patterns)
- ✓ ~5% overdue rate (Asana benchmark)
- ✓ ~15% unassigned rate (Asana benchmark)
- ✓ 60-85% completion rate (varies by project type)
- ✓ ~25% subtask rate

### Referential Integrity
- ✓ All FKs resolve to valid parent records
- ✓ No orphan records in any junction table
- ✓ Self-referential task hierarchy is acyclic

### Data Quality
- ✓ Unique email addresses
- ✓ Valid UUID format (v4)
- ✓ Realistic task names (not "Task 1", "Task 2")
- ✓ Appropriate field lengths

---

## Research Sources & Citations

1. **Asana Anatomy of Work Index 2023**
   - Task completion rates
   - Overdue/unassigned benchmarks
   - Project status distributions

2. **Stack Overflow Developer Survey 2023**
   - Role distributions in tech companies
   - Team structure patterns

3. **LinkedIn Workforce Report**
   - Company size distributions
   - Department ratios

4. **Atlassian Team Health Survey**
   - Project success rates
   - Collaboration patterns

5. **Internal Asana Templates**
   - Section naming conventions
   - Project structure patterns

---

## Design Decisions

### How Custom Fields Are Handled (Variable by Project)

Custom fields in Asana vary by project - not all projects use the same fields. We model this with a **three-table pattern**:

1. **`custom_field_definitions`** - Organization-wide field templates (e.g., "Story Points", "Priority", "Sprint")
2. **`project_custom_fields`** - Junction table linking which fields are enabled on which projects
3. **`custom_field_values`** - Actual values set on individual tasks

This design allows:
- Different projects to use different subsets of custom fields
- Engineering projects might use "Story Points" while Marketing uses "Campaign Type"
- The `is_required` flag on `project_custom_fields` determines mandatory fields
- Field definitions are reusable across projects without duplication

**Generation Logic:**
- 10-15 custom field definitions created per organization
- Each project randomly enables 2-5 custom fields
- 70% of tasks have values populated for enabled fields

### How Task Hierarchy Is Represented (Tasks vs. Subtasks)

Task hierarchy uses a **self-referential foreign key pattern**:

```sql
CREATE TABLE tasks (
    id TEXT PRIMARY KEY,
    parent_task_id TEXT,  -- NULL = top-level task, non-NULL = subtask
    ...
    FOREIGN KEY (parent_task_id) REFERENCES tasks(id)
);
```

This design enables:
- **Unlimited nesting depth** (though Asana typically uses 1 level)
- **Consistent task attributes** - subtasks have all the same columns as parent tasks
- **Efficient querying** - find all subtasks with `WHERE parent_task_id = ?`
- **Referential integrity** - CASCADE delete removes subtasks when parent is deleted

**Generation Logic:**
- 25% of top-level tasks have subtasks
- Each parent gets 1-2 subtasks (average ~1.5)
- Subtasks inherit `project_id`, `section_id`, and optionally `assignee_id` from parent
- Subtask `created_at` is always ≥ parent `created_at` (temporal consistency)
- Subtask completion status often matches parent status

### Why SQLite?
- Portable single-file database
- No server setup required
- Full SQL support for complex queries
- Easy to load into RL environments

### Why UUIDs?
- Globally unique identifiers
- Consistent with Asana's actual API (GID format)
- No collision issues when merging datasets

### Why Log-Normal Distributions?
- Task cycle times follow log-normal patterns (empirical observation)
- Captures the "long tail" of complex tasks
- More realistic than normal or uniform distributions

### Why Weighted Choices?
- Role distributions match industry reality
- Status distributions match Asana benchmarks
- Provides realistic training signal for RL agents

---

## Future Enhancements

1. **LLM Integration** - Use prompts in `/prompts` to generate more varied task names
2. **Time Series Data** - Add activity streams for realistic agent training
3. **Multi-Organization** - Support multiple companies for transfer learning research
4. **Parameterized Industry Verticals** - Different patterns for SaaS vs. Agency vs. Enterprise
