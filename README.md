# Asana Simulation Data Generator

> High-Quality Seed Data for Reinforcement Learning Environment

This repository generates realistic seed data simulating a **B2B SaaS company's Asana workspace** with 5,000-10,000 employees. The generated data is designed to train and evaluate AI agents on project management workflows.

## 🎯 Overview

This project creates a complete simulation of an enterprise Asana workspace including:

- **Organizations** with realistic company profiles
- **Teams** organized by department (Engineering, Sales, Marketing, etc.)
- **Users** with role-based distributions matching industry standards
- **Projects** with sections following Kanban, Scrum, and custom workflows
- **Tasks** with subtasks, realistic completion patterns, and temporal consistency
- **Comments** simulating team collaboration
- **Custom Fields** for tracking story points, effort, priority, etc.
- **Tags** for cross-project organization
- **Goals** and **Portfolios** for executive tracking
- **Attachments** and **Dependencies**

## 📊 Key Statistics

| Entity | Target Count | Notes |
|--------|-------------|-------|
| Users | 5,000-10,000 | Configurable via `NUM_USERS` |
| Teams | ~40 | Based on organizational structure |
| Projects | 200-400 | 3-10 per team |
| Tasks | 10,000+ | 15-50 per project |
| Comments | 6,000+ | 60% of tasks have comments |
| Subtasks | ~2,500 | 25% of tasks have subtasks |

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- pip

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd Seed_Data

# Install dependencies
pip install -r requirements.txt
```

### Generate Data

```bash
# Run with default settings (5000 users)
python -m src.main

# Run with custom user count
python -m src.main --users 7500

# Quiet mode (minimal output)
python -m src.main --quiet
```

### Verify Data Quality

```bash
python -m src.verify_data
```

### Output

The generated SQLite database will be saved to:
```
output/asana_simulation.sqlite
```

## 📁 Project Structure

```
├── README.md                    # This file
├── documentation.md             # Detailed methodology documentation
├── requirements.txt             # Python dependencies
├── schema.sql                   # Complete SQLite DDL schema
├── .env.example                 # Environment configuration template
├── src/
│   ├── main.py                  # Entry point / orchestration
│   ├── verify_data.py           # Data quality verification
│   ├── generators/              # Data generation modules
│   │   ├── users.py             # Users, teams, organization
│   │   ├── projects.py          # Projects, sections, goals
│   │   └── tasks.py             # Tasks, comments, attachments
│   ├── scrapers/                # Seed data sources
│   │   └── seed_data.py         # Curated realistic data
│   ├── utils/                   # Utility functions
│   │   ├── db.py                # Database connections
│   │   └── helpers.py           # Date/distribution helpers
│   └── models/                  # (Optional) Data models
├── prompts/                     # LLM prompt templates
│   ├── task_names.md            # Task name generation prompts
│   └── descriptions.md          # Description generation prompts
└── output/
    └── asana_simulation.sqlite  # Generated database
```

## ⚙️ Configuration

Copy `.env.example` to `.env` and customize:

```bash
cp .env.example .env
```

Key configuration options:

| Variable | Default | Description |
|----------|---------|-------------|
| `NUM_USERS` | 5000 | Number of users to generate |
| `MIN_PROJECTS_PER_TEAM` | 3 | Minimum projects per team |
| `MAX_PROJECTS_PER_TEAM` | 10 | Maximum projects per team |
| `MIN_TASKS_PER_PROJECT` | 15 | Minimum tasks per project |
| `MAX_TASKS_PER_PROJECT` | 50 | Maximum tasks per project |
| `SUBTASK_PROBABILITY` | 0.25 | Probability of task having subtasks |
| `COMMENT_PROBABILITY` | 0.60 | Probability of task having comments |

## 📈 Data Realism Features

### Temporal Consistency
- Tasks cannot be completed before creation
- Comments appear after task creation
- Due dates follow business day patterns (< 5% on weekends)

### Distribution Alignment
- **Overdue rate**: ~5% of tasks (matching Asana benchmarks)
- **Unassigned rate**: ~15% of tasks
- **Completion rate**: 50-75% depending on project type
- **Subtask rate**: ~25% of parent tasks

### Role-Based Generation
- **Engineering**: 35% of workforce
- **Sales**: 20%
- **Marketing**: 12%
- **Operations**: 8%
- **Product**: 8%
- Other departments: remaining

### Realistic Patterns
- Task names follow engineering patterns (component-action-subject)
- Project names derived from real Asana templates
- Comments simulate actual team communication

## 🔍 Verification

The verification script checks:

1. **Temporal Consistency**
   - No tasks completed before creation
   - No future completion dates
   - Comments after task creation

2. **Referential Integrity**
   - All foreign keys resolve correctly
   - No orphan records

3. **Statistical Distributions**
   - Weekend due date rate
   - Overdue task rate
   - Unassigned task rate
   - Completion rate

4. **Business Logic**
   - All projects have sections
   - Users have team memberships
   - Role distribution is realistic

5. **Data Quality**
   - Task names are realistic (not generic)
   - Unique email addresses
   - Valid UUID format

## 📚 Documentation

See [documentation.md](documentation.md) for:
- Complete database schema with ERD
- Column-by-column data generation methodology
- Research sources and benchmarks
- Design decisions and rationale

## 🛠️ Development

### Adding New Generators

1. Create a new file in `src/generators/`
2. Import utilities from `src/utils/`
3. Add the generator call to `src/main.py`

### Extending Seed Data

Edit `src/scrapers/seed_data.py` to add:
- New task templates
- Company names
- Role distributions
- Tag definitions

## 📊 Sample Queries

```sql
-- Get overdue tasks by project
SELECT p.name as project, COUNT(t.id) as overdue_count
FROM tasks t
JOIN projects p ON t.project_id = p.id
WHERE t.completed = 0 
  AND t.due_date < date('now')
GROUP BY p.id
ORDER BY overdue_count DESC;

-- Get task completion rates by team
SELECT tm.name as team, 
       COUNT(CASE WHEN t.completed = 1 THEN 1 END) * 100.0 / COUNT(*) as completion_rate
FROM tasks t
JOIN projects p ON t.project_id = p.id
JOIN teams tm ON p.team_id = tm.id
GROUP BY tm.id;

-- Get user workload distribution
SELECT u.name, u.role, COUNT(t.id) as assigned_tasks
FROM users u
LEFT JOIN tasks t ON u.id = t.assignee_id AND t.completed = 0
GROUP BY u.id
ORDER BY assigned_tasks DESC
LIMIT 20;
```

## 📝 License

This project is created for the Research Scientist Internship assignment.

## 👤 Author

Generated for Antigravity AI evaluation.
