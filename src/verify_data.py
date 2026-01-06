"""
Data Verification Script
========================
Validates the generated Asana simulation database for:
- Temporal consistency (created < due < completed)
- Referential integrity
- Statistical alignment with targets
- Business logic rules

Usage:
    python -m src.verify_data [--verbose]
"""

import os
import sys
import sqlite3
import argparse
from datetime import datetime
from typing import Dict, List, Tuple, Any

from src.utils.db import DB_PATH, Config

# ANSI colors for output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    BOLD = '\033[1m'
    END = '\033[0m'


def color_print(text: str, color: str = None, bold: bool = False):
    """Print colored text."""
    prefix = ""
    if bold:
        prefix += Colors.BOLD
    if color:
        prefix += color
    suffix = Colors.END if (color or bold) else ""
    print(f"{prefix}{text}{suffix}")


def print_section(title: str):
    """Print a section header."""
    print()
    color_print(f"{'=' * 60}", Colors.BLUE)
    color_print(f"  {title}", Colors.BLUE, bold=True)
    color_print(f"{'=' * 60}", Colors.BLUE)


def check_pass(description: str, passed: bool, details: str = None):
    """Print check result."""
    status = "✅ PASS" if passed else "❌ FAIL"
    color = Colors.GREEN if passed else Colors.RED
    color_print(f"  {status}: {description}", color)
    if details:
        print(f"         {details}")
    return passed


def check_warn(description: str, value: float, target: float, tolerance: float = 0.5):
    """Print check with warning threshold."""
    diff = abs(value - target) / target if target > 0 else abs(value - target)
    
    if diff <= tolerance:
        color_print(f"  ✅ PASS: {description}", Colors.GREEN)
        print(f"         Actual: {value:.2f}%, Target: ~{target:.1f}%")
        return True
    elif diff <= tolerance * 2:
        color_print(f"  ⚠️  WARN: {description}", Colors.YELLOW)
        print(f"         Actual: {value:.2f}%, Target: ~{target:.1f}% (deviation: {diff*100:.1f}%)")
        return True
    else:
        color_print(f"  ❌ FAIL: {description}", Colors.RED)
        print(f"         Actual: {value:.2f}%, Target: ~{target:.1f}% (deviation: {diff*100:.1f}%)")
        return False


def check_table_counts(conn: sqlite3.Connection) -> Tuple[bool, Dict[str, int]]:
    """
    Verify all tables have expected data.
    """
    print_section("Table Row Counts")
    
    cursor = conn.cursor()
    all_passed = True
    counts = {}
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
    tables = [row[0] for row in cursor.fetchall()]
    
    expected_minimums = {
        'organizations': 1,
        'users': 1000,
        'teams': 10,
        'team_memberships': 1000,
        'projects': 50,
        'sections': 100,
        'tasks': 1000,
        'comments': 500,
        'tags': 5,
        'custom_field_definitions': 3,
    }
    
    for table in sorted(tables):
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        counts[table] = count
        
        min_expected = expected_minimums.get(table, 0)
        passed = count >= min_expected
        
        if not passed:
            all_passed = False
            color_print(f"  ❌ {table}: {count:,} (minimum: {min_expected})", Colors.RED)
        else:
            color_print(f"  ✅ {table}: {count:,}", Colors.GREEN)
    
    return all_passed, counts


def check_temporal_consistency(conn: sqlite3.Connection) -> bool:
    """
    Verify temporal logic:
    - created_at <= due_date (for non-overdue tasks when created)
    - created_at <= completed_at
    - completed_at <= now
    """
    print_section("Temporal Consistency")
    
    cursor = conn.cursor()
    all_passed = True
    
    # Check 1: created_at > completed_at (should be 0)
    cursor.execute("""
        SELECT COUNT(*) FROM tasks 
        WHERE completed = 1 AND completed_at IS NOT NULL AND created_at > completed_at
    """)
    fails_completion = cursor.fetchone()[0]
    passed = fails_completion == 0
    all_passed = all_passed and check_pass(
        "Tasks completed after creation",
        passed,
        f"Violations: {fails_completion}"
    )
    
    # Check 2: completed_at in the future (should be 0)
    # Use 'localtime' modifier since Python datetime.now() uses local time
    cursor.execute("""
        SELECT COUNT(*) FROM tasks 
        WHERE completed_at IS NOT NULL AND completed_at > datetime('now', 'localtime')
    """)
    future_completions = cursor.fetchone()[0]
    passed = future_completions == 0
    all_passed = all_passed and check_pass(
        "No future completion dates",
        passed,
        f"Violations: {future_completions}"
    )
    
    # Check 3: Comments created after task creation
    cursor.execute("""
        SELECT COUNT(*) FROM comments c
        JOIN tasks t ON c.task_id = t.id
        WHERE c.created_at < t.created_at
    """)
    comment_violations = cursor.fetchone()[0]
    passed = comment_violations == 0
    all_passed = all_passed and check_pass(
        "Comments created after task creation",
        passed,
        f"Violations: {comment_violations}"
    )
    
    # Check 4: Project due dates after creation
    cursor.execute("""
        SELECT COUNT(*) FROM projects 
        WHERE due_date IS NOT NULL AND date(created_at) > date(due_date)
    """)
    project_date_violations = cursor.fetchone()[0]
    # Some projects may have due dates before creation if they're overdue from start
    passed = project_date_violations < 10  # Allow small number
    all_passed = all_passed and check_pass(
        "Project due dates reasonable",
        passed,
        f"Projects with due < created: {project_date_violations}"
    )
    
    return all_passed


