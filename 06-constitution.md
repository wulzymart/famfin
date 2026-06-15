# Project Constitution: FamFin — Family Finance Manager

## Purpose
This document governs all code written for FamFin. Every contributor — human or
agent — MUST comply with these rules. Code that violates this constitution will
not be approved in review. This is not aspirational. It is enforceable.

## Code Quality Standards

### No Code Duplication (DRY)
- Never copy-paste code. Extract shared logic into functions, modules, or utilities.
- If the same pattern appears in more than two places, abstract it.
- Shared utilities go into a dedicated `utils/` or `common/` module.
- Shared API logic goes into `services/`.
- Shared frontend logic goes into `hooks/` or `utils/`.

### Clean Code
- Functions should do one thing. If a function name contains "and", split it.
- Variable names must be descriptive. No single-letter names except loop indices (i, j).
- Comments explain WHY, not WHAT. If you need a comment to explain what, refactor.
- Dead code, commented-out code, and unused imports are FORBIDDEN. Remove them immediately.
- No `print()` statements in production code. Use proper logging.
- No `TODO` comments without a ticket reference.

### Modular Design
- Each module/file has a single responsibility.
- Dependencies between modules are explicit and unidirectional (no circular imports).
- Use dependency injection or factory patterns for testability.
- Interfaces/contracts are defined before implementations.
- Backend: routers -> services -> models (never skip layers).
- Frontend: components -> hooks -> api (never call API directly from components).

### File Size Limit
- NO source code file SHALL exceed 300 lines of code.
- If a file approaches 250 lines, proactively refactor into smaller modules.
- Exceptions: auto-generated code, test fixtures, configuration schemas (must be justified in PR).
- Test files are exempt from the line limit but should still be organized.

### Dependency Policy
- BEFORE installing any dependency:
  1. Search for the latest stable version: `web_search("<package> latest version npm/pypi")`
  2. Check for known vulnerabilities: `web_search("<package> CVE 2025")` or `web_search("<package> security advisory")`
  3. Prefer packages with active maintenance (commits within last 6 months)
  4. Prefer packages with fewer transitive dependencies
  5. Pin exact versions in lock files (package-lock.json, requirements.txt with ==)
- Do NOT install packages with known unpatched CVEs.
- Do NOT install packages "just in case." Only install what the current task needs.
- Document WHY each dependency was added in the commit message.
- Backend: Python packages in `requirements.txt` with pinned versions.
- Frontend: npm packages in `package.json` with exact versions.

### Error Handling
- Never silently catch errors. Log or handle every exception.
- User-facing errors must be friendly and actionable (no stack traces in UI).
- Internal errors must be logged with full context for debugging.
- Use custom error types for domain-specific errors.
- Backend: Use FastAPI exception handlers. Return structured error JSON.
- Frontend: Use error boundaries. Show user-friendly messages.

### Testing Code
- Every public function/method MUST have corresponding tests.
- Tests must be independent — no shared mutable state between tests.
- Test names describe behavior: `test_<unit>_<scenario>_<expected_outcome>`
- Minimum 80% code coverage for business logic.
- Integration tests for API endpoints and database operations.
- Tests MUST pass before any code review approval.
- Backend: pytest with async support. Test database: separate SQLite file.
- Frontend: Vitest + React Testing Library. Mock API calls.

### Security (Non-Negotiable)
- Never log sensitive data (passwords, tokens, financial amounts in plain text).
- Never hardcode secrets. Use environment variables or a secret manager.
- All user input MUST be validated and sanitized before use.
- SQL queries MUST use parameterized queries or ORM — never string concatenation.
- Output encoding for any data rendered in HTML/UI to prevent XSS.
- Authentication required for all endpoints except explicitly public ones.
- Rate limiting on all public endpoints.
- JWT tokens expire after 30 minutes.
- Passwords hashed with bcrypt (min 12 rounds).
- Telegram webhook must verify the request is from Telegram.

### Data Privacy and Compliance
- All financial data stored locally only. ZERO cloud transmission.
- SQLite database encrypted at rest (SQLCipher, AES-256).
- Receipt images stored in encrypted filesystem.
- Consent acknowledgment required before first use.
- Users can export all their data (CSV/JSON) at any time.
- Users can delete their data permanently at any time.
- Audit trail for all data access and modifications.
- 6-year retention for financial records (FIRS tax compliance).
- Receipt images auto-deleted after 2 years.
- No analytics, telemetry, or external tracking of any kind.

