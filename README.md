# 🤖 Azhar AI WhatsApp Assistant

**Advanced personal WhatsApp automation platform** built with Evolution API v2, n8n, a Python FastAPI backend, Gemini, SQLite conversation memory, lightweight RAG, and a Streamlit operations dashboard.

> This project automates replies. Keep a human in control: use handoff for sensitive conversations, test with a non-critical WhatsApp account first, and never expose the dashboard or API publicly without HTTPS and access controls.

## Features

- **Preserved n8n workflow:** Existing webhook, message normalization, safety filters, reply cleanup, and Evolution API send node remain in place. The AI generation node now calls the Python backend.
- **Conversation memory:** Recent per-contact messages are persisted in SQLite.
- **RAG knowledge base:** Upload PDF, DOCX, TXT, Markdown, and CSV files; text is chunked and retrieved with TF-IDF similarity.
- **Sentiment and urgency signals:** Lightweight English/Roman Urdu keyword heuristics flag positive, negative, neutral, and urgent messages.
- **Human handoff:** Pause automated responses per contact from the dashboard; resume AI when ready.
- **Streamlit dashboard:** Message metrics, activity chart, sentiment distribution, contact controls, document ingestion, and backend logs.
- **Containerized stack:** Evolution API, PostgreSQL, Redis, n8n, FastAPI, and Streamlit run with Docker Compose.

## Architecture

```mermaid
flowchart LR
  A[WhatsApp] --> B[Evolution API]
  B --> C[n8n workflow]
  C --> D[FastAPI backend]
  D --> E[Conversation memory SQLite]
  D --> F[Sentiment analysis]
  D --> G[RAG retrieval]
  D --> H[Gemini API]
  H --> D
  D --> C
  C --> B
  I[Streamlit dashboard] --> D
```

## Repository layout

```text
backend/
  main.py             FastAPI endpoints and OpenAI-compatible chat route
  ai_engine.py        Gemini chat completion client and response policy
  database.py         SQLite memory, contacts, metrics and logs
  rag_engine.py       Document ingestion, chunking and retrieval
  sentiment.py        Lightweight sentiment and urgency analysis
  config.py           Environment-backed configuration
dashboard/
  app.py              Streamlit monitoring and handoff interface
workflows/
  personal_whatsapp_ai_agent.json  Existing n8n workflow, updated to call FastAPI
knowledge_base/
  azhar_profile.md   Existing personal profile knowledge
  uploads/            Documents uploaded for retrieval
tests/
  test_sentiment.py
Dockerfile.backend
Dockerfile.dashboard
docker-compose.yml
.env.example
```

## Quick start (Windows PowerShell)

### 1. Requirements
- Docker Desktop with Docker Compose
- Gemini API key from [Google AI Studio](https://aistudio.google.com/)
- WhatsApp account for Evolution API pairing

### 2. Configure secrets

```powershell
git clone https://github.com/azhar-data/whatsapp-ai-agent.git
cd whatsapp-ai-agent
Copy-Item .env.example .env
notepad .env
```

Set unique strong values for `EVOLUTION_API_KEY`, `POSTGRES_PASSWORD`, and `BACKEND_API_KEY`; add your Gemini key. Do not reuse the sample placeholders or commit `.env`.

### 3. Start the stack

```powershell
docker compose up -d --build
docker compose ps
```

Services:
| Service | Local URL |
|---|---|
| Evolution API | http://localhost:8080 |
| n8n | http://localhost:5678 |
| FastAPI / OpenAPI docs | http://localhost:8000/docs |
| Health check | http://localhost:8000/health |
| Streamlit dashboard | http://localhost:8501 |

### 4. Connect WhatsApp and activate workflow

1. Open Evolution Manager at `http://localhost:8080/manager` (or create the instance through its API).
2. Create the instance named `personal-bot` and scan the QR code with WhatsApp Linked Devices.
3. Configure the Evolution webhook to call n8n's webhook path `/webhook/personal-whatsapp-ai-incoming` and subscribe to `MESSAGES_UPSERT`. Within the Compose network, use `http://n8n:5678/webhook/personal-whatsapp-ai-incoming`.
4. Import `workflows/personal_whatsapp_ai_agent.json` into n8n and activate it.
5. The workflow calls `http://backend:8000/v1/chat/completions`; Compose injects the shared `BACKEND_API_KEY` into n8n and FastAPI. The Evolution send node reads `EVOLUTION_API_KEY` from the n8n container environment. The backend calls Gemini using `GEMINI_API_KEY`.

### 5. Use the dashboard

Open http://localhost:8501 to view metrics, inspect recent backend events, pause AI replies for a contact (human handoff), and upload knowledge documents.

## API overview

- `GET /health` — service health
- `POST /v1/chat/completions` — OpenAI-compatible endpoint used by n8n
- `GET /api/metrics` — message and sentiment metrics
- `GET /api/contacts` — contacts and handoff state
- `POST /api/contacts/{contact_id}/handoff` — enable/disable human handoff
- `GET /api/logs?limit=30` — recent backend events
- `POST /api/knowledge/upload` — ingest one PDF/DOCX/TXT/MD/CSV document

Protected dashboard/API routes accept the `X-API-Key` header when `BACKEND_API_KEY` is configured.

## Local development

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
pip install -r dashboard/requirements.txt
$env:DATABASE_PATH = "data/whatsapp_ai.db"
uvicorn backend.main:app --reload
```

In another terminal:
```powershell
$env:BACKEND_URL = "http://localhost:8000"
streamlit run dashboard/app.py
```

Run the included tests:
```powershell
python -m unittest discover -s tests -v
```

## Important operational notes

- SQLite is suitable for a personal/small deployment. For multi-worker or higher-volume production, migrate conversation storage to PostgreSQL.
- Sentiment detection is a transparent heuristic, not a clinical or reliable language-understanding classifier.
- RAG retrieval is lexical TF-IDF, not a vector database or embedding model. Verify uploaded document contents and keep private files private.
- Message history is stored locally in the backend data volume. Define retention and backup policies before real use.
- Do not expose ports 8000/8501 directly to the public internet without TLS, authentication, firewalling, and rate limiting.
- The workflow's response guards are retained. The backend also strips unsolicited Salam greetings when the incoming message did not contain one.
- Human handoff suppresses the workflow send step for the selected contact. The operator must reply manually through WhatsApp.

## Troubleshooting

```powershell
docker compose logs -f backend
docker compose logs -f n8n
docker compose restart backend dashboard n8n
```

If AI replies fail, check `GEMINI_API_KEY`, provider quota, backend logs, and that the n8n workflow is active. If handoff does not apply, confirm the workflow was re-imported after the latest JSON update.

## Author

**Muhammad Azhar**  
GitHub: https://github.com/azhar-data  
LinkedIn: https://www.linkedin.com/in/muhammad-azhar-ai-engineer

## License

MIT
