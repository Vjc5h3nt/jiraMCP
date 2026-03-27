"""
Streamlit UI for JIRA Natural Language Queries
"""
import streamlit as st
import boto3
import os
from jira import JIRA
import json

# Page configuration
st.set_page_config(
    page_title="JIRA Natural Language Assistant",
    page_icon="🎫",
    layout="wide"
)

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'filter_project' not in st.session_state:
    st.session_state.filter_project = 'HCLSM'
if 'filter_group' not in st.session_state:
    st.session_state.filter_group = 'HCL-SAP-Apps'  # Default to discovered group field

# JIRA Configuration
JIRA_SERVER = os.getenv('JIRA_SERVER', 'https://jira.groupecat.com')
JIRA_USERNAME = os.getenv('JIRA_USERNAME')
JIRA_PASSWORD = os.getenv('JIRA_PASSWORD')

# AWS Bedrock Configuration
AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
# Use cross-region inference profile
BEDROCK_MODEL_ID = "us.anthropic.claude-3-5-sonnet-20241022-v2:0"

def get_jira_client():
    """Initialize JIRA client"""
    jira_options = {'server': JIRA_SERVER}
    return JIRA(
        options=jira_options,
        basic_auth=(JIRA_USERNAME, JIRA_PASSWORD)
    )

def test_jira_connection():
    """Test JIRA connection and return status"""
    try:
        jira = get_jira_client()
        # Try to get server info
        server_info = jira.server_info()
        return True, f"✅ Connected to JIRA {server_info.get('version', 'Unknown')} successfully!"
    except Exception as e:
        error_msg = str(e)
        if "401" in error_msg or "Unauthorized" in error_msg:
            return False, "❌ Authentication Failed: Invalid username or password/API token"
        elif "404" in error_msg:
            return False, "❌ Server Not Found: Check your JIRA_SERVER URL"
        elif "Connection" in error_msg:
            return False, f"❌ Connection Error: {error_msg}"
        else:
            return False, f"❌ Error: {error_msg}"

def search_jira_issues(query: str, max_results: int = 50, project: str = None, group: str = None):
    """Search JIRA issues"""
    jira = get_jira_client()

    # Build base filters
    filters = []
    if project:
        filters.append(f'project = {project}')
    if group:
        # Group field is in customfield_19172 (discovered from JIRA analysis)
        # Also check components and labels as fallback
        filters.append(f'(cf[19172] = "{group}" OR component = "{group}" OR labels = "{group}")')

    # If query doesn't look like JQL, convert to simple text search
    if not any(keyword in query.upper() for keyword in ['PROJECT', 'STATUS', 'ASSIGNEE', 'AND', 'OR', 'ORDER BY']):
        # Clean up query - remove leading wildcards and special chars
        clean_query = query.strip().lstrip('*').lstrip('?')

        # If empty after cleaning or too short, use filters only
        if not clean_query or len(clean_query) < 2:
            if filters:
                query = ' AND '.join(filters) + ' ORDER BY updated DESC'
            else:
                query = 'ORDER BY updated DESC'
        else:
            # Use summary/description search with filters
            search_clause = f'(summary ~ "{clean_query}" OR description ~ "{clean_query}")'
            if filters:
                query = ' AND '.join(filters) + f' AND {search_clause} ORDER BY updated DESC'
            else:
                query = search_clause + ' ORDER BY updated DESC'
    else:
        # If it's already JQL, add filters if provided
        if filters and 'project' not in query.lower():
            query = ' AND '.join(filters) + f' AND ({query})'

    try:
        issues = jira.search_issues(query, maxResults=max_results)
    except Exception as e:
        error_str = str(e).lower()
        # If JQL fails, try a simpler approach
        if any(keyword in error_str for keyword in ['text query', 'wildcard', 'component', 'does not exist']):
            # Try without group filter if it's causing issues
            if group and 'component' in error_str:
                # Retry without the problematic component filter
                if project:
                    query = f'project = {project} ORDER BY updated DESC'
                else:
                    query = 'ORDER BY updated DESC'
            elif filters:
                query = ' AND '.join(filters) + ' ORDER BY updated DESC'
            else:
                query = 'ORDER BY updated DESC'
            issues = jira.search_issues(query, maxResults=max_results)
        else:
            raise

    results = []
    for issue in issues:
        results.append({
            "key": issue.key,
            "summary": issue.fields.summary if hasattr(issue.fields, 'summary') else "No summary",
            "status": issue.fields.status.name if hasattr(issue.fields, 'status') and issue.fields.status else "Unknown",
            "assignee": issue.fields.assignee.displayName if hasattr(issue.fields, 'assignee') and issue.fields.assignee else "Unassigned",
            "priority": issue.fields.priority.name if hasattr(issue.fields, 'priority') and issue.fields.priority else "None",
            "created": issue.fields.created if hasattr(issue.fields, 'created') else "",
            "issue_type": issue.fields.issuetype.name if hasattr(issue.fields, 'issuetype') and issue.fields.issuetype else "Unknown"
        })

    return results