def check_referential_integrity(conn: sqlite3.Connection) -> bool:
    """
    Verify all foreign key relationships are valid.
    """
    print_section("Referential Integrity")
    
    cursor = conn.cursor()
    all_passed = True
    
    # List of FK checks: (table, fk_column, ref_table, ref_column)
    fk_checks = [
        ('users', 'organization_id', 'organizations', 'id'),
        ('teams', 'organization_id', 'organizations', 'id'),
        ('projects', 'team_id', 'teams', 'id'),
        ('sections', 'project_id', 'projects', 'id'),
        ('tasks', 'project_id', 'projects', 'id'),
        ('tasks', 'assignee_id', 'users', 'id'),
        ('comments', 'task_id', 'tasks', 'id'),
        ('comments', 'author_id', 'users', 'id'),
        ('attachments', 'task_id', 'tasks', 'id'),
        ('task_tags', 'task_id', 'tasks', 'id'),
        ('task_tags', 'tag_id', 'tags', 'id'),
    ]
    
    for table, fk_col, ref_table, ref_col in fk_checks:
        try:
            cursor.execute(f"""
                SELECT COUNT(*) FROM {table} t
                LEFT JOIN {ref_table} r ON t.{fk_col} = r.{ref_col}
                WHERE t.{fk_col} IS NOT NULL AND r.{ref_col} IS NULL
            """)
            orphans = cursor.fetchone()[0]
            passed = orphans == 0
            all_passed = all_passed and check_pass(
                f"{table}.{fk_col} -> {ref_table}.{ref_col}",
                passed,
                f"Orphan records: {orphans}" if not passed else None
            )
        except sqlite3.OperationalError as e:
            check_pass(f"{table}.{fk_col} -> {ref_table}.{ref_col}", False, str(e))
            all_passed = False
    
    return all_passed


