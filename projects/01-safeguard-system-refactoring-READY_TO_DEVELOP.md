# Safeguard System Refactoring

## Priority
HIGH

## Category
Infrastructure / Safeguards

## Description
Refactor the safeguard/gate system to enable reuse across both the orchestrator flow and direct tool usage. Safeguards should run before tool execution, return problems for user adjustment, and support parallel execution for quick feedback.

## Instructions
Refactor the safeguard system with the following requirements:

1. **Dual Usage Pattern**: Enable safeguards to work in two contexts:
   - As part of orchestrator output flow (current behavior)
   - Directly with tools before execution (new behavior)

2. **Tool-Level Integration**: Modify all "create" tools to:
   - Check associated gates before execution (based on YAML config)
   - Halt execution if gates are not satisfied
   - Return gate problems to the agent/user for adjustment

3. **Parallel Gate Execution**: Implement parallel safeguard checking:
   - Run all applicable gates simultaneously (not sequentially)
   - Collect all problems before returning to user
   - Provide comprehensive feedback in a single response

4. **Problem Reporting**: Gates must return structured problem reports containing:
   - Which gate failed
   - Why it failed (specific violation)
   - What needs to be adjusted
   - Suggested remediation

5. **Override Mechanism**: Implement safeguard override functionality:
   - Use GREP patterns to detect override keywords in user input
   - Support phrases like "override safeguard", "skip checks", etc.
   - When override is detected, skip all safeguards for that action
   - Log override events for audit purposes

6. **Message Recycling**: Add capability to recycle messages back to user:
   - When a gate fails, return the draft content to the user
   - Include gate problems and recommendations
   - Allow user to revise and resubmit

7. **Orchestrator Integration**: Create a mechanism to call overseer agents from safeguards:
   - Enable complex checks (like style validation for VIPs)
   - Safeguards can trigger agent consultations
   - Return agent feedback as part of gate results

## Context
The current safeguard system is primarily associated with output in the orchestrator flow. The brain dump emphasizes moving this association to tools themselves, enabling the same safeguards to be used whether tools are called via orchestrator or directly. Quick feedback is a key design goal, hence parallel execution.

## Dependencies
- Project 00: YAML Configuration for Create Tools

## Server Restart Required
YES
