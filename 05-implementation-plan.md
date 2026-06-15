# Implementation Plan: FamFin — Family Finance Manager
Created: 2026-06-08
Trigger: "Build a family finance manager, AI integrated, track income/expenses, budget planning, categorize with AI, receipt OCR via Telegram, grocery price tracking with savings suggestions, Telegram bot for receipts and reminders, dashboard with daily/weekly/monthly/yearly views"
Settings: Self-hosted, You + spouse, Full Telegram bot, English, NGN only, Local-only

## Repository Guide Documents (to be placed in repo root)
5. constitution.md — Coding standards, rules, and best practices (GOVERNING)
6. design.md — Design system, UI patterns, and component library
7. agents.md — Agent orientation and project reference

## Documents Generated
1. Research Summary — 01-research-summary.md
2. Requirements & Specifications — 02-requirements-specifications.md
3. Compliance & Regulatory Report — 03-compliance-regulatory-report.md
4. System Architecture — 04-system-architecture.md

## Summary
FamFin is a self-hosted, local-only family finance manager for Olawole and spouse
in Lagos. It uses Python FastAPI + React + SQLite + Ollama (local AI) + Telegram bot.
All data stays on local disk with zero cloud dependency. The app tracks income/expenses
in NGN, auto-categorizes via AI, extracts receipt data via OCR, tracks grocery prices,
suggests savings, and provides a rich dashboard.

## Compliance Summary
- NDPA 2023 personal/household exemption likely applies (2 users, personal use)
- NDPR still relevant as best practice
- Cybercrimes Act 2015 applies (unauthorized access)
- SQLite encryption (SQLCipher) required
- 6-year retention for FIRS tax compliance
- No external data transmission

## Phase ordering
Phase 1: Foundation (DB, Auth, API skeleton, Docker)
Phase 2: Core Transactions (CRUD, Categories, Dashboard queries)
Phase 3: AI/ML Integration (Ollama client, Prompts, Categorization)
Phase 4: Receipt OCR Pipeline (llava OCR, item extraction, receipt review)
Phase 5: Grocery Management (lists, price tracking, suggestions)
Phase 6: Budget Planning (budgets, alerts, progress tracking)
Phase 7: Telegram Bot (bot setup, handlers, webhooks, scheduled jobs)
Phase 8: Frontend Dashboard (all views, charts, responsive design)
Phase 9: Savings Engine (AI suggestions, pattern analysis)
Phase 10: Polish & Integration (testing, E2E, deployment)

## Tasks

