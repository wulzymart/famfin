# System Architecture: FamFin — Family Finance Manager

## Architecture Overview
FamFin is a self-hosted, local-only three-tier web application. The backend
(FastAPI) serves a REST API and hosts a Telegram bot. The frontend (React SPA)
consumes the API for the dashboard. All AI runs locally via Ollama. All data
lives in a single SQLite database on local disk. Everything runs via Docker
Compose on a single machine.

## System Diagram
```
┌──────────────────────────────────────────────────────────────────────┐
│                        FAMFIN SYSTEM                                 │
│                   Self-Hosted · Local-Only · NGN                     │
└──────────────────────────────────────────────────────────────────────┘

┌──────────┐     ┌──────────────┐     ┌──────────────────────────────┐
│ Telegram │────▶│  Telegram    │────▶│                              │
│   Bot    │◀────│  Bot Handler │     │                              │
│(Receipt/ │     │  (Python)    │     │                              │
│  Text)   │     └──────┬───────┘     │                              │
└──────────┘            │             │                              │
                        │             │                              │
                        ▼             │                              │
               ┌────────────────┐     │                              │
               │  FastAPI       │     │                              │
               │  Backend       │     │                              │
               │  (Python)      │     │                              │
               │                │     │                              │
               │ ┌────────────┐ │     │                              │
               │ │ Auth Layer │ │     │                              │
               │ │ JWT +      │ │     │                              │
               │ │ API Keys   │ │     │                              │
               │ └────────────┘ │     │                              │
               │ ┌────────────┐ │     │                              │
               │ │ REST API   │ │     │                              │
               │ │ Endpoints  │ │     │                              │
               │ └────────────┘ │     │                              │
               │ ┌────────────┐ │     │                              │
               │ │ Business   │ │     │                              │
               │ │ Logic      │ │     │                              │
               │ └────────────┘ │     │                              │
               └───────┬────────┘     │                              │
                       │              │                              │
          ┌────────────┼──────────────┤                              │
          │            │              │                              │
          ▼            ▼              ▼                              │
   ┌────────────┐ ┌─────────┐ ┌──────────────┐                      │
   │  SQLite    │ │  Local  │ │   Ollama     │                      │
   │  Database  │ │  File   │ │   (Local AI) │                      │
   │            │ │  Store  │ │              │                      │
   │ • users    │ │         │ │ • llama3.2   │                      │
   │ • trans    │ │ • /data │ │   (chat/NLP) │                      │
   │ • receipts │ │   /receipts              │ • llava     │                      │
   │ • grocery  │ │         │ │   (vision)   │                      │
   │ • budgets  │ │         │ │              │                      │
   └────────────┘ └─────────┘ └──────────────┘                      │
                                                                      │
┌──────────┐     ┌──────────────────────────────────────────────────┐│
│  React   │────▶│  Frontend (React + TypeScript + Vite)           ││
│  Browser │◀────│  • Dashboard (charts)                            ││
│          │     │  • Transaction management                        ││
│          │     │  • Grocery lists                                 ││
│          │     │  • Budget views                                  ││
│          │     │  • Receipt gallery                               ││
└──────────┘     └──────────────────────────────────────────────────┘│
```

## Component Breakdown

### Backend (Python FastAPI)
```
famfin-backend/
├── app/
│   ├── main.py                 # FastAPI app entry point
│   ├── config.py               # Configuration (env vars, paths)
│   ├── database.py             # SQLite connection & session management
│   ├── models/                 # SQLAlchemy ORM models (9 tables)
│   ├── schemas/                # Pydantic request/response schemas
│   ├── routers/                # API route handlers (8 routers)
│   ├── services/               # Business logic (8 services)
│   ├── ai/                     # AI/ML integration layer (provider-agnostic)
│   │   ├── provider_factory.py  # Provider selection + config from .env
│   │   ├── providers/           # Provider implementations
│   │   │   ├── base.py          # Abstract base provider
│   │   │   ├── openrouter.py    # OpenRouter (default)
│   │   │   ├── ollama.py        # Local Ollama
│   │   │   ├── anthropic.py     # Anthropic native
│   │   │   ├── openai.py        # OpenAI native
│   │   │   └── google.py        # Google Gemini
│   │   ├── ocr_processor.py     # Receipt OCR (uses configured vision model)
│   │   ├── categorizer.py       # Expense categorization
│   │   ├── nlp_parser.py        # Natural language text parsing
│   │   ├── chat_engine.py       # Conversational AI
│   │   └── prompts.py           # System prompts for all AI tasks
│   ├── telegram/               # Telegram bot integration
│   │   ├── bot.py              # Bot initialization
│   │   ├── handlers.py         # Message/photo handlers
│   │   ├── webhook.py          # Webhook setup
│   │   └── keyboards.py        # Inline keyboards
│   └── utils/
│       ├── security.py         # Password hashing, JWT
│       └── file_storage.py     # Local file management
├── tests/
├── Dockerfile
└── requirements.txt
```

### Frontend (React + TypeScript + Vite)
```
famfin-frontend/
├── src/
│   ├── api/                    # API client layer
│   ├── components/
│   │   ├── Dashboard/          # Charts, summary cards, savings widget
│   │   ├── Transactions/       # List, form, filter
│   │   ├── Receipts/           # Gallery, detail, upload
│   │   ├── Grocery/            # Lists, price tracker, price chart
│   │   ├── Budgets/            # List, form
│   │   └── common/             # Shared UI components
│   ├── hooks/                  # Custom React hooks
│   ├── context/                # Auth and app context
│   ├── types/                  # TypeScript type definitions
│   ├── utils/                  # NGN formatting, dates, chart helpers
│   └── styles/                 # Tailwind CSS
├── Dockerfile
├── package.json
└── vite.config.ts
```

