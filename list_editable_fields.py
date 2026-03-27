#!/usr/bin/env python3
"""
List all editable fields and available actions/buttons for a JIRA ticket
"""
from jira import JIRA
import json
import os
import sys

# JIRA Configuration from environment variables
JIRA_SERVER = os.getenv('JIRA_SERVER')
JIRA_USERNAME = os.getenv('JIRA_USERNAME')
JIRA_PASSWORD = os.getenv('JIRA_PASSWORD')
PROJECT_KEY = os.getenv('JIRA_PROJECT', 'PROJECT')

def main():
    if not all([JIRA_SERVER, JIRA_USERNAME, JIRA_PASSWORD]):
        print("Error: Missing environment variables")
        print("Required: JIRA_SERVER, JIRA_USERNAME, JIRA_PASSWORD")
        print("Optional: JIRA_PROJECT (defaults to 'PROJECT')")
        sys.exit(1)

    print("=" * 80)
    print("JIRA Ticket - Editable Fields & Available Actions")
    print("=" * 80)
    print()

    try:
        jira = JIRA(
            options={'server': JIRA_SERVER},
            basic_auth=(JIRA_USERNAME, JIRA_PASSWORD)
        )

        # Get a recent issue
        issues = jira.search_issues(f'project = {PROJECT_KEY}', maxResults=1)

        if not issues:
            print(f"❌ No issues found in project {PROJECT_KEY}")
            return

        issue = issues[0]
        print(f"📋 Analyzing Issue: {issue.key}")
        print(f"   Summary: {issue.fields.summary}")
        print(f"   Status: {issue.fields.status.name}")
        print()

        # Get editable metadata
        print("=" * 80)
        print("EDITABLE FIELDS (from JIRA metadata):")
        print("=" * 80)
        print()

        try:
            editmeta = jira.editmeta(issue.key)

            if 'fields' in editmeta:
                for field_key, field_info in editmeta['fields'].items():
                    field_name = field_info.get('name', field_key)
                    field_type = field_info.get('schema', {}).get('type', 'unknown')
                    required = field_info.get('required', False)

                    print(f"📝 {field_name}")
                    print(f"   Key: {field_key}")
                    print(f"   Type: {field_type}")
                    print(f"   Required: {'Yes' if required else 'No'}")

                    # Show allowed values if available
                    if 'allowedValues' in field_info:
                        values = field_info['allowedValues']
                        if len(values) > 0:
                            print(f"   Allowed Values:")
                            for val in values[:5]:
                                if isinstance(val, dict):
                                    print(f"      - {val.get('name', val.get('value', str(val)))}")
                                else:
                                    print(f"      - {val}")
                            if len(values) > 5:
                                print(f"      ... and {len(values) - 5} more")

                    print()
        except Exception as e:
            print(f"Could not fetch edit metadata: {e}")
            print()

        # Get available transitions (status changes)
        print("=" * 80)
        print("AVAILABLE TRANSITIONS (Status Change Buttons):")
        print("=" * 80)
        print()

        transitions = jira.transitions(issue)
        if transitions:
            for transition in transitions:
                print(f"🔄 {transition['name']}")
                print(f"   ID: {transition['id']}")
                print(f"   To Status: {transition.get('to', {}).get('name', 'Unknown')}")
                print()
        else:
            print("No transitions available")
            print()

        # Common action buttons
        print("=" * 80)
        print("COMMON ACTION BUTTONS (always available):")
        print("=" * 80)
        print()

        actions = [
            "💬 Add Comment",
            "📎 Attach Files",
            "🔗 Link Issue",
            "👁️ Watch/Unwatch",
            "📊 Log Work (time tracking)",
            "🔔 Share",
            "⋯ More Actions Menu:",
            "   - Assign",
            "   - Move",
            "   - Clone",
            "   - Delete",
            "   - Create Sub-task",
            "   - Convert to Sub-task",
            "   - Workflow actions"
        ]

        for action in actions:
            print(action)

        print()
        print("=" * 80)
        print("INPUT FIELD TYPES:")
        print("=" * 80)
        print()

        field_types = {
            "Text Fields": [
                "Summary (single line)",
                "Description (rich text/wiki markup)",
                "Comment (rich text)",
                "Environment",
                "Custom text fields"
            ],
            "Select Fields": [
                "Priority (dropdown)",
                "Issue Type (dropdown)",
                "Status (via transitions)",
                "Resolution (dropdown)",
                "Components (multi-select)",
                "Labels (tag input)",
                "Affects Versions (multi-select)",
                "Fix Versions (multi-select)"
            ],
            "User Fields": [
                "Assignee (user picker)",
                "Reporter (user picker)",
                "Watchers (user picker)"
            ],
            "Date Fields": [
                "Due Date (date picker)",
                "Custom date fields"
            ],
            "Number Fields": [
                "Original Estimate",
                "Remaining Estimate",
                "Time Spent",
                "Custom number fields"
            ],
            "Link Fields": [
                "Issue Links (relates to, blocks, etc.)",
                "Subtasks",
                "Epic Link"
            ]
        }

        for category, fields in field_types.items():
            print(f"📂 {category}:")
            for field in fields:
                print(f"   • {field}")
            print()

        # Get current field values
        print("=" * 80)
        print("CURRENT FIELD VALUES (for this ticket):")
        print("=" * 80)
        print()

        important_fields = {
            'Summary': issue.fields.summary,
            'Status': issue.fields.status.name if hasattr(issue.fields, 'status') else None,
            'Priority': issue.fields.priority.name if hasattr(issue.fields, 'priority') and issue.fields.priority else None,
            'Assignee': issue.fields.assignee.displayName if hasattr(issue.fields, 'assignee') and issue.fields.assignee else 'Unassigned',
            'Reporter': issue.fields.reporter.displayName if hasattr(issue.fields, 'reporter') and issue.fields.reporter else None,
            'Issue Type': issue.fields.issuetype.name if hasattr(issue.fields, 'issuetype') else None,
            'Created': issue.fields.created if hasattr(issue.fields, 'created') else None,
            'Updated': issue.fields.updated if hasattr(issue.fields, 'updated') else None,
            'Components': [c.name for c in issue.fields.components] if hasattr(issue.fields, 'components') and issue.fields.components else [],
            'Labels': issue.fields.labels if hasattr(issue.fields, 'labels') else [],
        }

        for field_name, value in important_fields.items():
            if value:
                if isinstance(value, list) and len(value) > 0:
                    print(f"✓ {field_name}: {', '.join(str(v) for v in value)}")
                elif isinstance(value, list):
                    print(f"○ {field_name}: (empty)")
                else:
                    print(f"✓ {field_name}: {value}")

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
