"""
Helper Utilities
================
Common utility functions for data generation with realistic distributions.

References for distributions:
- Asana "Anatomy of Work" Index 2023: Task completion rates, collaboration patterns
- Stack Overflow Developer Survey: Engineering workflow patterns
- Industry benchmarks: Sprint durations, planning horizons, cycle times
"""

import random
import uuid
import math
import json
from datetime import datetime, timedelta, date
from typing import List, Dict, Any, Optional, Tuple, Union
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


# =============================================================================
# DATE/TIME UTILITIES
# =============================================================================

def random_date(start_date: Union[datetime, date], end_date: Union[datetime, date]) -> datetime:
    """
    Generate a random datetime between start_date and end_date.
    
    Args:
        start_date: The earliest possible date
        end_date: The latest possible date
        
    Returns:
        A random datetime between the two dates
    """
    if isinstance(start_date, date) and not isinstance(start_date, datetime):
        start_date = datetime.combine(start_date, datetime.min.time())
    if isinstance(end_date, date) and not isinstance(end_date, datetime):
        end_date = datetime.combine(end_date, datetime.max.time())
        
    delta = end_date - start_date
    int_delta = int(delta.total_seconds())
    if int_delta <= 0:
        return start_date
    random_second = random.randrange(int_delta)
    return start_date + timedelta(seconds=random_second)


def adjust_to_weekday(dt: Union[datetime, date], prefer_friday: float = 0.5) -> Union[datetime, date]:
    """
    If date falls on weekend, adjust to nearest weekday.
    
    Research indicates ~95-98% of due dates in professional settings are on weekdays.
    Source: Asana "Anatomy of Work" patterns
    
    Args:
        dt: The date to adjust
        prefer_friday: Probability of moving to Friday vs Monday (default 50/50)
        
    Returns:
        Adjusted date on a weekday
    """
    if dt.weekday() >= 5:  # Saturday = 5, Sunday = 6
        if random.random() < prefer_friday:
            # Move back to Friday
            days_back = dt.weekday() - 4
            return dt - timedelta(days=days_back)
        else:
            # Move forward to Monday
            days_forward = 7 - dt.weekday()
            return dt + timedelta(days=days_forward)
    return dt


def random_business_datetime(
    start_date: datetime, 
    end_date: datetime,
    business_hours: Tuple[int, int] = (9, 18),
    weekday_bias: float = 0.85
) -> datetime:
    """
    Generate a random datetime weighted towards business hours and weekdays.
    
    Research shows ~70% of task activity happens during business hours.
    Source: Asana "Anatomy of Work" Index
    
    Args:
        start_date: Earliest datetime
        end_date: Latest datetime
        business_hours: Tuple of (start_hour, end_hour) in 24h format
        weekday_bias: Probability of falling on a weekday
        
    Returns:
        Random datetime weighted to business hours/weekdays
    """
    dt = random_date(start_date, end_date)
    
    # Adjust to weekday with given probability
    if random.random() < weekday_bias:
        dt = adjust_to_weekday(dt)
    
    # Adjust to business hours with 70% probability
    if random.random() < 0.7:
        hour = random.randint(business_hours[0], business_hours[1] - 1)
        minute = random.randint(0, 59)
        dt = dt.replace(hour=hour, minute=minute)
    
    return dt


def workday_weighted_date(
    start_date: datetime,
    end_date: datetime,
    early_week_bias: float = 0.6
) -> datetime:
    """
    Generate dates with Monday-Wednesday bias (higher creation rates early week).
    
    Research: Task creation is 40% higher Mon-Wed vs Thu-Fri
    Source: Productivity research, Asana patterns
    
    Args:
        start_date: Earliest date
        end_date: Latest date
        early_week_bias: Probability of falling on Mon-Wed
        
    Returns:
        Weighted random datetime
    """
    dt = random_date(start_date, end_date)
    
    # Apply early week bias
    if dt.weekday() > 2 and random.random() < early_week_bias:
        # Move to earlier in the week
        days_back = dt.weekday() - random.randint(0, 2)
        dt = dt - timedelta(days=days_back)
    
    return dt


