"""
Database Utilities
==================
Database connection management and configuration for the Asana simulation.
"""

import os
import sqlite3
from contextlib import contextmanager
from typing import Generator, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# =============================================================================
# CONFIGURATION
# =============================================================================

# Database path - can be overridden via environment variable
DB_PATH = os.environ.get("ASANA_DB_PATH", "output/asana_simulation.sqlite")

# Generation configuration - can be adjusted for different scales
class Config:
    """Configuration for data generation scale and parameters."""
    
    # Number of users to generate (target: 5000-10000)
    NUM_USERS: int = int(os.environ.get("NUM_USERS", "5000"))
    
    # Projects per team (range)
    MIN_PROJECTS_PER_TEAM: int = int(os.environ.get("MIN_PROJECTS_PER_TEAM", "3"))
    MAX_PROJECTS_PER_TEAM: int = int(os.environ.get("MAX_PROJECTS_PER_TEAM", "10"))
    
    # Tasks per project (range)
    MIN_TASKS_PER_PROJECT: int = int(os.environ.get("MIN_TASKS_PER_PROJECT", "15"))
    MAX_TASKS_PER_PROJECT: int = int(os.environ.get("MAX_TASKS_PER_PROJECT", "50"))
    
    # Subtask probability
    SUBTASK_PROBABILITY: float = float(os.environ.get("SUBTASK_PROBABILITY", "0.25"))
    
    # Comment probability (per task)
    COMMENT_PROBABILITY: float = float(os.environ.get("COMMENT_PROBABILITY", "0.6"))
    
    # Tag probability (per task)
    TAG_PROBABILITY: float = float(os.environ.get("TAG_PROBABILITY", "0.4"))
    
    # Attachment probability (per task)
    ATTACHMENT_PROBABILITY: float = float(os.environ.get("ATTACHMENT_PROBABILITY", "0.15"))
    
    # Custom field value probability (per applicable task)
    CUSTOM_FIELD_PROBABILITY: float = float(os.environ.get("CUSTOM_FIELD_PROBABILITY", "0.5"))
    
    # Date range for historical data (days back)
    HISTORY_DAYS: int = int(os.environ.get("HISTORY_DAYS", "365"))
    
    # Batch size for database inserts
    BATCH_SIZE: int = int(os.environ.get("BATCH_SIZE", "1000"))
    
    # Target percentages
    TARGET_OVERDUE_RATE: float = 0.05  # 5% of tasks overdue
    TARGET_UNASSIGNED_RATE: float = 0.15  # 15% unassigned
    TARGET_NO_DUE_DATE_RATE: float = 0.10  # 10% no due date
    TARGET_WEEKEND_DUE_RATE: float = 0.02  # Max 2% weekend due dates
    
    @classmethod
    def log_config(cls):
        """Log current configuration."""
        logger.info("=== Generation Configuration ===")
        logger.info(f"NUM_USERS: {cls.NUM_USERS}")
        logger.info(f"PROJECTS_PER_TEAM: {cls.MIN_PROJECTS_PER_TEAM}-{cls.MAX_PROJECTS_PER_TEAM}")
        logger.info(f"TASKS_PER_PROJECT: {cls.MIN_TASKS_PER_PROJECT}-{cls.MAX_TASKS_PER_PROJECT}")
        logger.info(f"HISTORY_DAYS: {cls.HISTORY_DAYS}")
        logger.info(f"BATCH_SIZE: {cls.BATCH_SIZE}")
        logger.info("================================")


# =============================================================================
# DATABASE CONNECTION
# =============================================================================

@contextmanager
def get_db_connection(db_path: Optional[str] = None) -> Generator[sqlite3.Connection, None, None]:
    """
    Get a database connection with proper configuration.
    
    Args:
        db_path: Optional path override
        
    Yields:
        SQLite connection with row factory set
    """
    path = db_path or DB_PATH
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    
    # Enable foreign keys
    conn.execute("PRAGMA foreign_keys = ON")
    
    # Optimize for bulk inserts
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA synchronous = NORMAL")
    conn.execute("PRAGMA cache_size = -64000")  # 64MB cache
    
    try:
        yield conn
    finally:
        conn.close()


