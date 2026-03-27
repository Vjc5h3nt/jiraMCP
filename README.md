# JIRA MCP - Natural Language Interface for JIRA

A Model Context Protocol (MCP) server and Streamlit application that enables natural language interaction with JIRA Service Desk using AWS Bedrock and Claude AI.

## Architecture

### Core Components

1. **MCP Server** (`mcp_server/`): Protocol-compliant JIRA integration server
2. **Streamlit Application** (`streamlit_app/`): Natural language query interface using AWS Bedrock
3. **Utility Scripts**: Helper tools for JIRA inspection and testing

### Technology Stack

- **AI/ML**: AWS Bedrock (Claude 3.5 Sonnet), Anthropic Messages API
- **JIRA Integration**: python-jira library
- **Frontend**: Streamlit framework
- **Authentication**: AWS IAM credentials, JIRA basic auth/API tokens

## Features

### Natural Language Query Processing

The application translates natural language queries into JIRA API calls:

- Search issues by keywords, status, assignee, or custom fields
- Retrieve detailed issue information
- List user-assigned tickets
- Add comments (public or internal/Service Desk restricted)

### Service Desk Comment Management

Supports JIRA Service Desk internal comments with automatic visibility detection:

- **Internal Comments**: Visible to agents/team only, hidden from customers
- **Public Comments**: Visible to all users including customers
- Automatic fallback strategies for different JIRA configurations

### AWS Bedrock Integration

- Uses cross-region inference profiles for Claude 3.5 Sonnet
- Tool-based function calling with the Converse API
- Automatic credential management via AWS SDK

## Installation

### Prerequisites

- Python 3.9+
- AWS CLI configured with Bedrock access
- JIRA instance with API access
- Valid JIRA credentials (username and API token recommended)

### Setup

1. Clone the repository:
```bash
git clone https://github.com/Vjc5h3nt/jiraMCP.git
cd jiraMCP
```

2. Install dependencies:
```bash
# MCP Server
pip install -r mcp_server/requirements.txt

# Streamlit Application
pip install -r streamlit_app/requirements.txt
```

3. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your credentials
```

### Environment Configuration

Create a `.env` file:

```bash
# JIRA Configuration
JIRA_SERVER=https://your-instance.atlassian.net
JIRA_USERNAME=your-email@company.com
JIRA_PASSWORD=your-api-token
JIRA_PROJECT=PROJ

# AWS Configuration
AWS_REGION=us-east-1
```

**Security Note**: The `.env` file is gitignored and contains sensitive credentials. Never commit this file.

## Usage

### Streamlit Application

Start the natural language interface:

```bash
cd streamlit_app
streamlit run app.py
```

Access at `http://localhost:8501`

**Query Examples**:
- "Show me all open bugs in project X"
- "What tickets are assigned to me?"
- "Add comment to PROJ-123: Issue has been resolved"
- "Add internal comment to PROJ-123: Waiting for team response"

### MCP Server

Start the MCP server:

```bash
cd mcp_server
python jira_mcp_server.py
```

