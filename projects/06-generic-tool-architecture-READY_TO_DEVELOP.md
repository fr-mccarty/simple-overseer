# Generic Tool Architecture for Multiple Providers

## Priority
LOW

## Category
Architecture / Extensibility

## Description
Refactor calendar, text, email, and documents tools to be provider-agnostic with pluggable backends. This allows switching between Gmail, Dropbox, Outlook, or other services via configuration parameters rather than rewriting tools.

## Instructions
Design and implement a generic tool architecture:

1. **Interface Definition**: Create abstract interfaces for:
   - Email provider (send, receive, list, search)
   - Calendar provider (create event, update, delete, list)
   - Text/SMS provider (send, receive, list)
   - Document storage provider (create, read, update, delete, list)

2. **Provider Implementations**: Build concrete implementations:
   - Gmail email provider
   - Google Calendar provider
   - Google Drive document provider
   - SMS provider (Twilio, etc.)
   - Leave hooks for future providers (Outlook, Dropbox, etc.)

3. **Configuration System**: Extend YAML configs to specify providers:
   - Default provider for each tool type
   - Provider-specific credentials and settings
   - Fallback providers if primary fails
   - Provider selection per-user or per-request

4. **Tool Refactoring**: Update existing tools to use provider interfaces:
   - Replace direct Google API calls with provider interface calls
   - Keep tool logic provider-agnostic
   - Pass provider selection through parameters
   - Maintain backward compatibility

5. **Provider Registry**: Create a provider registry system:
   - Register available providers at startup
   - Validate provider configurations
   - Handle provider initialization and connection
   - Provide provider discovery/listing

6. **Testing Strategy**: Build tests that work across providers:
   - Mock provider implementations for testing
   - Test tool logic independent of provider
   - Integration tests for each real provider
   - Provider switching tests

7. **Migration Path**: Plan how to migrate existing integrations:
   - Ensure current Google integrations work unchanged
   - Provide gradual migration path
   - Document configuration changes needed

## Context
The brain dump states "calendar, text, email, and documents tool should be as generic as possible, and they should hook into Gmail or Dropbox or whatever sort of other matters." This project creates that flexibility, allowing the system to work with multiple backend services without rewriting core logic.

## Dependencies
- Project 00: YAML Configuration for Create Tools (to extend with provider configs)

## Server Restart Required
YES
