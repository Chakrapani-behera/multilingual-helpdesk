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
- Configurable AI model providers: Groq, OpenRouter, and NVIDIA NIM.
- Model configuration interface for selecting a provider and configuring its API key and model.
- AI provider connection testing.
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
- Kept AI provider API keys configurable through the application instead of hardcoding them in source code.

### Documentation

- Added project installation and configuration instructions.
- Documented Docker-based setup and application usage.
- Added instructions for initial administrator creation and routing rule initialization.
- Added instructions for configuring supported AI model providers.
- Added dataset evaluation instructions.
- Added testing and troubleshooting instructions.
- Documented database persistence and security considerations.
- Documented customer ticket tracking limitations.

### Known Limitations

- Supports English, Hindi, and Bangla only, including romanized Hinglish and Banglish.
- AI-powered features require a valid API key from a supported model provider.
- Classification performance depends on the configured model and dataset.
- Customer ticket tracking currently uses browser localStorage rather than customer account authentication. Saved tickets are browser- and device-specific.
- Real email-server integration is not included.
- Voice-based ticket submission is not included.