### Git and Version Control
- Atomic commits: one logical change per commit.
- Commit messages follow conventional commits: `type(scope): description`
  Types: feat, fix, docs, style, refactor, test, chore, security
- No commits to main without code review approval.
- Branch naming: `feat/<description>`, `fix/<description>`, `docs/<description>`
- Every PR must pass tests and constitution compliance check.

### Performance
- API response times: < 500ms for 95th percentile.
- Database queries must use indexes. EXPLAIN before deploying new queries.
- Lazy loading for large datasets. Pagination for lists (default 50 items/page).
- Receipt images compressed after OCR (keep original for 30 days, then compress).
- Frontend: code splitting, lazy loading for routes.
- Ollama inference: batch similar requests, cache frequent categorizations.

### Accessibility (Frontend)
- WCAG 2.1 AA compliance minimum.
- Semantic HTML elements.
- Keyboard navigation support for all interactive elements.
- Screen reader compatibility (ARIA labels, roles).
- Color contrast ratio >= 4.5:1 for normal text.
- Focus indicators visible on all interactive elements.
- Form inputs associated with labels.
- Error messages announced to screen readers.

### Documentation
- Every module has a top-level doc comment explaining its purpose.
- Public APIs have usage examples in documentation.
- README.md updated when setup or usage changes.
- Architecture Decision Records (ADRs) for significant technical choices.
- API docs auto-generated from FastAPI (Swagger UI at /docs).

## Tech Stack (Locked)
| Layer | Technology | Version Constraint |
|-------|-----------|-------------------|
| Backend | Python | 3.11+ |
| Web Framework | FastAPI | >= 0.110 |
| ORM | SQLAlchemy | >= 2.0 |
| Database | SQLite (WAL) | 3.40+ |
| AI Provider | Provider-agnostic | Configurable via .env |
| AI Default | OpenRouter | Via AI_API_KEY |
| AI Fallback | Ollama (local) | >= 0.5 |
| Telegram Bot | python-telegram-bot | >= 21.0 |
| Frontend | React | >= 18.2 |
| Language | TypeScript | >= 5.3 |
| Build Tool | Vite | >= 5.0 |
| Styling | Tailwind CSS | >= 3.4 |
| Charts | Recharts | >= 2.10 |
| Testing (BE) | pytest | >= 8.0 |
| Testing (FE) | Vitest | >= 1.0 |
| Deployment | Docker Compose | >= 2.20 |

## AI Provider Configuration
The AI layer MUST be provider-agnostic. All AI capabilities (chat, vision OCR,
NLP parsing, savings advice) route through a provider factory that selects the
implementation based on environment configuration.

**Required env vars**:
- `AI_PROVIDER` — Provider name (openrouter, ollama, anthropic, openai, google, custom)
- `AI_API_KEY` — API key for the selected provider
- `AI_MODEL` — Default model for all tasks
- `AI_BASE_URL` — Custom base URL (for custom providers)

**Optional per-task overrides**:
- `AI_CHAT_MODEL` — Override model for conversational queries
- `AI_VISION_MODEL` — Override model for receipt OCR
- `AI_PARSER_MODEL` — Override model for NLP text parsing
- `AI_SAVINGS_MODEL` — Override model for savings advice

**Provider interface** (all providers must implement):
- `chat(messages, model=None) -> str` — Text generation
- `chat_stream(messages, model=None) -> Iterator[str]` — Streaming text
- `vision(image_base64, prompt, model=None) -> str` — Image understanding
- `embeddings(text, model=None) -> list[float]` — Text embeddings (optional)

## Architecture Boundaries
- Frontend NEVER talks to database directly — always through FastAPI API.
- Frontend NEVER calls Ollama directly — always through FastAPI AI endpoints.
- Telegram bot NEVER accesses database directly — always through FastAPI services.
- Services NEVER import from routers — dependency direction is: routers -> services -> models.
- AI layer NEVER contains business logic — it only provides intelligence to services.
- Components NEVER contain business logic — they delegate to hooks/services.

## Enforcement
- Code review REJECTS any PR that violates this constitution.
- The code-reviewer-agent checklist includes constitution compliance.
- Violations are treated as bugs and must be fixed before merge.
- The constitution is a living document — update it when new standards emerge.
