# Project Status — Agentic CRM Intelligence Platform

## Overview

**Agentic CRM** is an AI-powered customer support CRM that watches an incoming email queue, filters out spam and security threats with fast rules, classifies each message with Google Gemini, and runs an autonomous ReAct agent grounded in internal policy docs (via RAG + ChromaDB) to draft replies, flag legal issues, or escalate to humans. The React + Vite + Tailwind dashboard gives support teams an Inbox, a Thread Workspace with full agent reasoning traces, and an Analytics view.

The core MVP pipeline and deployment config (Docker + Render + GitHub Actions CI) are already built and working. We are now moving into small, single-commit hardening, testing, and enterprise enhancement sub-tasks drawn from `docs/TODO.md`.

## Current Phase

- **Current Phase:** Phase A — Testing & Pipeline Hardening
- **Last completed:** `2026-12-30` — Repo cleanup complete: removed scratch files/stubs (`112086f`), untracked `chroma_db/` artifacts (`9dcceed`), fixed `alembic.ini`/`requirements.txt`/Gemini config drift (`e114519`), organized docs into `docs/` and consolidated `backend/scripts/reset_db.py` (`eed7e0e`), and fixed `rag.py` lazy loading + `main.py`/`schemas.py`/`job_processor.py` cleanup (`12a62da`).

---

## Completed Baseline (MVP & Deployment)

- [x] **Project setup:** FastAPI backend, React 19 + Vite + Tailwind 4 frontend, `.env.example`, and Python/Node dependencies
- [x] **Database models:** 10 SQLAlchemy ORM models under `backend/models/` with JSONB reasoning logs and relationships
- [x] **Alembic setup:** `alembic.ini`, `backend/alembic/env.py`, and initial migration `0001_initial_schema.py`
- [x] **Ingestion pipeline:** `POST /api/ingest`, `GET /api/status/{job_id}`, deduplication, HTML unescaping, body truncation, and thread linking (`backend/services/ingestion.py`)
- [x] **Heuristic pre-filter:** Spam, security, legal, internal, and priority scoring rules (`backend/services/heuristic_filter.py`)
- [x] **Background job processor:** FastAPI `BackgroundTasks` runner with `Queued -> Processing -> Completed/Failed` state transitions (`backend/services/job_processor.py`)
- [x] **RAG knowledge base:** 6 policy markdown docs in `backend/knowledge_base/`, chunker, lazy-loaded `all-MiniLM-L6-v2` embeddings, ChromaDB persistence, and `GET /rag/search` (`backend/services/rag.py`)
- [x] **LLM classification engine:** Structured Gemini output, conflicting-signal precedence, and `< 0.70` confidence routing (`backend/services/llm_classifier.py`)
- [x] **Agent tools:** 7 registered tools including `scrape_public_sentiment` with 6h TTL cache and `robots.txt` check (`backend/services/agent_tools.py`)
- [x] **Autonomous ReAct agent:** `MAX_STEPS = 6` loop, no-auto-reply guardrails, and `POST /agent/dry-run/{email_id}` (`backend/services/agent.py`)
- [x] **CRM API endpoints:** Email listing/update, dashboard stats, thread view, respond, drafts edit/approve, contacts, analytics, reputation, and audit routes (`backend/main.py`)
- [x] **Frontend dashboard:** `Inbox.jsx`, `ThreadWorkspace.jsx`, `Analytics.jsx`, and `useApi.js` hook
- [x] **Existing unit tests:** `test_ingestion.py`, `test_heuristic_filter.py`, `test_job_processor.py`, and `test_agent_tools.py`
- [x] **DevOps & deployment:** `Dockerfile.backend`, `Dockerfile.frontend`, `docker-compose.yml`, `render.yaml`, and `.github/workflows/ci.yml`
- [x] **Repository cleanup & baseline optimization:** Removed scratch scripts, empty stubs, and duplicate `backend/venv/` & `backend/chroma_db/`; untracked runtime `chroma_db/`; added missing `google-genai` to `requirements.txt`; aligned Gemini configs; moved docs/diagrams/specs under `docs/`; consolidated `backend/scripts/reset_db.py`; fixed true lazy loading in `rag.py` (`pytest` `31.51s -> 2.85s`)

---

## Phase A: Testing & Pipeline Hardening

