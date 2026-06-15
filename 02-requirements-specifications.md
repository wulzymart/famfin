# Requirements & Specifications: FamFin — Family Finance Manager

## Functional Requirements

### Income & Expense Tracking
| ID | Requirement | Priority | Notes |
|----|-------------|----------|-------|
| FR-001 | Record income with amount, date, category, description | Must | Manual entry + Telegram |
| FR-002 | Record expenses with amount, date, category, description | Must | Manual + Telegram + Receipt |
| FR-003 | AI auto-categorize expenses based on description/merchant | Must | Local LLM, learns from corrections |
| FR-004 | Edit and delete transactions | Must | With audit trail |
| FR-005 | Bulk import transactions (CSV) | Should | For migrating from other tools |
| FR-006 | Recurring income/expense templates | Should | Salary, rent, subscriptions |
| FR-007 | Transaction search and filter | Must | By date, category, amount, description |

### Receipt OCR
| ID | Requirement | Priority | Notes |
|----|-------------|----------|-------|
| FR-008 | Upload receipt photo via Telegram bot | Must | JPEG/PNG, max 10MB |
| FR-009 | AI extract merchant name, date, total, line items | Must | Local vision LLM |
| FR-010 | Auto-categorize receipt items | Must | Map to expense categories |
| FR-011 | Link receipt to transaction | Must | One receipt = one transaction |
| FR-012 | Review/edit extracted receipt data | Must | Before saving |
| FR-013 | Store receipt image locally | Must | In /data/receipts/ |
| FR-014 | Handle poor quality receipts (faded, crumpled) | Should | Preprocessing + retry |

### Grocery Management
| ID | Requirement | Priority | Notes |
|----|-------------|----------|-------|
| FR-015 | Create and manage grocery lists | Must | Multiple lists, add/remove items |
| FR-016 | Track estimated vs actual prices | Must | Per item, per store |
| FR-017 | Price history per item over time | Must | From receipt data |
| FR-018 | Price change alerts | Should | When item price increases > X% |
| FR-019 | Suggest cheaper alternatives | Could | Based on price history across stores |
| FR-020 | Mark items as purchased | Must | From list or from receipt |

### Budget Planning
| ID | Requirement | Priority | Notes |
|----|-------------|----------|-------|
| FR-021 | Set monthly budget per category | Must | With alert threshold |
| FR-022 | Set overall monthly budget | Must | Total spending limit |
| FR-023 | Budget vs actual tracking | Must | Real-time progress bars |
| FR-024 | Budget alerts via Telegram | Must | At 80%, 100% of budget |
| FR-025 | AI savings suggestions | Should | Based on spending patterns |

### Telegram Bot
| ID | Requirement | Priority | Notes |
|----|-------------|----------|-------|
| FR-026 | Receive and process receipt photos | Must | OCR + extract + save |
| FR-027 | Record expenses via text ("Spent 5000 on Uber") | Must | NLP parse + categorize |
| FR-028 | Record income via text ("Received 200000 salary") | Must | NLP parse + categorize |
| FR-029 | Daily reminder to record expenses | Must | Configurable time |
| FR-030 | Weekly spending summary | Must | Sent via Telegram |
| FR-031 | Monthly financial report | Must | Income, expenses, savings, trends |
| FR-032 | Conversational queries | Must | "How much on food this month?" |
| FR-033 | Budget alert notifications | Must | When approaching limit |
| FR-034 | Link Telegram account to app user | Must | Via /start command + code |

### Dashboard
| ID | Requirement | Priority | Notes |
|----|-------------|----------|-------|
| FR-035 | Daily view: income, expenses, net | Must | Summary cards + chart |
| FR-036 | Weekly view: daily breakdown | Must | Bar chart + category pie |
| FR-037 | Monthly view: trends + comparison | Must | vs previous month |
| FR-038 | Yearly view: annual summary | Must | Monthly comparison bars |
| FR-039 | Category breakdown (pie/donut chart) | Must | Drill-down capability |
| FR-040 | Spending trends over time | Must | Line chart, selectable period |
| FR-041 | Savings rate indicator | Must | Income - Expenses / Income |
| FR-042 | Top expenses list | Should | By amount, by frequency |
| FR-043 | Budget progress bars | Must | Per category + overall |
| FR-044 | AI savings suggestions panel | Should | Actionable recommendations |