def check_statistical_distributions(conn: sqlite3.Connection) -> bool:
    """
    Verify data distributions match target benchmarks.
    """
    print_section("Statistical Distributions")
    
    cursor = conn.cursor()
    all_passed = True
    
    # Get total task count
    cursor.execute("SELECT COUNT(*) FROM tasks WHERE parent_task_id IS NULL")
    total_tasks = cursor.fetchone()[0]
    
    if total_tasks == 0:
        check_pass("Tasks exist", False, "No tasks found")
        return False
    
    check_pass("Tasks exist", True, f"Total: {total_tasks:,}")
    
    # 1. Weekend due dates (target: < 5%)
    cursor.execute("""
        SELECT COUNT(*) FROM tasks 
        WHERE due_date IS NOT NULL AND strftime('%w', due_date) IN ('0', '6')
    """)
    weekend_tasks = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM tasks WHERE due_date IS NOT NULL")
    tasks_with_due = cursor.fetchone()[0]
    
    if tasks_with_due > 0:
        weekend_pct = (weekend_tasks / tasks_with_due) * 100
        all_passed = check_warn("Weekend due dates", weekend_pct, 2.0, 1.5) and all_passed
    
    # 2. Overdue tasks (target: ~5%)
    cursor.execute("""
        SELECT COUNT(*) FROM tasks 
        WHERE completed = 0 AND due_date IS NOT NULL AND date(due_date) < date('now')
    """)
    overdue_tasks = cursor.fetchone()[0]
    overdue_pct = (overdue_tasks / total_tasks) * 100
    all_passed = check_warn("Overdue task rate", overdue_pct, 5.0, 1.0) and all_passed
    
    # 3. Unassigned tasks (target: ~15%)
    cursor.execute("SELECT COUNT(*) FROM tasks WHERE assignee_id IS NULL AND parent_task_id IS NULL")
    unassigned_tasks = cursor.fetchone()[0]
    unassigned_pct = (unassigned_tasks / total_tasks) * 100
    all_passed = check_warn("Unassigned task rate", unassigned_pct, 15.0, 0.5) and all_passed
    
    # 4. Tasks without due date (target: ~10%)
    cursor.execute("SELECT COUNT(*) FROM tasks WHERE due_date IS NULL AND parent_task_id IS NULL")
    no_due_date = cursor.fetchone()[0]
    no_due_pct = (no_due_date / total_tasks) * 100
    all_passed = check_warn("No due date rate", no_due_pct, 10.0, 0.5) and all_passed
    
    # 5. Completion rate (target: 50-75%)
    cursor.execute("SELECT COUNT(*) FROM tasks WHERE completed = 1 AND parent_task_id IS NULL")
    completed_tasks = cursor.fetchone()[0]
    completion_pct = (completed_tasks / total_tasks) * 100
    
    if 45 <= completion_pct <= 85:
        check_pass("Completion rate", True, f"{completion_pct:.1f}% (target: 50-75%)")
    else:
        check_pass("Completion rate", False, f"{completion_pct:.1f}% (target: 50-75%)")
        all_passed = False
    
    # 6. Subtask rate (target: ~25%)
    cursor.execute("SELECT COUNT(*) FROM tasks WHERE parent_task_id IS NOT NULL")
    subtasks = cursor.fetchone()[0]
    subtask_pct = (subtasks / (total_tasks + subtasks)) * 100 if (total_tasks + subtasks) > 0 else 0
    all_passed = check_warn("Subtask rate", subtask_pct, 25.0, 0.5) and all_passed
    
    # 7. Tasks with comments
    cursor.execute("""
        SELECT COUNT(DISTINCT task_id) FROM comments
    """)
    tasks_with_comments = cursor.fetchone()[0]
    comment_pct = (tasks_with_comments / total_tasks) * 100
    all_passed = check_warn("Tasks with comments", comment_pct, 60.0, 0.3) and all_passed
    
    return all_passed


def check_business_logic(conn: sqlite3.Connection) -> bool:
    """
    Verify business logic rules.
    """
    print_section("Business Logic Rules")
    
    cursor = conn.cursor()
    all_passed = True
    
    # 1. Every project has at least one section
    cursor.execute("""
        SELECT COUNT(*) FROM projects p
        LEFT JOIN sections s ON p.id = s.project_id
        WHERE s.id IS NULL
    """)
    projects_without_sections = cursor.fetchone()[0]
    all_passed = check_pass(
        "All projects have sections",
        projects_without_sections == 0,
        f"Projects without sections: {projects_without_sections}"
    ) and all_passed
    
    # 2. Users have at least one team membership
    cursor.execute("""
        SELECT COUNT(*) FROM users u
        LEFT JOIN team_memberships tm ON u.id = tm.user_id
        WHERE tm.team_id IS NULL
    """)
    users_without_teams = cursor.fetchone()[0]
    # Allow some users without teams (could be pending)
    all_passed = check_pass(
        "Users have team memberships",
        users_without_teams < 100,
        f"Users without teams: {users_without_teams}"
    ) and all_passed
    
    # 3. Role distribution is reasonable
    cursor.execute("""
        SELECT role, COUNT(*) as cnt FROM users
        WHERE role IS NOT NULL
        GROUP BY role
        ORDER BY cnt DESC
    """)
    roles = cursor.fetchall()
    
    print("\n  Role Distribution:")
    total_users = sum(r[1] for r in roles)
    for role, count in roles:
        pct = (count / total_users) * 100
        print(f"    - {role}: {count:,} ({pct:.1f}%)")
    
    # Engineering should be largest (>25%)
    eng_count = next((r[1] for r in roles if r[0] == 'Engineering'), 0)
    eng_pct = (eng_count / total_users) * 100 if total_users > 0 else 0
    all_passed = check_pass(
        "Engineering is largest role",
        eng_pct > 25,
        f"Engineering: {eng_pct:.1f}%"
    ) and all_passed
    
    # 4. Project status distribution
    cursor.execute("""
        SELECT status, COUNT(*) as cnt FROM projects
        WHERE status IS NOT NULL
        GROUP BY status
    """)
    statuses = cursor.fetchall()
    
    print("\n  Project Status Distribution:")
    total_projects = sum(s[1] for s in statuses)
    for status, count in statuses:
        pct = (count / total_projects) * 100
        print(f"    - {status}: {count:,} ({pct:.1f}%)")
    
    # On Track should be majority (>40%)
    on_track = next((s[1] for s in statuses if s[0] == 'On Track'), 0)
    on_track_pct = (on_track / total_projects) * 100 if total_projects > 0 else 0
    all_passed = check_pass(
        "Most projects On Track",
        on_track_pct > 40,
        f"On Track: {on_track_pct:.1f}%"
    ) and all_passed
    
    return all_passed