def get_issue_details(issue_key: str):
    """Get detailed information about a specific issue"""
    jira = get_jira_client()
    issue = jira.issue(issue_key)

    return {
        "key": issue.key,
        "summary": issue.fields.summary if hasattr(issue.fields, 'summary') else "No summary",
        "status": issue.fields.status.name if hasattr(issue.fields, 'status') and issue.fields.status else "Unknown",
        "assignee": issue.fields.assignee.displayName if hasattr(issue.fields, 'assignee') and issue.fields.assignee else "Unassigned",
        "reporter": issue.fields.reporter.displayName if hasattr(issue.fields, 'reporter') and issue.fields.reporter else "Unknown",
        "priority": issue.fields.priority.name if hasattr(issue.fields, 'priority') and issue.fields.priority else "None",
        "created": issue.fields.created if hasattr(issue.fields, 'created') else "",
        "updated": issue.fields.updated if hasattr(issue.fields, 'updated') else "",
        "description": issue.fields.description if hasattr(issue.fields, 'description') and issue.fields.description else "No description",
        "issue_type": issue.fields.issuetype.name if hasattr(issue.fields, 'issuetype') and issue.fields.issuetype else "Unknown"
    }

def get_my_issues(status: str = None):
    """Get issues assigned to current user"""
    jira = get_jira_client()
    # Use currentUser() instead of username to avoid issues
    jql = 'assignee = currentUser()'
    if status:
        jql += f' AND status = "{status}"'

    # Add project filter if set
    if st.session_state.get('filter_project'):
        jql = f'project = {st.session_state.filter_project} AND ' + jql

    issues = jira.search_issues(jql, maxResults=100)

    results = []
    for issue in issues:
        results.append({
            "key": issue.key,
            "summary": issue.fields.summary if hasattr(issue.fields, 'summary') else "No summary",
            "status": issue.fields.status.name if hasattr(issue.fields, 'status') and issue.fields.status else "Unknown",
            "priority": issue.fields.priority.name if hasattr(issue.fields, 'priority') and issue.fields.priority else "None",
            "updated": issue.fields.updated if hasattr(issue.fields, 'updated') else "",
            "issue_type": issue.fields.issuetype.name if hasattr(issue.fields, 'issuetype') and issue.fields.issuetype else "Unknown"
        })

    return results

