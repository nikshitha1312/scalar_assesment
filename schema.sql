-- ============================================================================
-- Asana Simulation Database Schema
-- High-Quality Seed Data for RL Environment
-- Simulating a B2B SaaS company with 5000-10000 employees
-- ============================================================================

-- Enable Foreign Key support
PRAGMA foreign_keys = ON;

-- ============================================================================
-- ORGANIZATIONS / WORKSPACES
-- ============================================================================
-- Top-level container for the company. Organizations are for companies 
-- with verified email domains.
CREATE TABLE organizations (
    id TEXT PRIMARY KEY,                    -- UUIDv4 (Asana GID format)
    name TEXT NOT NULL,                     -- Company name (e.g., "Stripe")
    domain TEXT NOT NULL UNIQUE,            -- Email domain (e.g., "stripe.com")
    industry TEXT,                          -- Industry vertical
    employee_count INTEGER,                 -- Company size
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- USERS
-- ============================================================================
-- Members of the workspace with profiles and roles
CREATE TABLE users (
    id TEXT PRIMARY KEY,                    -- UUIDv4
    organization_id TEXT NOT NULL,
    name TEXT NOT NULL,                     -- Full name
    email TEXT NOT NULL UNIQUE,             -- Work email
    role TEXT CHECK(role IN ('Engineering', 'Product', 'Design', 'Marketing', 'Sales', 'Operations', 'Leadership', 'HR', 'Finance', 'Legal')),
    title TEXT,                             -- Job title
    department TEXT,                        -- Department name
    is_active BOOLEAN DEFAULT 1,            -- Account status
    profile_photo_url TEXT,                 -- Avatar URL
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_active_at TIMESTAMP,               -- Last activity timestamp
    FOREIGN KEY (organization_id) REFERENCES organizations(id) ON DELETE CASCADE
);

-- ============================================================================
-- TEAMS
-- ============================================================================
-- Groups of users within a workspace who collaborate on projects
CREATE TABLE teams (
    id TEXT PRIMARY KEY,                    -- UUIDv4
    organization_id TEXT NOT NULL,
    name TEXT NOT NULL,                     -- Team name
    description TEXT,                       -- Team description
    visibility TEXT CHECK(visibility IN ('public', 'private', 'hidden')) DEFAULT 'public',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (organization_id) REFERENCES organizations(id) ON DELETE CASCADE
);

-- ============================================================================
-- TEAM MEMBERSHIPS
-- ============================================================================
-- Many-to-Many relationship between Users and Teams
CREATE TABLE team_memberships (
    user_id TEXT NOT NULL,
    team_id TEXT NOT NULL,
    role TEXT CHECK(role IN ('member', 'admin', 'owner')) DEFAULT 'member',
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, team_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE CASCADE
);

-- ============================================================================
-- PROJECTS
-- ============================================================================
-- A collection of tasks organized around a goal, initiative, or workstream
CREATE TABLE projects (
    id TEXT PRIMARY KEY,                    -- UUIDv4
    team_id TEXT NOT NULL,
    owner_id TEXT,                          -- Project owner (User)
    name TEXT NOT NULL,                     -- Project name
    description TEXT,                       -- Rich text description
    notes TEXT,                             -- Additional project notes
    color TEXT,                             -- Color code for UI
    status TEXT CHECK(status IN ('On Track', 'At Risk', 'Off Track', 'On Hold', 'Complete', 'Archived')),
    privacy_setting TEXT CHECK(privacy_setting IN ('public', 'private')) DEFAULT 'public',
    start_date DATE,                        -- Project start date
    due_date DATE,                          -- Project deadline
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    modified_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    archived BOOLEAN DEFAULT 0,
    archived_at TIMESTAMP,
    FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE CASCADE,
    FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE SET NULL
);

-- ============================================================================
-- SECTIONS
-- ============================================================================
-- Subdivisions within a project (e.g., "To Do", "In Progress", "Done")
CREATE TABLE sections (
    id TEXT PRIMARY KEY,                    -- UUIDv4
    project_id TEXT NOT NULL,
    name TEXT NOT NULL,                     -- Section name
    position_order INTEGER NOT NULL,        -- Visual ordering (0-indexed)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
);

-- ============================================================================
-- TASKS
-- ============================================================================
-- The fundamental unit of work; includes subtask support via self-reference
CREATE TABLE tasks (
    id TEXT PRIMARY KEY,                    -- UUIDv4
    project_id TEXT NOT NULL,
    section_id TEXT,                        -- Section within project
    assignee_id TEXT,                       -- Assigned user
    parent_task_id TEXT,                    -- Self-reference for subtasks (NULL = top-level)
    name TEXT NOT NULL,                     -- Task title
    description TEXT,                       -- Rich text description (HTML/Markdown)
    priority TEXT CHECK(priority IN ('Low', 'Medium', 'High', 'Urgent')),
    status TEXT CHECK(status IN ('To Do', 'In Progress', 'Blocked', 'In Review', 'Complete')),
    due_date DATE,                          -- Task deadline
    start_date DATE,                        -- Task start date
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    modified_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed BOOLEAN DEFAULT 0,
    completed_at TIMESTAMP,
    likes_count INTEGER DEFAULT 0,          -- Engagement metric
    num_subtasks INTEGER DEFAULT 0,         -- Denormalized count
    is_milestone BOOLEAN DEFAULT 0,         -- Milestone marker
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
    FOREIGN KEY (section_id) REFERENCES sections(id) ON DELETE SET NULL,
    FOREIGN KEY (assignee_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (parent_task_id) REFERENCES tasks(id) ON DELETE CASCADE,
    CHECK (completed_at IS NULL OR (completed = 1 AND completed_at >= created_at))
);

-- ============================================================================
-- COMMENTS (Stories/Activity)
-- ============================================================================
-- Activity and discussion on tasks
CREATE TABLE comments (
    id TEXT PRIMARY KEY,                    -- UUIDv4
    task_id TEXT NOT NULL,
    author_id TEXT NOT NULL,
    content TEXT NOT NULL,                  -- Comment text
    is_edited BOOLEAN DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    modified_at TIMESTAMP,
    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE,
    FOREIGN KEY (author_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ============================================================================
-- TAGS
-- ============================================================================
-- Labels that can be applied across projects
CREATE TABLE tags (
    id TEXT PRIMARY KEY,                    -- UUIDv4
    organization_id TEXT NOT NULL,
    name TEXT NOT NULL,                     -- Tag name
    color TEXT,                             -- Color code
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (organization_id) REFERENCES organizations(id) ON DELETE CASCADE,
    UNIQUE(organization_id, name)
);

-- ============================================================================
-- TASK TAGS
-- ============================================================================
-- Many-to-Many relationship between Tasks and Tags
CREATE TABLE task_tags (
    task_id TEXT NOT NULL,
    tag_id TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (task_id, tag_id),
    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE
);

-- ============================================================================
-- CUSTOM FIELD DEFINITIONS
-- ============================================================================
-- User-defined fields for tracking additional metadata (priority, effort, etc.)
CREATE TABLE custom_field_definitions (
    id TEXT PRIMARY KEY,                    -- UUIDv4
    organization_id TEXT NOT NULL,
    name TEXT NOT NULL,                     -- Field name (e.g., "Story Points")
    description TEXT,
    field_type TEXT NOT NULL CHECK(field_type IN ('text', 'number', 'enum', 'date', 'people', 'currency')),
    is_required BOOLEAN DEFAULT 0,
    enum_options TEXT,                      -- JSON array for enum types
    precision INTEGER,                      -- Decimal precision for numbers
    currency_code TEXT,                     -- For currency fields (e.g., "USD")
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (organization_id) REFERENCES organizations(id) ON DELETE CASCADE
);

-- ============================================================================
-- CUSTOM FIELD VALUES
-- ============================================================================
-- Custom field values per task
CREATE TABLE custom_field_values (
    id TEXT PRIMARY KEY,                    -- UUIDv4
    task_id TEXT NOT NULL,
    field_definition_id TEXT NOT NULL,
    value_text TEXT,                        -- For text fields
    value_number REAL,                      -- For number/currency fields
    value_date DATE,                        -- For date fields
    value_enum TEXT,                        -- Selected enum option
    value_people TEXT,                      -- JSON array of user IDs
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    modified_at TIMESTAMP,
    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE,
    FOREIGN KEY (field_definition_id) REFERENCES custom_field_definitions(id) ON DELETE CASCADE,
    UNIQUE(task_id, field_definition_id)
);

-- ============================================================================
-- PROJECT CUSTOM FIELDS
-- ============================================================================
-- Which custom fields are enabled for which projects
CREATE TABLE project_custom_fields (
    project_id TEXT NOT NULL,
    field_definition_id TEXT NOT NULL,
    is_required BOOLEAN DEFAULT 0,
    position_order INTEGER DEFAULT 0,
    PRIMARY KEY (project_id, field_definition_id),
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
    FOREIGN KEY (field_definition_id) REFERENCES custom_field_definitions(id) ON DELETE CASCADE
);

-- ============================================================================
-- ATTACHMENTS
-- ============================================================================
-- Files attached to tasks
CREATE TABLE attachments (
    id TEXT PRIMARY KEY,                    -- UUIDv4
    task_id TEXT NOT NULL,
    uploader_id TEXT NOT NULL,
    name TEXT NOT NULL,                     -- File name
    file_type TEXT,                         -- MIME type
    file_size INTEGER,                      -- Size in bytes
    download_url TEXT,                      -- Simulated URL
    source TEXT CHECK(source IN ('upload', 'google_drive', 'dropbox', 'box', 'onedrive')) DEFAULT 'upload',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE,
    FOREIGN KEY (uploader_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ============================================================================
-- TASK FOLLOWERS
-- ============================================================================
-- Users following a task for notifications
CREATE TABLE task_followers (
    task_id TEXT NOT NULL,
    user_id TEXT NOT NULL,
    followed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (task_id, user_id),
    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ============================================================================
-- PROJECT MEMBERS
-- ============================================================================
-- Users who are members of a project (beyond team membership)
CREATE TABLE project_members (
    project_id TEXT NOT NULL,
    user_id TEXT NOT NULL,
    role TEXT CHECK(role IN ('viewer', 'editor', 'owner')) DEFAULT 'editor',
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (project_id, user_id),
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ============================================================================
-- TASK DEPENDENCIES
-- ============================================================================
-- Dependencies between tasks (blocked by relationships)
CREATE TABLE task_dependencies (
    dependent_task_id TEXT NOT NULL,        -- Task that is blocked
    prerequisite_task_id TEXT NOT NULL,     -- Task that must complete first
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (dependent_task_id, prerequisite_task_id),
    FOREIGN KEY (dependent_task_id) REFERENCES tasks(id) ON DELETE CASCADE,
    FOREIGN KEY (prerequisite_task_id) REFERENCES tasks(id) ON DELETE CASCADE
);

-- ============================================================================
-- GOALS
-- ============================================================================
-- Company/Team level goals that projects align to
CREATE TABLE goals (
    id TEXT PRIMARY KEY,                    -- UUIDv4
    organization_id TEXT NOT NULL,
    team_id TEXT,                           -- Optional: team-level goal
    owner_id TEXT,
    name TEXT NOT NULL,
    description TEXT,
    status TEXT CHECK(status IN ('On Track', 'At Risk', 'Off Track', 'Achieved', 'Missed', 'Dropped')),
    progress_percent INTEGER DEFAULT 0 CHECK(progress_percent >= 0 AND progress_percent <= 100),
    start_date DATE,
    due_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (organization_id) REFERENCES organizations(id) ON DELETE CASCADE,
    FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE SET NULL,
    FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE SET NULL
);

-- ============================================================================
-- PROJECT GOALS
-- ============================================================================
-- Link projects to goals
CREATE TABLE project_goals (
    project_id TEXT NOT NULL,
    goal_id TEXT NOT NULL,
    PRIMARY KEY (project_id, goal_id),
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
    FOREIGN KEY (goal_id) REFERENCES goals(id) ON DELETE CASCADE
);

-- ============================================================================
-- PORTFOLIOS
-- ============================================================================
-- Collections of projects for executive-level tracking
CREATE TABLE portfolios (
    id TEXT PRIMARY KEY,                    -- UUIDv4
    organization_id TEXT NOT NULL,
    owner_id TEXT,
    name TEXT NOT NULL,
    description TEXT,
    color TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (organization_id) REFERENCES organizations(id) ON DELETE CASCADE,
    FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE SET NULL
);

-- ============================================================================
-- PORTFOLIO PROJECTS
-- ============================================================================
CREATE TABLE portfolio_projects (
    portfolio_id TEXT NOT NULL,
    project_id TEXT NOT NULL,
    position_order INTEGER DEFAULT 0,
    PRIMARY KEY (portfolio_id, project_id),
    FOREIGN KEY (portfolio_id) REFERENCES portfolios(id) ON DELETE CASCADE,
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
);

-- ============================================================================
-- STATUS UPDATES
-- ============================================================================
-- Project status updates/reports
CREATE TABLE status_updates (
    id TEXT PRIMARY KEY,                    -- UUIDv4
    project_id TEXT NOT NULL,
    author_id TEXT NOT NULL,
    title TEXT NOT NULL,
    status TEXT CHECK(status IN ('On Track', 'At Risk', 'Off Track', 'On Hold', 'Complete')),
    text_content TEXT,                      -- Update narrative
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
    FOREIGN KEY (author_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ============================================================================
-- INDICES FOR PERFORMANCE
-- ============================================================================
CREATE INDEX idx_users_org ON users(organization_id);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);

CREATE INDEX idx_teams_org ON teams(organization_id);

CREATE INDEX idx_projects_team ON projects(team_id);
CREATE INDEX idx_projects_owner ON projects(owner_id);
CREATE INDEX idx_projects_status ON projects(status);
CREATE INDEX idx_projects_due ON projects(due_date);

CREATE INDEX idx_sections_project ON sections(project_id);

CREATE INDEX idx_tasks_project ON tasks(project_id);
CREATE INDEX idx_tasks_section ON tasks(section_id);
CREATE INDEX idx_tasks_assignee ON tasks(assignee_id);
CREATE INDEX idx_tasks_parent ON tasks(parent_task_id);
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_due ON tasks(due_date);
CREATE INDEX idx_tasks_completed ON tasks(completed);
CREATE INDEX idx_tasks_created ON tasks(created_at);

CREATE INDEX idx_comments_task ON comments(task_id);
CREATE INDEX idx_comments_author ON comments(author_id);

CREATE INDEX idx_tags_org ON tags(organization_id);

CREATE INDEX idx_attachments_task ON attachments(task_id);

CREATE INDEX idx_custom_fields_org ON custom_field_definitions(organization_id);
CREATE INDEX idx_custom_values_task ON custom_field_values(task_id);

CREATE INDEX idx_goals_org ON goals(organization_id);
CREATE INDEX idx_goals_team ON goals(team_id);