def generate_due_date_distribution(
    created_at: datetime,
    project_type: str = "default"
) -> Optional[datetime]:
    """
    Generate due dates following realistic distributions.
    
    Distribution based on research:
    - 25% within 1 week
    - 40% within 1 month  
    - 20% 1-3 months out
    - 10% no due date
    - 5% already overdue (for active tasks)
    
    Source: Asana "Anatomy of Work" benchmarks
    
    Args:
        created_at: Task creation timestamp
        project_type: Type of project (affects distribution)
        
    Returns:
        Due date or None
    """
    # 10% have no due date
    if random.random() < 0.10:
        return None
    
    # Sprint projects have tighter deadlines
    if project_type in ["sprint", "Engineering"]:
        weights = [0.35, 0.45, 0.15, 0.05]  # More near-term
    else:
        weights = [0.25, 0.40, 0.25, 0.10]  # Standard distribution
    
    category = random.choices(
        ["week", "month", "quarter", "far"],
        weights=weights,
        k=1
    )[0]
    
    now = datetime.now()
    
    if category == "week":
        days = random.randint(1, 7)
    elif category == "month":
        days = random.randint(8, 30)
    elif category == "quarter":
        days = random.randint(31, 90)
    else:
        days = random.randint(91, 180)
    
    due_date = created_at + timedelta(days=days)
    
    # Ensure due date doesn't exceed reasonable bounds
    max_due = now + timedelta(days=365)
    if due_date > max_due:
        due_date = random_date(now, max_due)
    
    return adjust_to_weekday(due_date)


def generate_completion_time(
    created_at: datetime,
    due_date: Optional[datetime] = None,
    task_complexity: str = "medium"
) -> datetime:
    """
    Generate completion timestamp following log-normal distribution.
    
    Cycle time research:
    - Simple tasks: 1-3 days median
    - Medium tasks: 3-7 days median
    - Complex tasks: 7-14 days median
    
    Source: Agile cycle time benchmarks
    
    Args:
        created_at: Task creation timestamp
        due_date: Optional due date to consider
        task_complexity: "simple", "medium", or "complex"
        
    Returns:
        Completion timestamp
    """
    now = datetime.now()
    
    # Log-normal parameters for cycle time
    if task_complexity == "simple":
        mean_days, sigma = 2, 0.5
    elif task_complexity == "medium":
        mean_days, sigma = 5, 0.8
    else:
        mean_days, sigma = 10, 1.0
    
    # Generate log-normal distributed days
    log_mean = math.log(mean_days)
    days = random.lognormvariate(log_mean, sigma)
    days = max(0.1, min(days, 60))  # Cap at 60 days
    
    completed_at = created_at + timedelta(days=days)
    
    # Ensure completed_at is strictly before now (never in the future)
    if completed_at >= now:
        # Set to sometime between created_at and now
        time_available = (now - created_at).total_seconds()
        if time_available > 3600:  # At least 1 hour
            random_seconds = random.randint(1, int(time_available) - 1)
            completed_at = created_at + timedelta(seconds=random_seconds)
        else:
            # Very recent task, complete within the hour
            completed_at = created_at + timedelta(minutes=random.randint(5, 55))
    
    # Ensure completed_at is after created_at
    if completed_at <= created_at:
        completed_at = created_at + timedelta(hours=random.randint(1, 24))
    
    return completed_at


# =============================================================================
# DISTRIBUTION UTILITIES
# =============================================================================

def weighted_choice(choices: List[Any], weights: List[float]) -> Any:
    """
    Select from choices with given weights.
    
    Args:
        choices: List of options
        weights: Corresponding weights (must sum to ~1.0)
        
    Returns:
        Selected choice
    """
    return random.choices(choices, weights=weights, k=1)[0]


def log_normal_int(mean: float, sigma: float = 0.5, min_val: int = 1, max_val: int = 100) -> int:
    """
    Generate log-normally distributed integer.
    Useful for task counts, comment counts, etc.
    
    Args:
        mean: Mean value
        sigma: Standard deviation of underlying normal
        min_val: Minimum value
        max_val: Maximum value
        
    Returns:
        Log-normally distributed integer
    """
    log_mean = math.log(mean)
    value = random.lognormvariate(log_mean, sigma)
    return int(max(min_val, min(value, max_val)))


