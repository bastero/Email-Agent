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

# Email account configurations (reads from .env file)
EMAIL_ACCOUNTS = {
    'gmail': {
        'type': 'api',  # Use Gmail API
        'enabled': True
    },
    'icloud': {
        'type': 'imap',
        'server': 'imap.mail.me.com',
        'email': os.getenv('ICLOUD_EMAIL'),
        'password': os.getenv('ICLOUD_PASSWORD'),
        'enabled': os.getenv('ICLOUD_ENABLED', 'false').lower() == 'true'
    },
    'yahoo': {
        'type': 'imap',
        'server': 'imap.mail.yahoo.com',
        'email': os.getenv('YAHOO_EMAIL'),
        'password': os.getenv('YAHOO_PASSWORD'),
        'enabled': os.getenv('YAHOO_ENABLED', 'false').lower() == 'true'
    },
    'hotmail': {
        'type': 'imap',
        'server': 'imap-mail.outlook.com',
        'email': os.getenv('HOTMAIL_EMAIL'),
        'password': os.getenv('HOTMAIL_PASSWORD'),
        'enabled': os.getenv('HOTMAIL_ENABLED', 'false').lower() == 'true'
    },
    'verizon': {
        'type': 'imap',
        'server': 'imap.aol.com',
        'email': os.getenv('VERIZON_EMAIL'),
        'password': os.getenv('VERIZON_PASSWORD'),
        'enabled': os.getenv('VERIZON_ENABLED', 'false').lower() == 'true'
    }
}


def get_gmail_service():
    """Authenticate and return Gmail API service."""
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)

        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    return build('gmail', 'v1', credentials=creds)


def get_email_body_from_payload(payload):
    """Extract email body from Gmail API payload."""
    body = ""
    if 'parts' in payload:
        for part in payload['parts']:
            if part['mimeType'] == 'text/plain':
                if 'data' in part['body']:
                    body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
                    break
            elif part['mimeType'] == 'text/html' and not body:
                if 'data' in part['body']:
                    body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
    else:
        if 'data' in payload['body']:
            body = base64.urlsafe_b64decode(payload['body']['data']).decode('utf-8')
    return body


def fetch_gmail_emails(max_results=10):
    """Fetch emails from Gmail via API."""
    try:
        print("  Connecting to Gmail...")
        service = get_gmail_service()

        results = service.users().messages().list(
            userId='me',
            maxResults=max_results,
            q=''
        ).execute()

        messages = results.get('messages', [])
        emails = []

        for msg in messages:
            message = service.users().messages().get(
                userId='me',
                id=msg['id'],
                format='full'
            ).execute()

            headers = message['payload']['headers']
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
            sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
            date = next((h['value'] for h in headers if h['name'] == 'Date'), '')

            body = get_email_body_from_payload(message['payload'])

            emails.append({
                'id': msg['id'],
                'subject': subject,
                'sender': sender,
                'body': body[:1000],
                'date': date,
                'account': 'Gmail'
            })

        print(f"  ✓ Found {len(emails)} emails from Gmail")
        return emails

    except HttpError as error:
        print(f'  ✗ Gmail error: {error}')
        return []


def decode_mime_header(header):
    """Decode MIME encoded email headers."""
    if not header:
        return ''
    decoded = decode_header(header)
    parts = []
    for content, encoding in decoded:
        if isinstance(content, bytes):
            parts.append(content.decode(encoding or 'utf-8', errors='ignore'))
        else:
            parts.append(content)
    return ''.join(parts)


def get_email_body_from_message(msg):
    """Extract body from email.message object."""
    body = ""
    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            if content_type == 'text/plain':
                try:
                    body = part.get_payload(decode=True).decode('utf-8', errors='ignore')
                    break
                except:
                    pass
            elif content_type == 'text/html' and not body:
                try:
                    body = part.get_payload(decode=True).decode('utf-8', errors='ignore')
                except:
                    pass
    else:
        try:
            body = msg.get_payload(decode=True).decode('utf-8', errors='ignore')
        except:
            pass
    return body


