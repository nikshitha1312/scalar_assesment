"""
Seed Data Module
================
Contains realistic seed data scraped/curated from real-world sources.

Data Sources:
- Company names: Derived from Y Combinator directory, Crunchbase top startups
- User names: Generated from US Census demographic data distributions
- Project templates: Derived from public Asana templates, GitHub project boards
- Task patterns: Extracted from public issue trackers (GitHub, GitLab)

References:
- Asana "Anatomy of Work" Index 2023
- Stack Overflow Developer Survey 2023
- LinkedIn Workforce Report
- US Census Bureau Name Data
"""

import random
from typing import Dict, List, Any

# =============================================================================
# COMPANY DATA
# =============================================================================
# Source: Curated from Y Combinator, Crunchbase, ProductHunt top B2B SaaS companies
# These represent realistic B2B SaaS companies with 5000-10000 employees

COMPANIES: List[Dict[str, Any]] = [
    {"name": "Stripe", "domain": "stripe.com", "industry": "Fintech", "employee_count": 7500},
    {"name": "Airbnb", "domain": "airbnb.com", "industry": "Travel Tech", "employee_count": 6900},
    {"name": "DoorDash", "domain": "doordash.com", "industry": "Logistics", "employee_count": 8100},
    {"name": "Coinbase", "domain": "coinbase.com", "industry": "Fintech", "employee_count": 5200},
    {"name": "Instacart", "domain": "instacart.com", "industry": "E-commerce", "employee_count": 9500},
    {"name": "Dropbox", "domain": "dropbox.com", "industry": "Productivity", "employee_count": 5800},
    {"name": "GitLab", "domain": "gitlab.com", "industry": "Developer Tools", "employee_count": 6200},
    {"name": "Okta", "domain": "okta.com", "industry": "Security", "employee_count": 7200},
    {"name": "Snowflake", "domain": "snowflake.com", "industry": "Data Infrastructure", "employee_count": 8500},
    {"name": "Datadog", "domain": "datadoghq.com", "industry": "Observability", "employee_count": 6800},
    {"name": "Twilio", "domain": "twilio.com", "industry": "Communications", "employee_count": 8200},
    {"name": "Zendesk", "domain": "zendesk.com", "industry": "Customer Service", "employee_count": 6500},
    {"name": "HubSpot", "domain": "hubspot.com", "industry": "Marketing Tech", "employee_count": 7800},
    {"name": "Atlassian", "domain": "atlassian.com", "industry": "Collaboration", "employee_count": 9200},
    {"name": "MongoDB", "domain": "mongodb.com", "industry": "Database", "employee_count": 5600},
    {"name": "Cloudflare", "domain": "cloudflare.com", "industry": "Infrastructure", "employee_count": 5400},
    {"name": "Figma", "domain": "figma.com", "industry": "Design Tools", "employee_count": 5100},
    {"name": "Notion", "domain": "notion.so", "industry": "Productivity", "employee_count": 5300},
    {"name": "Airtable", "domain": "airtable.com", "industry": "Productivity", "employee_count": 5800},
    {"name": "Gusto", "domain": "gusto.com", "industry": "HR Tech", "employee_count": 5700},
]

# =============================================================================
# ROLE AND DEPARTMENT DATA
# =============================================================================
# Source: LinkedIn Workforce Report, Stack Overflow Developer Survey 2023
# Distribution reflects typical B2B SaaS company structure

