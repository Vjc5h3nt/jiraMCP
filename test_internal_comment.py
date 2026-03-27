#!/usr/bin/env python3
"""
Test script to add internal comments to JIRA Service Desk tickets
Run this to test if internal comments work with your account
"""
from jira import JIRA
import sys
import os

# JIRA Configuration from environment variables
JIRA_SERVER = os.getenv('JIRA_SERVER')
JIRA_USERNAME = os.getenv('JIRA_USERNAME')
JIRA_PASSWORD = os.getenv('JIRA_PASSWORD')

def test_internal_comment(issue_key, comment_text):
    """
    Test adding an internal comment to a JIRA Service Desk issue
    """
    if not all([JIRA_SERVER, JIRA_USERNAME, JIRA_PASSWORD]):
        print("Error: Missing environment variables")
        print("Required: JIRA_SERVER, JIRA_USERNAME, JIRA_PASSWORD")
        sys.exit(1)

    print("=" * 80)
    print("Testing Internal Comment on JIRA Service Desk")
    print("=" * 80)
    print()

    try:
        jira = JIRA(
            options={'server': JIRA_SERVER},
            basic_auth=(JIRA_USERNAME, JIRA_PASSWORD)
        )

        print(f"✓ Connected to JIRA: {JIRA_SERVER}")
        print(f"✓ Issue: {issue_key}")
        print(f"✓ Comment: {comment_text}")
        print()

        # Test different visibility options for internal comments
        visibility_options = [
            ('Service Desk Users Group', {'type': 'group', 'value': 'jira-servicedesk-users'}),
            ('JIRA Users Group', {'type': 'group', 'value': 'jira-users'}),
            ('Service Desk Team Role', {'type': 'role', 'value': 'Service Desk Team'}),
            ('Developers Role', {'type': 'role', 'value': 'Developers'}),
            ('Users Role', {'type': 'role', 'value': 'Users'}),
        ]

        print("Attempting to add internal comment with different visibility options...")
        print("-" * 80)
        print()

        successful = False
        successful_method = None

        for method_name, visibility in visibility_options:
            try:
                print(f"🔄 Trying: {method_name}")
                print(f"   Visibility: {visibility}")

                # Try to add comment
                comment = jira.add_comment(
                    issue_key,
                    f"[TEST INTERNAL] {comment_text}",
                    visibility=visibility
                )

                # Success!
                print(f"✅ SUCCESS! Comment added with {method_name}")
                print(f"   Comment ID: {comment.id}")
                print(f"   Author: {comment.author}")

                # Check if visibility is set
                if hasattr(comment, 'visibility') and comment.visibility:
                    print(f"   Visibility: {comment.visibility}")
                    print(f"   ✓ This is an INTERNAL comment (not visible to customers)")
                else:
                    print(f"   ⚠️  No visibility set (might be public)")

                successful = True
                successful_method = method_name
                print()
                break

            except Exception as e:
                error = str(e)
                if "commentLevel" in error:
                    print(f"   ❌ Failed: You don't have permission for this visibility level")
                elif "does not exist" in error:
                    print(f"   ❌ Failed: This group/role doesn't exist in your JIRA")
                else:
                    print(f"   ❌ Failed: {error[:100]}")
                print()

        if successful:
            print("=" * 80)
            print("✅ INTERNAL COMMENT FEATURE WORKS!")
            print("=" * 80)
            print()
            print(f"Successful method: {successful_method}")
            print()
            print("How to use in your app:")
            print(f'  "Add internal comment to {issue_key}: Your message here"')
            print()
            print("To verify the comment is internal:")
            print(f"  1. Open: {JIRA_SERVER}/browse/{issue_key}")
            print(f"  2. Scroll to comments section")
            print(f"  3. Look for comment with 🔒 'Internal comment' badge")
            print(f"  4. If logged out/as customer, the internal comment should NOT be visible")
            print()

        else:
            print("=" * 80)
            print("⚠️  NO METHOD WORKED FOR INTERNAL COMMENTS")
            print("=" * 80)
            print()
            print("This could mean:")
            print("  • Your account doesn't have permission for internal comments")
            print("  • The project isn't configured for Service Desk internal comments")
            print("  • Different visibility groups/roles are configured")
            print()
            print("Fallback: Add public comment with [INTERNAL] prefix")
            print(f'  Example: "Add comment to {issue_key}: [INTERNAL] Your message"')
            print()

            # Try adding a public comment as fallback
            try:
                print("Attempting to add PUBLIC comment as fallback...")
                comment = jira.add_comment(issue_key, f"[INTERNAL] {comment_text}")
                print(f"✅ Public comment added successfully (ID: {comment.id})")
                print(f"   Note: This is visible to everyone but marked with [INTERNAL]")
            except Exception as e:
                print(f"❌ Even public comment failed: {e}")

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

def main():
    print()
    if len(sys.argv) < 2:
        print("Usage: python3 test_internal_comment.py <ISSUE_KEY> [comment_text]")
        print()
        print("Examples:")
        print("  python3 test_internal_comment.py PROJ-123")
        print("  python3 test_internal_comment.py PROJ-123 'Testing internal comment'")
        print()
        sys.exit(1)

    issue_key = sys.argv[1]
    comment_text = sys.argv[2] if len(sys.argv) > 2 else "TEST - Internal comment feature test"

    test_internal_comment(issue_key, comment_text)

if __name__ == "__main__":
    main()