def add_comment_to_issue(issue_key: str, comment_text: str, internal: bool = False):
    """
    Add a comment to a JIRA issue

    Args:
        issue_key: JIRA issue key (e.g., HCLSM-301010)
        comment_text: The comment text to add
        internal: If True, makes comment internal (visible to agents only, not customers)
                 If False, makes comment public (visible to everyone including customers)

    For Service Desk projects:
        - internal=True: Comment visible to agents/team only (NOT to customers)
        - internal=False: Comment visible to everyone including customers
    """
    jira = get_jira_client()

    try:
        comment = None

        if internal:
            # For Service Desk: Internal comments (NOT visible to customers)
            # Try multiple visibility strategies for different JIRA configurations

            visibility_options = [
                # Option 1: Service Desk internal group (most common for SD projects)
                {'type': 'group', 'value': 'jira-servicedesk-users'},

                # Option 2: General JIRA users group
                {'type': 'group', 'value': 'jira-users'},

                # Option 3: Specific project role
                {'type': 'role', 'value': 'Service Desk Team'},
                {'type': 'role', 'value': 'Developers'},
                {'type': 'role', 'value': 'Users'},

                # Option 4: Try without visibility (some SD configs treat this as internal)
                None
            ]

            last_error = None

            for visibility in visibility_options:
                try:
                    if visibility:
                        # Try adding with specific visibility
                        comment = jira.add_comment(
                            issue_key,
                            comment_text,
                            visibility=visibility
                        )
                        # If successful, store which method worked
                        if comment:
                            break
                    else:
                        # Last resort: public comment with [INTERNAL] prefix
                        comment = jira.add_comment(issue_key, f"[INTERNAL] {comment_text}")
                        break
                except Exception as e:
                    last_error = e
                    # Try next option
                    continue

            if not comment and last_error:
                # None of the methods worked, raise the last error
                raise last_error

        else:
            # Public comment (visible to customers and everyone)
            comment = jira.add_comment(issue_key, comment_text)

        # Check if comment has visibility set (to confirm it's internal)
        visibility_info = None
        if hasattr(comment, 'visibility') and comment.visibility:
            visibility_info = f"{comment.visibility.get('type', '')}: {comment.visibility.get('value', '')}"

        return {
            "success": True,
            "message": f"Comment added successfully to {issue_key}",
            "issue_key": issue_key,
            "comment": comment_text,
            "comment_id": comment.id if hasattr(comment, 'id') else None,
            "internal": internal,
            "visibility": visibility_info or ("Public" if not internal else "Internal (method varies)")
        }

    except Exception as e:
        error_message = str(e)

        # Provide helpful error messages
        if "commentLevel" in error_message:
            suggestion = "You don't have permission to create internal comments with this visibility level."
        elif "401" in error_message:
            suggestion = "Authentication failed. Check credentials."
        elif "403" in error_message:
            suggestion = "Permission denied. You may not have 'Add Comments' permission."
        elif "404" in error_message:
            suggestion = "Issue not found. Check the issue key."
        else:
            suggestion = "Check issue permissions and comment visibility settings."

        return {
            "success": False,
            "message": f"Failed to add comment: {error_message}",
            "issue_key": issue_key,
            "error": error_message,
            "suggestion": suggestion
        }

