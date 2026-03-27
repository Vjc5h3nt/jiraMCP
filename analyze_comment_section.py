#!/usr/bin/env python3
"""
Analyze the JIRA Comment section - fields, buttons, and options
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

    print("=" * 80)
    print("JIRA COMMENT SECTION - Fields, Buttons & Options")
    print("=" * 80)
    print()

    try:
        jira = JIRA(
            options={'server': JIRA_SERVER},
            basic_auth=(JIRA_USERNAME, JIRA_PASSWORD)
        )

        # Get an issue with comments
        issues = jira.search_issues(f'project = {PROJECT_KEY} AND comment is not EMPTY', maxResults=1)

        if not issues:
            print("No issues with comments found, analyzing structure anyway...")
            issues = jira.search_issues(f'project = {PROJECT_KEY}', maxResults=1)

        issue = issues[0] if issues else None

        print("=" * 80)
        print("📝 COMMENT INPUT SECTION (When Adding New Comment)")
        print("=" * 80)
        print()

        print("🔹 INPUT FIELD:")
        print("   • Rich Text Editor / Wiki Markup Editor")
        print("     - Multi-line text area")
        print("     - Supports formatting (bold, italic, lists, links, code, etc.)")
        print("     - Auto-complete for @mentions")
        print("     - Drag & drop for images/attachments")
        print()

        print("🔹 FORMATTING TOOLBAR BUTTONS:")
        formatting_buttons = [
            "**B** - Bold text",
            "*I* - Italic text",
            "U - Underline",
            "S - Strikethrough",
            "≡ - Heading levels (H1-H6)",
            "• - Bullet list",
            "1. - Numbered list",
            "\" - Block quote",
            "{ } - Code block",
            "🔗 - Insert link",
            "📷 - Insert image",
            "📊 - Insert table",
            "@ - Mention user",
            "😀 - Insert emoji",
            "📎 - Attach file",
        ]

        for btn in formatting_buttons:
            print(f"   • {btn}")
        print()

        print("🔹 COMMENT VISIBILITY OPTIONS:")
        print("   Dropdown to set who can view the comment:")
        print()
        print("   • 🌐 **All Users** (Public comment)")
        print("     - Visible to everyone who can view the issue")
        print()
        print("   • 🔒 **Internal Comment** options:")
        print("     - Project role (e.g., Administrators, Developers)")
        print("     - Project group (e.g., jira-servicedesk-users)")
        print("     - Customer visible: Yes/No (for Service Desk)")
        print()

        print("🔹 ACTION BUTTONS:")
        print("   • ✅ **Save** / **Add** - Post the comment")
        print("   • ❌ **Cancel** - Discard the comment")
        print()

        print("=" * 80)
        print("💬 EXISTING COMMENT DISPLAY (For Each Comment)")
        print("=" * 80)
        print()

        print("🔹 COMMENT HEADER:")
        print("   • 👤 **Author name** (with avatar)")
        print("   • 🕐 **Timestamp** (when posted, e.g., '2 hours ago')")
        print("   • 🔒 **Visibility indicator** (if restricted)")
        print("     - 'Internal comment' badge")
        print("     - 'Visible to [role/group]' label")
        print()

        print("🔹 COMMENT BODY:")
        print("   • Formatted text content")
        print("   • @mentions (highlighted and linkable)")
        print("   • Embedded images")
        print("   • Attached files")
        print("   • Links")
        print()

        print("🔹 COMMENT ACTION BUTTONS (on hover/click):")
        action_buttons = [
            "✏️ **Edit** - Modify the comment (if you're the author or have permission)",
            "🗑️ **Delete** - Remove the comment (if you have permission)",
            "⋯ **More options:**",
            "   • Copy link to comment",
            "   • Permalink",
        ]

        for btn in action_buttons:
            print(f"   • {btn}")
        print()

        print("=" * 80)
        print("📊 COMMENT SECTION FEATURES")
        print("=" * 80)
        print()

        features = {
            "Sorting & Filtering": [
                "• Sort by: Oldest first / Newest first",
                "• Show: All comments / Internal only / Public only",
                "• Expand/Collapse all comments",
            ],
            "Tab Options": [
                "• Comments tab (default view)",
                "• Work log tab (time tracking entries)",
                "• History tab (field changes)",
                "• All tab (combined view)",
            ],
            "Notifications": [
                "• Auto-notify watchers when comment is added",
                "• Notify specific users via @mentions",
                "• Email notifications for comments",
            ],
            "Keyboard Shortcuts": [
                "• 'M' key - Quick add comment",
                "• Ctrl/Cmd + Enter - Submit comment",
                "• Escape - Cancel editing",
            ],
        }

        for category, items in features.items():
            print(f"🔹 {category}:")
            for item in items:
                print(f"   {item}")
            print()

        # Get actual comments from the issue
        if issue and hasattr(issue.fields, 'comment') and issue.fields.comment.comments:
            print("=" * 80)
            print(f"📋 SAMPLE COMMENTS FROM {issue.key}")
            print("=" * 80)
            print()

            comments = issue.fields.comment.comments[:3]  # Show first 3 comments

            for i, comment in enumerate(comments, 1):
                print(f"Comment #{i}:")
                print(f"   Author: {comment.author.displayName if hasattr(comment.author, 'displayName') else comment.author}")
                print(f"   Created: {comment.created}")
                print(f"   Updated: {comment.updated if hasattr(comment, 'updated') else 'N/A'}")

                # Check visibility
                if hasattr(comment, 'visibility') and comment.visibility:
                    print(f"   Visibility: {comment.visibility}")
                else:
                    print(f"   Visibility: Public (All users)")

                # Body (truncate if long)
                body = comment.body if hasattr(comment, 'body') else 'No body'
                if len(body) > 100:
                    print(f"   Body: {body[:100]}...")
                else:
                    print(f"   Body: {body}")

                print()

        print("=" * 80)
        print("🎨 COMMENT EDITOR MODES")
        print("=" * 80)
        print()

        modes = {
            "Visual Editor (Default)": [
                "• WYSIWYG interface",
                "• Toolbar with formatting buttons",
                "• Real-time preview",
                "• Beginner-friendly",
            ],
            "Text/Wiki Markup Editor": [
                "• Plain text with markup syntax",
                "• *italic*, **bold**, {code}",
                "• More control for power users",
                "• Can toggle between modes",
            ],
        }

        for mode, features_list in modes.items():
            print(f"🔹 {mode}:")
            for feature in features_list:
                print(f"   {feature}")
            print()

        print("=" * 80)
        print("🔐 COMMENT SECURITY & PERMISSIONS")
        print("=" * 80)
        print()

        print("✓ Who can ADD comments:")
        print("   • Users with 'Add Comments' permission")
        print("   • Usually: Project members, reporters, assignees")
        print()

        print("✓ Who can EDIT comments:")
        print("   • Comment author (within edit window, if configured)")
        print("   • Users with 'Edit All Comments' permission")
        print()

        print("✓ Who can DELETE comments:")
        print("   • Users with 'Delete All Comments' permission")
        print("   • Usually: Project admins")
        print()

        print("✓ Who can see INTERNAL comments:")
        print("   • Members of the specified role/group")
        print("   • Project admins")
        print()

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
