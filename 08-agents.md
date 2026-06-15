# Agent Guide: FamFin — Family Finance Manager

## Read This First
Before writing any code, you MUST read these files in order:
1. `constitution.md` — Code standards and rules (COMPLIANCE IS MANDATORY)
2. `design.md` — Design system and UI patterns (for ALL frontend work)
3. `docs/architecture.md` — System architecture and data flow
4. `docs/compliance.md` — Regulatory requirements (NDPR, data privacy)

## Project Overview
FamFin is a self-hosted, local-only family finance manager for Olawole and spouse
in Lagos, Nigeria. It tracks income/expenses in NGN, uses local AI (Ollama) for
receipt OCR and categorization, manages grocery lists with price tracking, and
provides a conversational Telegram bot. A web dashboard shows financial performance.

## Tech Stack
| Layer | Technology | Notes |
|-------|-----------|-------|
| Backend | Python FastAPI | Async, auto API docs at /docs |
| Frontend | React + TypeScript + Vite | Tailwind CSS, Recharts |
| Database | SQLite (WAL mode) | Single file, SQLCipher encryption |
| AI | Provider-agnostic | OpenRouter default, Ollama fallback |
| Bot | python-telegram-bot v21+ | Async, webhook mode |
| Deployment | Docker Compose | 5 services, single machine |

## Directory Structure
```
famfin/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry
│   │   ├── config.py            # Settings from env
│   │   ├── database.py          # SQLite session
│   │   ├── models/              # SQLAlchemy models
│   │   ├── schemas/             # Pydantic schemas
│   │   ├── routers/             # API route handlers
│   │   ├── services/            # Business logic
│   │   ├── ai/                  # Ollama integration
│   │   ├── telegram/            # Bot handlers
│   │   └── utils/               # Security, file storage
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/                 # API client functions
│   │   ├── components/          # React components
│   │   ├── hooks/               # Custom hooks
│   │   ├── context/             # Auth/app context
│   │   ├── types/               # TypeScript types
│   │   ├── utils/               # Formatters, helpers
│   │   └── styles/              # Tailwind CSS
│   ├── Dockerfile
│   └── package.json
├── data/                        # Runtime data (gitignored)
│   ├── famfin.db               # SQLite database
│   ├── receipts/               # Receipt images
│   └── backups/                # Automated backups
├── docker-compose.yml
├── constitution.md              # CODING STANDARDS (READ FIRST)
├── design.md                    # DESIGN SYSTEM (READ FOR UI WORK)
└── agents.md                    # THIS FILE
```

## Key Patterns

### Backend Pattern: Router -> Service -> Model
```python
# router handles HTTP, delegates to service
@router.post("/transactions")
async def create_tx(data: TransactionCreate, db: Session = Depends(get_db)):
    return transaction_service.create(db, data)

# service handles business logic, uses models
class TransactionService:
    def create(self, db, data):
        tx = Transaction(**data.dict())
        db.add(tx)
        db.commit()
        return tx
```

### Frontend Pattern: Component -> Hook -> API
```tsx
// Component uses hook, never calls API directly
function TransactionList() {
  const { transactions, loading } = useTransactions();
  if (loading) return <Skeleton />;
  return transactions.map(t => <TransactionCard key={t.id} {...t} />);
}

// Hook calls API layer
function useTransactions() {
  const [data, setData] = useState([]);
  useEffect(() => { api.transactions.list().then(setData); }, []);
  return { transactions: data, loading: !data.length };
}
```

### AI Pattern: Service -> Provider Factory -> Provider
```python
# Service calls AI layer through provider factory
class CategorizerService:
    def categorize(self, description: str) -> Category:
        provider = provider_factory.get_provider("chat")
        result = provider.chat(
            messages=[{"role": "user", prompts.CATEGORIZE_PROMPT.format(description=description)}],
            model=os.getenv("AI_PARSER_MODEL")  # optional override
        )
        return self._resolve_category(result)

# Provider factory selects implementation based on AI_PROVIDER env var
class ProviderFactory:
    def get_provider(self, capability: str) -> BaseProvider:
        provider_name = os.getenv("AI_PROVIDER", "openrouter")
        if provider_name == "openrouter":
            return OpenRouterProvider(api_key=os.getenv("AI_API_KEY"))
        elif provider_name == "ollama":
            return OllamaProvider(base_url=os.getenv("OLLAMA_BASE_URL"))
        # ... etc
```

