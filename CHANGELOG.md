# Changelog

All notable changes to the Multilingual AI Helpdesk project are documented here.

## [1.0.0] - 2026-12-30

### Added

- Multilingual ticket classification for English, Hindi, and Bangla.
- Language and writing-script detection.
- Support for romanized Hinglish and Banglish inputs.
- Ticket category and urgency prediction with confidence scores.
- Automatic ticket routing based on configurable routing rules.
- Low-confidence ticket handling and triage support.
- Agent workspace for managing customer support tickets.
- Customer ticket creation and tracking.
- Ticket conversation history and internal notes.
- Ticket assignment and status management.
- SLA tracking for support tickets.
- AI-assisted reply generation with editable drafts.
- Reports for ticket volume, language distribution, and categories.
- Routing accuracy and response-time reporting.
- Per-language classification evaluation.
- Classification metrics, including accuracy, precision, recall, F1-score, confusion matrices, and exact-match accuracy.
- Role-based authentication and authorization.
- JWT-based authentication with HTTP-only cookies.
- Password hashing using Argon2.
- Encryption for stored model API keys.
- Rate limiting for public ticket submission.
- Backend application logging.
- Synthetic dataset containing 600 multilingual support tickets.
- Backend automated tests for authentication, authorization, classification, language detection, routing, reports, SLA, and rate limiting.
- Docker and Docker Compose configuration for local installation.
- SQLite support for local development and PostgreSQL support for hosted deployments.

### Security

- Added environment-based configuration for sensitive credentials.
- Added encrypted storage for model API keys.
- Added role-based access controls.
- Added request rate limiting.
- Added secure authentication cookie configuration.

### Documentation

- Added project installation and configuration instructions.
- Documented Docker-based setup and application usage.
- Added dataset evaluation instructions.
- Added testing and troubleshooting instructions.
- Documented database persistence and security considerations.

### Known Limitations

- Supports English, Hindi, and Bangla only.
- AI-powered features require a valid supported model provider API key.
- Classification performance depends on the configured model and dataset.
- Real email-server integration is not included.
- Voice-based ticket submission is not included.