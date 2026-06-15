# Research Summary: FamFin — Family Finance Manager

## Domain
Fintech — Personal Finance Management (Nigerian Market)

## What We're Building
FamFin is a self-hosted, local-only family finance manager for Olawole and spouse
in Lagos, Nigeria. It tracks income and expenses in NGN, uses local AI (Ollama)
for receipt OCR and expense categorization, manages grocery lists with price
tracking, and provides a conversational Telegram bot for receipt capture, expense
entry, reminders, and natural language queries. A web dashboard shows daily,
weekly, monthly, and yearly financial performance.

## Market / Competitive Landscape
- **Firefly III**: Open-source, self-hosted, double-entry bookkeeping. Strong but
  complex, no AI, no Telegram, no receipt OCR.
- **Actual Budget**: Privacy-focused, envelope budgeting. No AI, no receipt
  scanning, no Nigerian context.
- **ExpenseOwl**: Simple self-hosted tracker. Beautiful UI but minimal features.
- **Nigerian fintech apps (Moniepoint, Kuda, Opay)**: Commercial, cloud-based,
  not self-hosted, not privacy-first.
- **Gap in market**: No self-hosted, AI-powered, Nigerian-contextualized family
  finance manager with Telegram integration and receipt OCR.

## Tech Stack Recommendations
| Layer | Technology | Justification |
|-------|-----------|---------------|
| Backend | Python FastAPI | Async, modern, great API docs, easy Telegram bot integration |
| Frontend | React + TypeScript + Vite | Fast, component-based, great charting libraries |
| Database | SQLite (WAL mode) | Zero-config, single-file, perfect for 2-user self-hosted app |
| AI/ML | Provider-agnostic | OpenRouter (default) + Ollama (fallback) |
| AI Models | Configurable via .env | Per-task model overrides supported |
| Bot | python-telegram-bot | Mature, async, webhook support |
| Charts | Recharts / Chart.js | React-native, responsive, customizable |
| Deployment | Docker Compose | Single-command setup, reproducible, easy backups |
| Auth | JWT + bcrypt | Stateless, secure, simple for 2 users |

## Key Technical Challenges
1. **Receipt OCR on thermal paper**: Nigerian receipts are often thermal paper
   (faded, crumpled). Need preprocessing + vision LLM with good prompting.
2. **Local AI on modest hardware**: Must work on 8GB RAM without GPU. Model
   selection and prompt engineering are critical.
3. **Nigerian expense categories**: Must understand local context (NEPA bills,
   "okada", "keke", church offerings, "aso-ebi", etc.).
4. **Grocery price tracking**: Need to normalize item names across different
   stores and receipt formats for meaningful price comparison.
5. **Telegram bot conversational AI**: Natural language understanding for
   expense queries without cloud APIs.
6. **Data encryption at rest**: SQLite encryption (SQLCipher) for financial data.
7. **Offline-first**: App must work without internet (except Telegram which
   requires it).
