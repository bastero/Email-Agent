# Multi-Account Email Agent 📧🤖

AI-powered email categorization, analysis, and response assistant for multiple email accounts using Claude AI.

## ✨ Features

- **🔄 Multi-account support**: Gmail, iCloud, Yahoo, Verizon (Hotmail not supported due to Microsoft's OAuth requirements)
- **🤖 AI categorization**: Automatic email analysis using Claude Sonnet 4
- **💡 Smart suggestions**: Get recommended actions (reply/archive/flag/delete)
- **⚡ Priority detection**: High/medium/low priority classification
- **✍️ Draft generation**: Auto-generate contextual email replies
- **🎯 Interactive triage**: Review and respond to emails efficiently
- **📊 Email dashboard**: Visualize email statistics and priorities
- **🔒 Secure**: Environment variables for credentials, OAuth for Gmail

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Anthropic API key
- Gmail account (for Gmail API access)
- Email accounts you want to manage

### 1. Clone and Setup

```bash
git clone <your-repo-url>
cd review-and-assess-emai-accounts

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```bash
# Required
ANTHROPIC_API_KEY=sk-ant-xxxxx

# Email accounts (set enabled=true for accounts you want to use)
ICLOUD_EMAIL=your@icloud.com
ICLOUD_PASSWORD=xxxx-xxxx-xxxx-xxxx
ICLOUD_ENABLED=true

YAHOO_EMAIL=your@yahoo.com
YAHOO_PASSWORD=your-app-password
YAHOO_ENABLED=true

VERIZON_EMAIL=your@verizon.net
VERIZON_PASSWORD=your-app-password
VERIZON_ENABLED=true

# Hotmail not supported (Microsoft blocked basic auth)
HOTMAIL_ENABLED=false
```

### 3. Set Up Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a new project
3. Enable Gmail API
4. Configure OAuth consent screen (add yourself as test user)
5. Create OAuth credentials (Desktop app)
6. Download `credentials.json` to project directory
7. First run will open browser for authorization

### 4. Get App-Specific Passwords

**iCloud:**
- Go to https://appleid.apple.com
- Security → App-Specific Passwords → Generate
- Name it "Email Agent"

**Yahoo:**
- Go to https://login.yahoo.com/account/security
- Generate app password

**Verizon:**
- Go to https://login.aol.com/account/security (Verizon uses AOL)
- Generate app password

## 📖 Usage

### Option 1: Interactive Triage Mode (Recommended)

The most efficient way to manage your emails:

```bash
python interactive_triage.py
```

**Features:**
- Shows only actionable emails (need reply/flagging)
- Sorted by priority (high → medium → low)
- Auto-generates draft replies
- Copy to clipboard or edit drafts
- Keyboard-driven interface

**Commands:**
- `[1]` - Interactive Triage
- `[2]` - Dashboard (statistics)
- `[3]` - Exit

### Option 2: Analyze All Accounts

View categorized emails from all accounts:

```bash
python unified_email_agent.py
```

### Option 3: Gmail Only

Analyze just your Gmail account:

```bash
python review_and_assess_emails.py
```

## 📊 Example Output

### Interactive Triage

```
================================================================================
Email 1/3
🔴 Priority: HIGH
⚠️ Category: urgent
================================================================================
Account: [Gmail]
From: client@example.com
Subject: Project deadline question

📝 Summary: Client asking about project delivery timeline for Q1 deliverables.

⏳ Generating draft reply...
--------------------------------------------------------------------------------
DRAFT REPLY:
--------------------------------------------------------------------------------
Hi [Client],

Thank you for reaching out. The Q1 deliverables are on track for delivery by
January 15th as originally scheduled. I'll send you a detailed status update
by end of week.

Please let me know if you need any clarification.

Best regards
--------------------------------------------------------------------------------

📋 Options:
  [c] Copy draft to clipboard
  [e] Edit draft
  [s] Skip this email
  [q] Quit triage

?
```

### Dashboard

```
📊 EMAIL DASHBOARD
================================================================================

SUMMARY
================================================================================
📧 Total Emails: 20
🔴 Urgent: 3
✉️  Need Reply: 5
📁 Can Archive: 12

================================================================================
BY PRIORITY
================================================================================
🔴 High: 3
🟡 Medium: 8
🟢 Low: 9

================================================================================
BY ACCOUNT
================================================================================
  Gmail: 5
  Icloud: 5
  Yahoo: 5
  Verizon: 5

================================================================================
BY CATEGORY
================================================================================
  ⚠️ Urgent: 3
  📋 Actionable: 5
  ℹ️ Informational: 10
  🗑️ Spam: 2
```

## 🏗️ Project Structure

```
review-and-assess-emai-accounts/
├── .env                          # Your credentials (DO NOT COMMIT)
├── .env.example                  # Template for credentials
├── .gitignore                    # Git ignore file
├── README.md                     # This file
├── requirements.txt              # Python dependencies
├── credentials.json              # Gmail OAuth credentials (DO NOT COMMIT)
├── token.json                    # Gmail OAuth token (auto-generated)
│
├── review_and_assess_emails.py   # Gmail-only email analyzer
├── unified_email_agent.py        # Multi-account email analyzer
└── interactive_triage.py         # Interactive triage mode (recommended)
```

## 🔧 Configuration

### Supported Email Providers

| Provider | IMAP Server | Auth Method | Status |
|----------|-------------|-------------|--------|
| Gmail | Gmail API | OAuth2 | ✅ Working |
| iCloud | imap.mail.me.com | App Password | ✅ Working |
| Yahoo | imap.mail.yahoo.com | App Password | ✅ Working |
| Verizon | imap.aol.com | App Password | ✅ Working |
| Hotmail/Outlook | N/A | OAuth2 (not implemented) | ❌ Not Supported |

### Email Analysis Categories

- **urgent**: Time-sensitive emails requiring immediate attention
- **actionable**: Emails that need a response or action
- **informational**: FYI emails, receipts, confirmations
- **spam**: Promotional or unwanted emails

### Suggested Actions

- **reply**: Email needs a response
- **archive**: Can be archived (informational)
- **flag**: Important but doesn't need immediate reply
- **delete**: Spam or unwanted

### Priority Levels

- **high**: Urgent or important emails
- **medium**: Normal priority
- **low**: Can be handled later

## 🔐 Security Best Practices

### What NOT to Commit

The following files contain sensitive information and should NEVER be committed:

- `.env` - Contains all passwords and API keys
- `token.json` - Gmail OAuth refresh token
- `credentials.json` - Gmail OAuth client credentials

All these files are already in `.gitignore`.

### Recommended Practices

1. **Use app-specific passwords** instead of main account passwords
2. **Enable 2FA** on all email accounts
3. **Regularly rotate** app-specific passwords
4. **Review OAuth permissions** periodically
5. **Keep credentials.json secure** - it contains your OAuth client secret

## 🐛 Troubleshooting

### Common Issues

**"No module named 'dotenv'"**
```bash
pip install python-dotenv
```

**IMAP login failed**
- Verify app-specific password is correct
- Check IMAP is enabled in email provider settings
- Ensure email/password in `.env` match exactly

**Gmail authentication failed**
```bash
# Delete token and re-authenticate
rm token.json
python unified_email_agent.py
```

**"BasicAuthBlocked" for Hotmail**
- Hotmail/Outlook.com no longer supports IMAP with app passwords
- Microsoft requires OAuth2 (not implemented)
- Keep `HOTMAIL_ENABLED=false`

**iCloud errors**
- Make sure you generated app-specific password (not regular password)
- Verify IMAP is enabled: Settings → iCloud → Mail

**Import errors in interactive_triage.py**
```bash
# Make sure unified_email_agent.py is in the same directory
ls -la *.py
```

## 📝 API Costs

This tool uses the Anthropic Claude API. Costs are based on:

- **Input tokens**: Email content sent to Claude
- **Output tokens**: Analysis and draft replies generated

**Estimated costs** (as of 2025):
- ~$0.01-0.03 per 10 emails analyzed
- ~$0.02-0.05 per 10 draft replies generated

Monitor your usage at https://console.anthropic.com

## 🤝 Contributing

Contributions are welcome! Areas for improvement:

- [ ] Add Microsoft Graph API support for Hotmail/Outlook
- [ ] Implement email sending functionality
- [ ] Add support for more email providers
- [ ] Create web interface
- [ ] Add email threading/conversation support
- [ ] Implement automatic archiving/labeling
- [ ] Add scheduling for automated runs
- [ ] Export analysis to CSV/JSON

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- Built with [Anthropic Claude](https://www.anthropic.com)
- Gmail API by Google
- IMAP protocol for universal email access

## 📞 Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing issues for solutions

---

**⚠️ Important**: This tool is for personal use. Always review generated replies before sending. The AI suggestions are helpful but not perfect.