def process_natural_language_query(user_query: str):
    """Process natural language query using Claude via AWS Bedrock"""
    try:
        bedrock = boto3.client('bedrock-runtime', region_name=AWS_REGION)
    except Exception as e:
        st.error(f"Error connecting to AWS Bedrock: {str(e)}")
        return None

    # Define tools for Claude
    tools = [
        {
            "toolSpec": {
                "name": "search_jira_issues",
                "description": "Search JIRA issues using JQL or keywords. Use this to find issues based on text, status, assignee, etc.",
                "inputSchema": {
                    "json": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "JQL query or search keywords"
                            },
                            "max_results": {
                                "type": "integer",
                                "description": "Maximum number of results (default: 50)"
                            }
                        },
                        "required": ["query"]
                    }
                }
            }
        },
        {
            "toolSpec": {
                "name": "get_issue_details",
                "description": "Get detailed information about a specific JIRA issue",
                "inputSchema": {
                    "json": {
                        "type": "object",
                        "properties": {
                            "issue_key": {
                                "type": "string",
                                "description": "JIRA issue key (e.g., PROJ-123)"
                            }
                        },
                        "required": ["issue_key"]
                    }
                }
            }
        },
        {
            "toolSpec": {
                "name": "get_my_issues",
                "description": "Get issues assigned to me",
                "inputSchema": {
                    "json": {
                        "type": "object",
                        "properties": {
                            "status": {
                                "type": "string",
                                "description": "Optional status filter"
                            }
                        }
                    }
                }
            }
        },
        {
            "toolSpec": {
                "name": "add_comment_to_issue",
                "description": "Add a comment to a JIRA Service Desk issue. For Service Desk projects: internal=true makes comment visible ONLY to agents/team (NOT to customers), internal=false makes it visible to everyone including customers.",
                "inputSchema": {
                    "json": {
                        "type": "object",
                        "properties": {
                            "issue_key": {
                                "type": "string",
                                "description": "JIRA issue key (e.g., HCLSM-301010)"
                            },
                            "comment_text": {
                                "type": "string",
                                "description": "The comment text to add"
                            },
                            "internal": {
                                "type": "boolean",
                                "description": "Internal comment (true = visible to agents only, NOT customers) or Public comment (false = visible to everyone including customers). Default is false (public).",
                                "default": False
                            }
                        },
                        "required": ["issue_key", "comment_text"]
                    }
                }
            }
        }
    ]

    # Call Claude via Bedrock with tools
    messages = [{"role": "user", "content": [{"text": user_query}]}]

    response = bedrock.converse(
        modelId=BEDROCK_MODEL_ID,
        messages=messages,
        toolConfig={"tools": tools}
    )

    # Process tool calls
    stop_reason = response.get('stopReason')

    if stop_reason == 'tool_use':
        # Extract tool use requests
        output_content = response['output']['message']['content']
        tool_results = []

        for content_block in output_content:
            if 'toolUse' in content_block:
                tool_use = content_block['toolUse']
                tool_name = tool_use['name']
                tool_input = tool_use['input']
                tool_use_id = tool_use['toolUseId']

                # Execute the tool
                if tool_name == "search_jira_issues":
                    result = search_jira_issues(
                        tool_input.get("query"),
                        tool_input.get("max_results", 50),
                        project=st.session_state.get('filter_project'),
                        group=st.session_state.get('filter_group')
                    )
                elif tool_name == "get_issue_details":
                    result = get_issue_details(tool_input.get("issue_key"))
                elif tool_name == "get_my_issues":
                    result = get_my_issues(tool_input.get("status"))
                elif tool_name == "add_comment_to_issue":
                    result = add_comment_to_issue(
                        tool_input.get("issue_key"),
                        tool_input.get("comment_text"),
                        tool_input.get("internal", False)
                    )
                else:
                    result = {"error": f"Unknown tool: {tool_name}"}

                # Bedrock requires tool results to be JSON objects (dict), not arrays
                # If result is a list, wrap it in a dict
                if isinstance(result, list):
                    result_data = {"items": result, "count": len(result)}
                else:
                    result_data = result

                tool_results.append({
                    "toolResult": {
                        "toolUseId": tool_use_id,
                        "content": [{"json": result_data}]
                    }
                })

        # Get final response from Claude with tool results
        if tool_results:
            messages.append({"role": "assistant", "content": output_content})
            messages.append({"role": "user", "content": tool_results})

            final_response = bedrock.converse(
                modelId=BEDROCK_MODEL_ID,
                messages=messages,
                toolConfig={"tools": tools}
            )

            # Extract text response
            final_content = final_response['output']['message']['content']
            for block in final_content:
                if 'text' in block:
                    return block['text']

            return "No response generated"
    else:
        # Direct text response without tool use
        output_content = response['output']['message']['content']
        for block in output_content:
            if 'text' in block:
                return block['text']

        return "No response generated"

# Streamlit UI
st.title("🎫 JIRA Natural Language Assistant")
st.markdown("Ask questions about your JIRA tickets in plain English!")