### AI Layer (Provider-Agnostic)
The AI layer is fully provider-agnostic. Provider, model, and API keys are
configured via .env file. Supports multiple providers simultaneously with
per-task model overrides.

**Default provider**: OpenRouter (configured via AI_API_KEY)

**Supported providers**:
- **openrouter** (default): OpenRouter API, access to 100+ models
- **ollama**: Local Ollama server (llama3.2, llava, etc.)
- **anthropic**: Anthropic native API (Claude models)
- **openai**: OpenAI native API (GPT models)
- **google**: Google Gemini API
- **custom**: Any OpenAI-compatible endpoint

**Per-task model override** (optional):
- AI_CHAT_MODEL: Model for conversational queries
- AI_VISION_MODEL: Model for receipt OCR
- AI_PARSER_MODEL: Model for NLP text parsing
- AI_SAVINGS_MODEL: Model for savings advice

**Configuration (.env)**:
```
AI_PROVIDER=openrouter
AI_API_KEY=sk-or-...
AI_MODEL=openrouter/meta-llama/llama-3.1-8b-instruct:free
AI_CHAT_MODEL=openrouter/meta-llama/llama-3.1-8b-instruct:free
AI_VISION_MODEL=openrouter/llava:v1.6-mistral-7b
AI_PARSER_MODEL=openrouter/meta-llama/llama-3.1-8b-instruct:free
AI_SAVINGS_MODEL=openrouter/anthropic/claude-3.5-sonnet
OLLAMA_BASE_URL=http://localhost:11434
```

**Provider implementations**:
- Each provider implements a common interface (chat, vision, streaming)
- Provider factory selects the right implementation based on AI_PROVIDER
- Easy to add new providers by implementing the base interface
- All providers use the same prompt templates (prompts.py)

### Telegram Bot
- Library: python-telegram-bot v21+ (async)
- Handlers: /start, /help, /balance, /spent, /grocery, /budget, /summary
- Photo messages: Receipt OCR pipeline
- Text messages: NLP parse -> transaction
- Scheduled jobs: Daily reminder (8PM), Weekly summary (Mon 9AM), Monthly report (1st)
- Auth: Telegram user ID mapped to FamFin user account

### Database (SQLite with WAL mode)
- File: /data/famfin.db
- 9 tables: users, categories, transactions, receipts, receipt_items,
  grocery_lists, grocery_items, price_history, budgets, reminders
- 2 views: v_monthly_summary, v_budget_status
- Indexes optimized for time-range queries
- Optional SQLCipher encryption

## Data Flows

### Receipt Upload -> OCR -> Storage
1. User sends receipt photo to Telegram bot
2. Bot downloads image -> saves to /data/receipts/{user_id}/{date}_{uuid}.jpg
3. Backend receives webhook, triggers OCR pipeline
4. Ollama llava extracts: store_name, date, items[], subtotal, tax, total
5. Ollama llama3.2 categorizes each item
6. Data saved: receipts -> receipt_items -> transactions -> price_history
7. Confirmation sent to user via Telegram

### Telegram Text Entry -> Storage
1. User sends "Spent 5000 on food at buka today"
2. Ollama llama3.2 parses: {amount, description, category_hint, date, type}
3. Category resolved against user's categories
4. Transaction saved to database
5. Confirmation sent to user

### Dashboard Query -> Charts
1. User opens dashboard, selects period (daily/weekly/monthly/yearly)
2. FastAPI queries SQLite with aggregated SQL
3. JSON response: summary, categories[], trends[], savings_suggestions[]
4. React renders: SummaryCards, SpendingChart, CategoryBreakdown, TrendChart, SavingsWidget

## API Endpoints (50+)
BASE: http://localhost:8000/api

Auth: register, login, refresh, me, telegram/link
Transactions: CRUD + summary
Categories: CRUD + stats
Receipts: upload, get, update, delete, reprocess, image
Grocery: CRUD lists, CRUD items, purchase, price-history
Budgets: CRUD + status
Reminders: CRUD + test
Dashboard: summary, categories, trends, savings-suggestions, recent
AI: parse, categorize, chat, savings-advice
Telegram: webhook, set-webhook

## Docker Compose Services
1. **backend** (FastAPI + Telegram bot) — port 8000
2. **frontend** (React + Nginx) — port 3000
3. **ollama** (Local AI) — port 11434
4. **ollama-pull** (Model downloader) — init container
5. **backup** (Daily DB backup) — cron container

## Security
- JWT authentication with bcrypt password hashing
- Session timeout: 30 minutes
- SQLite encryption via SQLCipher (AES-256)
- Full-disk encryption recommended (LUKS)
- No external API calls (all AI local)
- Firewall enabled, no unnecessary services
- Daily encrypted backups

## Deployment
- Single machine, Docker Compose
- Minimum: 4GB RAM, 2 CPU cores, 10GB disk
- Recommended: 8GB RAM, 4 CPU cores, 20GB disk
- Setup: `docker compose up -d`
- Access: http://localhost:3000 (dashboard), http://localhost:8000/docs (API docs)
