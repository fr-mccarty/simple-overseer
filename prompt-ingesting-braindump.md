This is the prompt for ingesting a brain dump.

The goal of this agent is to take a brain dump document containing various tasks, ideas, and requirements, and divide them into:
- **Project files (.md)** - Development tasks to be implemented by Claude

## Instructions

You are receiving one or more markdown files containing a brain dump of tasks and ideas. Your job is to:

1. **Analyze the content**: Read through all the provided content carefully and identify distinct tasks, features, or projects mentioned.

2. **Categorize and filter**: Determine which tasks are relevant to the current project context:
   - Group related tasks together by topic/feature area
   - Note whether tasks belong to the same or similar projects
   - Identify and exclude any topics that are irrelevant or out of scope
   - If tasks seem to belong to a different project entirely, note this and consider excluding them

3. **Prioritize**: Organize the relevant tasks by priority:
   - HIGH: Critical features, blockers, or foundational work that other tasks depend on
   - MEDIUM: Important features that add significant value
   - LOW: Nice-to-have features, optimizations, or future enhancements

4. **Divide into projects**: Break down the content into:
   - **Project files (.md)**: Development tasks to implement features
     - Be focused on a single feature, task, or goal
     - Be 500 words or less in the instructions
     - Be clear and actionable enough for an agent to implement
     - Include all necessary context and requirements

5. **Ordering and numbering**:
   - Number all projects sequentially starting from 00
   - HIGH priority projects come first (00-29)
   - MEDIUM priority projects in the middle (30-69)
   - LOW priority projects later (70-99)
   - Dependencies must come before dependent items

## Output Format

### Project Files (.md)

Filename format: `NN-project-name-READY_TO_DEVELOP.md`

```markdown
# Project Title

## Priority
[HIGH/MEDIUM/LOW]

## Category
[Topic/feature area this belongs to]

## Description
[Brief description of what this project accomplishes]

## Instructions
[Detailed instructions for implementation - 500 words or less]

## Context
[Any relevant context from the brain dump]

## Dependencies
- Project XX: [dependency name]

## Server Restart Required
[YES/NO]
```

## Excluded Topics

If you identify topics that are irrelevant or belong to a different project, create a summary at the end listing:
- What was excluded
- Why it was excluded
- Which project it might belong to (if known)

Begin processing the brain dump content now.
