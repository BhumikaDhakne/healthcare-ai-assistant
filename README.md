# Healthcare Operations AI Assistant

An MVP AI-powered healthcare operations copilot for operations and support teams. It accepts incidents, retrieves local SOP context, produces structured operational analysis and next steps, executes supported workflow actions through an Action Engine, and retains operational and audit records.

This is an operations copilot rather than a standalone chatbot, dashboard, or CRUD application: it connects incident intake → AI analysis → SOP retrieval → recommendations → supported automation → persistence → auditability → operational visibility.

> **MVP notice:** This portfolio project is not a production healthcare system or clinical decision-support system, and it makes no clinical decisions. Incident, ticket, notification, and escalation executors are simulated MVP behaviors. Email uses SMTP but is not verified as a production-grade integration.

## The Problem

Healthcare operations teams may investigate appointment issues, diagnostics delays, medicine delivery, hospital/cashless appointment issues, and escalations across SOPs, records, dashboards, and communication workflows. This project demonstrates how an AI operations layer can bring those steps together without claiming real hospital deployment.

## Target Users

- Operations Managers
- Support Teams
- Healthcare operations teams

## What the Copilot Does

- Accepts New Incident submissions and produces summary, business impact, priority, owner team, category/subcategory, escalation assessment, confidence, recommendations, and automation actions.
- Persists Event History and action results, exposes Audit Logs, browses local SOP Knowledge, answers SOP questions in Ask Ops Copilot, and derives Dashboard metrics from persisted data.

## Key Features

| Feature | Description |
| --- | --- |
| New Incident | Submit an operational event for structured AI analysis. |
| Event History | Review persisted events, requested actions, and actual results. |
| Audit Logs | Review action execution records and statuses. |
| Knowledge | Browse local SOP documents and extracted sections. |
| Ask Ops Copilot | RAG-based SOP Q&A with source metadata. |
| Dashboard | Persisted event, action, audit, priority, status, department, and category metrics. |

## End-to-End Architecture

```mermaid
flowchart TD
  UI[React + Vite + TypeScript frontend] -->|HTTP| API[FastAPI backend]
  API --> AI[AI Service]
  AI --> RAG[RAG Service]
  RAG --> SOP[Local SOP documents]
  RAG --> CHROMA[Chroma vector store]
  AI --> OPENAI[OpenAI structured analysis]
  API --> ENGINE[Action Engine]
  ENGINE --> SIM[Simulated MVP incident / ticket / notification / escalation]
  ENGINE --> SMTP[SMTP email attempt]
  ENGINE --> RESULTS[Action results]
  API --> STORE[JSON persistence]
  STORE --> EVENTS[operational_events.json]
  STORE --> AUDIT[audit_logs.json]
```

## How an Operational Incident Flows Through the System

1. A user submits an event and FastAPI validates it.
2. The AI service retrieves relevant SOP context.
3. OpenAI returns a structured `AIResponse`.
4. Supported actions reach the Action Engine and action results are generated.
5. The event is persisted; audit records are written when possible.
6. Frontend operational views read persisted data through the APIs.

Unsupported actions are schema-rejected in normal AI responses. If one reaches the Action Engine defensively, it is recorded as failed rather than silently treated as successful.

## AI + RAG Approach

Local SOP sources are `lab_sop.txt`, `medicine_sop.txt`, and `cashless_appointment_sop.txt`. They are sectioned and stored in a Chroma persistent vector store. The service uses `text-embedding-3-small`; structured incident analysis retrieves the top three contexts and supplies them to `gpt-4.1-mini`. Ask Ops Copilot returns source document, section, and excerpt metadata.

The implementation supplies retrieved local SOP context to the AI prompt; automated tests verify retrieval-result handling and error paths, while formal retrieval-quality and grounding evaluation remains future work.

## Action Engine

Supported actions: `CREATE_INCIDENT`, `CREATE_TICKET`, `NOTIFY_OWNER_TEAM`, `SEND_EMAIL`, and `ESCALATE_CASE`.

`automation_actions` are AI-recommended instructions; `action_results` capture actual Action Engine attempts and statuses. Incident, ticket, notification, and escalation are simulated. `SEND_EMAIL` attempts SMTP delivery but is not verified as a production-grade external integration. Failed or unsupported actions are explicit, and audit records are written when audit persistence succeeds.