### Telegram Pattern: Handler -> Service -> Response
```python
# Handler receives message, delegates to service
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = await auth_service.get_user(update.effective_user.id)
    parsed = await ai_service.parse_expense(update.message.text)
    tx = await transaction_service.create(user.id, parsed)
    await update.message.reply_text(f"Recorded: ₦{tx.amount:,.2f} - {tx.category.name}")
```

## API Conventions
- Base URL: `/api`
- Authentication: Bearer JWT in Authorization header
- Response format: JSON, camelCase for frontend, snake_case for Python
- Error format: `{"error": "message", "code": "ERROR_CODE", "details": {...}}`
- Pagination: `?page=1&limit=50`, response includes `total`, `page`, `pages`
- Filtering: Query params (e.g., `?date_from=2026-06-01&date_to=2026-06-30`)

## Database Schema (Summary)
- **users**: id, username, email, password_hash, display_name, telegram_id, role
- **categories**: id, user_id (null=global), name, type (income/expense), icon, color, budget_limit
- **transactions**: id, user_id, category_id, type, amount, description, date, source, receipt_id
- **receipts**: id, user_id, image_path, store_name, receipt_date, subtotal, tax, total, status
- **receipt_items**: id, receipt_id, name, quantity, unit_price, total_price, category_id, is_grocery
- **grocery_lists**: id, user_id, name, is_active
- **grocery_items**: id, list_id, name, quantity, unit, estimated_price, actual_price, is_purchased
- **price_history**: id, item_name, store_name, price, quantity, unit, date, receipt_item_id, user_id
- **budgets**: id, user_id, category_id, name, amount, period, start_date, end_date, alert_threshold
- **reminders**: id, user_id, type, title, message, schedule, is_active, telegram_chat_id

## Environment Setup
```bash
# Clone and start
git clone <repo> && cd famfin
cp .env.example .env
# Edit .env with your AI provider credentials
docker compose up -d

# Access
# Dashboard: http://localhost:3000
# API docs:  http://localhost:8000/docs
```

### AI Provider Configuration (.env)
```bash
# Required
AI_PROVIDER=openrouter
AI_API_KEY=sk-or-...your-key-here
AI_MODEL=openrouter/meta-llama/llama-3.1-8b-instruct:free

# Optional per-task overrides
AI_CHAT_MODEL=openrouter/meta-llama/llama-3.1-8b-instruct:free
AI_VISION_MODEL=openrouter/llava:v1.6-mistral-7b
AI_PARSER_MODEL=openrouter/meta-llama/llama-3.1-8b-instruct:free
AI_SAVINGS_MODEL=openrouter/anthropic/claude-3.5-sonnet

# Ollama fallback (optional)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_CHAT_MODEL=llama3.2
OLLAMA_VISION_MODEL=llava
```

## Running Tests
```bash
# Backend
cd backend && pip install -r requirements-dev.txt && pytest -v

# Frontend
cd frontend && npm install && npm run test
```

## Compliance Notes
- ALL data stays local. No external API calls except Telegram Bot API.
- SQLite must be encrypted (SQLCipher).
- No logging of financial amounts or personal data.
- Receipt images auto-deleted after 2 years.
- 6-year retention for financial records.
- Consent acknowledgment required on first use.

## Common Pitfalls
- **Don't** call Ollama directly from routers — use the AI service layer.
- **Don't** call the database from frontend — always through API.
- **Don't** store secrets in code — use environment variables.
- **Don't** forget to handle Ollama being unavailable (graceful degradation).
- **Don't** use floating point for money — use DECIMAL/REAL in SQLite, format in frontend.
- **Don't** forget NGN formatting: ₦5,000.00 (comma thousands, 2 decimal places).
- **Don't** skip input validation — especially on Telegram text parsing.
- **Don't** forget to index date columns — dashboard queries are date-range heavy.

## Contact / Questions
If you are an AI agent working on this project and something is unclear,
stop and ask the orchestrator. Do NOT guess. Financial data accuracy is critical.