ROLES_WITH_TITLES: Dict[str, List[str]] = {
    "Engineering": [
        "Software Engineer", "Senior Software Engineer", "Staff Engineer",
        "Principal Engineer", "Engineering Manager", "Director of Engineering",
        "Frontend Developer", "Backend Developer", "Full Stack Developer",
        "DevOps Engineer", "SRE", "Platform Engineer", "QA Engineer",
        "Security Engineer", "Data Engineer", "ML Engineer", "Mobile Developer",
        "Tech Lead", "VP of Engineering", "CTO"
    ],
    "Product": [
        "Product Manager", "Senior Product Manager", "Director of Product",
        "VP of Product", "Chief Product Officer", "Product Analyst",
        "Technical Product Manager", "Growth Product Manager", "Platform PM"
    ],
    "Design": [
        "Product Designer", "Senior Product Designer", "UX Designer",
        "UI Designer", "Design Manager", "Head of Design", "UX Researcher",
        "Visual Designer", "Brand Designer", "Design Director"
    ],
    "Marketing": [
        "Marketing Manager", "Content Marketing Manager", "Growth Marketing Manager",
        "SEO Specialist", "Performance Marketing Manager", "Brand Manager",
        "VP of Marketing", "CMO", "Marketing Coordinator", "Demand Gen Manager",
        "Product Marketing Manager", "Social Media Manager", "Events Manager"
    ],
    "Sales": [
        "Account Executive", "Senior Account Executive", "Sales Development Rep",
        "Enterprise Account Executive", "Sales Manager", "VP of Sales",
        "Chief Revenue Officer", "Sales Engineer", "Solutions Architect",
        "Customer Success Manager", "Account Manager", "Sales Director"
    ],
    "Operations": [
        "Operations Manager", "Business Operations Analyst", "Program Manager",
        "Project Manager", "Strategy & Ops Manager", "Chief Operating Officer",
        "Administrative Assistant", "Office Manager", "Facilities Manager"
    ],
    "HR": [
        "HR Manager", "Recruiter", "Senior Recruiter", "Talent Acquisition Manager",
        "HR Business Partner", "VP of People", "Chief People Officer",
        "Compensation Analyst", "Benefits Specialist", "Learning & Development Manager"
    ],
    "Finance": [
        "Financial Analyst", "Senior Financial Analyst", "Controller",
        "VP of Finance", "CFO", "Accountant", "Accounts Payable Specialist",
        "FP&A Manager", "Revenue Analyst", "Treasury Analyst"
    ],
    "Legal": [
        "Legal Counsel", "Senior Legal Counsel", "General Counsel",
        "Paralegal", "Contract Manager", "Privacy Counsel", "VP of Legal"
    ],
    "Leadership": [
        "CEO", "President", "Chief of Staff", "Executive Assistant"
    ]
}

# Role distribution weights based on typical B2B SaaS org structure
# Source: LinkedIn data on B2B SaaS company compositions
ROLE_WEIGHTS: Dict[str, float] = {
    "Engineering": 0.35,      # 35% - typically largest department
    "Product": 0.08,          # 8%
    "Design": 0.05,           # 5%
    "Marketing": 0.12,        # 12%
    "Sales": 0.20,            # 20% - second largest typically
    "Operations": 0.08,       # 8%
    "HR": 0.04,               # 4%
    "Finance": 0.04,          # 4%
    "Legal": 0.02,            # 2%
    "Leadership": 0.02        # 2%
}

# =============================================================================
# TEAM STRUCTURE
# =============================================================================
# Teams organized by department - reflects realistic B2B SaaS structure

TEAMS_BY_ROLE: Dict[str, List[Dict[str, str]]] = {
    "Engineering": [
        {"name": "Platform Infrastructure", "description": "Core platform and infrastructure services"},
        {"name": "Backend Services", "description": "API development and backend systems"},
        {"name": "Frontend Core", "description": "Web application frontend development"},
        {"name": "Mobile Engineering", "description": "iOS and Android development"},
        {"name": "Data Infrastructure", "description": "Data pipelines and warehousing"},
        {"name": "Site Reliability Engineering", "description": "Reliability, scaling, and operations"},
        {"name": "Security Engineering", "description": "Application and infrastructure security"},
        {"name": "Quality Assurance", "description": "Testing and quality engineering"},
        {"name": "Machine Learning", "description": "ML/AI systems and model development"},
        {"name": "Developer Experience", "description": "Internal tools and developer productivity"},
    ],
    "Product": [
        {"name": "Core Product", "description": "Main product features and functionality"},
        {"name": "Growth Product", "description": "User acquisition and activation"},
        {"name": "Enterprise Product", "description": "Enterprise features and integrations"},
        {"name": "Platform Product", "description": "API and platform capabilities"},
    ],
    "Design": [
        {"name": "Product Design", "description": "Product UI/UX design"},
        {"name": "Brand Design", "description": "Brand identity and visual design"},
        {"name": "Design Systems", "description": "Component library and design standards"},
    ],
    "Marketing": [
        {"name": "Content Marketing", "description": "Blog, guides, and thought leadership"},
        {"name": "Demand Generation", "description": "Lead generation and nurture"},
        {"name": "Product Marketing", "description": "Positioning and go-to-market"},
        {"name": "Brand & Creative", "description": "Brand campaigns and creative"},
        {"name": "Events & Field Marketing", "description": "Conferences and events"},
        {"name": "Marketing Operations", "description": "Marketing tech stack and analytics"},
    ],
    "Sales": [
        {"name": "Enterprise Sales", "description": "Large enterprise accounts"},
        {"name": "Mid-Market Sales", "description": "Mid-market segment"},
        {"name": "SMB Sales", "description": "Small business segment"},
        {"name": "Sales Development", "description": "Outbound prospecting"},
        {"name": "Sales Engineering", "description": "Technical pre-sales"},
        {"name": "Customer Success", "description": "Customer retention and growth"},
        {"name": "Revenue Operations", "description": "Sales operations and enablement"},
    ],
    "Operations": [
        {"name": "Business Operations", "description": "Strategic operations and planning"},
        {"name": "IT Operations", "description": "Internal IT systems"},
        {"name": "Facilities", "description": "Office and workplace management"},
    ],
    "HR": [
        {"name": "Talent Acquisition", "description": "Recruiting and hiring"},
        {"name": "People Operations", "description": "HR operations and policies"},
        {"name": "Learning & Development", "description": "Training and growth"},
    ],
    "Finance": [
        {"name": "Financial Planning & Analysis", "description": "Budgeting and forecasting"},
        {"name": "Accounting", "description": "Financial accounting and reporting"},
        {"name": "Treasury", "description": "Cash management and investments"},
    ],
    "Legal": [
        {"name": "Corporate Legal", "description": "Corporate legal matters"},
        {"name": "Commercial Legal", "description": "Contracts and commercial agreements"},
    ],
    "Leadership": [
        {"name": "Executive Team", "description": "C-suite and executive leadership"},
    ]
}