| # | Task | Assignee | Depends On | Complexity | Files | Compliance | Status |
|---|------|----------|------------|------------|-------|------------|--------|
| 1 | Set up project structure + Docker Compose | full-stack-software-engineer-agent | - | Low | docker-compose.yml, backend/, frontend/ | NFR-001 | complete |
| 2 | Set up FastAPI backend skeleton with config + database | full-stack-software-engineer-agent | 1 | Medium | backend/app/main.py, config.py, database.py | NFR-001 | complete |
| 3 | Define SQLAlchemy models (9 tables) | database-architect-agent | 2 | Medium | backend/app/models/*.py | - | complete |
| 4 | Set up SQLite with WAL mode + SQLCipher encryption | database-architect-agent | 3 | Medium | backend/app/database.py, encryption config | NFR-010, NDPR | complete |
| 5 | Create Pydantic schemas for all models | full-stack-software-engineer-agent | 3 | Medium | backend/app/schemas/*.py | - | complete |
| 6 | Implement user registration + login (JWT + bcrypt) | full-stack-software-engineer-agent | 4, 5 | Medium | backend/app/routers/auth.py, services/auth_service.py | NFR-010 | complete |
| 7 | Implement auth middleware + protected route decorator | full-stack-software-engineer-agent | 6 | Low | backend/app/utils/security.py | - | complete |
| 8 | Implement category CRUD endpoints (seed Nigerian categories) | full-stack-software-engineer-agent | 4, 5 | Low | backend/app/routers/categories.py | - | complete |
| 9 | Implement transaction CRUD + filtering + pagination | full-stack-software-engineer-agent | 4, 5 | Medium | backend/app/routers/transactions.py, services/transaction_service.py | FR-001-004 | complete |
| 10 | Implement transaction summary/stats aggregation queries | full-stack-software-engineer-agent | 9 | Medium | services/transaction_service.py | FR-007 | complete |
| 11 | Implement SQLite views (v_monthly_summary, v_budget_status) | database-architect-agent | 4, 10 | Low | backend/app/database.py (migration) | - | complete |
| 12 | Implement AI provider factory + base interface | full-stack-software-engineer-agent | 2 | High | backend/app/ai/provider_factory.py, providers/base.py | - | complete |
| 13 | Implement OpenRouter provider | full-stack-software-engineer-agent | 12 | Medium | backend/app/ai/providers/openrouter.py | - | complete |
| 14 | Implement Ollama provider (fallback) | full-stack-software-engineer-agent | 12 | Medium | backend/app/ai/providers/ollama.py | - | complete |
| 15 | Implement system prompts module (Nigerian context) | full-stack-software-engineer-agent | 12 | High | backend/app/ai/prompts.py | FR-003 | complete |
| 16 | Implement .env configuration loader for AI settings | full-stack-software-engineer-agent | 12 | Low | backend/app/config.py | - | complete |
| 17 | Implement AI expense categorization service | full-stack-software-engineer-agent | 13, 14, 15 | Medium | backend/app/ai/categorizer.py | FR-003 | complete |
| 18 | Implement AI natural language expense parser | full-stack-software-engineer-agent | 13, 14, 15 | High | backend/app/ai/nlp_parser.py | FR-027-028 | complete |
| 19 | Implement AI chat engine for conversational queries | full-stack-software-engineer-agent | 13, 14, 15 | High | backend/app/ai/chat_engine.py | FR-032 | complete |
| 20 | Implement AI savings advice engine | full-stack-software-engineer-agent | 13, 14, 15 | High | backend/app/ai/savings_advice.py | FR-025 | complete |
| 21 | Implement receipt CRUD endpoints + file upload | full-stack-software-engineer-agent | 4, 5 | Medium | backend/app/routers/receipts.py, services/receipt_service.py | FR-008, FR-013 | complete |
| 22 | Implement receipt image preprocessing (compression, resize) | full-stack-software-engineer-agent | 21 | Medium | backend/app/services/receipt_service.py | - | complete |
| 23 | Implement OCR processor using configured vision model | full-stack-software-engineer-agent | 13, 14, 21 | High | backend/app/ai/ocr_processor.py | FR-009, FR-014 | complete |
| 24 | Implement receipt item categorization + price history update | full-stack-software-engineer-agent | 17, 23 | Medium | backend/app/services/receipt_service.py | FR-010 | complete |
| 25 | Implement receipt review/edit flow (correct OCR) | full-stack-software-engineer-agent | 21 | Medium | backend/app/routers/receipts.py | FR-012 | complete |
| 26 | Implement grocery list CRUD endpoints | full-stack-software-engineer-agent | 4, 5 | Medium | backend/app/routers/grocery.py, services/grocery_service.py | FR-015 | complete |
| 27 | Implement grocery item purchase flow + price recording | full-stack-software-engineer-agent | 26, 17 | Medium | services/grocery_service.py | FR-016, FR-020 | complete |
| 28 | Implement price history tracking + query endpoints | full-stack-software-engineer-agent | 27 | Medium | services/grocery_service.py, routers/grocery.py | FR-017 | complete |
| 29 | Implement price change alert logic | full-stack-software-engineer-agent | 28 | Low | services/grocery_service.py | FR-018 | complete |
| 30 | Implement budget CRUD endpoints | full-stack-software-engineer-agent | 4, 5 | Medium | backend/app/routers/budgets.py, services/budget_service.py | FR-021-022 | pending |
| 28 | Implement budget progress tracking + status endpoint | full-stack-software-engineer-agent | 27 | Medium | services/budget_service.py | FR-023 | pending |
| 29 | Implement budget alert threshold logic | full-stack-software-engineer-agent | 28 | Low | services/budget_service.py | FR-024 | pending |
| 30 | Implement reminder CRUD endpoints | full-stack-software-engineer-agent | 4, 5 | Medium | backend/app/routers/reminders.py, services/reminder_service.py | FR-029 | pending |
| 31 | Implement Telegram bot initialization + webhook setup | full-stack-software-engineer-agent | 2, 6 | Medium | backend/app/telegram/bot.py, webhook.py | FR-034 | pending |
| 32 | Implement Telegram /start command + user linking | full-stack-software-engineer-agent | 31, 6 | Medium | backend/app/telegram/handlers.py | FR-034 | pending |
| 33 | Implement Telegram receipt photo handler (OCR pipeline) | full-stack-software-engineer-agent | 31, 20, 21 | High | backend/app/telegram/handlers.py | FR-008-011 | pending |
| 34 | Implement Telegram text message handler (NLP parse) | full-stack-software-engineer-agent | 31, 15 | Medium | backend/app/telegram/handlers.py | FR-027-028 | pending |
| 35 | Implement Telegram query commands (/balance, /spent, /budget) | full-stack-software-engineer-agent | 31, 16 | Medium | backend/app/telegram/handlers.py | FR-032 | pending |
| 36 | Implement Telegram scheduled jobs (daily reminder, weekly/monthly reports) | full-stack-software-engineer-agent | 31, 30 | Medium | backend/app/telegram/scheduler.py | FR-029-031 | pending |
| 37 | Implement Telegram /grocery command | full-stack-software-engineer-agent | 31, 23 | Low | backend/app/telegram/handlers.py | - | pending |
| 38 | Implement dashboard API endpoints (summary, categories, trends) | full-stack-software-engineer-agent | 10, 11 | High | backend/app/routers/dashboard.py, services/dashboard_service.py | FR-035-041 | pending |
| 39 | Implement AI savings suggestions endpoint | full-stack-software-engineer-agent | 17, 38 | Medium | backend/app/routers/ai.py | FR-044 | pending |
| 40 | Implement data export endpoint (CSV + JSON) | full-stack-software-engineer-agent | 4 | Low | backend/app/routers/export.py | NDPR rights | pending |
| 41 | Implement consent acknowledgment flow | full-stack-software-engineer-agent | 6 | Low | backend/app/routers/auth.py | NDPR consent | pending |
| 42 | Set up React frontend with Vite + Tailwind + TypeScript | full-stack-software-engineer-agent | 1 | Medium | frontend/src/main.tsx, App.tsx, styles/ | - | pending |
| 43 | Implement dark mode toggle + theme context | full-stack-software-engineer-agent | 42 | Low | frontend/src/context/ThemeContext.tsx | NFR-013 | pending |
| 44 | Implement API client layer (auth, transactions, receipts, grocery, budgets, dashboard) | full-stack-software-engineer-agent | 42 | Medium | frontend/src/api/*.ts | - | pending |
| 45 | Implement auth pages (login, register) | full-stack-software-engineer-agent | 44 | Medium | frontend/src/components/Auth/*.tsx | - | pending |
| 46 | Implement app layout (sidebar nav, header, mobile responsive) | full-stack-software-engineer-agent | 42, 43 | Medium | frontend/src/components/Layout.tsx | NFR-013 | pending |
| 47 | Implement dashboard page with SummaryCards | full-stack-software-engineer-agent | 46, 44 | Medium | frontend/src/components/Dashboard/Dashboard.tsx, SummaryCards.tsx | FR-035 | pending |
| 48 | Implement SpendingChart (line/bar with Recharts) | full-stack-software-engineer-agent | 47 | Medium | frontend/src/components/Dashboard/SpendingChart.tsx | FR-040 | pending |
| 49 | Implement CategoryBreakdown (pie/donut chart) | full-stack-software-engineer-agent | 47 | Medium | frontend/src/components/Dashboard/CategoryBreakdown.tsx | FR-039 | pending |
| 50 | Implement TrendChart (monthly comparison bar chart) | full-stack-software-engineer-agent | 47 | Medium | frontend/src/components/Dashboard/TrendChart.tsx | FR-037 | pending |
| 51 | Implement SavingsWidget (AI suggestions display) | full-stack-software-engineer-agent | 47 | Medium | frontend/src/components/Dashboard/SavingsWidget.tsx | FR-044 | pending |
| 52 | Implement period selector (daily/weekly/monthly/yearly) | full-stack-software-engineer-agent | 47 | Medium | frontend/src/components/Dashboard/PeriodSelector.tsx | FR-035-038 | pending |
| 53 | Implement TransactionList with pagination + filter | full-stack-software-engineer-agent | 44, 46 | Medium | frontend/src/components/Transactions/TransactionList.tsx | FR-007 | pending |
| 54 | Implement TransactionForm (add/edit with AI categorization) | full-stack-software-engineer-agent | 53, 14 | Medium | frontend/src/components/Transactions/TransactionForm.tsx | FR-001-002 | pending |
| 55 | Implement ReceiptGallery (thumbnail grid) | full-stack-software-engineer-agent | 44 | Medium | frontend/src/components/Receipts/ReceiptGallery.tsx | - | pending |
| 56 | Implement ReceiptDetail (full view + item list + edit) | full-stack-software-engineer-agent | 55 | High | frontend/src/components/Receipts/ReceiptDetail.tsx | FR-012 | pending |
| 57 | Implement GroceryList component | full-stack-software-engineer-agent | 44 | Medium | frontend/src/components/Grocery/GroceryList.tsx | FR-015 | pending |
| 58 | Implement PriceTracker (price history chart per item) | full-stack-software-engineer-agent | 57 | Medium | frontend/src/components/Grocery/PriceTracker.tsx | FR-017 | pending |
| 59 | Implement BudgetList + BudgetForm components | full-stack-software-engineer-agent | 44 | Medium | frontend/src/components/Budgets/BudgetList.tsx, BudgetForm.tsx | FR-021-022 | pending |
| 60 | Implement BudgetProgress bars on dashboard | full-stack-software-engineer-agent | 47, 59 | Medium | frontend/src/components/Dashboard/BudgetProgress.tsx | FR-023 | pending |
| 61 | Implement authentication tests (register, login, JWT refresh) | automated-tester-agent | 6, 7 | Medium | backend/tests/test_auth.py | - | pending |
| 62 | Implement transaction CRUD tests | automated-tester-agent | 9 | Medium | backend/tests/test_transactions.py | - | pending |
| 63 | Implement receipt OCR pipeline tests (mock provider) | automated-tester-agent | 23, 24 | Medium | backend/tests/test_receipts.py | - | pending |
| 64 | Implement grocery + price tracking tests | automated-tester-agent | 25, 26, 27 | Medium | backend/tests/test_grocery.py | - | pending |
| 65 | Implement budget + alert tests | automated-tester-agent | 27, 28, 29 | Medium | backend/tests/test_budgets.py | - | pending |
| 66 | Implement dashboard API tests | automated-tester-agent | 38 | Medium | backend/tests/test_dashboard.py | - | pending |
| 67 | Implement Telegram bot handler tests (mock update) | automated-tester-agent | 31, 33, 34 | Medium | backend/tests/test_telegram.py | - | pending |
| 68 | Implement E2E dashboard tests (Playwright) | automated-tester-agent | 42-60 | Medium | frontend/tests/dashboard.spec.ts | - | pending |
| 69 | Write docker-compose.prod.yml + deployment guide | devops-enginner-agent | 1-68 | Low | docker-compose.prod.md | - | pending |
| 70 | Implement daily automated backup script | devops-enginner-agent | 4 | Low | scripts/backup.sh | NFR-011 | pending |
| 71 | Implement E2E integration test (Telegram -> OCR -> DB) | automated-tester-agent | 33, 63 | High | tests/e2e/test_receipt_flow.py | - | pending |
| 72 | Final compliance checklist verification | automated-tester-agent | All above | Medium | compliance-checklist.md | All NDPR | pending |

## Dependency Graph
```
Phase 1: Foundation
  Task 1 (Project+Docker)
    -> Task 2 (FastAPI skeleton)
      -> Task 3 (Models)
        -> Task 4 (SQLite+Encryption)
          -> Task 5 (Schemas)
            -> Task 6 (Auth)
              -> Task 7 (Auth middleware)
            -> Task 8 (Categories)
            -> Task 9 (Transactions)
              -> Task 10 (Summary queries)
                -> Task 11 (Views)
                  -> Task 38 (Dashboard API)
                  -> Task 39 (AI savings endpoint)
                  -> Task 40 (Export)
                  -> Task 41 (Consent)
            -> Task 21 (Receipt CRUD)
              -> Task 22 (Image preprocessing)
            -> Task 25 (Grocery CRUD)
            -> Task 27 (Budget CRUD)
              -> Task 28 (Budget progress)
                -> Task 29 (Budget alerts)
            -> Task 30 (Reminders)

Phase 2: AI/ML (Provider-Agnostic)
  Task 2 (Skeleton) -> Task 12 (Provider factory) -> Task 13 (OpenRouter provider)
                                      -> Task 14 (Ollama provider)
                  -> Task 15 (Prompts)
                  -> Task 16 (.env config loader)
    -> Task 17 (Categorization) [depends on 13, 14, 15]
    -> Task 18 (NLP parser) [depends on 13, 14, 15]
    -> Task 19 (Chat engine) [depends on 13, 14, 15]
    -> Task 20 (Savings advice) [depends on 13, 14, 15]
    -> Task 23 (OCR processor) [depends on 13, 14, 21]
      -> Task 24 (Item categorization + price history) [depends on 17, 23]
        -> Task 26 (Receipt review flow) [depends on 24]

Phase 3: Telegram
  Task 31 (Bot setup)
    -> Task 32 (/start + user linking)
    -> Task 33 (Receipt photo handler) [depends on 23, 24]
    -> Task 34 (Text message handler) [depends on 18]
    -> Task 35 (Query commands) [depends on 19]
    -> Task 36 (Scheduled jobs) [depends on 30]

Phase 4: Grocery deepening
  Task 25 -> Task 26 (Purchase flow) [depends on 17] -> Task 27 (Price history) -> Task 28 (Alerts)

Phase 5: Frontend
  Task 42 (React setup) -> Task 43 (Dark mode) -> Task 44 (API client)
    -> Task 45 (Auth pages)
    -> Task 46 (Layout)
      -> Task 47 (Dashboard + SummaryCards)
        -> Task 48 (SpendingChart)
        -> Task 49 (CategoryBreakdown)
        -> Task 50 (TrendChart)
        -> Task 51 (SavingsWidget)
        -> Task 52 (PeriodSelector)
        -> Task 53 (TransactionList)
          -> Task 54 (TransactionForm) [depends on 17]
        -> Task 55 (ReceiptGallery)
          -> Task 56 (ReceiptDetail)
        -> Task 57 (GroceryList)
          -> Task 58 (PriceTracker)
        -> Task 59 (Budget components)
          -> Task 60 (BudgetProgress on dashboard)

Phase 6: Testing
  Task 61-67 (Backend tests)
  Task 68 (Frontend E2E tests)
  Task 71 (Integration tests)

Phase 7: DevOps + Polish
  Task 69 (Production Docker)
  Task 70 (Backup script)
  Task 72 (Compliance verification)
```

## Estimated Total Effort
72 tasks, ~80+ files across backend, frontend, tests, and infrastructure
