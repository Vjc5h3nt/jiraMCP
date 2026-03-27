#!/usr/bin/env python3
"""
Helper script to update JIRA credentials and test connection
"""
import os
from jira import JIRA
from getpass import getpass

def test_connection(server, username, password):
    """Test JIRA connection with given credentials"""
    try:
        jira_options = {'server': server}
        jira = JIRA(options=jira_options, basic_auth=(username, password))
        server_info = jira.server_info()
        return True, server_info
    except Exception as e:
        return False, str(e)

def main():
    print("=" * 60)
    print("JIRA Credentials Configuration & Test")
    print("=" * 60)
    print()

    # Get current values from .env if it exists
    env_file = os.path.expanduser("~/jira-mcp/.env")
    current_server = os.getenv('JIRA_SERVER', 'https://your-jira-instance.com')
    current_username = ""

    if os.path.exists(env_file):
        with open(env_file, 'r') as f:
            for line in f:
                if line.startswith('JIRA_SERVER='):
                    current_server = line.split('=', 1)[1].strip()
                elif line.startswith('JIRA_USERNAME='):
                    current_username = line.split('=', 1)[1].strip()

    # Get new credentials
    print("Enter your JIRA credentials:")
    print()

    server = input(f"JIRA Server [{current_server}]: ").strip() or current_server
    username = input(f"Username/Email [{current_username}]: ").strip() or current_username
    password = getpass("Password/API Token: ")

    print()
    print("Testing connection...")
    print()

    success, result = test_connection(server, username, password)

    if success:
        print("✅ SUCCESS! Connection to JIRA established")
        print(f"   Server Version: {result.get('version', 'Unknown')}")
        print(f"   Server Title: {result.get('serverTitle', 'Unknown')}")
        print()

        # Save to .env
        save = input("Save these credentials to .env? (yes/no): ").strip().lower()
        if save in ['yes', 'y']:
            with open(env_file, 'w') as f:
                f.write(f"JIRA_SERVER={server}\n")
                f.write(f"JIRA_USERNAME={username}\n")
                f.write(f"JIRA_PASSWORD={password}\n")
                f.write(f"AWS_REGION=us-east-1\n")
            print(f"✅ Credentials saved to {env_file}")
            print()
            print("You can now run the Streamlit app with:")
            print("  cd ~/jira-mcp/streamlit_app")
            print("  ~/Library/Python/3.9/bin/streamlit run app.py")
        else:
            print("Credentials not saved.")
    else:
        print("❌ FAILED! Could not connect to JIRA")
        print(f"   Error: {result}")
        print()
        print("Common issues:")
        print("  • Wrong username/email")
        print("  • Wrong password (try using an API token instead)")
        print("  • Wrong server URL")
        print()
        print("To generate a JIRA API token:")
        print("  1. Log into your JIRA instance")
        print("  2. Go to: Profile → Personal Access Tokens")
        print("  3. Create a new token and use it as the password")

if __name__ == "__main__":
    main()