# =============================================================================
# PROJECT TEMPLATES
# =============================================================================
# Source: Derived from public Asana templates, GitHub project boards, ProductHunt launches
# Organized by department/category

PROJECT_TEMPLATES: Dict[str, List[str]] = {
    "Engineering": [
        "Q{quarter} Sprint Planning",
        "Bug Triage & Fixes",
        "Infrastructure Migration",
        "API v{version} Development",
        "Performance Optimization Initiative",
        "Security Audit {year}",
        "Mobile App Rewrite",
        "Database Migration",
        "CI/CD Pipeline Improvements",
        "Tech Debt Reduction",
        "Microservices Refactoring",
        "Observability Improvements",
        "Feature Flagging System",
        "Load Testing Framework",
        "Developer Onboarding",
        "Documentation Overhaul",
        "Accessibility Improvements",
        "Internationalization (i18n)",
        "SDK Development",
        "Integration Testing Suite",
    ],
    "Product": [
        "User Research Q{quarter}",
        "Feature Prioritization",
        "Beta Testing Program",
        "Competitor Analysis",
        "Product Requirements",
        "Customer Feedback Analysis",
        "Pricing Strategy Review",
        "Feature Launch Checklist",
        "Product Roadmap Planning",
        "A/B Testing Program",
        "User Interview Schedule",
        "NPS Survey Analysis",
        "Feature Adoption Tracking",
    ],
    "Design": [
        "Design System Updates",
        "Brand Refresh {year}",
        "UX Audit",
        "User Flow Optimization",
        "Mobile App Redesign",
        "Landing Page Designs",
        "Marketing Asset Creation",
        "Icon Library Update",
        "Accessibility Design Review",
        "Component Library v{version}",
    ],
    "Marketing": [
        "Q{quarter} Brand Campaign",
        "Social Media Calendar",
        "Product Launch: {product}",
        "Content Strategy {year}",
        "SEO Optimization Initiative",
        "Event Planning: {event}",
        "Email Marketing Revamp",
        "Case Study Development",
        "Webinar Series",
        "Influencer Partnership",
        "Analyst Relations",
        "Customer Advocacy Program",
        "Marketing Automation Setup",
        "Website Redesign",
        "Lead Nurture Campaigns",
    ],
    "Sales": [
        "Q{quarter} Pipeline Review",
        "Enterprise Deal Tracking",
        "Sales Onboarding Program",
        "Territory Planning {year}",
        "Sales Playbook Development",
        "Competitive Battlecards",
        "Demo Environment Setup",
        "Quota Planning Q{quarter}",
        "Customer Expansion Plays",
        "Partner Channel Development",
        "Sales Enablement Content",
        "Win/Loss Analysis",
    ],
    "Operations": [
        "Office Expansion Project",
        "Employee Onboarding Revamp",
        "Quarterly Business Review",
        "Vendor Management",
        "Process Improvement Initiative",
        "Remote Work Policy Update",
        "Tool Consolidation Project",
        "Annual Planning {year}",
        "OKR Tracking Q{quarter}",
        "Company All-Hands Planning",
    ],
    "HR": [
        "Recruiting Pipeline",
        "Performance Review Cycle",
        "Compensation Review {year}",
        "Benefits Open Enrollment",
        "Employee Engagement Survey",
        "DEI Initiatives",
        "Manager Training Program",
        "Culture & Values Refresh",
        "Internship Program",
        "Employee Handbook Update",
    ],
    "Finance": [
        "Annual Budget Planning",
        "Monthly Close Process",
        "Audit Preparation",
        "Financial Modeling",
        "Expense Policy Update",
        "Revenue Recognition",
        "Tax Planning {year}",
        "Investor Reporting",
        "Procurement Process",
        "Contract Renewals",
    ],
    "Legal": [
        "Contract Review Pipeline",
        "Privacy Policy Update",
        "Terms of Service Review",
        "Compliance Audit",
        "IP Protection Strategy",
        "NDAs & MSAs Processing",
        "Regulatory Compliance",
        "Data Processing Agreements",
    ],
}

