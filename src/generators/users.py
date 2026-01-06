"""
User Generator
==============
Generates realistic users with demographic distributions based on census data.

Data Sources:
- Name distributions: US Census Bureau name frequency data
- Role distributions: LinkedIn Workforce Report, Stack Overflow Developer Survey
- Team structures: Industry standard B2B SaaS organizational patterns
"""

import uuid
import random
from datetime import datetime, timedelta
from faker import Faker
from tqdm import tqdm
from typing import Dict, List, Tuple, Any

from src.utils.db import get_db_connection, Config, batch_insert
from src.utils.helpers import (
    generate_uuid, random_date, random_business_datetime,
    weighted_choice
)
from src.scrapers.seed_data import (
    COMPANIES, ROLE_WEIGHTS, ROLES_WITH_TITLES, 
    TEAMS_BY_ROLE, get_random_company, get_random_role,
    get_title_for_role, TAGS, CUSTOM_FIELDS
)

import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

fake = Faker()

# Seed Faker for reproducibility (optional)
# Faker.seed(42)
# random.seed(42)


def generate_organization(conn, company: Dict[str, Any]) -> str:
    """
    Generate the organization record.
    
    Args:
        conn: Database connection
        company: Company data from seed data
        
    Returns:
        Organization ID
    """
    org_id = generate_uuid()
    now = datetime.now()
    
    # Organization created ~2 years ago (simulating established company)
    created_at = now - timedelta(days=random.randint(700, 800))
    
    conn.execute(
        """INSERT INTO organizations 
           (id, name, domain, industry, employee_count, created_at, updated_at) 
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (org_id, company['name'], company['domain'], 
         company.get('industry', 'Technology'),
         company.get('employee_count', Config.NUM_USERS),
         created_at, now)
    )
    
    logger.info(f"Created organization: {company['name']} ({org_id})")
    return org_id


def generate_teams(conn, org_id: str) -> Dict[str, List[str]]:
    """
    Generate all teams based on the role structure.
    
    Args:
        conn: Database connection
        org_id: Organization ID
        
    Returns:
        Dictionary mapping roles to list of team IDs
    """
    team_ids_by_role = {}
    all_team_data = []
    
    now = datetime.now()
    org_created = now - timedelta(days=730)  # Org is ~2 years old
    
    for role, teams in TEAMS_BY_ROLE.items():
        team_ids_by_role[role] = []
        
        for team_info in teams:
            team_id = generate_uuid()
            team_name = team_info['name'] if isinstance(team_info, dict) else team_info
            team_desc = team_info.get('description', '') if isinstance(team_info, dict) else ''
            
            # Teams created shortly after org
            team_created = random_date(org_created, org_created + timedelta(days=90))
            
            # Visibility: 70% public, 25% private, 5% hidden
            visibility = weighted_choice(
                ['public', 'private', 'hidden'],
                [0.70, 0.25, 0.05]
            )
            
            all_team_data.append((
                team_id, org_id, team_name, team_desc, visibility, team_created
            ))
            team_ids_by_role[role].append(team_id)
    
    # Batch insert teams
    batch_insert(
        conn, 'teams',
        ['id', 'organization_id', 'name', 'description', 'visibility', 'created_at'],
        all_team_data
    )
    
    total_teams = sum(len(teams) for teams in team_ids_by_role.values())
    logger.info(f"Created {total_teams} teams across {len(team_ids_by_role)} departments")
    
    return team_ids_by_role


def generate_users_batch(
    org_id: str,
    company_domain: str,
    num_users: int,
    team_ids_by_role: Dict[str, List[str]]
) -> Tuple[List[Tuple], List[Tuple]]:
    """
    Generate user and membership data in memory.
    
    Args:
        org_id: Organization ID
        company_domain: Company email domain
        num_users: Number of users to generate
        team_ids_by_role: Mapping of roles to team IDs
        
    Returns:
        Tuple of (users_data, memberships_data)
    """
    users_data = []
    memberships_data = []
    generated_emails = set()
    
    now = datetime.now()
    org_created = now - timedelta(days=730)
    
    roles = list(ROLE_WEIGHTS.keys())
    role_weight_values = list(ROLE_WEIGHTS.values())
    all_team_ids = [tid for tids in team_ids_by_role.values() for tid in tids]
    
    for _ in tqdm(range(num_users), desc="Generating users"):
        user_id = generate_uuid()
        
        # Select role with weighted distribution
        role = random.choices(roles, weights=role_weight_values, k=1)[0]
        
        # Generate name
        name = fake.name()
        
        # Get title for role
        title = get_title_for_role(role)
        
        # Generate unique email
        base_email_name = name.replace(' ', '.').lower()
        # Remove special characters
        base_email_name = ''.join(c for c in base_email_name if c.isalnum() or c == '.')
        email = f"{base_email_name}@{company_domain}"
        
        counter = 1
        while email in generated_emails:
            email = f"{base_email_name}{counter}@{company_domain}"
            counter += 1
        generated_emails.add(email)
        
        # 95% of users are active
        is_active = random.random() < 0.95
        
        # User join date (spread over org lifetime)
        created_at = random_date(org_created, now - timedelta(days=7))
        
        # Last active (if active, within last 30 days; otherwise, older)
        if is_active:
            last_active = random_date(now - timedelta(days=30), now)
        else:
            last_active = random_date(created_at, now - timedelta(days=60))
        
        # Profile photo URL (simulated)
        profile_photo = f"https://avatars.{company_domain}/users/{user_id[:8]}.png"
        
        users_data.append((
            user_id, org_id, name, email, role, title, role,  # department = role for simplicity
            is_active, profile_photo, created_at, last_active
        ))
        
        # Team memberships
        # Primary team based on role
        available_teams = team_ids_by_role.get(role, all_team_ids)
        if available_teams:
            primary_team = random.choice(available_teams)
            
            # Membership role: 80% member, 15% admin, 5% owner
            membership_role = weighted_choice(
                ['member', 'admin', 'owner'],
                [0.80, 0.15, 0.05]
            )
            
            memberships_data.append((
                user_id, primary_team, membership_role, created_at
            ))
            
            # 30% chance of cross-functional team membership
            if random.random() < 0.30:
                other_teams = [t for t in all_team_ids if t != primary_team]
                if other_teams:
                    secondary_team = random.choice(other_teams)
                    secondary_joined = random_date(created_at, now)
                    memberships_data.append((
                        user_id, secondary_team, 'member', secondary_joined
                    ))
            
            # Leadership and PMs often in multiple teams (60% chance)
            if role in ['Leadership', 'Product'] and random.random() < 0.60:
                other_teams = [t for t in all_team_ids 
                              if t not in [m[1] for m in memberships_data if m[0] == user_id]]
                if other_teams:
                    tertiary_team = random.choice(other_teams)
                    tertiary_joined = random_date(created_at, now)
                    memberships_data.append((
                        user_id, tertiary_team, 'member', tertiary_joined
                    ))
    
    return users_data, memberships_data


def generate_tags(conn, org_id: str) -> List[str]:
    """
    Generate organization-level tags.
    
    Args:
        conn: Database connection
        org_id: Organization ID
        
    Returns:
        List of tag IDs
    """
    tag_data = []
    tag_ids = []
    now = datetime.now()
    
    for tag_info in TAGS:
        tag_id = generate_uuid()
        tag_ids.append(tag_id)
        
        tag_data.append((
            tag_id, org_id, tag_info['name'], tag_info.get('color'),
            tag_info.get('description', ''), now
        ))
    
    batch_insert(
        conn, 'tags',
        ['id', 'organization_id', 'name', 'color', 'description', 'created_at'],
        tag_data
    )
    
    logger.info(f"Created {len(tag_ids)} tags")
    return tag_ids


def generate_custom_fields(conn, org_id: str) -> List[str]:
    """
    Generate organization-level custom field definitions.
    
    Args:
        conn: Database connection
        org_id: Organization ID
        
    Returns:
        List of custom field definition IDs
    """
    field_data = []
    field_ids = []
    now = datetime.now()
    
    for field_info in CUSTOM_FIELDS:
        field_id = generate_uuid()
        field_ids.append(field_id)
        
        # Convert enum_options list to JSON string
        enum_options = None
        if field_info.get('enum_options'):
            import json
            enum_options = json.dumps(field_info['enum_options'])
        
        field_data.append((
            field_id, org_id, field_info['name'],
            field_info.get('description', ''),
            field_info['field_type'],
            0,  # is_required
            enum_options,
            field_info.get('precision'),
            field_info.get('currency_code'),
            now
        ))
    
    batch_insert(
        conn, 'custom_field_definitions',
        ['id', 'organization_id', 'name', 'description', 'field_type',
         'is_required', 'enum_options', 'precision', 'currency_code', 'created_at'],
        field_data
    )
    
    logger.info(f"Created {len(field_ids)} custom field definitions")
    return field_ids


def generate_users(num_users: int = None) -> str:
    """
    Main function to generate organization, teams, and users.
    
    Args:
        num_users: Number of users to generate (default from Config)
        
    Returns:
        Organization ID
    """
    num_users = num_users or Config.NUM_USERS
    
    logger.info(f"Starting user generation for {num_users} users...")
    
    # Select random company
    company = get_random_company()
    logger.info(f"Selected company: {company['name']} ({company['domain']})")
    
    with get_db_connection() as conn:
        # 1. Create Organization
        org_id = generate_organization(conn, company)
        conn.commit()
        
        # 2. Create Teams
        team_ids_by_role = generate_teams(conn, org_id)
        conn.commit()
        
        # 3. Generate Users and Memberships
        users_data, memberships_data = generate_users_batch(
            org_id, company['domain'], num_users, team_ids_by_role
        )
        
        # 4. Batch insert users
        batch_insert(
            conn, 'users',
            ['id', 'organization_id', 'name', 'email', 'role', 'title',
             'department', 'is_active', 'profile_photo_url', 'created_at', 'last_active_at'],
            users_data
        )
        logger.info(f"Inserted {len(users_data)} users")
        
        # 5. Batch insert memberships
        batch_insert(
            conn, 'team_memberships',
            ['user_id', 'team_id', 'role', 'joined_at'],
            memberships_data
        )
        logger.info(f"Inserted {len(memberships_data)} team memberships")
        
        # 6. Generate Tags
        generate_tags(conn, org_id)
        
        # 7. Generate Custom Field Definitions
        generate_custom_fields(conn, org_id)
        
        conn.commit()
    
    logger.info(f"Successfully created organization with {num_users} users")
    return org_id