def init_database(schema_path: str = "schema.sql", db_path: Optional[str] = None) -> None:
    """
    Initialize the database with the schema.
    
    Args:
        schema_path: Path to the schema SQL file
        db_path: Optional database path override
    """
    path = db_path or DB_PATH
    
    # Ensure output directory exists
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    
    # Remove existing database
    if os.path.exists(path):
        os.remove(path)
        logger.info(f"Removed existing database: {path}")
    
    conn = sqlite3.connect(path)
    
    try:
        with open(schema_path, 'r') as f:
            schema_sql = f.read()
            conn.executescript(schema_sql)
        logger.info(f"Database initialized with schema from {schema_path}")
    finally:
        conn.close()


def get_table_counts(db_path: Optional[str] = None) -> dict:
    """
    Get row counts for all tables in the database.
    
    Args:
        db_path: Optional database path override
        
    Returns:
        Dictionary mapping table names to row counts
    """
    path = db_path or DB_PATH
    counts = {}
    
    with get_db_connection(path) as conn:
        # Get all table names
        cursor = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        )
        tables = [row[0] for row in cursor.fetchall()]
        
        for table in tables:
            cursor = conn.execute(f"SELECT COUNT(*) FROM {table}")
            counts[table] = cursor.fetchone()[0]
    
    return counts


def vacuum_database(db_path: Optional[str] = None) -> None:
    """
    Vacuum the database to optimize storage.
    
    Args:
        db_path: Optional database path override
    """
    path = db_path or DB_PATH
    conn = sqlite3.connect(path)
    conn.execute("VACUUM")
    conn.close()
    logger.info("Database vacuumed successfully")


def analyze_database(db_path: Optional[str] = None) -> None:
    """
    Run ANALYZE to update query planner statistics.
    
    Args:
        db_path: Optional database path override
    """
    path = db_path or DB_PATH
    conn = sqlite3.connect(path)
    conn.execute("ANALYZE")
    conn.close()
    logger.info("Database analyzed successfully")


# =============================================================================
# BATCH INSERT HELPERS
# =============================================================================

def batch_insert(
    conn: sqlite3.Connection,
    table: str,
    columns: list,
    data: list,
    batch_size: int = None
) -> int:
    """
    Perform batch insert with configurable batch size.
    
    Args:
        conn: Database connection
        table: Table name
        columns: List of column names
        data: List of tuples with values
        batch_size: Insert batch size
        
    Returns:
        Number of rows inserted
    """
    if not data:
        return 0
    
    batch_size = batch_size or Config.BATCH_SIZE
    placeholders = ", ".join(["?" for _ in columns])
    column_str = ", ".join(columns)
    sql = f"INSERT INTO {table} ({column_str}) VALUES ({placeholders})"
    
    cursor = conn.cursor()
    total_inserted = 0
    
    for i in range(0, len(data), batch_size):
        batch = data[i:i + batch_size]
        cursor.executemany(sql, batch)
        total_inserted += len(batch)
    
    return total_inserted


def batch_insert_ignore(
    conn: sqlite3.Connection,
    table: str,
    columns: list,
    data: list,
    batch_size: int = None
) -> int:
    """
    Perform batch insert with IGNORE for duplicate handling.
    
    Args:
        conn: Database connection
        table: Table name
        columns: List of column names
        data: List of tuples with values
        batch_size: Insert batch size
        
    Returns:
        Number of rows inserted
    """
    if not data:
        return 0
    
    batch_size = batch_size or Config.BATCH_SIZE
    placeholders = ", ".join(["?" for _ in columns])
    column_str = ", ".join(columns)
    sql = f"INSERT OR IGNORE INTO {table} ({column_str}) VALUES ({placeholders})"
    
    cursor = conn.cursor()
    total_inserted = 0
    
    for i in range(0, len(data), batch_size):
        batch = data[i:i + batch_size]
        cursor.executemany(sql, batch)
        total_inserted += len(batch)
    
    return total_inserted