# =============================================================================
# SECTION TEMPLATES
# =============================================================================
# Different section layouts for different project types

SECTION_TEMPLATES: Dict[str, List[str]] = {
    "kanban": ["Backlog", "Ready", "In Progress", "In Review", "Blocked", "Done"],
    "sprint": ["Sprint Backlog", "Current Sprint", "In Development", "Code Review", "QA", "Done"],
    "simple": ["To Do", "In Progress", "Done"],
    "marketing": ["Ideation", "Planning", "In Progress", "Review", "Scheduled", "Published"],
    "sales": ["Prospect", "Contacted", "Qualified", "Proposal", "Negotiation", "Closed"],
    "hiring": ["New Applicants", "Phone Screen", "Technical Interview", "Onsite", "Offer", "Hired", "Rejected"],
    "bug_tracking": ["New", "Triaged", "In Progress", "In Review", "Resolved", "Won't Fix"],
    "default": ["To Do", "In Progress", "Review", "Complete"],
}

# =============================================================================
# TASK TEMPLATES
# =============================================================================
# Real-world inspired task patterns extracted from GitHub issues, Asana templates
# Uses placeholder format: {placeholder_name}

TASK_TEMPLATES: Dict[str, List[str]] = {
    "Engineering": [
        # Bug fixes and investigation
        "Fix {severity} bug in {component}",
        "Investigate {error_type} errors in {service}",
        "Debug performance issue in {component}",
        "Fix flaky test: {test_name}",
        "Resolve {error_type} on {endpoint}",
        "Fix memory leak in {service}",
        "Address security vulnerability in {component}",
        
        # Feature development
        "Implement {feature} for {service}",
        "Add {feature} to {component}",
        "Build {component} API endpoint",
        "Create {feature} UI component",
        "Develop {integration} integration",
        "Add support for {technology}",
        
        # Refactoring and improvements
        "Refactor {component} for better maintainability",
        "Optimize {component} performance",
        "Improve error handling in {service}",
        "Add logging to {component}",
        "Update {component} to use {technology}",
        "Migrate {component} to {technology}",
        
        # Documentation and testing
        "Write unit tests for {component}",
        "Add integration tests for {service}",
        "Update documentation for {component}",
        "Create runbook for {service}",
        "Document {feature} API",
        
        # Infrastructure
        "Set up {service} monitoring",
        "Configure alerting for {component}",
        "Update {service} deployment config",
        "Scale {service} infrastructure",
        "Implement caching for {endpoint}",
    ],
    "Product": [
        "Define requirements for {feature}",
        "Write PRD for {feature}",
        "Create user stories for {feature}",
        "Analyze usage data for {feature}",
        "Conduct user interviews for {feature}",
        "Review competitive analysis for {product}",
        "Prioritize backlog for {sprint}",
        "Define success metrics for {feature}",
        "Create feature spec for {feature}",
        "Plan launch for {feature}",
        "Review customer feedback on {feature}",
        "Update roadmap for {quarter}",
        "Conduct A/B test for {feature}",
    ],
    "Design": [
        "Design mockups for {feature}",
        "Create wireframes for {feature}",
        "Update {component} designs",
        "Design {component} icons",
        "Review UX flow for {feature}",
        "Create prototype for {feature}",
        "Conduct design review for {feature}",
        "Update design system with {component}",
        "Design marketing assets for {campaign}",
        "Create presentation deck for {event}",
        "Audit accessibility for {feature}",
    ],
    "Marketing": [
        "Draft copy for {campaign} campaign",
        "Create social media posts for {campaign}",
        "Design email template for {campaign}",
        "Schedule content for {channel}",
        "Review analytics for {campaign}",
        "Coordinate with {team} on {campaign}",
        "Write blog post on {topic}",
        "Update website copy for {page}",
        "Create landing page for {campaign}",
        "Plan webinar on {topic}",
        "Prepare for {event} conference",
        "Review SEO for {page}",
        "Launch email campaign for {campaign}",
        "Analyze campaign performance for {campaign}",
        "Create case study for {customer}",
    ],
    "Sales": [
        "Follow up with {customer}",
        "Prepare proposal for {customer}",
        "Send contract to {customer}",
        "Schedule demo with {customer}",
        "Update CRM for {customer}",
        "Review deal status for {customer}",
        "Conduct discovery call with {customer}",
        "Prepare deck for {customer} meeting",
        "Negotiate terms with {customer}",
        "Coordinate with legal on {customer} contract",
        "Onboard {customer}",
        "Conduct QBR with {customer}",
        "Process renewal for {customer}",
        "Identify upsell opportunities for {customer}",
    ],
    "Operations": [
        "Review vendor contract for {vendor}",
        "Update {policy} policy",
        "Prepare for {meeting} meeting",
        "Create process documentation for {process}",
        "Analyze data for {report}",
        "Coordinate {event} logistics",
        "Update OKR tracking for {quarter}",
        "Review budget for {department}",
        "Set up new tool: {tool}",
        "Plan team offsite for {team}",
    ],
    "HR": [
        "Review resume for {role} position",
        "Schedule interview for {candidate}",
        "Prepare offer letter for {candidate}",
        "Conduct phone screen for {role}",
        "Update job description for {role}",
        "Plan onboarding for {employee}",
        "Conduct performance review for {employee}",
        "Process {type} request",
        "Update employee handbook section on {topic}",
        "Coordinate training on {topic}",
        "Review benefits for {year}",
    ],
    "Finance": [
        "Process invoice from {vendor}",
        "Review expense report for {employee}",
        "Prepare financial report for {period}",
        "Update budget forecast for {quarter}",
        "Reconcile accounts for {period}",
        "Review contract for {vendor}",
        "Prepare for {type} audit",
        "Process payroll for {period}",
        "Analyze spending for {department}",
        "Update financial model for {scenario}",
    ],
    "Legal": [
        "Review contract for {customer}",
        "Draft NDA for {company}",
        "Update {policy} policy",
        "Review {type} agreement",
        "Coordinate with outside counsel on {matter}",
        "Research compliance requirements for {regulation}",
        "Process trademark for {product}",
        "Review terms of service update",
        "Prepare for {type} litigation",
    ],
}

