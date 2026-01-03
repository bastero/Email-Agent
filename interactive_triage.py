import anthropic
import os
import json
import base64
import imaplib
import email
from email.header import decode_header
from datetime import datetime
from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Load environment variables from .env file
load_dotenv()

# Gmail API scope
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

client = anthropic.Anthropic()  # Uses ANTHROPIC_API_KEY from .env

# Import functions from unified_email_agent
from unified_email_agent import (
    fetch_all_emails,
    categorize_emails,
    EMAIL_ACCOUNTS
)


def filter_actionable_emails(categorized):
    """Filter and sort emails that need action."""
    actionable = []

    for item in categorized:
        try:
            analysis = json.loads(item['analysis'])

            # Only include emails that need reply or flag
            if analysis.get('suggested_action') in ['reply', 'flag']:
                actionable.append({
                    'email': item['email'],
                    'analysis': analysis
                })
        except json.JSONDecodeError:
            # Skip if analysis isn't valid JSON
            continue

    # Sort by priority: high -> medium -> low
    priority_order = {'high': 0, 'medium': 1, 'low': 2}
    return sorted(actionable, key=lambda x: priority_order.get(x['analysis'].get('priority', 'low'), 2))


def generate_reply_draft(email_data, analysis):
    """Generate a professional reply draft using Claude."""
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=500,
        messages=[{
            "role": "user",
            "content": f"""Generate a professional, concise email reply.

Account: {email_data['account']}
From: {email_data['sender']}
Subject: {email_data['subject']}
Body: {email_data['body']}

Email Context:
- Priority: {analysis['priority']}
- Category: {analysis['category']}
- Summary: {analysis['summary']}

Write a brief, professional reply that addresses the email appropriately.
Return ONLY the email body text, no subject line or signature."""
        }]
    )
    return response.content[0].text


def display_email_summary(email_data, analysis, idx, total):
    """Display a formatted email summary."""
    priority_emoji = {'high': '🔴', 'medium': '🟡', 'low': '🟢'}
    category_emoji = {
        'urgent': '⚠️',
        'actionable': '📋',
        'informational': 'ℹ️',
        'spam': '🗑️'
    }

    print("\n" + "="*80)
    print(f"Email {idx}/{total}")
    print(f"{priority_emoji.get(analysis['priority'], '⚪')} Priority: {analysis['priority'].upper()}")
    print(f"{category_emoji.get(analysis['category'], '📧')} Category: {analysis['category']}")
    print("="*80)
    print(f"Account: [{email_data['account']}]")
    print(f"From: {email_data['sender']}")
    print(f"Subject: {email_data['subject']}")
    print(f"\n📝 Summary: {analysis['summary']}")


def interactive_triage():
    """Interactive triage mode - review and respond to emails efficiently."""

    print("\n🚀 INTERACTIVE EMAIL TRIAGE MODE")
    print("="*80)

    # Fetch all emails
    all_emails = fetch_all_emails(max_per_account=10)

    if not all_emails:
        print("No emails found.")
        return

    # Categorize with Claude
    print("\n🤖 Analyzing emails with Claude...\n")
    categorized = categorize_emails(all_emails)

    # Filter to actionable emails only
    actionable = filter_actionable_emails(categorized)

    if not actionable:
        print("\n✅ No emails need action! All caught up.")
        return

    print(f"\n📊 Found {len(actionable)} email(s) that need your attention")
    print("="*80)

    # Process each actionable email
    for idx, item in enumerate(actionable, 1):
        email_data = item['email']
        analysis = item['analysis']

        # Display email summary
        display_email_summary(email_data, analysis, idx, len(actionable))

        # Generate draft reply
        print("\n⏳ Generating draft reply...")
        try:
            draft = generate_reply_draft(email_data, analysis)
            print("\n" + "-"*80)
            print("DRAFT REPLY:")
            print("-"*80)
            print(draft)
            print("-"*80)
        except Exception as e:
            print(f"\n❌ Error generating draft: {e}")
            draft = None

        # Interactive options
        print("\n📋 Options:")
        print("  [c] Copy draft to clipboard")
        print("  [e] Edit draft")
        print("  [s] Skip this email")
        print("  [q] Quit triage")

        while True:
            choice = input("\n? ").lower().strip()

            if choice == 'c':
                if draft:
                    # Copy to clipboard (requires pyperclip)
                    try:
                        import pyperclip
                        pyperclip.copy(draft)
                        print("✅ Draft copied to clipboard!")
                    except ImportError:
                        print("⚠️  Install pyperclip to use clipboard: pip install pyperclip")
                        print("\nDraft text (copy manually):")
                        print(draft)
                break
            elif choice == 'e':
                print("\n✏️  Enter your edited reply (press Ctrl+D when done):")
                print("-"*80)
                lines = []
                try:
                    while True:
                        line = input()
                        lines.append(line)
                except EOFError:
                    edited_draft = '\n'.join(lines)
                    print("\n✅ Edited draft:")
                    print("-"*80)
                    print(edited_draft)
                    print("-"*80)

                    try:
                        import pyperclip
                        pyperclip.copy(edited_draft)
                        print("✅ Copied to clipboard!")
                    except ImportError:
                        pass
                break
            elif choice == 's':
                print("⏭️  Skipped")
                break
            elif choice == 'q':
                print("\n👋 Exiting triage mode")
                return
            else:
                print("Invalid choice. Please enter c, e, s, or q")

    print("\n" + "="*80)
    print("✅ Triage complete! All actionable emails reviewed.")
    print("="*80)