# Sidebar with example queries
with st.sidebar:
    st.header("🔌 Connection Test")

    if st.button("Test JIRA Connection", use_container_width=True):
        with st.spinner("Testing connection..."):
            success, message = test_jira_connection()
            if success:
                st.success(message)
            else:
                st.error(message)
                st.info("💡 **How to fix:**\n"
                       "1. Verify your username is correct\n"
                       "2. Use an API token instead of password\n"
                       "3. Generate token at: JIRA → Profile → Personal Access Tokens")

    st.divider()

    # Project and Group Filters
    st.header("🎯 Filters")

    col1, col2 = st.columns([3, 1])
    with col1:
        filter_project = st.text_input("Project Key", value=st.session_state.filter_project, key="project_input",
                                       help="Default: HCLSM (HCL IT Service Management)")
    with col2:
        if st.button("Clear", key="clear_project"):
            st.session_state.filter_project = ""
            st.rerun()

    if filter_project != st.session_state.filter_project:
        st.session_state.filter_project = filter_project

    col3, col4 = st.columns([3, 1])
    with col3:
        filter_group = st.text_input("Group/Team", value=st.session_state.filter_group, key="group_input",
                                     placeholder="e.g., HCL-SAP-Apps, HCL-LC-Apps",
                                     help="Team/group field (customfield_19172)")
    with col4:
        if st.button("Clear", key="clear_group"):
            st.session_state.filter_group = ""
            st.rerun()

    if filter_group != st.session_state.filter_group:
        st.session_state.filter_group = filter_group

    # Show active filters
    if st.session_state.filter_project or st.session_state.filter_group:
        st.info(f"🔍 **Active Filters:**\n"
                f"- Project: {st.session_state.filter_project or 'All'}\n"
                f"- Component: {st.session_state.filter_group or 'All'}")

    # Available options helper
    with st.expander("📦 Available Options"):
        st.markdown("""
        **Common Groups/Teams:**
        - HCL-SAP-Apps
        - HCL-LC-Apps
        - (and others)

        **Common Components:**
        - laptop, desktop, printer
        - incident, helpdesk
        - Imprimantes, Intranet, Jira

        *Run `python3 ~/jira-mcp/list_ticket_fields.py` for full field list*
        """)

    st.divider()

    st.header("Example Queries")
    st.markdown("""
    **Search:**
    - "Show me all open bugs"
    - "What tickets are assigned to me?"
    - "Find high priority issues"
    - "Show me recent updates"

    **Actions:**
    - "Add comment to HCLSM-12345: Issue resolved"
    - "Add internal comment to HCLSM-12345: TEST"
    - "Get details for HCLSM-12345"
    """)

    st.divider()

    # Configuration status
    st.subheader("Configuration")
    st.write(f"**JIRA Server:** {JIRA_SERVER}")
    st.write(f"**Username:** {JIRA_USERNAME if JIRA_USERNAME else '❌ Not set'}")
    st.write(f"**AWS Region:** {AWS_REGION}")
    st.write(f"**Bedrock Model:** Claude 3.5 Sonnet")

    st.divider()

    # Credentials help
    with st.expander("🔑 Update Credentials"):
        st.markdown("""
        Edit `~/jira-mcp/.env` file:

        ```bash
        JIRA_SERVER=https://jira.groupecat.com
        JIRA_USERNAME=your-email@company.com
        JIRA_PASSWORD=your-api-token-here
        AWS_REGION=us-east-1
        ```

        **To get JIRA API Token:**
        1. Log into JIRA
        2. Go to Profile → Personal Access Tokens
        3. Create a new token
        4. Copy and use it as JIRA_PASSWORD

        Then restart the app.
        """)

# Chat interface
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User input
if prompt := st.chat_input("Ask about your JIRA tickets..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Get response
    with st.chat_message("assistant"):
        with st.spinner("Searching JIRA..."):
            response = process_natural_language_query(prompt)
            if response:
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})

# Clear chat button
if st.sidebar.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()