# =============================================================================
# TASK NAME COMPONENTS
# =============================================================================
# Components to fill in task template placeholders

TASK_COMPONENTS: Dict[str, List[str]] = {
    "component": [
        "authentication", "payment processing", "search", "notifications",
        "user profiles", "dashboard", "settings", "admin panel", "analytics",
        "reporting", "file upload", "comments", "messaging", "calendar",
        "integrations", "permissions", "billing", "onboarding", "export"
    ],
    "service": [
        "auth-service", "payment-gateway", "notification-service", "api-gateway",
        "user-service", "analytics-engine", "search-service", "file-service",
        "email-service", "webhook-handler", "rate-limiter", "cache-layer"
    ],
    "severity": ["critical", "major", "minor", "cosmetic", "P0", "P1", "P2"],
    "error_type": ["500", "timeout", "rate limit", "validation", "null pointer", "memory", "deadlock"],
    "endpoint": ["/api/users", "/api/payments", "/api/search", "/api/webhooks", "/api/auth", "/api/export"],
    "feature": [
        "SSO", "2FA", "bulk import", "advanced search", "custom reports",
        "API rate limiting", "webhook retry", "batch processing", "dark mode",
        "keyboard shortcuts", "mobile support", "offline mode", "real-time sync"
    ],
    "integration": ["Slack", "Salesforce", "Zendesk", "Jira", "GitHub", "HubSpot", "Zapier", "Stripe"],
    "technology": ["Redis", "PostgreSQL", "GraphQL", "gRPC", "Kubernetes", "TypeScript", "React 18"],
    "test_name": ["TestUserAuth", "TestPaymentFlow", "TestSearchQuery", "TestWebhookDelivery", "TestAPIRateLimit"],
    "sprint": ["Sprint 42", "Sprint 43", "Sprint 44", "Sprint 45", "Sprint 46"],
    "quarter": ["Q1", "Q2", "Q3", "Q4"],
    "product": ["Enterprise Plan", "API Platform", "Mobile App", "Dashboard v2", "Analytics Suite"],
    "campaign": ["Product Launch", "Brand Awareness", "Lead Gen", "Customer Win", "Holiday", "Webinar Series"],
    "channel": ["Twitter", "LinkedIn", "Blog", "Email", "YouTube", "Newsletter"],
    "topic": ["AI/ML trends", "remote work", "productivity tips", "industry insights", "product updates"],
    "page": ["homepage", "pricing page", "features page", "about page", "blog"],
    "event": ["AWS re:Invent", "Dreamforce", "SaaStr", "Web Summit", "SXSW", "Internal Summit"],
    "customer": [
        "Acme Corp", "TechStart Inc", "Global Systems", "Innovate Labs", "Enterprise Co",
        "StartupXYZ", "MegaCorp", "Digital Dynamics", "Future Tech", "Cloud Nine"
    ],
    "vendor": ["AWS", "Google Cloud", "Microsoft", "Salesforce", "Workday", "Adobe", "Zoom"],
    "role": ["Software Engineer", "Product Manager", "Designer", "Sales Rep", "Data Analyst"],
    "candidate": ["J. Smith", "A. Johnson", "M. Williams", "S. Brown", "L. Garcia"],
    "employee": ["Team Member", "New Hire", "Manager", "Individual Contributor"],
    "department": ["Engineering", "Product", "Sales", "Marketing", "Operations"],
    "type": ["PTO", "expense", "equipment", "software", "training", "travel"],
    "period": ["January", "February", "March", "Q1", "Q2", "FY2024", "Month-End"],
    "policy": ["vacation", "expense", "security", "data retention", "remote work"],
    "regulation": ["GDPR", "SOC2", "CCPA", "HIPAA", "PCI-DSS"],
    "matter": ["IP dispute", "contract negotiation", "compliance review", "M&A due diligence"],
    "meeting": ["board", "all-hands", "quarterly review", "planning", "retrospective"],
    "process": ["hiring", "onboarding", "procurement", "expense approval", "code review"],
    "report": ["monthly metrics", "quarterly review", "annual planning", "board deck"],
    "team": ["Engineering", "Product", "Marketing", "Sales", "Leadership"],
    "tool": ["Notion", "Figma", "Linear", "Datadog", "PagerDuty", "Snowflake"],
    "year": ["2024", "2025", "2026"],
    "scenario": ["growth case", "base case", "downside case", "acquisition scenario"],
    "company": ["Partner Co", "Vendor Inc", "Client LLC", "Strategic Partner"],
}

