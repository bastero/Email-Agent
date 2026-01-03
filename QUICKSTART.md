# Quick Start Guide

Get up and running with the Email Agent in 5 minutes!

## 1. Install (2 minutes)

```bash
# Clone the repository
git clone <your-repo-url>
cd review-and-assess-emai-accounts

# Set up virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## 2. Configure Gmail (2 minutes)

### Get Gmail API Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a project → Enable Gmail API
3. OAuth consent screen → Add yourself as test user
4. Create credentials → OAuth Client ID → Desktop app
5. Download `credentials.json` to project folder

## 3. Set Up Environment (1 minute)

```bash
# Copy example file
cp .env.example .env

# Edit .env and add your Anthropic API key
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

For now, leave other email accounts disabled.

## 4. Run! (30 seconds)

```bash
# Gmail only (first run will open browser for OAuth)
python review_and_assess_emails.py
```

That's it! You should see your emails analyzed.

## Next Steps

### Add More Email Accounts

Edit `.env` and add app-specific passwords:

```bash
# iCloud
ICLOUD_EMAIL=your@icloud.com
ICLOUD_PASSWORD=xxxx-xxxx-xxxx-xxxx  # Get from appleid.apple.com
ICLOUD_ENABLED=true

# Yahoo
YAHOO_EMAIL=your@yahoo.com
YAHOO_PASSWORD=your-app-password  # Get from login.yahoo.com/account/security
YAHOO_ENABLED=true
```

Then run:
```bash
python unified_email_agent.py
```

### Try Interactive Mode

The best way to manage emails:

```bash
python interactive_triage.py
```

Choose option `[1]` for Interactive Triage!

## Common Commands

```bash
# Analyze all accounts
python unified_email_agent.py

# Interactive triage (with draft replies)
python interactive_triage.py

# Gmail only
python review_and_assess_emails.py

# Check if virtual env is active
which python  # Should show path to venv

# Deactivate virtual env
deactivate
```

## Troubleshooting

**Error: "No module named 'anthropic'"**
```bash
# Make sure venv is activated
source venv/bin/activate
pip install -r requirements.txt
```

**Gmail won't authorize**
```bash
# Delete token and try again
rm token.json
python review_and_assess_emails.py
```

**IMAP login fails**
- Use app-specific passwords, not your main password
- Check IMAP is enabled in email settings

## What's Next?

- Read the full [README.md](README.md) for detailed documentation
- Check [CONTRIBUTING.md](CONTRIBUTING.md) if you want to contribute
- Open an issue for bugs or feature requests

Happy emailing! 📧
