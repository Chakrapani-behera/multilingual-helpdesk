# Multilingual AI Helpdesk

An AI-powered helpdesk application that classifies and routes customer support tickets written in English, Hindi, and Bangla. It helps support teams manage tickets, track conversations, generate AI-assisted replies, and monitor support performance through reports.

## Features

### 1. Multilingual Ticket Classification
- Supports English, Hindi, and Bangla.
- Detects language and writing script.
- Predicts ticket category and urgency.
- Provides classification confidence scores.
- Supports romanized language input, such as Hinglish and Banglish.

### 2. Automatic Ticket Routing
- Routes tickets to appropriate support queues based on classification results.
- Supports configurable routing rules.
- Allows agents to manually update ticket assignments.
- Records routing changes and agent feedback.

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
- Detailed classification evaluation on the synthetic ticket dataset, including accuracy, precision, recall, F1-score, confusion matrices, exact-match accuracy, and per-language performance, printed through a backend evaluation script.

### 6. Administration and Security
- Role-based access for administrators and agents.
- Configurable routing rules.
- AI model and endpoint settings.
- JWT-based authentication.
- HTTP-only authentication cookies.
- Password hashing using Argon2.
- Encryption of stored model API keys.
- API rate limiting and application logging.

## Technology Stack

### Backend
- Python
- FastAPI
- SQLAlchemy
- SQLite
- Groq API
- PyJWT
- Cryptography
- SlowAPI

### Frontend
- Next.js
- React
- TypeScript
- Tailwind CSS

### Deployment
- Docker
- Docker Compose

## Project Structure

```text
multilingual-helpdesk/
├── backend/
│   ├── app/
│   │   ├── database/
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
└── .gitignore
```
## Prerequisites

Install the following before running the project:

- Docker
- Docker Compose
- Git

A Groq API key is required for AI-powered classification and reply generation.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd multilingual-helpdesk
```

### 2. Configure Environment Variables

Create the backend environment file:

```bash
cp backend/.env.example backend/.env
```

Open `backend/.env` and configure the required environment variables.

Important settings include:

```env
# Groq AI Configuration
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=your_supported_groq_model

# JWT Authentication
JWT_SECRET_KEY=your_secure_random_secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7

# Encryption
SETTINGS_ENCRYPTION_KEY=your_fernet_key

# Cookie Security
COOKIE_SECURE=false

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/backend.log
```

Generate a Fernet encryption key using:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Use the generated value for `SETTINGS_ENCRYPTION_KEY`.

**Important:** Keep the encryption key unchanged after configuring model API keys. Changing it without re-encrypting stored keys will make previously encrypted keys unreadable.

Never commit `.env` files or actual API keys to version control.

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

### 4. Access the Application

Once the containers are running:

| Component | URL |
|---|---|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| API Documentation | http://localhost:8000/docs |
| Health Check | http://localhost:8000/health |

Log in using an account configured for the application.

### 5. Configure the AI Model

After logging in with an administrator account:

1. Open the Model Settings page.
2. Select the supported provider and model.
3. Enter your API key.
4. Save the settings.
5. Use the Test Connection option to verify the configuration.

The API key is encrypted before being stored in the database.

## Dataset and Evaluation

The project includes a synthetic dataset containing 600 multilingual support tickets:

```text
backend/data/synthetic_tickets_600.csv
```

The dataset is used to evaluate ticket classification and routing-related performance.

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

For local testing, install the backend dependencies and the required test packages:

```bash
cd backend
pip install -r requirements.txt
pip install pytest httpx
python -m pytest -v
```

## Database Persistence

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

## Logging

The backend uses Python logging to record application events and errors.

Logs can be viewed through Docker:

```bash
sudo docker compose logs -f backend
```

Log level and log file settings can be configured through environment variables.

## Current Limitations

- The application supports English, Hindi, and Bangla.
- AI-powered features require a valid model provider API key.
- Classification performance depends on the model, dataset, and available API quota.
- The included dataset is synthetic and does not represent real customer support traffic.
- Real email-server integration and voice-based support are not included in the current implementation.

## Future Improvements

- Support for additional languages.
- Improved urgency classification.
- More comprehensive classification evaluation.
- Integration with real email support systems.
- Additional analytics and reporting features.

## Security Notes

- Do not commit environment files or API keys.
- Use strong, unique JWT secrets.
- Keep the settings encryption key secure and persistent.
- Enable secure cookies when deploying behind HTTPS.
- Use appropriate access permissions for administrator and agent accounts.

## License

This project was developed as a multilingual AI helpdesk assessment project.