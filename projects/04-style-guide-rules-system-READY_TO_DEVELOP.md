# Style Guide and Rules System

## Priority
MEDIUM

## Category
Quality Control / Rules Engine

## Description
Implement a flexible rules system that allows users to create style guides and associate them with safeguards. Rules can trigger agent consultation for style checking based on conditions like VIP recipients, "important" keywords, or other criteria.

## Instructions
Build a comprehensive style guide and rules system:

1. **Style Guide Structure**: Create style guide data model:
   - Title and description
   - Style rules (tone, formality, length guidelines, formatting)
   - Example good/bad messages
   - Context where it applies (email, text, calendar)
   - Agent consultation flag (whether to check with agent)

2. **Rules Engine**: Implement rule definition system with:
   - Condition types: recipient category (VIP, Family, Favorites), keyword presence, importance flags
   - Action types: apply style guide, require agent review, skip certain checks
   - Priority/ordering for rule evaluation
   - Enable/disable toggle for each rule

3. **Conditional Style Checking**: Create rules that determine when to check style:
   - If recipient is VIP → trigger agent style check with style guide
   - If message contains "important" → trigger agent style check
   - If recipient is Favorite → allow mistakes, skip rigorous checks
   - Allow user-defined custom conditions

4. **Agent Integration for Style Checking**: Build style consultation workflow:
   - Safeguard triggers agent when rule conditions met
   - Pass draft message and applicable style guide to agent
   - Agent reviews and returns suggestions/approval
   - Present agent feedback to user for revision

5. **Rule Management Interface**: Create functions to:
   - Create/update/delete rules
   - List all rules and their conditions
   - Test rules against sample scenarios
   - Enable/disable rules without deleting

6. **Style Guide Templates**: Provide default style guides:
   - Professional/VIP communication style
   - Casual/Family communication style
   - Brief/Quick response style
   - Formal business communication style

7. **Configuration Decision**: Determine and implement:
   - Whether to use multiple style guides or single comprehensive guide with sections
   - How to handle conflicting rules
   - Default behavior when no rules match

8. **Override Integration**: Ensure rules respect safeguard overrides:
   - When user says "override safeguard", skip style checking
   - Log when rules are bypassed
   - Maintain audit trail

## Context
The brain dump discusses creating rules that include style guides with flags for agent consultation. The key insight is that style checking rigor should vary based on context: VIPs need careful review, while messages to favorites can be more casual. The presence of keywords like "important" should also trigger additional scrutiny. This creates a flexible, context-aware quality control system.

## Dependencies
- Project 01: Safeguard System Refactoring (to trigger agent consultation)

## Server Restart Required
YES
