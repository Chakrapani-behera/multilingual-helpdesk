# Multilingual AI Helpdesk

An AI-powered helpdesk application that classifies and routes customer support tickets written in English, Hindi, and Bangla. It helps support teams manage tickets, track conversations, generate AI-assisted replies, and monitor support performance through reports.

## Features

### 1. Multilingual Ticket Classification

- Supports English, Hindi, and Bangla.
- Detects language and writing script.
- Predicts ticket category and urgency.
- Provides classification confidence scores.
- Supports romanized language input, including Hinglish and Banglish.

### 2. Automatic Ticket Routing

- Routes tickets to appropriate support queues based on classification results.
- Supports configurable routing rules.
- Allows agents to manually update ticket assignments.
- Records routing changes and agent feedback.
- Supports triage handling for uncertain classifications through configured routing rules.

### 3. Ticket and Conversation Management

- Create and track customer support tickets.
- View ticket details and conversation history.
- Add internal notes for agents.
- Update ticket status and manage assignments.
- Track ticket response and resolution times.

### 4. AI-Assisted Agent Workspace

- Generates AI-assisted reply drafts.
- Allows agents to review and edit replies before sending.
- Supports customer conversations and internal notes.
- Provides ticket management tools for support agents.

### 5. Reports and Analytics

- Ticket volume reports grouped by language and category.
- Routing accuracy displayed using agent feedback and accuracy percentages.
- Average first-response and resolution times.
- Per-language classification accuracy displayed in the reports dashboard.
- Detailed classification evaluation on the synthetic ticket dataset, including:
  - Accuracy
  - Precision
  - Recall
  - F1-score
  - Confusion matrices
  - Exact-match accuracy
  - Per-language classification performance

Detailed evaluation results are printed through backend evaluation scripts.

### 6. Administration and Security

- Role-based access for administrators and agents.
- Configurable routing rules.
- AI model and endpoint settings.
- Support for Groq, OpenRouter, and NVIDIA NIM model providers.
- AI provider connection testing.
- JWT-based authentication.
- HTTP-only authentication cookies.
- Password hashing using Argon2.
- Encryption of stored model API keys.
- API rate limiting.
- Application logging.

## Technology Stack

### Backend

- Python
- FastAPI
- SQLAlchemy
- SQLite (local Docker development)
- PostgreSQL (hosted database)
- Neon PostgreSQL
- OpenAI-compatible model API integration
- Groq, OpenRouter, and NVIDIA NIM provider configuration
- PyJWT
- Cryptography
- SlowAPI

### Frontend

- Next.js
- React
- TypeScript
- Tailwind CSS

### Deployment and Infrastructure

- Docker
- Docker Compose
- PostgreSQL database support

## Project Structure

```text
multilingual-helpdesk/
├── backend/
│   ├── app/
│   │   ├── database/
│   │   │   ├── create_admin.py
│   │   │   ├── seed_routing_rules.py
│   │   │   └── import_dataset.py
│   │   ├── evaluation/
│   │   ├── routers/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── config.py
│   │   ├── logging_config.py
│   │   └── main.py
│   ├── data/
│   │   └── synthetic_tickets_600.csv
│   ├── tests/
│   ├── requirements.txt
│   ├── .env.example
│   └── Dockerfile
├── frontend/
│   ├── app/
│   ├── components/
│   ├── lib/
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── README.md
├── CHANGELOG.md
└── .gitignore
```

## Prerequisites

Install the following before running the project:

- Git
- Docker
- Docker Compose
- Python 3 (for running tests outside Docker)

An AI provider API key is required for AI-powered classification and reply generation. You can configure a supported provider from the administrator Model Settings page.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Chakrapani-behera/multilingual-helpdesk.git
cd multilingual-helpdesk
```

### 2. Configure Environment Variables

Create the backend environment file:

```bash
cp backend/.env.example backend/.env
```

Open `backend/.env` and configure the required environment variables.

Example configuration:

```env
# AI Configuration (optional fallback configuration)
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=your_supported_groq_model