def fetch_imap_emails(account_name, config, max_results=10):
    """Fetch emails from any IMAP account."""
    try:
        print(f"  Connecting to {account_name}...")

        mail = imaplib.IMAP4_SSL(config['server'])
        mail.login(config['email'], config['password'])
        mail.select('inbox')

        _, message_numbers = mail.search(None, 'ALL')
        email_ids = message_numbers[0].split()

        # Get last N emails
        recent_ids = email_ids[-max_results:] if len(email_ids) > max_results else email_ids
        emails = []

        for email_id in list(reversed(recent_ids)):  # Most recent first
            try:
                # Ensure email_id is bytes
                if not isinstance(email_id, bytes):
                    email_id = str(email_id).encode()

                _, msg_data = mail.fetch(email_id, '(RFC822)')

                # Handle different IMAP response formats
                email_body = None
                if msg_data and len(msg_data) > 0:
                    if isinstance(msg_data[0], tuple) and len(msg_data[0]) > 1:
                        # Standard IMAP format: [(b'...', b'email data')]
                        email_body = msg_data[0][1]
                    elif isinstance(msg_data[0], bytes):
                        # iCloud format: [b'email data']
                        email_body = msg_data[0]
                    elif len(msg_data) > 1:
                        email_body = msg_data[1]

                # Ensure email_body is bytes
                if not email_body or not isinstance(email_body, bytes):
                    continue

                msg = email.message_from_bytes(email_body)

                subject = decode_mime_header(msg.get("Subject", "No Subject"))
                sender = decode_mime_header(msg.get("From", "Unknown"))
                date = msg.get("Date", "")
                body = get_email_body_from_message(msg)

                emails.append({
                    'id': email_id.decode() if isinstance(email_id, bytes) else str(email_id),
                    'subject': subject,
                    'sender': sender,
                    'body': body[:1000],
                    'date': date,
                    'account': account_name.capitalize()
                })
            except Exception as e:
                import traceback
                print(f"  Warning: Skipped one email due to error: {e}")
                print(f"  Error details: {traceback.format_exc()}")
                continue

        mail.close()
        mail.logout()

        print(f"  ✓ Found {len(emails)} emails from {account_name}")
        return emails

    except Exception as error:
        print(f'  ✗ {account_name} error: {error}')
        return []


def fetch_all_emails(max_per_account=10):
    """Fetch emails from all configured accounts."""
    all_emails = []

    print("\n📬 Fetching emails from all accounts...\n")

    for account_name, config in EMAIL_ACCOUNTS.items():
        if not config.get('enabled', False):
            print(f"  ⊝ {account_name.capitalize()} (disabled)")
            continue

        if config['type'] == 'api':
            emails = fetch_gmail_emails(max_per_account)
        elif config['type'] == 'imap':
            emails = fetch_imap_emails(account_name, config, max_per_account)
        else:
            continue

        all_emails.extend(emails)

    print(f"\n✓ Total: {len(all_emails)} emails from {sum(1 for c in EMAIL_ACCOUNTS.values() if c.get('enabled'))} accounts\n")
    return all_emails


def review_email(subject: str, body: str, sender: str, account: str) -> str:
    """Have Claude analyze an email."""
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        messages=[{
            "role": "user",
            "content": f"""Analyze this email and return JSON with:
- category: (urgent/actionable/informational/spam)
- summary: (1-2 sentence summary)
- suggested_action: (reply/archive/flag/delete)
- priority: (high/medium/low)

Account: {account}
From: {sender}
Subject: {subject}
Body: {body}"""
        }]
    )
    return response.content[0].text


def categorize_emails(emails):
    """Categorize a list of emails using Claude."""
    categorized = []

    for email_data in emails:
        account = email_data.get('account', 'Unknown')
        print(f"Analyzing [{account}]: {email_data['subject'][:50]}...")

        analysis = review_email(
            subject=email_data['subject'],
            body=email_data['body'],
            sender=email_data['sender'],
            account=account
        )

        categorized.append({
            'email': email_data,
            'analysis': analysis
        })

    return categorized


def main():
    """Main function to retrieve and categorize emails from all accounts."""

    # Fetch emails from all accounts
    all_emails = fetch_all_emails(max_per_account=5)

    if not all_emails:
        print("No emails found from any account.")
        return

    # Categorize with Claude
    print("🤖 Categorizing emails with Claude...\n")
    categorized = categorize_emails(all_emails)

    # Display results
    print("\n" + "="*80)
    print("EMAIL CATEGORIZATION RESULTS - ALL ACCOUNTS")
    print("="*80)

    for item in categorized:
        print(f"\n[{item['email']['account']}] {item['email']['subject']}")
        print(f"From: {item['email']['sender']}")
        print(f"Analysis:\n{item['analysis']}")
        print("-"*80)


if __name__ == "__main__":
    main()