# =============================================================================
# COMMENT TEMPLATES
# =============================================================================
# Realistic comment patterns based on actual Asana/project management usage

COMMENT_TEMPLATES: List[str] = [
    "Updated the status. Moving to {status}.",
    "Blocked on {blocker}. Need input from {person}.",
    "This is taking longer than expected. New ETA: {date}.",
    "@{person} can you review this?",
    "Completed the initial implementation. Ready for review.",
    "Found an issue during testing. Will need another iteration.",
    "LGTM! Approved to merge.",
    "Thanks for the update. Let's discuss in our next sync.",
    "Can we prioritize this? Customer is asking about it.",
    "Added more context to the description.",
    "Splitting this into smaller tasks.",
    "Dependencies resolved. Can proceed now.",
    "Need clarification on the requirements.",
    "This was more complex than anticipated. See notes in the doc.",
    "Great work on this! 🎉",
    "Moving to next sprint due to capacity constraints.",
    "FYI - related to the discussion in #channel",
    "Updated based on feedback from the design review.",
    "This addresses the customer feedback from last week.",
    "Closing as duplicate of #{task_id}",
]

# =============================================================================
# TAG DEFINITIONS
# =============================================================================
# Common tags used in project management

TAGS: List[Dict[str, str]] = [
    {"name": "urgent", "color": "#E53935", "description": "Needs immediate attention"},
    {"name": "blocked", "color": "#FB8C00", "description": "Currently blocked"},
    {"name": "bug", "color": "#E53935", "description": "Bug or defect"},
    {"name": "feature", "color": "#43A047", "description": "New feature request"},
    {"name": "improvement", "color": "#1E88E5", "description": "Enhancement to existing functionality"},
    {"name": "documentation", "color": "#8E24AA", "description": "Documentation work"},
    {"name": "tech-debt", "color": "#795548", "description": "Technical debt"},
    {"name": "customer-request", "color": "#00ACC1", "description": "Requested by customer"},
    {"name": "p0", "color": "#E53935", "description": "Highest priority"},
    {"name": "p1", "color": "#FB8C00", "description": "High priority"},
    {"name": "p2", "color": "#FDD835", "description": "Medium priority"},
    {"name": "p3", "color": "#43A047", "description": "Low priority"},
    {"name": "needs-review", "color": "#7B1FA2", "description": "Pending review"},
    {"name": "in-progress", "color": "#1976D2", "description": "Currently being worked on"},
    {"name": "ready", "color": "#388E3C", "description": "Ready to start"},
    {"name": "on-hold", "color": "#757575", "description": "On hold"},
    {"name": "quick-win", "color": "#4CAF50", "description": "Easy win, low effort"},
    {"name": "spike", "color": "#9C27B0", "description": "Research/investigation task"},
    {"name": "security", "color": "#E53935", "description": "Security-related"},
    {"name": "accessibility", "color": "#2196F3", "description": "Accessibility improvements"},
]

