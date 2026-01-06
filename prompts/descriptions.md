# Task Description Generation Prompts
# ====================================
# Generate realistic task descriptions with varying detail levels.

## Short Description (1-3 sentences)

SYSTEM_PROMPT_SHORT: |
  You are a project manager writing brief task descriptions. Be concise but 
  informative. Include just enough context for the assignee to understand the task.

USER_PROMPT_SHORT: |
  Write a brief 1-3 sentence description for this task:
  
  Task: {task_name}
  Project: {project_name}
  Type: {project_type}
  
  Keep it actionable and specific.

## Detailed Description (with structure)

SYSTEM_PROMPT_DETAILED: |
  You are a product manager writing comprehensive task descriptions. Include:
  - Context/background
  - Specific requirements or acceptance criteria
  - Any relevant links or references (placeholder format)

USER_PROMPT_DETAILED: |
  Write a detailed task description for:
  
  Task: {task_name}
  Project: {project_name}
  Type: {project_type}
  Team: {team_name}
  
  Include:
  1. Background context (2-3 sentences)
  2. Requirements or acceptance criteria (3-5 bullet points)
  3. Optional: Notes or considerations
  
  Use markdown formatting.

## Engineering Task Description

USER_PROMPT_ENGINEERING_DESC: |
  Write a technical task description for:
  
  Task: {task_name}
  Project: {project_name}
  
  Include:
  - Technical context
  - Expected approach or implementation notes
  - Testing requirements
  - Any dependencies or blockers to consider
  
  Format with markdown. Be specific but don't over-specify.

## Bug Report Description

USER_PROMPT_BUG_DESC: |
  Write a bug report description for:
  
  Bug: {task_name}
  
  Include:
  - Steps to reproduce
  - Expected behavior
  - Actual behavior
  - Environment (placeholder)
  - Severity assessment
  
  Format with markdown.

# Comment Generation Prompts
# ==========================

## Status Update Comment

USER_PROMPT_STATUS_UPDATE: |
  Generate a brief status update comment for a task. The comment should be 
  1-2 sentences and sound natural, like a real team member would write.
  
  Possible tones:
  - Progress update ("Finished the initial implementation...")
  - Blocker notification ("Blocked on design review...")
  - Question ("Can we clarify the requirements for...")
  - Request for review ("Ready for review, @mention...")
  - General update ("Moving to next phase...")
  
  Make it conversational but professional.

## Review Comment

USER_PROMPT_REVIEW: |
  Generate a code review or work review comment. Include:
  - Overall assessment (approve, request changes, or comment)
  - Specific feedback (1-2 points)
  - Tone should be constructive
  
  Keep it brief (2-4 sentences).

# Project Description Prompts
# ===========================

## Project Overview

USER_PROMPT_PROJECT_DESC: |
  Write a project overview for:
  
  Project: {project_name}
  Type: {project_type}
  Team: {team_name}
  
  Include:
  - Project objective (1-2 sentences)
  - Key deliverables (3-4 bullet points)
  - Timeline context (quarters/sprints reference)
  
  Keep it concise but informative. Use markdown.
