#!/bin/bash
# Script to run the email review tool with proper environment

cd "$(dirname "$0")"
source venv/bin/activate
python "Review and assess emails.py"