def show_dashboard():
    """Show email statistics dashboard."""
    print("\n📊 EMAIL DASHBOARD")
    print("="*80)

    all_emails = fetch_all_emails(max_per_account=10)

    if not all_emails:
        print("No emails found.")
        return

    print("\n🤖 Analyzing emails...\n")
    categorized = categorize_emails(all_emails)

    # Calculate statistics
    stats = {
        'total': len(categorized),
        'urgent': 0,
        'need_reply': 0,
        'can_archive': 0,
        'by_account': {},
        'by_priority': {'high': 0, 'medium': 0, 'low': 0},
        'by_category': {}
    }

    for item in categorized:
        try:
            analysis = json.loads(item['analysis'])
            account = item['email']['account']

            # Priority stats
            priority = analysis.get('priority', 'low')
            stats['by_priority'][priority] = stats['by_priority'].get(priority, 0) + 1

            # Action stats
            action = analysis.get('suggested_action', 'archive')
            if priority == 'high':
                stats['urgent'] += 1
            if action == 'reply':
                stats['need_reply'] += 1
            if action == 'archive':
                stats['can_archive'] += 1

            # Account stats
            stats['by_account'][account] = stats['by_account'].get(account, 0) + 1

            # Category stats
            category = analysis.get('category', 'unknown')
            stats['by_category'][category] = stats['by_category'].get(category, 0) + 1

        except json.JSONDecodeError:
            continue

    # Display dashboard
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"📧 Total Emails: {stats['total']}")
    print(f"🔴 Urgent: {stats['urgent']}")
    print(f"✉️  Need Reply: {stats['need_reply']}")
    print(f"📁 Can Archive: {stats['can_archive']}")

    print("\n" + "="*80)
    print("BY PRIORITY")
    print("="*80)
    print(f"🔴 High: {stats['by_priority']['high']}")
    print(f"🟡 Medium: {stats['by_priority']['medium']}")
    print(f"🟢 Low: {stats['by_priority']['low']}")

    print("\n" + "="*80)
    print("BY ACCOUNT")
    print("="*80)
    for account, count in sorted(stats['by_account'].items()):
        print(f"  {account}: {count}")

    print("\n" + "="*80)
    print("BY CATEGORY")
    print("="*80)
    for category, count in sorted(stats['by_category'].items()):
        emoji = {'urgent': '⚠️', 'actionable': '📋', 'informational': 'ℹ️', 'spam': '🗑️'}
        print(f"  {emoji.get(category, '📧')} {category.capitalize()}: {count}")

    print("\n" + "="*80)


def main():
    """Main menu for interactive email management."""
    print("\n" + "="*80)
    print("EMAIL AGENT - INTERACTIVE MODE")
    print("="*80)
    print("\nWhat would you like to do?")
    print("  [1] Interactive Triage (review & reply to actionable emails)")
    print("  [2] Dashboard (view email statistics)")
    print("  [3] Exit")

    choice = input("\n? ").strip()

    if choice == '1':
        interactive_triage()
    elif choice == '2':
        show_dashboard()
    elif choice == '3':
        print("\n👋 Goodbye!")
    else:
        print("Invalid choice")


if __name__ == "__main__":
    main()
