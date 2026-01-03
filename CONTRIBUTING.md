# Contributing to Multi-Account Email Agent

Thank you for your interest in contributing! This document provides guidelines for contributing to this project.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/YOUR-USERNAME/review-and-assess-emai-accounts.git`
3. Create a branch: `git checkout -b feature/your-feature-name`
4. Make your changes
5. Test thoroughly
6. Submit a pull request

## Development Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set up .env file (see .env.example)
cp .env.example .env
# Edit .env with your credentials for testing
```

## Code Style

- Follow PEP 8 style guidelines
- Use type hints where appropriate
- Write clear, descriptive docstrings
- Keep functions focused and modular
- Add comments for complex logic

## Testing

Before submitting a PR:

1. Test with multiple email accounts
2. Verify error handling works correctly
3. Check that sensitive data isn't logged
4. Ensure `.env` and credentials aren't committed

## Areas for Contribution

### High Priority

- [ ] Microsoft Graph API support for Hotmail/Outlook
- [ ] Email sending functionality (via SMTP or APIs)
- [ ] Automated testing suite
- [ ] Better HTML email parsing

### Medium Priority

- [ ] Support for more email providers
- [ ] Email threading/conversation support
- [ ] Automatic archiving/labeling
- [ ] Export analysis to CSV/JSON
- [ ] Scheduled automated runs

### Nice to Have

- [ ] Web interface
- [ ] Mobile app
- [ ] Browser extension
- [ ] Email templates for common responses
- [ ] Multi-language support

## Pull Request Process

1. Update README.md with details of changes if needed
2. Update documentation for new features
3. Ensure your code follows the style guidelines
4. Test with at least 2 different email providers
5. The PR will be merged once reviewed and approved

## Security

- Never commit credentials or API keys
- Don't log sensitive email content
- Use environment variables for all secrets
- Follow OAuth best practices
- Report security vulnerabilities privately

## Questions?

Open an issue for:
- Bug reports
- Feature requests
- Questions about implementation
- Documentation improvements

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