def pareto_int(alpha: float = 1.5, min_val: int = 1, max_val: int = 100) -> int:
    """
    Generate Pareto-distributed integer (power law).
    Useful for modeling "80/20" distributions.
    
    Args:
        alpha: Shape parameter (lower = more skewed)
        min_val: Minimum value
        max_val: Maximum value
        
    Returns:
        Pareto-distributed integer
    """
    value = random.paretovariate(alpha) * min_val
    return int(min(value, max_val))


def normal_bounded(mean: float, std: float, min_val: float, max_val: float) -> float:
    """
    Generate normally distributed value bounded to a range.
    
    Args:
        mean: Mean value
        std: Standard deviation
        min_val: Minimum bound
        max_val: Maximum bound
        
    Returns:
        Bounded normal value
    """
    value = random.gauss(mean, std)
    return max(min_val, min(value, max_val))


# =============================================================================
# COMPLETION RATE UTILITIES
# =============================================================================

def get_completion_rate(
    project_type: str,
    task_age_days: int,
    is_subtask: bool = False
) -> float:
    """
    Calculate task completion probability based on various factors.
    
    Research-based completion rates:
    - Sprint projects: 70-85%
    - Bug tracking: 60-70%
    - Ongoing projects: 40-50%
    - Older tasks more likely complete
    - Subtasks often complete with parent
    
    Source: Asana productivity benchmarks
    
    Args:
        project_type: Type/category of project
        task_age_days: Days since task creation
        is_subtask: Whether this is a subtask
        
    Returns:
        Probability of task being completed (0.0 to 1.0)
    """
    # Base rates by project type
    base_rates = {
        "Engineering": 0.75,
        "sprint": 0.80,
        "bug_tracking": 0.65,
        "Marketing": 0.60,
        "Sales": 0.55,
        "Operations": 0.50,
        "default": 0.55,
    }
    
    rate = base_rates.get(project_type, 0.55)
    
    # Age modifier: older tasks more likely complete
    if task_age_days > 60:
        rate += 0.15
    elif task_age_days > 30:
        rate += 0.10
    elif task_age_days > 14:
        rate += 0.05
    
    # Subtasks often complete with parent
    if is_subtask:
        rate += 0.10
    
    return min(rate, 0.95)


def should_be_overdue(
    is_completed: bool,
    target_overdue_rate: float = 0.05
) -> bool:
    """
    Determine if an active task should be overdue.
    
    Target: ~5% of total incomplete tasks should be overdue
    
    Args:
        is_completed: Whether task is completed
        target_overdue_rate: Target overdue rate for incomplete tasks
        
    Returns:
        Whether this task should be marked overdue
    """
    if is_completed:
        return False
    
    # Only 5% of incomplete tasks should be overdue
    return random.random() < target_overdue_rate


# =============================================================================
# ID GENERATION
# =============================================================================

def generate_uuid() -> str:
    """Generate a UUIDv4 string (Asana GID format simulation)."""
    return str(uuid.uuid4())


def generate_gid() -> str:
    """
    Generate an Asana-style GID (numeric string).
    Asana GIDs are typically 16-digit numeric strings.
    """
    return str(random.randint(10**15, 10**16 - 1))


# =============================================================================
# TEXT GENERATION UTILITIES
# =============================================================================

def generate_description_type() -> str:
    """
    Determine what type of description to generate.
    
    Distribution:
    - 20% empty
    - 50% short (1-3 sentences)
    - 30% detailed (paragraph with bullets)
    
    Source: Analysis of Asana task patterns
    
    Returns:
        Description type: "empty", "short", or "detailed"
    """
    return weighted_choice(
        ["empty", "short", "detailed"],
        [0.20, 0.50, 0.30]
    )


def format_rich_text(text: str, include_bullets: bool = False) -> str:
    """
    Format text with rich text patterns common in Asana.
    
    Args:
        text: Base text content
        include_bullets: Whether to add bullet points
        
    Returns:
        Formatted text
    """
    if include_bullets:
        lines = text.split(". ")
        if len(lines) > 1:
            bullets = "\n\n**Key Points:**\n" + "\n".join(f"• {line.strip()}" for line in lines if line.strip())
            return bullets
    return text


