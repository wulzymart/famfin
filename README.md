# FamFin — Family Finance Manager

Self-hosted, local-only family finance management for Nigerian households.
Track income/expenses in NGN, manage grocery lists, scan receipts with AI,
and chat with a Telegram bot — all running on your own hardware.

## Features

- **Dashboard**: Income/expense summaries, spending charts, budget progress
- **Transactions**: Add, edit, filter, and categorize income and expenses
- **Receipt OCR**: Snap receipts via Telegram, AI extracts items and amounts
- **Grocery Lists**: Track shopping lists with price history across stores
- **Budgets**: Set category budgets with progress tracking and alerts
- **Telegram Bot**: Conversational expense entry, receipt scanning, queries
- **AI-Powered**: Provider-agnostic AI (OpenRouter default, Ollama fallback)

## Architecture

```
Telegram Bot ──┐
               ▼
          FastAPI Backend ◀── SQLite (encrypted)
               ▲
  React Frontend ─┘
```

- **Backend**: Python FastAPI with SQLAlchemy ORM, JWT auth, provider-agnostic AI layer
- **Frontend**: React + TypeScript + Vite, Tailwind CSS, Recharts
- **Database**: SQLite with WAL mode, SQLCipher encryption
- **AI**: OpenRouter (default) or local Ollama fallback
- **Deployment**: Docker Compose, 5 services, single machine

## Quick Start

### Prerequisites

- Docker >= 24.0 and Docker Compose >= 2.20
- 4GB RAM minimum (8GB recommended)
- 10GB disk space minimum

### Setup

```bash
# Clone the repository
git clone <repo-url> && cd famfin

# Copy and edit environment variables
cp .env.example .env
# Edit .env with your AI provider credentials

# Start all services
docker compose up -d

# Access the application
# Dashboard:  http://localhost:3000
# API docs:   http://localhost:8000/docs
# Ollama:     http://localhost:11434
```

### Environment Variables

Copy `.env.example` to `.env` and configure:

| Variable | Required | Description |
|----------|----------|-------------|
| `AI_PROVIDER` | Yes | AI provider: `openrouter`, `ollama`, `anthropic`, `openai`, `google` |
| `AI_API_KEY` | Yes | API key for the selected provider |
| `AI_MODEL` | Yes | Default model for all AI tasks |
| `AI_CHAT_MODEL` | No | Override model for conversational queries |
| `AI_VISION_MODEL` | No | Override model for receipt OCR |
| `AI_PARSER_MODEL` | No | Override model for NLP text parsing |
| `AI_SAVINGS_MODEL` | No | Override model for savings advice |
| `OLLAMA_BASE_URL` | No | Ollama server URL (default: `http://ollama:11434`) |
| `SECRET_KEY` | Yes | Application secret key |
| `JWT_SECRET` | Yes | JWT signing secret |
| `TELEGRAM_BOT_TOKEN` | No | Telegram bot token |
| `ENCRYPTION_KEY` | No | Database encryption key |

## Development

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

### Running Tests

```bash
# Backend
cd backend && pytest -v

# Frontend
cd frontend && npm test
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.11, FastAPI, SQLAlchemy 2.0 |
| Frontend | React 18, TypeScript 5.3, Vite 5, Tailwind CSS 3.4 |
| Database | SQLite (WAL), SQLCipher |
| AI | Provider-agnostic (OpenRouter, Ollama, Anthropic, OpenAI, Google) |
| Bot | python-telegram-bot 21+ |
| Charts | Recharts 2 |
| Deployment | Docker Compose |

## Security

- JWT authentication with 30-minute expiration
- Bcrypt password hashing (12+ rounds)
- SQLite encryption via SQLCipher (AES-256)
- All data stored locally — zero cloud transmission
- No analytics, telemetry, or external tracking

## License

Private — All rights reserved.
