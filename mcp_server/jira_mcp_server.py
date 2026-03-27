#!/usr/bin/env python3
"""
JIRA MCP Server - Provides tools to interact with JIRA via MCP protocol
"""
import os
import json
from typing import Any
from jira import JIRA
from mcp.server import Server
from mcp.types import Tool, TextContent
import mcp.server.stdio

# JIRA Configuration
JIRA_SERVER = os.getenv('JIRA_SERVER', 'https://jira.groupecat.com')
JIRA_USERNAME = os.getenv('JIRA_USERNAME')
JIRA_PASSWORD = os.getenv('JIRA_PASSWORD')

# Initialize JIRA client
jira_client = None

def get_jira_client():
    """Initialize and return JIRA client"""
    global jira_client
    if jira_client is None:
        jira_options = {'server': JIRA_SERVER}
        jira_client = JIRA(
            options=jira_options,
            basic_auth=(JIRA_USERNAME, JIRA_PASSWORD)
        )
    return jira_client

# Initialize MCP server
app = Server("jira-mcp")

@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available JIRA tools"""
    return [
        Tool(
            name="search_issues",
            description="Search JIRA issues using JQL (JIRA Query Language) or natural language description",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "JQL query or natural language description of what to search"
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "Maximum number of results to return (default: 50)",
                        "default": 50
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="get_issue",
            description="Get detailed information about a specific JIRA issue by its key",
            inputSchema={
                "type": "object",
                "properties": {
                    "issue_key": {
                        "type": "string",
                        "description": "JIRA issue key (e.g., PROJ-123)"
                    }
                },
                "required": ["issue_key"]
            }
        ),
        Tool(
            name="get_my_issues",
            description="Get issues assigned to the current user",
            inputSchema={
                "type": "object",
                "properties": {
                    "status": {
                        "type": "string",
                        "description": "Filter by status (e.g., 'Open', 'In Progress', 'Done')"
                    }
                }
            }
        ),
        Tool(
            name="get_project_issues",
            description="Get all issues for a specific project",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_key": {
                        "type": "string",
                        "description": "Project key (e.g., PROJ)"
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "Maximum number of results (default: 50)",
                        "default": 50
                    }
                },
                "required": ["project_key"]
            }
        ),
        Tool(
            name="list_projects",
            description="List all available JIRA projects",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        )
    ]

def format_issue(issue) -> dict:
    """Format a JIRA issue for display"""
    return {
        "key": issue.key,
        "summary": issue.fields.summary,
        "status": issue.fields.status.name,
        "assignee": issue.fields.assignee.displayName if issue.fields.assignee else "Unassigned",
        "reporter": issue.fields.reporter.displayName if issue.fields.reporter else "Unknown",
        "priority": issue.fields.priority.name if issue.fields.priority else "None",
        "created": issue.fields.created,
        "updated": issue.fields.updated,
        "description": issue.fields.description[:500] if issue.fields.description else "No description",
        "issue_type": issue.fields.issuetype.name
    }

@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls"""
    jira = get_jira_client()

    try:
        if name == "search_issues":
            query = arguments.get("query", "")
            max_results = arguments.get("max_results", 50)

            # If query doesn't look like JQL, convert to simple JQL
            if not any(keyword in query.upper() for keyword in ['PROJECT', 'STATUS', 'ASSIGNEE', 'AND', 'OR']):
                # Simple text search
                query = f'text ~ "{query}"'

            issues = jira.search_issues(query, maxResults=max_results)
            results = [format_issue(issue) for issue in issues]

            return [TextContent(
                type="text",
                text=json.dumps({
                    "count": len(results),
                    "issues": results
                }, indent=2)
            )]

        elif name == "get_issue":
            issue_key = arguments.get("issue_key")
            issue = jira.issue(issue_key)
            result = format_issue(issue)

            # Add comments
            comments = []
            for comment in issue.fields.comment.comments:
                comments.append({
                    "author": comment.author.displayName,
                    "body": comment.body,
                    "created": comment.created
                })
            result["comments"] = comments

            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]

        elif name == "get_my_issues":
            status = arguments.get("status")
            jql = f'assignee = currentUser()'
            if status:
                jql += f' AND status = "{status}"'

            issues = jira.search_issues(jql, maxResults=100)
            results = [format_issue(issue) for issue in issues]

            return [TextContent(
                type="text",
                text=json.dumps({
                    "count": len(results),
                    "issues": results
                }, indent=2)
            )]

        elif name == "get_project_issues":
            project_key = arguments.get("project_key")
            max_results = arguments.get("max_results", 50)

            jql = f'project = {project_key} ORDER BY updated DESC'
            issues = jira.search_issues(jql, maxResults=max_results)
            results = [format_issue(issue) for issue in issues]

            return [TextContent(
                type="text",
                text=json.dumps({
                    "count": len(results),
                    "issues": results
                }, indent=2)
            )]

        elif name == "list_projects":
            projects = jira.projects()
            results = [{"key": p.key, "name": p.name} for p in projects]

            return [TextContent(
                type="text",
                text=json.dumps({
                    "count": len(results),
                    "projects": results
                }, indent=2)
            )]

        else:
            return [TextContent(
                type="text",
                text=f"Unknown tool: {name}"
            )]

    except Exception as e:
        return [TextContent(
            type="text",
            text=f"Error: {str(e)}"
        )]

async def main():
    """Run the MCP server"""
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