# Security
SETTINGS_ENCRYPTION_KEY=your_fernet_encryption_key

# Database
DATABASE_URL=sqlite:///./helpdesk.db

# Cookie Configuration
COOKIE_SECURE=false

# Frontend URL
FRONTEND_URL=http://localhost:3000

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/backend.log
```

Generate a Fernet encryption key:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Use the generated value for `SETTINGS_ENCRYPTION_KEY`.

**Important security notes:**

- Keep your encryption key secure.
- Keep the encryption key unchanged after configuring model API keys. Changing it without re-encrypting stored keys will make previously encrypted keys unreadable.
- Never commit `.env` files or actual API keys to version control.
- Use separate credentials for development and production.

### 3. Build and Start the Application

From the project root, run:

```bash
sudo docker compose build
sudo docker compose up -d
```

Check the running containers:

```bash
sudo docker compose ps
```

View backend logs:

```bash
sudo docker compose logs -f backend
```

Docker Compose configures the local backend to use SQLite inside the container.

### 4. Access the Application

Once the containers are running:

| Component | URL |
|---|---|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| API Documentation | http://localhost:8000/docs |
| Health Check | http://localhost:8000/health |

Log in using an administrator or agent account configured for the application.

### 5. Create the Initial Administrator

After the backend container is running, open a second terminal at the project root and run:

```bash
sudo docker compose exec backend python -m app.database.create_admin
```

Follow the prompts to enter the administrator name, email address, and password. Use a strong password and do not share it.

Run this command when initializing a new database. Do not create duplicate administrator accounts unnecessarily.

### 6. Seed the Default Routing Rules

Run the routing-rule seed module:

```bash
sudo docker compose exec backend python -m app.database.seed_routing_rules
```

This initializes the default routing rules used by the ticket-routing workflow. Run it when setting up a new database. If you are unsure whether the seed operation is safe to repeat, check the existing database before running it again.

### 7. Import the Synthetic Dataset (Optional)

To load the synthetic evaluation tickets into the application database, run:

```bash
sudo docker compose exec backend python -m app.database.import_dataset
```

The import script reads `data/synthetic_tickets_600.csv` from the backend container's working directory and imports the synthetic tickets, their initial customer messages, and ticket creation events.

The script checks whether each ticket number already exists. Existing tickets are skipped to avoid importing the same ticket twice.

This step is optional and is intended for testing and classification evaluation. It is not required to create the administrator account or start the helpdesk. Run it after the database and required queues have been initialized.

### 8. Configure the AI Model

Log in using the administrator account:

1. Open the Model Settings page.
2. Select a provider: Groq, OpenRouter, or NVIDIA NIM.
3. Enter the exact model identifier supported by that provider.
4. Enter the provider API key.
5. Set the base URL if a custom endpoint is required. The application provides defaults for supported providers.
6. Save the settings.
7. Use **Test Connection** to verify the configuration.

The application uses an OpenAI-compatible client for the supported providers. Stored model API keys are encrypted before being saved in the database. Never commit API keys to the repository or include them in the release ZIP.

Provider access, model availability, rate limits, and pricing depend on the provider and the selected model. Review the provider's current terms before use.

## Dataset and Evaluation

The project includes a synthetic dataset containing 600 multilingual support tickets:

```text
backend/data/synthetic_tickets_600.csv
```

The dataset contains labeled support examples used for classification evaluation.

### Run Classification

To process pending synthetic tickets using the configured AI model:

```bash
sudo docker compose exec backend python -m app.evaluation.evaluate_classifier
```

The classifier processes tickets in batches and stores the predicted language, script, category, urgency, and confidence information.

The number of tickets processed per run is limited to avoid excessive API requests.

### Run Classification Metrics

To evaluate completed classifications:

```bash
sudo docker compose exec backend python -m app.evaluation.evaluate_metrics
```

The evaluation script prints:

- Accuracy
- Precision
- Recall
- F1-score
- Confusion matrices
- Exact-match accuracy
- Per-language classification performance
- Routing accuracy based on available agent feedback

Metrics are calculated using completed classifications with available ground-truth labels.

## Running Tests

The backend test suite covers:

- Authentication
- Authorization
- Ticket classification
- Language detection
- Ticket routing
- Reports
- SLA functionality
- Rate limiting

To run tests locally:

```bash
cd backend
pip install -r requirements.txt
pip install pytest httpx
python -m pytest -v
```

## Database Configuration and Persistence

The application supports SQLite for local development and PostgreSQL for hosted database deployments.

### Local Docker Database

Docker Compose uses a named volume to persist the SQLite database.

The database is stored inside the backend container at:

```text
/data/helpdesk.db
```

The named Docker volume keeps database records available when containers are recreated.

To stop the application:

```bash
sudo docker compose down
```

The database volume is preserved.

**Warning:** The following command also deletes the database volume and its stored data:

```bash
sudo docker compose down -v
```

Use it only when you intentionally want to remove the local database.

### PostgreSQL Database

For hosted deployments, configure the `DATABASE_URL` environment variable with your PostgreSQL connection string.

The application supports PostgreSQL through SQLAlchemy and the PostgreSQL database driver.

For production deployment, keep database credentials in the hosting platform's environment variables rather than committing them to the repository.

## Logging

The backend uses Python logging to record application events and errors.

Logs can be viewed through Docker:

```bash
sudo docker compose logs -f backend
```

Log level and log file settings can be configured through environment variables.

## Troubleshooting

### Backend container is not starting

Check the backend logs:

```bash
sudo docker compose logs backend
```

Verify that the required environment variables are configured correctly.

### Frontend cannot connect to the backend

Check that both containers are running:

```bash
sudo docker compose ps
```

Verify the frontend API configuration and backend URL.

### AI requests are failing

Check the following:

- The selected provider API key is valid.
- The configured model identifier is supported by that provider.
- The provider's API quota and rate limits have not been exceeded.
- The configured base URL is correct.
- Backend logs do not show authentication or connection errors.

### Dataset import fails

Check that:

- The CSV file exists at `backend/data/synthetic_tickets_600.csv` in the project.
- The backend container can access the file at `data/synthetic_tickets_600.csv` relative to its working directory.
- The required support queues have been initialized before importing tickets.
- The CSV columns match the fields expected by the import script.

### Database records are missing

Check that the Docker named volume is present and that the application is using the expected database URL.

Avoid running `docker compose down -v` unless you intend to delete the database volume.

## Current Limitations

- The application supports English, Hindi, and Bangla; other languages are not included.
- AI-powered classification and reply generation require a valid API key for a supported model provider. Provider availability and usage limits may vary.
- Classification performance depends on the selected model, evaluation data, and available API quota.
- The included 600-ticket dataset is synthetic and does not represent real customer support traffic.
- Customer login and account-based authentication have not been implemented. The customer **My Tickets** functionality stores ticket information in the browser's `localStorage`. Saved tickets are therefore available only in the same browser on the same device. They will not automatically appear in another browser or on another device.
- Real email-server integration is not included.
- Voice-based support is not included.
- Customer ticket history is not synchronized across devices. Account-based customer history and server-side synchronization are possible future improvements.

## Future Improvements

- Support for additional languages.
- Improved urgency classification.
- More comprehensive classification evaluation.
- Integration with real email support systems.
- Additional analytics and reporting features.
- Customer authentication and server-side ticket history synchronization.

## Security Notes

- Do not commit environment files or API keys.
- Use strong, unique authentication secrets.
- Keep the settings encryption key secure and persistent.
- Enable secure cookies when deploying behind HTTPS.
- Use appropriate access permissions for administrator and agent accounts.
- Keep database connection strings and production credentials outside source control.

## License

This project was developed as a multilingual AI helpdesk assessment project.