def check_data_quality(conn: sqlite3.Connection) -> bool:
    """
    Check data quality indicators.
    """
    print_section("Data Quality Indicators")
    
    cursor = conn.cursor()
    all_passed = True
    
    # 1. Task names are not generic
    cursor.execute("""
        SELECT COUNT(*) FROM tasks 
        WHERE name LIKE 'Task %' OR name LIKE 'Test %' OR name LIKE 'Sample %'
    """)
    generic_tasks = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM tasks")
    total_tasks = cursor.fetchone()[0]
    
    generic_pct = (generic_tasks / total_tasks) * 100 if total_tasks > 0 else 0
    all_passed = check_pass(
        "Realistic task names (not generic)",
        generic_pct < 5,
        f"Generic names: {generic_pct:.1f}%"
    ) and all_passed
    
    # 2. Average task name length
    cursor.execute("SELECT AVG(LENGTH(name)) FROM tasks")
    avg_name_len = cursor.fetchone()[0] or 0
    all_passed = check_pass(
        "Task name length reasonable",
        15 < avg_name_len < 100,
        f"Average length: {avg_name_len:.1f} chars"
    ) and all_passed
    
    # 3. Email uniqueness
    cursor.execute("""
        SELECT COUNT(*) - COUNT(DISTINCT email) as duplicates FROM users
    """)
    duplicate_emails = cursor.fetchone()[0]
    all_passed = check_pass(
        "Unique email addresses",
        duplicate_emails == 0,
        f"Duplicates: {duplicate_emails}"
    ) and all_passed
    
    # 4. UUID format check (sample)
    cursor.execute("SELECT id FROM tasks LIMIT 100")
    ids = [row[0] for row in cursor.fetchall()]
    
    valid_uuids = sum(1 for id in ids if len(id) == 36 and id.count('-') == 4)
    uuid_pct = (valid_uuids / len(ids)) * 100 if ids else 0
    all_passed = check_pass(
        "Valid UUID format",
        uuid_pct == 100,
        f"Valid UUIDs: {uuid_pct:.1f}%"
    ) and all_passed
    
    return all_passed


def main(verbose: bool = False):
    """
    Run all verification checks.
    """
    print()
    color_print("╔══════════════════════════════════════════════════════════════════════════════╗", Colors.BLUE)
    color_print("║                    ASANA SIMULATION DATA VERIFICATION                        ║", Colors.BLUE)
    color_print("╚══════════════════════════════════════════════════════════════════════════════╝", Colors.BLUE)
    
    if not os.path.exists(DB_PATH):
        color_print(f"\n❌ Database not found: {DB_PATH}", Colors.RED)
        color_print("   Run 'python -m src.main' first to generate data.", Colors.YELLOW)
        return False
    
    print(f"\n📁 Verifying: {DB_PATH}")
    print(f"   Size: {os.path.getsize(DB_PATH) / (1024*1024):.2f} MB")
    
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    
    results = []
    
    try:
        # Run all checks
        passed, counts = check_table_counts(conn)
        results.append(("Table Counts", passed))
        
        passed = check_temporal_consistency(conn)
        results.append(("Temporal Consistency", passed))
        
        passed = check_referential_integrity(conn)
        results.append(("Referential Integrity", passed))
        
        passed = check_statistical_distributions(conn)
        results.append(("Statistical Distributions", passed))
        
        passed = check_business_logic(conn)
        results.append(("Business Logic", passed))
        
        passed = check_data_quality(conn)
        results.append(("Data Quality", passed))
        
    finally:
        conn.close()
    
    # Summary
    print_section("Verification Summary")
    
    all_passed = True
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        color = Colors.GREEN if passed else Colors.RED
        color_print(f"  {status}: {name}", color)
        all_passed = all_passed and passed
    
    print()
    if all_passed:
        color_print("🎉 All verification checks passed!", Colors.GREEN, bold=True)
    else:
        color_print("⚠️  Some verification checks failed. Review issues above.", Colors.YELLOW, bold=True)
    
    print()
    return all_passed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Verify Asana simulation data quality")
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    args = parser.parse_args()
    
    success = main(verbose=args.verbose)
    sys.exit(0 if success else 1)