# =============================================================================
# VALIDATION UTILITIES
# =============================================================================

def ensure_temporal_consistency(
    created_at: datetime,
    due_date: Optional[datetime],
    completed_at: Optional[datetime],
    now: datetime = None
) -> Tuple[datetime, Optional[datetime], Optional[datetime]]:
    """
    Ensure all temporal fields are logically consistent.
    
    Rules:
    - created_at must be in the past
    - due_date must be after created_at (if set)
    - completed_at must be after created_at and strictly before now (if set)
    
    Args:
        created_at: Creation timestamp
        due_date: Due date
        completed_at: Completion timestamp
        now: Current time (for bounds checking)
        
    Returns:
        Tuple of corrected (created_at, due_date, completed_at)
    """
    if now is None:
        now = datetime.now()
    
    # Ensure created_at is in the past
    if created_at >= now:
        created_at = now - timedelta(hours=random.randint(1, 24))
    
    # Ensure due_date is after created_at
    if due_date and due_date < created_at:
        due_date = created_at + timedelta(days=random.randint(1, 14))
    
    # Ensure completed_at is after created_at and strictly before now
    if completed_at:
        if completed_at < created_at:
            completed_at = created_at + timedelta(hours=random.randint(1, 48))
        if completed_at >= now:
            # Generate a time between created_at and now
            time_available = (now - created_at).total_seconds()
            if time_available > 3600:  # at least 1 hour
                completed_at = created_at + timedelta(seconds=random.randint(1, int(time_available) - 1))
            else:
                # Very short window, just set a few minutes before now
                completed_at = now - timedelta(minutes=random.randint(5, 55))
    
    return created_at, due_date, completed_at


def validate_referential_integrity(
    entity_id: str,
    valid_ids: set,
    entity_type: str = "entity"
) -> bool:
    """
    Validate that an ID exists in the set of valid IDs.
    
    Args:
        entity_id: ID to validate
        valid_ids: Set of valid IDs
        entity_type: Type name for logging
        
    Returns:
        True if valid, False otherwise
    """
    if entity_id not in valid_ids:
        logger.warning(f"Invalid {entity_type} ID: {entity_id}")
        return False
    return True


# =============================================================================
# STATISTICAL UTILITIES
# =============================================================================

def calculate_percentile(data: List[float], percentile: float) -> float:
    """
    Calculate the percentile value of a dataset.
    
    Args:
        data: List of numeric values
        percentile: Percentile to calculate (0-100)
        
    Returns:
        Percentile value
    """
    if not data:
        return 0.0
    sorted_data = sorted(data)
    k = (len(sorted_data) - 1) * (percentile / 100.0)
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return sorted_data[int(k)]
    return sorted_data[int(f)] * (c - k) + sorted_data[int(c)] * (k - f)


def generate_statistics_summary(
    data: List[float],
    name: str = "metric"
) -> Dict[str, float]:
    """
    Generate summary statistics for a dataset.
    
    Args:
        data: List of numeric values
        name: Name of the metric
        
    Returns:
        Dictionary with statistics
    """
    if not data:
        return {f"{name}_count": 0}
    
    return {
        f"{name}_count": len(data),
        f"{name}_mean": sum(data) / len(data),
        f"{name}_min": min(data),
        f"{name}_max": max(data),
        f"{name}_p50": calculate_percentile(data, 50),
        f"{name}_p90": calculate_percentile(data, 90),
        f"{name}_p99": calculate_percentile(data, 99),
    }


# =============================================================================
# JSON UTILITIES
# =============================================================================

def to_json_safe(obj: Any) -> str:
    """
    Convert object to JSON-safe string.
    Handles datetime objects.
    """
    def default_handler(o):
        if isinstance(o, (datetime, date)):
            return o.isoformat()
        raise TypeError(f"Object of type {type(o)} is not JSON serializable")
    
    return json.dumps(obj, default=default_handler)


def parse_json_safe(json_str: str) -> Any:
    """
    Safely parse JSON string, returning None on error.
    """
    try:
        return json.loads(json_str)
    except (json.JSONDecodeError, TypeError):
        return None
