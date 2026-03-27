#!/usr/bin/env python3
"""
List all fields and their values from a JIRA ticket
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
    print("JIRA Ticket Fields Explorer")
    print("=" * 80)
    print()

    try:
        jira = JIRA(
            options={'server': JIRA_SERVER},
            basic_auth=(JIRA_USERNAME, JIRA_PASSWORD)
        )

        # Get a recent issue from the project
        issues = jira.search_issues(f'project = {PROJECT_KEY}', maxResults=1)

        if not issues:
            print(f"❌ No issues found in project {PROJECT_KEY}")
            return

        issue = issues[0]
        print(f"📋 Analyzing Issue: {issue.key}")
        print(f"   Summary: {issue.fields.summary}")
        print()
        print("=" * 80)
        print("ALL AVAILABLE FIELDS:")
        print("=" * 80)
        print()

        # Get all field names
        fields = dir(issue.fields)

        # Filter out internal methods
        field_names = [f for f in fields if not f.startswith('_')]
        field_names.sort()

        for field_name in field_names:
            try:
                value = getattr(issue.fields, field_name)

                # Skip None values and methods
                if value is None or callable(value):
                    continue

                print(f"🔹 {field_name}:")

                # Handle different types of values
                if isinstance(value, list):
                    if len(value) == 0:
                        print(f"   (empty list)")
                    else:
                        for item in value[:3]:  # Show first 3 items
                            if hasattr(item, 'name'):
                                print(f"   - {item.name}")
                            elif hasattr(item, 'value'):
                                print(f"   - {item.value}")
                            else:
                                print(f"   - {str(item)[:100]}")
                        if len(value) > 3:
                            print(f"   ... and {len(value) - 3} more")

                elif hasattr(value, 'name'):
                    print(f"   {value.name}")
                    if hasattr(value, 'id'):
                        print(f"   ID: {value.id}")

                elif hasattr(value, 'displayName'):
                    print(f"   {value.displayName}")

                elif hasattr(value, 'value'):
                    print(f"   {value.value}")

                elif isinstance(value, (str, int, float, bool)):
                    # Truncate long strings
                    str_value = str(value)
                    if len(str_value) > 200:
                        print(f"   {str_value[:200]}...")
                    else:
                        print(f"   {str_value}")

                else:
                    # For complex objects, show type
                    print(f"   Type: {type(value).__name__}")
                    if hasattr(value, '__dict__'):
                        attrs = [k for k in dir(value) if not k.startswith('_')][:5]
                        print(f"   Attributes: {', '.join(attrs)}")

                print()

            except Exception as e:
                print(f"   Error reading field: {e}")
                print()

        print("=" * 80)
        print("COMMON USEFUL FIELDS:")
        print("=" * 80)
        print()

        useful_fields = {
            'key': issue.key,
            'summary': getattr(issue.fields, 'summary', None),
            'description': getattr(issue.fields, 'description', None),
            'status': getattr(issue.fields, 'status', None),
            'priority': getattr(issue.fields, 'priority', None),
            'issuetype': getattr(issue.fields, 'issuetype', None),
            'assignee': getattr(issue.fields, 'assignee', None),
            'reporter': getattr(issue.fields, 'reporter', None),
            'created': getattr(issue.fields, 'created', None),
            'updated': getattr(issue.fields, 'updated', None),
            'resolutiondate': getattr(issue.fields, 'resolutiondate', None),
            'components': getattr(issue.fields, 'components', None),
            'labels': getattr(issue.fields, 'labels', None),
        }

        for key, value in useful_fields.items():
            if value is not None:
                if hasattr(value, 'name'):
                    print(f"✓ {key}: {value.name}")
                elif hasattr(value, 'displayName'):
                    print(f"✓ {key}: {value.displayName}")
                elif isinstance(value, list):
                    if len(value) > 0:
                        names = [getattr(item, 'name', str(item)) for item in value]
                        print(f"✓ {key}: {', '.join(names)}")
                else:
                    print(f"✓ {key}: {value}")

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