For Claude Desktop integration, add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "jira": {
      "command": "python",
      "args": ["/path/to/jiraMCP/mcp_server/jira_mcp_server.py"],
      "env": {
        "JIRA_SERVER": "https://your-instance.atlassian.net",
        "JIRA_USERNAME": "username",
        "JIRA_PASSWORD": "token"
      }
    }
  }
}
```

### Utility Scripts

All scripts require environment variables set via `.env` file or export:

```bash
export JIRA_SERVER=https://your-instance.atlassian.net
export JIRA_USERNAME=username
export JIRA_PASSWORD=token
export JIRA_PROJECT=PROJ
```

**List Project Components**:
```bash
python3 get_components.py
```

**Inspect Ticket Fields**:
```bash
python3 list_ticket_fields.py
```

**Test Internal Comments**:
```bash
python3 test_internal_comment.py PROJ-123 "Test message"
```

**Configure Credentials**:
```bash
python3 update_credentials.py
```

## Architecture Details

### AWS Bedrock Integration

The application uses AWS Bedrock's Converse API with tool calling:

1. User query is sent to Claude via Bedrock
2. Claude determines which JIRA tools to invoke
3. Tool results are passed back to Claude
4. Claude generates natural language response

**Model**: `us.anthropic.claude-3-5-sonnet-20241022-v2:0` (cross-region inference profile)

### JIRA Tool Functions

Exposed to Claude as structured tools:

- `search_jira_issues(query, max_results, project, group)`: JQL-based search
- `get_issue_details(issue_key)`: Detailed ticket information
- `get_my_issues(status)`: User-assigned tickets
- `add_comment_to_issue(issue_key, comment_text, internal)`: Comment management

### Internal Comment Implementation

Service Desk internal comments use visibility restrictions:

```python
visibility = {
    'type': 'group',
    'value': 'jira-servicedesk-users'
}
```

The application tries multiple strategies:
1. Service Desk users group
2. JIRA users group
3. Project-specific roles
4. Fallback to public with `[INTERNAL]` prefix

## Project Structure

```
jiraMCP/
├── mcp_server/
│   ├── jira_mcp_server.py      # MCP protocol implementation
│   └── requirements.txt         # Server dependencies
├── streamlit_app/
│   ├── app.py                   # Streamlit UI with Bedrock integration
│   └── requirements.txt         # UI dependencies
├── get_components.py            # List project components
├── list_ticket_fields.py        # Inspect available fields
├── list_editable_fields.py      # Show editable fields
├── analyze_comment_section.py   # Comment feature analysis
├── test_internal_comment.py     # Test internal comments
├── update_credentials.py        # Credential configuration helper
├── INTERNAL_COMMENTS_GUIDE.md   # Internal comment documentation
├── .env.example                 # Environment template
├── .gitignore                   # Git ignore rules
└── README.md                    # This file
```

## Configuration

### Project and Group Filters

The Streamlit app supports default filters for scoping queries:

```python
# In streamlit_app/app.py
st.session_state.filter_project = 'YOUR_PROJECT'
st.session_state.filter_group = 'YOUR_TEAM'
```

### Custom Fields

JIRA custom fields can be queried using field IDs:

```python
# Example: Query by custom field
filters.append(f'cf[19172] = "Team-Name"')
```

Use `list_ticket_fields.py` to discover custom field mappings in your JIRA instance.

## Troubleshooting

### Authentication Errors

**Issue**: HTTP 401 Unauthorized

**Solution**:
- Verify JIRA credentials in `.env`
- Use API tokens instead of passwords (recommended)
- Generate token at: JIRA Settings → Security → API Tokens

### Internal Comments Not Working

**Issue**: Comments appear public despite `internal=True`

**Solution**:
- Run `python3 test_internal_comment.py PROJ-123` to check permissions
- Verify account has Service Desk agent role
- Check if project is configured as Service Desk project
- Review visibility options in `add_comment_to_issue()` function

### AWS Bedrock Errors

**Issue**: ValidationException or AccessDeniedException

**Solution**:
- Verify AWS credentials: `aws sts get-caller-identity`
- Check Bedrock model access in AWS Console
- Ensure cross-region inference profile is available in your region
- Verify IAM permissions include `bedrock:InvokeModel`

### Field Not Found Errors

**Issue**: Custom field or component doesn't exist

**Solution**:
- Run `python3 get_components.py` to list available components
- Run `python3 list_ticket_fields.py` to see custom field mappings
- Update queries to use correct field names/IDs

## Security Considerations

### Credential Management

- Store credentials in `.env` file (gitignored)
- Use JIRA API tokens instead of passwords
- Rotate credentials regularly
- Never commit credentials to version control

### AWS Permissions

Minimal IAM policy for Bedrock access:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel"
      ],
      "Resource": "arn:aws:bedrock:*::foundation-model/anthropic.claude-3-5-sonnet-*"
    }
  ]
}
```

### JIRA Permissions

Required JIRA permissions:
- Browse Projects
- View Issues
- Add Comments
- (Optional) Edit All Comments for internal comment management

## Development

### Adding New Tools

1. Implement function in `streamlit_app/app.py`
2. Add tool definition to `tools` array
3. Add execution logic in tool processing section
4. Update MCP server if needed

Example:

```python
def new_jira_function(param):
    jira = get_jira_client()
    # Implementation
    return result

# Add to tools array
{
    "toolSpec": {
        "name": "new_jira_function",
        "description": "Function description",
        "inputSchema": {
            "json": {
                "type": "object",
                "properties": {
                    "param": {"type": "string"}
                },
                "required": ["param"]
            }
        }
    }
}
```

### Testing

Test individual components:

```bash
# Test JIRA connection
python3 update_credentials.py

# Test internal comments
python3 test_internal_comment.py PROJ-123

# Test field discovery
python3 list_ticket_fields.py
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Implement changes with tests
4. Submit pull request with detailed description

## License

MIT License - See LICENSE file for details

## References

- [MCP Protocol Specification](https://modelcontextprotocol.io/)
- [JIRA REST API Documentation](https://developer.atlassian.com/cloud/jira/platform/rest/v3/)
- [AWS Bedrock Documentation](https://docs.aws.amazon.com/bedrock/)
- [Anthropic Claude API](https://docs.anthropic.com/)

## Support

For issues and questions:
- GitHub Issues: https://github.com/Vjc5h3nt/jiraMCP/issues
- Documentation: See INTERNAL_COMMENTS_GUIDE.md for detailed comment feature docs
