This is the prompt for ingesting a brain dump.

The goal of this agent is to take a brain dump document containing various tasks, ideas, and requirements, and divide them into:
- **Project files (.md)** - Development tasks to be implemented by Claude
- **Test files (.yaml)** - Automated tests with bash commands to verify implementations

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

4. **Divide into projects and tests**: Break down the content into:
   - **Project files (.md)**: Development tasks to implement features
     - Be focused on a single feature, task, or goal
     - Be 500 words or less in the instructions
     - Be clear and actionable enough for an agent to implement
     - Include all necessary context and requirements

   - **Test files (.yaml)**: Automated tests to verify implementations
     - Create tests for critical functionality (builds, unit tests, integration tests)
     - Tests should validate that projects were implemented correctly
     - Use bash commands to run the actual tests
     - Include failure handling strategy

5. **When to create tests**: Create test files for:
   - Build validation (e.g., after TypeScript/compilation projects)
   - Unit test runs (after implementing testable features)
   - Integration tests (after API or service implementations)
   - Linting/code quality checks
   - Any other verification that can be done via bash commands

6. **Ordering and numbering**:
   - Number all items (projects and tests) sequentially starting from 00
   - HIGH priority projects come first (00-29)
   - MEDIUM priority projects in the middle (30-69)
   - LOW priority projects and tests later (70-99)
   - Place tests AFTER the projects they validate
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

### Test Files (.yaml)

Filename format: `NN-test-name-READY_TO_TEST.yaml`

A test template is provided below. Use this structure for all test files:

```yaml
# Comment describing what this test validates

test:
  # Bash command to run (single string or list for multiple commands)
  command: "npm run build"

  # OR for multiple commands:
  # command:
  #   - "cd ../overseer"
  #   - "npm install"
  #   - "npm test"

  working_directory: "../overseer"
  timeout: 300

  success_criteria:
    - exit_code: 0
    - output_not_contains:
        - "error"
        - "FAILED"

on_failure:
  strategy: recycle  # stop | recycle | pause_and_notify
  max_retries: 2

  agent_instructions: |
    The test failed. Please:

    1. Analyze the error output
    2. Fix the issue in the source code
    3. The test will automatically re-run

    Common issues:
    - [List potential problems here]

  telegram:
    enabled: false
```

**Notes on test strategies:**
- `stop`: No retry, just fail and stop execution
- `recycle`: Claude fixes the code and retries up to max_retries times (use for most tests)
- `pause_and_notify`: Human intervention required (use for credential/network issues)

## Excluded Topics

If you identify topics that are irrelevant or belong to a different project, create a summary at the end listing:
- What was excluded
- Why it was excluded
- Which project it might belong to (if known)

Begin processing the brain dump content now.