### Multi-User
| ID | Requirement | Priority | Notes |
|----|-------------|----------|-------|
| FR-045 | Two user accounts (Olawole + spouse) | Must | Separate login |
| FR-046 | Shared view of all transactions | Must | Both see everything |
| FR-047 | Per-user transaction attribution | Must | Who made the expense |
| FR-048 | Admin role (Olawole) + regular user | Should | Admin can manage categories |

## Non-Functional Requirements
| ID | Requirement | Target | Notes |
|----|-------------|--------|-------|
| NFR-001 | All data stored locally | 100% | Zero cloud storage |
| NFR-002 | AI inference local only | 100% | Ollama, no external API calls |
| NFR-003 | Page load time | < 2s | On local network |
| NFR-004 | Receipt OCR processing | < 30s | On 8GB RAM, CPU only |
| NFR-005 | Expense categorization | < 2s | After description entered |
| NFR-006 | Telegram bot response | < 5s | For text commands |
| NFR-007 | Database size | < 1GB | For 2 years of data |
| NFR-008 | Concurrent users | 2 | Olawole + spouse |
| NFR-009 | Uptime | 99% | Self-hosted, user manages |
| NFR-010 | Data encryption | AES-256 | At rest (SQLCipher) |
| NFR-011 | Backup | Daily | Automated, encrypted |
| NFR-012 | Browser support | Chrome, Firefox, Safari, Edge | Last 2 versions |
| NFR-013 | Mobile responsive | Yes | Dashboard works on phone |
| NFR-014 | Accessibility | WCAG 2.1 AA | Keyboard nav, screen reader |

## User Stories / Use Cases
| ID | As a... | I want to... | So that... |
|----|---------|-------------|------------|
| UC-001 | Olawole | Snap a receipt photo in Telegram | I don't have to manually enter each item |
| UC-002 | Spouse | Send "Spent 3500 on Bolt to VI" | I can record expenses quickly |
| UC-003 | Olawole | See monthly spending by category | I can understand where money goes |
| UC-004 | Spouse | Get a daily reminder at 9pm | I don't forget to record expenses |
| UC-005 | Olawole | Track grocery prices over time | I can find the cheapest store |
| UC-006 | Spouse | Ask "How much did we spend on food?" | I can get quick answers |
| UC-007 | Olawole | Set a monthly food budget of 80000 | I can control spending |
| UC-008 | Spouse | Get alerted at 80% of budget | I don't overspend |
| UC-009 | Olawole | See yearly savings trend | I can measure financial progress |
| UC-010 | Spouse | Create a grocery list | I don't forget items at the store |

## Data Model (Preliminary)
Key entities: User, Transaction, Category, Receipt, ReceiptItem, GroceryList,
GroceryItem, PriceHistory, Budget, Reminder

## API Endpoints (Preliminary)
- Auth: POST /auth/login, POST /auth/register, POST /auth/refresh
- Transactions: CRUD /api/transactions, GET /api/transactions/summary
- Categories: CRUD /api/categories
- Receipts: POST /api/receipts/upload, GET /api/receipts/:id, PATCH /api/receipts/:id
- Grocery: CRUD /api/grocery-lists, CRUD /api/grocery-items
- Budgets: CRUD /api/budgets, GET /api/budgets/progress
- Dashboard: GET /api/dashboard/summary, /categories, /trends, /savings-suggestions
- Telegram: POST /api/telegram/webhook, POST /api/telegram/link
- Users: GET /api/users/me, PATCH /api/users/:id
- Export: GET /api/export/csv, /api/export/json

## UI / UX Requirements
- Dashboard as default landing page
- Mobile-responsive (Telegram is primary input, dashboard for review)
- Dark mode support
- Nigerian Naira (₦) formatting throughout
- Category colors consistent across charts and lists
- Quick-add floating button for manual entries
- Receipt gallery with thumbnail grid
- Grocery list with checkboxes and price comparison
