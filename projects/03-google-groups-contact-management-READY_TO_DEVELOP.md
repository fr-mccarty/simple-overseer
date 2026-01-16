# Google Groups Contact Management Integration

## Priority
MEDIUM

## Category
Integration / Contact Management

## Description
Migrate VIP, Family, and Favorites contact management to Google Groups and Google People API labels, allowing Google to maintain these structures natively instead of custom database tables. This simplifies contact categorization and leverages existing Google infrastructure.

## Instructions
Implement Google-based contact management:

1. **Google Groups Setup**: Create and configure Google Groups:
   - Create "VIP" group in Google Workspace
   - Create "Family" group in Google Workspace
   - Create "Daytime Parish Staff" group in Google Workspace
   - Document group IDs and access patterns

2. **Google People API Labels**: Implement label-based filtering:
   - Create "Favorites" label in Google People API
   - Implement label creation/assignment functions
   - Build queries to filter contacts by label

3. **Migration Strategy**: Migrate existing data:
   - Export current VIP, Family, and Favorites lists from database
   - Add contacts to appropriate Google Groups
   - Apply labels to relevant contacts
   - Verify data integrity after migration

4. **API Integration**: Build helper functions for:
   - Checking if contact is in VIP group
   - Checking if contact is in Family group
   - Checking if contact is in Favorites (via label)
   - Getting all contacts from a specific group
   - Adding/removing contacts from groups and labels

5. **Tool Updates**: Update existing tools that reference these categories:
   - Modify safeguards to check Google Groups instead of database
   - Update contact filtering logic
   - Adjust any reporting or analytics that use these categories

6. **Delete Legacy Tables**: After successful migration and testing:
   - Remove VIP table from database
   - Remove Family table from database
   - Remove Favorites table from database
   - Clean up related database migration files

7. **Caching Strategy**: Implement caching for:
   - Group memberships (reduce API calls)
   - Contact labels
   - Cache invalidation on updates

## Context
The brain dump explicitly states "we're going to delete the favorites list and use Google to handle that." This simplifies the architecture by leveraging Google's existing contact management infrastructure rather than maintaining parallel systems. Google People API provides robust filtering and the Groups feature provides scalable contact categorization.

## Dependencies
None - this is a standalone refactoring

## Server Restart Required
YES
