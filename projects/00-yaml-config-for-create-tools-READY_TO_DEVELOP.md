# YAML Configuration for Create Tools

## Priority
HIGH

## Category
Infrastructure / Safeguards

## Description
Create YAML configuration files for all "create" tools (create text, create email, create calendar event) to standardize how safeguards and gates are associated with these tools. This provides a declarative approach to tool configuration and safeguard enforcement.

## Instructions
Implement a YAML-based configuration system for create tools:

1. **Configuration Structure**: Create separate YAML files for each create tool type:
   - `email-config.yaml` - for email creation and reply tools
   - `text-config.yaml` - for text/SMS creation
   - `calendar-config.yaml` - for calendar event creation

2. **YAML Schema**: Each configuration file should define:
   - Tool name and description
   - Associated safeguards/gates that must be checked before execution
   - Gate parameters (what to check, when to trigger)
   - Override keywords/patterns (e.g., "override safeguard")
   - Style guide associations (if applicable)

3. **Configuration Loading**: Create a configuration loader that:
   - Reads YAML files at startup
   - Validates configuration schema
   - Makes configuration accessible to tools

4. **Integration Points**: The YAML configs should specify:
   - Which safeguards run for each tool
   - Whether safeguards run in parallel or sequential
   - Return format for gate problems/violations
   - Whether to recycle messages back to user on gate failure

5. **Example Structure**:
```yaml
tool_name: create_email
safeguards:
  - vip_check
  - style_check
gate_mode: parallel
recycle_on_failure: true
override_patterns:
  - "override safeguard"
  - "skip checks"
```

## Context
This is a foundational change moving from code-based safeguard associations to configuration-based. The brain dump emphasized the need to "more closely associate gates/safeguards with tools" rather than just with output. This YAML approach provides that clear association while maintaining flexibility.

## Dependencies
None - this is a foundational project

## Server Restart Required
YES
