# Internal Comments Feature - Implementation Guide

## 🎯 What Changed

I've updated your JIRA MCP app to support **Service Desk Internal Comments** - comments that are visible only to your team/agents and **NOT to customers**.

---

## 📝 Code Changes Made

### 1. **Updated `add_comment_to_issue()` Function**

**Location:** `~/jira-mcp/streamlit_app/app.py`

**What it does now:**
- Accepts `internal=True` parameter to create internal comments
- Tries multiple visibility strategies to find what works in your JIRA setup:
  - Service Desk users group (`jira-servicedesk-users`)
  - General JIRA users group (`jira-users`)
  - Project roles (Service Desk Team, Developers, Users)
  - Fallback to public with `[INTERNAL]` prefix if nothing works

**Key improvements:**
- Better error handling with helpful suggestions
- Returns visibility info to confirm if comment is internal
- Auto-detects which method works for your JIRA configuration

---

### 2. **Updated Claude AI Tool Definition**

**What changed:**
The tool description now clearly explains Service Desk behavior:
- `internal=true` → Visible to agents ONLY (NOT customers)
- `internal=false` → Visible to everyone INCLUDING customers

---

### 3. **Created Test Script**

**New file:** `~/jira-mcp/test_internal_comment.py`

A standalone script to test internal comments without using the Streamlit UI.

---

## 🧪 How to Test

### **Option 1: Using Test Script (Recommended)**

Run this command to test internal comments:

```bash
cd ~/jira-mcp
python3 test_internal_comment.py PROJ-123 "Testing internal comment"
```

**What it does:**
1. Connects to your JIRA
2. Tries all possible visibility methods
3. Shows which method works for your account
4. Tells you if internal comments are supported

**Expected output:**
```
✅ SUCCESS! Comment added with Service Desk Users Group
   Comment ID: 2609159
   Visibility: {'type': 'group', 'value': 'jira-servicedesk-users'}
   ✓ This is an INTERNAL comment (not visible to customers)
```

---

### **Option 2: Using Streamlit App**

1. **Make sure app is running:**
   ```bash
   cd ~/jira-mcp/streamlit_app
   ~/Library/Python/3.9/bin/streamlit run app.py
   ```

2. **Open browser:** http://localhost:8501

3. **Test queries:**
   - `"Add internal comment to PROJ-123: This is for agents only"`
   - `"Add comment to PROJ-123: This is public for everyone"`

4. **Verify in JIRA:**
   - Go to: https://your-jira-instance.atlassian.net/browse/PROJ-123
   - Scroll to comments section
   - Look for 🔒 "Internal comment" badge

---

## 🔍 How to Verify Internal Comments Work

### **Method 1: Check the Badge**
Internal comments show a 🔒 badge or "Internal comment" label in JIRA UI.

### **Method 2: Log Out Test**
1. Open the ticket in JIRA while logged in → See the internal comment
2. Log out or open in incognito mode → Internal comment should be HIDDEN
3. Log back in → Internal comment is visible again

### **Method 3: Customer Portal Test**
1. Open the ticket in Service Desk customer portal
2. Internal comments should NOT appear for customers
3. Only public comments are visible to customers

---

## 📊 Understanding the Results

### ✅ **If Internal Comments Work:**

You'll see output like:
```
✅ SUCCESS! Comment added with Service Desk Users Group
   Visibility: {'type': 'group', 'value': 'jira-servicedesk-users'}
   ✓ This is an INTERNAL comment
```

**This means:**
- Your account has permission to create internal comments
- The visibility method works in your JIRA setup
- Comments marked `internal=true` will be hidden from customers

---

### ⚠️ **If Internal Comments Don't Work:**

You'll see:
```
⚠️ NO METHOD WORKED FOR INTERNAL COMMENTS
```

**Possible reasons:**
1. **Permission issue:** Your account doesn't have "Service Desk Agent" or similar role
2. **Project setup:** HCLSM project might not be a Service Desk project
3. **Configuration:** Different groups/roles are used in your JIRA

**Fallback behavior:**
- App adds `[INTERNAL]` prefix to public comments
- Example: "[INTERNAL] This is a note"
- Visible to everyone but marked for team reference

---

## 🎯 Usage Examples

### **In Streamlit App (Natural Language):**

```
User: Add internal comment to PROJ-123: Working on this issue now
→ Creates internal comment (visible to agents only)

User: Add comment to PROJ-123: Issue has been resolved
→ Creates public comment (visible to everyone including customers)

User: Comment on PROJ-123 internally: Need more info from team
→ Creates internal comment
```

### **In Python Code:**

```python
from jira import JIRA

jira = JIRA(
    options={'server': 'https://your-jira-instance.atlassian.net'},
    basic_auth=('username', 'api-token')
)

# Internal comment (agents only)
jira.add_comment(
    'PROJ-123',
    'Internal note for team',
    visibility={'type': 'group', 'value': 'jira-servicedesk-users'}
)

# Public comment (everyone including customers)
jira.add_comment(
    'PROJ-123',
    'Public update for all'
)
```

---

## 🔐 Service Desk Visibility Options

Your JIRA might support these visibility levels:

| Visibility Type | Who Can See |
|-----------------|-------------|
| **No visibility** (public) | Everyone (agents + customers + reporters) |
| **Group: jira-servicedesk-users** | Service Desk agents only |
| **Group: jira-users** | All JIRA users (not external customers) |
| **Role: Service Desk Team** | Users in Service Desk Team role |
| **Role: Developers** | Users in Developers role |

The app automatically tries all options and uses the first one that works!

---

## 🐛 Troubleshooting

### **Error: "commentLevel - You are currently not a member of the project role"**

**Solution:**
- Your account isn't in the specified role/group
- Test script will try other visibility options automatically
- Contact JIRA admin to add you to appropriate role

### **Comments appear public even when marked internal**

**Checklist:**
1. Check if comment has 🔒 badge in JIRA UI
2. Verify the ticket is in a Service Desk project
3. Test with customer portal (not just JIRA main interface)
4. Run test script to confirm which visibility method works

### **Cannot add any comments**

**Possible causes:**
- No "Add Comments" permission
- Issue is closed/locked
- Authentication issue

---

## 📋 Summary

**What you can now do:**
- ✅ Add internal comments (visible to agents only)
- ✅ Add public comments (visible to everyone)
- ✅ Auto-detect which visibility method works
- ✅ Get clear feedback on comment visibility
- ✅ Test without using the Streamlit UI

**Files modified:**
- `~/jira-mcp/streamlit_app/app.py` (enhanced comment function)

**Files created:**
- `~/jira-mcp/test_internal_comment.py` (test script)
- `~/jira-mcp/INTERNAL_COMMENTS_GUIDE.md` (this guide)

---

## 🚀 Next Steps

1. **Run the test script:**
   ```bash
   python3 ~/jira-mcp/test_internal_comment.py PROJ-123
   ```

2. **Check the results** to see if internal comments work

3. **Try in Streamlit app:**
   - Open http://localhost:8501
   - Ask: "Add internal comment to PROJ-123: Test"

4. **Verify in JIRA browser:**
   - Open the ticket
   - Check for badge on comment

---

**Questions? Check:**
- This guide: `~/jira-mcp/INTERNAL_COMMENTS_GUIDE.md`
- Test script: `~/jira-mcp/test_internal_comment.py`
- JIRA docs: https://docs.atlassian.com/
