# Librarian Agent

## Priority
HIGH

## Category
Agent / Reporting

## Description
Create a librarian agent that analyzes documents across Google Docs, Google Sheets, Google Drive, database text content, and vector databases. The agent produces comprehensive reports and sends notifications via Telegram with drill-down URLs for detailed exploration.

## Instructions
Implement a librarian agent with the following capabilities:

1. **Data Access Integration**: Connect the agent to:
   - Google Docs API (read access)
   - Google Sheets API (read access)
   - Google Drive API (file listing and metadata)
   - Database text content tables
   - Vector database for semantic search

2. **Analysis Functionality**: The agent should:
   - Take extra time to carefully examine documents
   - Identify patterns, themes, and important information
   - Cross-reference information across different sources
   - Use vector search to find semantically related content

3. **Report Generation**: Create a report state that includes:
   - Executive summary of findings
   - Key insights and patterns discovered
   - Links to relevant documents and data
   - Drill-down sections organized by topic/category
   - Timestamps and data source references

4. **Telegram Integration**: Implement Telegram notification system:
   - Send report summary via Telegram when task completes
   - Include a URL to the full report
   - Support receiving URLs via Telegram for drill-down requests

5. **State Management**: Create persistent state for:
   - Generated reports (stored with unique IDs)
   - URL mappings to report sections
   - Drill-down navigation structure
   - Report access logs

6. **URL Handler**: Implement a web endpoint that:
   - Accepts report URLs from Telegram
   - Renders full report with navigation
   - Supports drill-down links to detailed sections
   - Provides export options (PDF, markdown, etc.)

7. **Task Trigger**: Create a schedulable task or manual trigger to:
   - Initiate librarian analysis
   - Specify scope (date range, document set, topics)
   - Configure report depth and detail level

## Context
The librarian agent serves as an intelligent document analysis system that bridges multiple data sources and provides actionable insights via easily accessible reports. The Telegram integration ensures timely notifications while the URL-based drill-down provides flexible exploration.

## Dependencies
None - this is a standalone feature

## Server Restart Required
YES
