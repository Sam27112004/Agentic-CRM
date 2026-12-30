# Agentic CRM — Repository Rules

Project-specific docs, invariants, and verification commands for this repo. Global teaching and single-task pacing rules live in the **Teach While Building** plugin and are not repeated here.

## Reference Docs

Read the relevant doc before changing code — never guess schemas, endpoints, or policies:

- `docs/project-status.md` — current progress tracker and next atomic sub-task
- `docs/TODO.md` — full enterprise enhancement roadmap (Layers 1–9)
- `README.md` — architecture overview, API contract, DB schema, and special scenarios (`msg_033`, `msg_038`, `msg_041`, `msg_052`, `msg_056`, `msg_060`)
- `docs/architecture/ARCHITECTURE.md` (source diagrams: `docs/architecture/architecture.mmd`, `docs/architecture/er_diagram.mmd`) — system flow and ER diagram
- `docs/project_deep_dive.md` — plain-English explanation of the current system
- `docs/openapi.json` and `docs/schema.sql` — API and SQL schema snapshots
- `backend/knowledge_base/*.md` — the 6 RAG policy source files (`pricing_policy.md`, `sla_policy.md`, `refund_policy.md`, `api_docs.md`, `compliance_faq.md`, `escalation_matrix.md`)
- Note: `COPILOT.md` is gitignored and reflects an older MVP snapshot (Phases 1–5 only). Treat the live code and `docs/project-status.md` as authoritative.

## Architecture & Domain Invariants

- **Processing pipeline order:** `Ingestion -> ProcessingJob (Queued) -> Heuristic Pre-filter -> LLM Classification -> Autonomous ReAct Agent -> Actions / Drafts -> Dashboard`. Do not skip or merge layers.
- **Ingestion (`backend/services/ingestion.py`, `backend/schemas.py`):**
  - `message_id` is the idempotency key; duplicates raise `DUPLICATE_MESSAGE_ID` (HTTP `409`).
  - Blank/missing subjects default to `"(no subject)"`.
  - Bodies are HTML-unescaped (`html.unescape`) and truncated past `MAX_BODY_LENGTH = 10_000` to `8_000` chars + `"[TRUNCATED]"`.
  - Sender email addresses are regex-validated and lowercased before contact lookup/creation.
  - Error responses follow the envelope `{"error_code": ..., "message": ..., "details": {...}}`.
- **Heuristic pre-filter (`backend/services/heuristic_filter.py`):**
  - `priority_score` is always clamped to `1..5`.
  - Domain blocklist (`mailinator.com`, `tempmail.com`, `example.com`) and `SPAM_PATTERNS` flag spam early.
  - Security and legal keywords (`ransomware`, `btc`, `bitcoin`, `data breach`, `cease and desist`, `gdpr`, etc.) must always be flagged and never auto-ignored.
- **LLM classifier (`backend/services/llm_classifier.py`):**
  - Validate outputs through Pydantic schemas.
  - Conflicting-signal precedence: `Legal / Security > Complaint > Billing > Inquiry`.
  - Clamp `confidence` to `0.0..1.0`; whenever `confidence < 0.70`, force `requires_human = true` and populate `escalation_reason`.
- **Autonomous agent (`backend/services/agent.py`, `backend/services/agent_tools.py`):**
  - Keep `MAX_STEPS = 6` hard cap per email.
  - Never auto-reply when `urgency == "Critical"`, `category` in `{"Spam", "Security", "Legal"}`, or `confidence < 0.70`.
  - Only invoke tools registered in `TOOL_REGISTRY` (`get_thread_history`, `search_knowledge_base`, `draft_reply`, `escalate_to_human`, `flag_for_legal`, `create_internal_ticket`, `scrape_public_sentiment`).
  - `POST /agent/dry-run/{email_id}` must never execute write actions (no drafts, escalations, legal flags, or tickets persisted).
  - Never hardcode policy text — always retrieve from ChromaDB via `backend/services/rag.py` (`all-MiniLM-L6-v2`). Keep embeddings lazy-loaded so the backend stays under Render's 512MB RAM limit.
  - Web scraping caches results for `WEB_INTEL_CACHE_TTL` (default `21600`s / 6h), respects `robots.txt`, and degrades gracefully on failure.
- **Database & migrations:**
  - All ORM models live under `backend/models/` and must be exported in `backend/models/__init__.py`.
  - Any schema change requires a matching Alembic migration under `backend/alembic/versions/` (`alembic.ini` points to `backend/alembic`).
- **Frontend & routing:**
  - Local dev proxies API prefixes via `frontend/vite.config.js`; deployed builds use `VITE_API_BASE_URL` in `frontend/src/hooks/useApi.js`. If adding a new top-level backend route prefix, add it to `frontend/vite.config.js` as well.
- **Repo hygiene & dependencies:**
  - Do not commit `.env`, secrets, or runtime vector store files (`chroma_db/`, `*.sqlite3`, `*.db`).
  - Keep utility scripts (like `backend/scripts/reset_db.py`) separate from runtime modules in `backend/services/`.
  - Keep all Pydantic API request/response payloads in `backend/schemas.py` rather than defining them inline in `backend/main.py`.
  - Allowlist sortable query columns instead of passing user input to `getattr()`.
  - Prefer the existing lightweight stack (FastAPI `BackgroundTasks`, ChromaDB, local `sentence-transformers`, SQLAlchemy/PostgreSQL, React/Vite/Tailwind). Get explicit approval before adding Redis, Celery, Kafka, LangGraph, `pgvector`, or new paid services.

## Verification Commands (Windows PowerShell)

CI (`.github/workflows/ci.yml`) runs `python -m pytest backend/tests -v` (Python 3.11) and `npm ci && npm run build` in `frontend/` (Node 20). Locally:

- **All backend tests:** `.\.venv\Scripts\python.exe -m pytest backend/tests -v`
- **Single test file:** `.\.venv\Scripts\python.exe -m pytest backend/tests/test_ingestion.py -v`
- **Frontend build check:** `Push-Location frontend; npm run build; Pop-Location`
- **Offline migration SQL check:** `.\.venv\Scripts\alembic.exe upgrade head --sql`

## Right-Sized Sub-Task Examples

- One SQLAlchemy model file + export in `backend/models/__init__.py`
- One Alembic migration file under `backend/alembic/versions/`
- One FastAPI endpoint handler (with matching schema in `backend/schemas.py`)
- One focused service helper (e.g., OOO detection in `heuristic_filter.py` or signature stripping in `ingestion.py`)
- One React component under `frontend/src/components/` or one focused update to a page (`Inbox.jsx`, `ThreadWorkspace.jsx`, `Analytics.jsx`)
- One unit test file under `backend/tests/`