# =============================================================================
# CUSTOM FIELD DEFINITIONS
# =============================================================================
# Common custom fields used in Asana

CUSTOM_FIELDS: List[Dict[str, Any]] = [
    {
        "name": "Story Points",
        "description": "Effort estimation in story points",
        "field_type": "number",
        "precision": 0,
    },
    {
        "name": "Effort",
        "description": "Effort level for the task",
        "field_type": "enum",
        "enum_options": ["XS", "S", "M", "L", "XL"],
    },
    {
        "name": "Sprint",
        "description": "Sprint assignment",
        "field_type": "enum",
        "enum_options": ["Sprint 42", "Sprint 43", "Sprint 44", "Sprint 45", "Sprint 46", "Backlog"],
    },
    {
        "name": "Customer Impact",
        "description": "Impact on customers",
        "field_type": "enum",
        "enum_options": ["None", "Low", "Medium", "High", "Critical"],
    },
    {
        "name": "Estimated Hours",
        "description": "Estimated hours to complete",
        "field_type": "number",
        "precision": 1,
    },
    {
        "name": "Target Release",
        "description": "Target release version",
        "field_type": "text",
    },
    {
        "name": "Due Date Override",
        "description": "Custom due date",
        "field_type": "date",
    },
    {
        "name": "Revenue Impact",
        "description": "Estimated revenue impact",
        "field_type": "currency",
        "currency_code": "USD",
    },
    {
        "name": "Risk Level",
        "description": "Risk assessment",
        "field_type": "enum",
        "enum_options": ["Low", "Medium", "High"],
    },
    {
        "name": "Initiative",
        "description": "Strategic initiative alignment",
        "field_type": "enum",
        "enum_options": ["Growth", "Retention", "Platform", "Compliance", "Innovation"],
    },
]

# =============================================================================
# ATTACHMENT TEMPLATES
# =============================================================================
# Common file types attached to tasks

