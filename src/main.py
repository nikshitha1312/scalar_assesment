"""
Asana Simulation Data Generator
===============================
Main entry point for generating realistic seed data for an Asana RL environment.

This script generates a complete Asana workspace simulation for a B2B SaaS company
with 5000-10000 employees, including:
- Organization and Teams
- Users with realistic role distributions
- Projects with sections and status tracking
- Tasks with subtasks, comments, and attachments
- Custom fields, tags, and dependencies
- Goals and portfolios

Usage:
    python -m src.main [--users N] [--quiet]

Environment Variables:
    NUM_USERS: Number of users to generate (default: 5000)
    ASANA_DB_PATH: Output database path (default: output/asana_simulation.sqlite)
    HISTORY_DAYS: Days of history to simulate (default: 365)

Output:
    SQLite database at output/asana_simulation.sqlite

Author: Research Scientist Internship Assignment
"""

import os
import sys
import time
import argparse
import logging
from datetime import datetime

from src.utils.db import DB_PATH, Config, init_database, get_table_counts, vacuum_database, analyze_database
from src.generators.users import generate_users
from src.generators.projects import generate_projects
from src.generators.tasks import generate_all_tasks

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(name)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('generation.log', mode='w')
    ]
)
logger = logging.getLogger(__name__)

SCHEMA_PATH = "schema.sql"
BANNER = """
╔══════════════════════════════════════════════════════════════════════════════╗
║                    ASANA SIMULATION DATA GENERATOR                           ║
║                    High-Quality Seed Data for RL Environment                 ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""


def print_banner():
    """Print the application banner."""
    print(BANNER)


def print_stats(stats: dict, title: str = "Generation Statistics"):
    """
    Print formatted statistics.
    
    Args:
        stats: Dictionary of statistics
        title: Section title
    """
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print('=' * 60)
    
    max_key_len = max(len(str(k)) for k in stats.keys())
    for key, value in stats.items():
        if isinstance(value, int):
            print(f"  {key.ljust(max_key_len + 2)}: {value:,}")
        elif isinstance(value, float):
            print(f"  {key.ljust(max_key_len + 2)}: {value:.2f}")
        else:
            print(f"  {key.ljust(max_key_len + 2)}: {value}")
    
    print('=' * 60)


def main(num_users: int = None, quiet: bool = False):
    """
    Main orchestration function for data generation.
    
    Args:
        num_users: Number of users to generate (overrides config)
        quiet: Suppress verbose output
    """
    start_time = time.time()
    
    if not quiet:
        print_banner()
    
    # Set user count if provided
    if num_users:
        Config.NUM_USERS = num_users
    
    # Log configuration
    Config.log_config()
    
    logger.info("=" * 70)
    logger.info("Starting Asana Simulation Data Generation")
    logger.info(f"Target users: {Config.NUM_USERS}")
    logger.info(f"Output: {DB_PATH}")
    logger.info("=" * 70)
    
    # Step 1: Initialize Database
    logger.info("\n[Step 1/4] Initializing database...")
    step_start = time.time()
    
    if not os.path.exists(SCHEMA_PATH):
        logger.error(f"Schema file not found: {SCHEMA_PATH}")
        sys.exit(1)
    
    init_database(SCHEMA_PATH)
    logger.info(f"Database initialized in {time.time() - step_start:.2f}s")
    
    # Step 2: Generate Organization, Teams, and Users
    logger.info("\n[Step 2/4] Generating organization, teams, and users...")
    step_start = time.time()
    
    org_id = generate_users(Config.NUM_USERS)
    logger.info(f"Users generated in {time.time() - step_start:.2f}s")
    
    # Step 3: Generate Projects, Sections, Goals, Portfolios
    logger.info("\n[Step 3/4] Generating projects and related entities...")
    step_start = time.time()
    
    project_stats = generate_projects(org_id)
    logger.info(f"Projects generated in {time.time() - step_start:.2f}s")
    
    # Step 4: Generate Tasks, Subtasks, Comments, Attachments
    logger.info("\n[Step 4/4] Generating tasks and related entities...")
    step_start = time.time()
    
    task_stats = generate_all_tasks()
    logger.info(f"Tasks generated in {time.time() - step_start:.2f}s")
    
    # Post-processing: Vacuum and Analyze
    logger.info("\n[Post] Optimizing database...")
    vacuum_database()
    analyze_database()
    
    # Calculate total time
    total_time = time.time() - start_time
    
    # Get final counts
    counts = get_table_counts()
    
    # Print summary
    if not quiet:
        print_stats(counts, "Final Database Contents")
        
        print(f"\n✅ Generation Complete!")
        print(f"   Total time: {total_time:.2f} seconds")
        print(f"   Database: {DB_PATH}")
        print(f"   Database size: {os.path.getsize(DB_PATH) / (1024*1024):.2f} MB")
        
        print("\n📊 Key Metrics:")
        if counts.get('tasks', 0) > 0:
            print(f"   Tasks per project: ~{counts['tasks'] // max(counts.get('projects', 1), 1)}")
        if counts.get('users', 0) > 0:
            print(f"   Teams per user: ~{counts.get('team_memberships', 0) / counts['users']:.1f}")
        
        print("\n🔍 To verify data quality, run:")
        print("   python -m src.verify_data")
    
    logger.info(f"\nGeneration complete in {total_time:.2f}s")
    logger.info(f"Database saved to: {DB_PATH}")
    
    return counts


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Generate realistic Asana simulation data",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    
    parser.add_argument(
        '--users', '-u',
        type=int,
        default=None,
        help='Number of users to generate (default: from config/env)'
    )
    
    parser.add_argument(
        '--quiet', '-q',
        action='store_true',
        help='Suppress verbose output'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        default=None,
        help='Output database path'
    )
    
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    
    # Override output path if provided
    if args.output:
        import src.utils.db as db_module
        db_module.DB_PATH = args.output
    
    try:
        main(num_users=args.users, quiet=args.quiet)
    except KeyboardInterrupt:
        logger.warning("\nGeneration interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.exception(f"Generation failed: {e}")
        sys.exit(1)
