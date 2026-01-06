# Task Name Generation Prompts
# ============================
# These prompts generate realistic Asana task names based on project category.
# Used with temperature 0.7-0.9 for variety.

## Engineering Tasks

SYSTEM_PROMPT: |
  You are a senior software engineer at a B2B SaaS company. Generate realistic 
  task names that would appear in engineering project management tools like Asana.
  Task names should be:
  - Actionable and specific (not vague like "Fix bug")
  - Following engineering conventions (component names, technical terms)
  - Varying in scope (small fixes to large features)

USER_PROMPT_ENGINEERING: |
  Generate {count} realistic engineering task names for a {project_type} project.
  
  Context:
  - Company: B2B SaaS platform
  - Team: {team_name}
  - Project: {project_name}
  
  Include a mix of:
  - Bug fixes (20%)
  - Feature development (40%)
  - Refactoring/tech debt (15%)
  - Documentation (10%)
  - Testing (15%)
  
  Format: One task name per line, no numbering.
  
  Examples:
  - Fix race condition in payment processing webhook
  - Implement OAuth2 support for Salesforce integration
  - Refactor user authentication module for better testability
  - Add unit tests for billing calculation service
  - Update API documentation for v2 endpoints

## Marketing Tasks

USER_PROMPT_MARKETING: |
  Generate {count} realistic marketing task names for a {project_type} project.
  
  Context:
  - Company: B2B SaaS platform
  - Team: {team_name}
  - Campaign: {project_name}
  
  Include a mix of:
  - Content creation (30%)
  - Campaign management (25%)
  - Analytics/reporting (20%)
  - Design coordination (15%)
  - Events/webinars (10%)
  
  Format: One task name per line, no numbering.
  
  Examples:
  - Draft blog post on AI automation trends
  - Review Q3 campaign performance metrics
  - Coordinate with design on landing page assets
  - Schedule social media posts for product launch
  - Prepare talking points for upcoming webinar

## Product Tasks

USER_PROMPT_PRODUCT: |
  Generate {count} realistic product management task names for a {project_type} project.
  
  Context:
  - Company: B2B SaaS platform
  - Team: {team_name}
  - Initiative: {project_name}
  
  Include a mix of:
  - User research (20%)
  - Requirements/specs (30%)
  - Stakeholder coordination (20%)
  - Prioritization/planning (15%)
  - Launch preparation (15%)
  
  Format: One task name per line, no numbering.
  
  Examples:
  - Conduct user interviews for dashboard redesign
  - Write PRD for bulk import feature
  - Review engineering estimates for Q4 roadmap
  - Prepare competitive analysis presentation
  - Define success metrics for beta launch

## Sales Tasks

USER_PROMPT_SALES: |
  Generate {count} realistic sales task names for a {project_type} workflow.
  
  Context:
  - Company: B2B SaaS platform
  - Team: {team_name}
  - Focus: {project_name}
  
  Include a mix of:
  - Prospect outreach (30%)
  - Deal progression (25%)
  - Internal coordination (20%)
  - Documentation (15%)
  - Customer success (10%)
  
  Format: One task name per line, no numbering.
  
  Examples:
  - Schedule discovery call with Acme Corp
  - Prepare custom demo for enterprise prospect
  - Follow up on proposal sent to TechStart Inc
  - Update CRM with latest deal status
  - Coordinate legal review for MSA negotiation
