#!/usr/bin/env python3
"""
Helper script to discover available components/groups in a JIRA project
"""
from jira import JIRA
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

    print("=" * 60)
    print(f"Discovering Components in Project: {PROJECT_KEY}")
    print("=" * 60)
    print()

    try:
        jira = JIRA(
            options={'server': JIRA_SERVER},
            basic_auth=(JIRA_USERNAME, JIRA_PASSWORD)
        )

        # Get project
        project = jira.project(PROJECT_KEY)
        print(f"✅ Project Found: {project.name}")
        print()

        # Get components
        print("📦 Available Components:")
        components = jira.project_components(PROJECT_KEY)
        if components:
            for comp in components:
                print(f"  - {comp.name}")
                if hasattr(comp, 'description') and comp.description:
                    print(f"    Description: {comp.description}")
        else:
            print("  (No components found)")
        print()

        # Get some sample issues to see what fields are used
        print("🔍 Sample Issues (to see field usage):")
        issues = jira.search_issues(f'project = {PROJECT_KEY}', maxResults=5)

        if issues:
            for issue in issues[:3]:
                print(f"\n  Issue: {issue.key} - {issue.fields.summary[:50]}")

                # Check for component
                if hasattr(issue.fields, 'components') and issue.fields.components:
                    print(f"    Components: {[c.name for c in issue.fields.components]}")

                # Check for labels
                if hasattr(issue.fields, 'labels') and issue.fields.labels:
                    print(f"    Labels: {issue.fields.labels}")

                # Check for custom fields that might contain group info
                if hasattr(issue.fields, 'customfield_10000'):
                    print(f"    Custom Field: {issue.fields.customfield_10000}")
        else:
            print("  (No issues found in project)")

        print("\n" + "=" * 60)
        print("💡 Use the component names shown above in the filter!")
        print("=" * 60)

    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    main()