- [ ] Add unit tests for `llm_classifier.py` (`backend/tests/test_llm_classifier.py`: schema validation, conflicting-signal precedence, confidence `< 0.70` routing)
- [ ] Add unit tests for `agent.py` (`backend/tests/test_agent.py`: 6-step cap, no-auto-reply guardrails, dry-run writes nothing)
- [ ] Add unit tests for `rag.py` (`backend/tests/test_rag.py`: chunk overlap logic and top-k retrieval shape with mocked ChromaDB)
- [ ] Add API route tests (`backend/tests/test_api.py`) using FastAPI `TestClient` with mocked DB/services
- [ ] Standardize the `{error_code, message, details}` error envelope across remaining routes in `backend/main.py`

## Phase B: Smarter Ingestion & Pre-Filtering (Layers 1–2)

- [ ] Add auto-responder and Out-of-Office (OOO) detection to `backend/services/heuristic_filter.py` (with unit tests)
- [ ] Add quoted-reply and email-signature stripping helper in `backend/services/ingestion.py` (with unit tests)
- [ ] Add PII/PCI redaction helper (credit cards, SSNs, API keys) before LLM payloads (with unit tests)
- [ ] Update priority scoring to read `Contact.account_value` / VIP status from the DB instead of hardcoded domains
- [ ] Add optional `in_reply_to` and `references` fields to `IngestEmailPayload` (`backend/schemas.py`) for RFC header threading
- [ ] Add normalized-subject fallback thread matching (stripping `Re:`, `Fwd:`, `[EXTERNAL]`) in `backend/services/ingestion.py`
- [ ] Add `HeuristicRule` SQLAlchemy model (`backend/models/heuristic_rule.py`) and export it in `backend/models/__init__.py`
- [ ] Generate Alembic migration for the `heuristic_rules` table
- [ ] Add CRUD API routes for heuristic rules (`/api/rules`)

## Phase C: Deeper AI Intelligence & Grounding (Layers 3–5)

- [ ] Add sentiment velocity / rolling deterioration detection helper (3+ consecutive negative emails) and tests
- [ ] Update `Contact.churn_risk_score` when sentiment deterioration is detected during processing
- [ ] Add post-generation citation grounding check comparing draft reply claims against retrieved RAG chunks
- [ ] Log low-similarity RAG queries (`< 0.60`) and expose `GET /analytics/knowledge-gaps`
- [ ] Add prompt-injection guard check inside `backend/services/agent.py` before executing tool calls
- [ ] Add Human-in-the-Loop (HITL) permission metadata (`read_only` vs. `requires_approval`) to `TOOL_REGISTRY`

## Phase D: Frontend Workspace Enhancements (Layer 7)

- [ ] Add reusable SLA countdown badge component (`frontend/src/components/SlaBadge.jsx`)
- [ ] Display SLA countdown badges in `Inbox.jsx` and `ThreadWorkspace.jsx`
- [ ] Add original-vs-edited draft diff viewer component in `ThreadWorkspace.jsx`
- [ ] Add interactive one-click action cards (escalate / flag legal / create ticket) in `ThreadWorkspace.jsx`
- [ ] Add WebSocket endpoint (`/ws/inbox`) for live inbox updates and agent trace streaming
- [ ] Connect `Inbox.jsx` to `/ws/inbox` with graceful fallback to polling

## Phase E: Scale, Integrations & Evaluations (Layers 6, 8 & 9)

- [ ] Create outbound email dispatcher interface (stubbed locally, ready for SendGrid / SES / Gmail API)
- [ ] Add Slack/Teams webhook notifier for `Critical` urgency and `Legal` escalations
- [ ] Add golden benchmark dataset (`data/eval_dataset.json`) covering edge-case emails
- [ ] Add standalone LLM evaluation script (`backend/evals/run_eval.py`) reporting classification accuracy and guardrail pass rate
- [ ] Add evaluation check job (optional/manual trigger) to `.github/workflows/ci.yml`

> **Deferred infrastructure upgrades:** Items that introduce new infrastructure or paid dependencies — such as Celery/Redis, LangGraph, `pgvector`, multi-tenant PostgreSQL RLS, and external SaaS connectors (Stripe, Jira, Gmail OAuth) — remain documented in `docs/TODO.md` and require explicit approval before being scheduled here.
