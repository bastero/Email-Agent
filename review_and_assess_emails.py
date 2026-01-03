import anthropic
import os
import json
import base64
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Gmail API scope - modify as needed
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

client = anthropic.Anthropic()  # Uses ANTHROPIC_API_KEY env var

def get_gmail_service():
    """Authenticate and return Gmail API service."""
    creds = None

    # Token file stores the user's access and refresh tokens
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)

    # If no valid credentials, let user log in
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            # You need to download credentials.json from Google Cloud Console
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)

        # Save credentials for next run
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    return build('gmail', 'v1', credentials=creds)

def get_email_body(payload):
    """Extract email body from message payload."""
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

def retrieve_emails(service, max_results=10, query=''):
    """Retrieve emails from Gmail."""
    try:
        results = service.users().messages().list(
            userId='me',
            maxResults=max_results,
            q=query
        ).execute()

        messages = results.get('messages', [])
        emails = []

        for msg in messages:
            # Get full message details
            message = service.users().messages().get(
                userId='me',
                id=msg['id'],
                format='full'
            ).execute()

            headers = message['payload']['headers']
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
            sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')

            body = get_email_body(message['payload'])

            emails.append({
                'id': msg['id'],
                'subject': subject,
                'sender': sender,
                'body': body[:1000]  # Limit body to first 1000 chars
            })

        return emails

    except HttpError as error:
        print(f'An error occurred: {error}')
        return []

def review_email(subject: str, body: str, sender: str) -> dict:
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
        print(f"\nAnalyzing: {email_data['subject'][:50]}...")

        analysis = review_email(
            subject=email_data['subject'],
            body=email_data['body'],
            sender=email_data['sender']
        )

        categorized.append({
            'email': email_data,
            'analysis': analysis
        })

    return categorized

def main():
    """Main function to retrieve and categorize emails."""
    print("Connecting to Gmail...")
    service = get_gmail_service()

    print("Retrieving emails...")
    emails = retrieve_emails(service, max_results=10, query='')

    print(f"Found {len(emails)} emails")

    if emails:
        print("\nCategorizing emails with Claude...")
        categorized = categorize_emails(emails)

        # Display results
        print("\n" + "="*80)
        print("EMAIL CATEGORIZATION RESULTS")
        print("="*80)

        for item in categorized:
            print(f"\nSubject: {item['email']['subject']}")
            print(f"From: {item['email']['sender']}")
            print(f"Analysis:\n{item['analysis']}")
            print("-"*80)
    else:
        print("No emails found.")

if __name__ == "__main__":
    main()