## Persistence and Auditability

Processed events use `data/operational_events.json`; audit records use `data/audit_logs.json`; Chroma runtime files are under `data/chroma`. JSON repositories use atomic file replacement and in-process locks. This is local MVP persistence: duplicate event IDs are possible, and non-fatal audit-write failure can diverge from event action results.

## API Overview

| Endpoint | Description |
| --- | --- |
| `GET /` | Basic service health message. |
| `POST /operational-events` | Analyze, execute supported actions, and persist an event. |
| `GET /operational-events` | Return persisted processed events. |
| `GET /audit-logs` | Return persisted action audit records. |
| `GET /knowledge` | Return the local SOP catalog. |
| `POST /ask` | Answer an SOP question with source metadata. |
| `GET /dashboard` | Return persisted event and audit metrics. |

## Technology Stack

| Area | Technology |
| --- | --- |
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI, Pydantic |
| AI | OpenAI, `gpt-4.1-mini`, `text-embedding-3-small` |
| RAG | Chroma |
| Testing | Python `unittest`, TypeScript typecheck/build |

## Repository Structure

```text
app/                 FastAPI application, services, schemas, actions, repositories, prompts, and RAG utilities
knowledge/documents/ Local SOP source documents
test/                Automated backend tests
docs/                Product, testing, and AI evaluation documentation
data/                Local runtime persistence (ignored by Git)
```

## Testing and AI Evaluation

The repository contains **27 automated backend tests** covering API behavior, JSON persistence, audit logs, Action Engine behavior, RAG/knowledge handling, Ask Ops Copilot, dashboard calculations, and controlled error paths.

- [Testing documentation](docs/TESTING.md)
- [AI evaluation and failure modes](docs/AI_EVALUATION.md)

The documentation distinguishes automated tests from reported manual verification. It does not claim formal LLM benchmarking or production RAG evaluation.

## Screenshots / Demo

Add synthetic-data screenshots before publishing: `docs/images/dashboard.png`, `docs/images/new-incident.png`, `docs/images/event-history.png`, `docs/images/audit-logs.png`, `docs/images/knowledge.png`, and `docs/images/ask-copilot.png`.

## Local Setup

### Backend

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn app.main:app --reload
```

Set `.env` values before using OpenAI or SMTP features. The backend runs at `http://127.0.0.1:8000`; Swagger is at `http://127.0.0.1:8000/docs`. Populate local Chroma from SOPs with `python -m app.rag.ingest`.

### Frontend

The React/Vite frontend is maintained in a separate workspace/repository. Its Vite project supports:

```bash
cd project
npm install
npm run dev
```

The API client supports `VITE_API_BASE_URL=http://127.0.0.1:8000`.

## Configuration

Copy `.env.example` to `.env` and provide `OPENAI_API_KEY`, `EMAIL_ADDRESS`, and `EMAIL_PASSWORD`. Never commit real credentials.

## Security / Privacy

- Do not commit `.env`, API keys, passwords, tokens, or SMTP credentials.
- `data/` is ignored because it contains local Chroma files, operational events, and audit records.
- Use synthetic/demo healthcare data only; do not publish real patient or member information.

## Limitations

- MVP JSON persistence; duplicate event IDs remain possible.
- Non-email actions are simulated; SMTP email is not verified as production-grade.
- Audit-write failures can diverge from event action results.
- No formal RAG quality or LLM consistency benchmark exists.
- No production hospital, CRM, or ticketing integration exists.
- Local-development project only; not a clinical decision system.

## Future Improvements

- Production database, real ticket/CRM and notification integrations, authentication/RBAC, idempotency, stronger audit guarantees, pagination/filtering, and observability.
- Formal RAG evaluation, automated LLM evaluation datasets, human-in-the-loop approval, production deployment, and healthcare-specific privacy/security controls.

## Project Status

**Completed MVP / portfolio project.** Implemented capabilities include structured incident analysis, SOP-backed retrieval, Action Engine results, event/audit persistence, knowledge browsing, Ask Ops Copilot Q&A, and a persisted-data dashboard.