ATTACHMENT_TEMPLATES: List[Dict[str, Any]] = [
    {"extension": ".pdf", "type": "application/pdf", "prefix": "Document", "size_range": (50000, 5000000)},
    {"extension": ".docx", "type": "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "prefix": "Report", "size_range": (20000, 500000)},
    {"extension": ".xlsx", "type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "prefix": "Data", "size_range": (10000, 2000000)},
    {"extension": ".png", "type": "image/png", "prefix": "Screenshot", "size_range": (50000, 3000000)},
    {"extension": ".jpg", "type": "image/jpeg", "prefix": "Photo", "size_range": (30000, 2000000)},
    {"extension": ".fig", "type": "application/figma", "prefix": "Design", "size_range": (10000, 100000)},
    {"extension": ".sketch", "type": "application/sketch", "prefix": "Mockup", "size_range": (50000, 5000000)},
    {"extension": ".csv", "type": "text/csv", "prefix": "Export", "size_range": (1000, 10000000)},
    {"extension": ".zip", "type": "application/zip", "prefix": "Archive", "size_range": (100000, 50000000)},
    {"extension": ".mp4", "type": "video/mp4", "prefix": "Recording", "size_range": (1000000, 100000000)},
]

# =============================================================================
# GOAL TEMPLATES
# =============================================================================
# Company and team level goals

GOAL_TEMPLATES: Dict[str, List[str]] = {
    "company": [
        "Achieve ${amount}M ARR by {date}",
        "Reach {count} paying customers",
        "Launch in {count} new markets",
        "Achieve {percent}% gross margin",
        "Reduce churn to under {percent}%",
        "Increase NPS to {score}+",
        "Complete SOC 2 Type II certification",
        "Launch mobile app in {app_store}",
    ],
    "Engineering": [
        "Reduce p99 latency to under {ms}ms",
        "Achieve {percent}% uptime SLA",
        "Migrate to {technology}",
        "Reduce deployment time by {percent}%",
        "Achieve {percent}% test coverage",
        "Zero critical security vulnerabilities",
    ],
    "Product": [
        "Launch {count} major features",
        "Increase feature adoption by {percent}%",
        "Reduce time-to-value by {percent}%",
        "Improve onboarding completion to {percent}%",
    ],
    "Sales": [
        "Achieve {percent}% of quota",
        "Close {count} enterprise deals",
        "Increase average deal size by {percent}%",
        "Expand into {industry} vertical",
    ],
    "Marketing": [
        "Generate {count} MQLs",
        "Achieve {percent}% conversion rate",
        "Increase organic traffic by {percent}%",
        "Launch brand refresh",
    ],
}

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def get_random_company() -> Dict[str, Any]:
    """Select a random company from the list."""
    return random.choice(COMPANIES)


def get_random_role(weights: bool = True) -> str:
    """Get a random role, optionally with realistic weights."""
    roles = list(ROLE_WEIGHTS.keys())
    if weights:
        w = list(ROLE_WEIGHTS.values())
        return random.choices(roles, weights=w, k=1)[0]
    return random.choice(roles)


def get_title_for_role(role: str) -> str:
    """Get a random job title for a given role."""
    titles = ROLES_WITH_TITLES.get(role, ["Team Member"])
    return random.choice(titles)


def get_teams_for_role(role: str) -> List[Dict[str, str]]:
    """Get teams associated with a role."""
    return TEAMS_BY_ROLE.get(role, TEAMS_BY_ROLE["Operations"])


def get_projects_for_category(category: str) -> List[str]:
    """Get project templates for a category."""
    return PROJECT_TEMPLATES.get(category, PROJECT_TEMPLATES["Operations"])


def get_sections_for_type(project_type: str = "default") -> List[str]:
    """Get section template for a project type."""
    return SECTION_TEMPLATES.get(project_type, SECTION_TEMPLATES["default"])


def get_task_template(category: str) -> str:
    """Get a random task template for a category."""
    templates = TASK_TEMPLATES.get(category, TASK_TEMPLATES["Engineering"])
    return random.choice(templates)


def fill_task_template(template: str) -> str:
    """Fill in a task template with random components."""
    result = template
    for key, values in TASK_COMPONENTS.items():
        placeholder = "{" + key + "}"
        if placeholder in result:
            result = result.replace(placeholder, random.choice(values), 1)
    return result


def get_random_tag() -> Dict[str, str]:
    """Get a random tag."""
    return random.choice(TAGS)


def get_random_comment_template() -> str:
    """Get a random comment template."""
    return random.choice(COMMENT_TEMPLATES)


def get_custom_field_definitions() -> List[Dict[str, Any]]:
    """Get all custom field definitions."""
    return CUSTOM_FIELDS


def get_random_attachment_template() -> Dict[str, Any]:
    """Get a random attachment template."""
    return random.choice(ATTACHMENT_TEMPLATES)
