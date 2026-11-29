<div align="center">

# 🤖 Azhar AI WhatsApp Assistant

### Intelligent WhatsApp Automation · Personal AI Agent · Python Backend

<p>
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI"/>
  <img src="https://img.shields.io/badge/n8n-Automation-EA4B71?style=for-the-badge&logo=n8n&logoColor=white" alt="n8n"/>
  <img src="https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit"/>
  <img src="https://img.shields.io/badge/Gemini-AI%20Engine-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white" alt="Gemini"/>
  <img src="https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker"/>
</p>

**A modular AI-powered WhatsApp assistant** that combines n8n workflow automation, a Python FastAPI backend, Gemini-powered responses, per-contact conversation memory, document-based retrieval, sentiment signals, and a Streamlit monitoring dashboard.

[✨ Features](#-key-features) · [🏗️ Architecture](#️-system-architecture) · [🚀 Quick Start](#-quick-start) · [📊 Dashboard](#-dashboard-preview) · [🔌 API](#-api-reference)

<br/>

<img src="docs/assets/dashboard-preview.svg" alt="Azhar AI premium dark control center dashboard preview" width="100%"/>

<sub>Premium dashboard concept preview · The running application displays live values returned by your backend.</sub>

</div>

---

## 🌟 Overview

Azhar AI WhatsApp Assistant is a personal automation project designed to help process incoming WhatsApp messages and generate context-aware replies.

The platform separates responsibilities into independent components:

- **Evolution API** connects the WhatsApp account.
- **n8n** orchestrates incoming messages and outgoing replies.
- **FastAPI** manages AI requests, conversation memory, sentiment signals, knowledge retrieval, and application APIs.
- **Gemini** generates natural-language responses.
- **SQLite** stores per-contact conversation history and application events.
- **Streamlit** provides an operator dashboard for monitoring, document uploads, and human handoff.

> ⚠️ **Responsible automation:** This is a personal assistant project, not an unattended customer-support system. Test with a secondary WhatsApp account first. Review sensitive conversations manually, and never expose the dashboard or backend publicly without appropriate authentication, HTTPS, and network restrictions.

## ✨ Key Features

<table>
<tr>
<td width="50%">

### 🧠 AI Conversation Engine
- Gemini-compatible chat completion API
- Concise, context-aware replies
- Roman Urdu and English response support
- Recent per-contact conversation context
- Existing workflow instructions passed to the AI

</td>
<td width="50%">

### 💾 Conversation Memory
- SQLite-based persistence
- Separate history for each contact
- Recent message context for responses
- Contact activity and message statistics
- Local persistent Docker volume

</td>
</tr>
<tr>
<td width="50%">

### 📚 Knowledge Base & RAG
- Upload PDF, DOCX, TXT, Markdown, and CSV
- Automatic text extraction and chunking
- TF-IDF-based relevant passage retrieval
- Existing profile Markdown indexed at startup
- Document ingestion through dashboard/API

</td>
<td width="50%">

### 💬 Human-in-the-Loop
- Pause AI replies for individual contacts
- Resume automated replies when appropriate
- Handoff state visible in dashboard
- Manual operator response for sensitive cases

</td>
</tr>
<tr>
<td width="50%">

### 📊 Analytics & Monitoring
- Incoming and outgoing message totals
- Contact count and handoff count
- Daily message activity chart
- Incoming sentiment distribution
- Recent backend event and error logs

</td>
<td width="50%">

### 🛡️ Safety & Operations
- Environment-based API credentials
- Optional shared backend API key
- Message length validation
- Greeting and reply cleanup safeguards
- Docker Compose deployment
- Basic sentiment and urgency indicators

</td>
</tr>
</table>

## 📊 Dashboard

The redesigned Streamlit interface is a compact operations console for monitoring and managing the assistant. It uses a dark navy visual system, a dedicated navigation sidebar, clean KPI cards, and focused pages for day-to-day operations.

<div align="center">

<img src="docs/assets/dashboard-preview.svg" alt="Premium Azhar AI WhatsApp Agent dashboard concept" width="100%"/>

<sub>Dashboard design preview · Values in this illustration are sample data; the running dashboard reads metrics from your backend.</sub>

</div>

### Dashboard workspace

| Page | Purpose |
|---|---|
| **Overview** | Message totals, incoming/outgoing counts, contacts, handoffs, daily activity, sentiment and automation snapshot |
| **Contacts & Handoff** | Search contacts, inspect AI/Human mode and pause or resume AI replies for an individual contact |
| **Knowledge Base** | Upload PDF, DOCX, TXT, Markdown and CSV files for indexing |
| **Activity Logs** | Review recent backend events, filter by severity and search event details |

### Open the dashboard

After starting the Docker services, visit **[http://localhost:8501](http://localhost:8501)**.

The dashboard talks to the FastAPI service over the internal Docker network. It does not replace the n8n workflow editor; n8n remains available at **[http://localhost:5678](http://localhost:5678)**.

> **Important:** The SVG above is a design illustration, not a live screenshot. Its figures and chart values are illustrative. The actual dashboard populates its cards and charts from the backend API.

## 🏗️ System Architecture

```mermaid
flowchart TD
    WA["📱 WhatsApp User"]
    EVO["🔗 Evolution API"]
    N8N["⚙️ n8n Workflow"]
    API["🐍 FastAPI Backend"]
    AI["✨ Gemini AI"]
    MEM[("💾 SQLite Memory")]
    RAG["📚 RAG / TF-IDF Retrieval"]
    SENT["💡 Sentiment & Urgency"]
    DASH["📊 Streamlit Dashboard"]
    OPS["👤 Human Operator"]

    WA <--> EVO
    EVO <--> N8N
    N8N <--> API
    API <--> AI
    API <--> MEM
    API --> RAG
    API --> SENT
    DASH <--> API
    DASH --> OPS
```

### Message lifecycle

1. A contact sends a WhatsApp message.
2. Evolution API forwards the event to the configured n8n webhook.
3. n8n normalizes the event and applies its existing safety filters.
4. n8n sends the message, contact metadata, and workflow instructions to FastAPI.
5. FastAPI checks human-handoff status and message limits.
6. Conversation history, sentiment signals, and relevant knowledge snippets are prepared.
7. The backend requests a response from Gemini.
8. The reply is stored and returned to n8n.
9. n8n applies its reply guards and sends the response through Evolution API.

If human handoff is enabled for a contact, the backend returns a handoff marker and the workflow skips the automated send step.

## 🧰 Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Main backend language |
| FastAPI | REST API and AI chat endpoint |
| n8n | Workflow automation |
| Evolution API | WhatsApp connectivity |
| Google Gemini | AI response generation |
| SQLite | Conversation memory and logs |
| scikit-learn | TF-IDF document retrieval |
| Streamlit | Monitoring and operator dashboard |
| Pandas & Plotly | Dashboard data and charts |
| Docker Compose | Multi-service deployment |
| PostgreSQL | Evolution API persistence |
| Redis | Evolution API cache |

## 📁 Project Structure

```text
whatsapp-ai-agent/
│
├── backend/
│   ├── __init__.py
│   ├── main.py                 # FastAPI routes and chat endpoint
│   ├── config.py               # Environment configuration
│   ├── database.py             # SQLite memory, contacts and logs
│   ├── ai_engine.py            # Gemini API integration and system policy
│   ├── rag_engine.py            # Document ingestion and retrieval
│   └── sentiment.py             # Sentiment and urgency heuristics
│
├── dashboard/
│   ├── app.py                  # Premium Streamlit control center
│   └── requirements.txt        # Dashboard dependencies
│
├── workflows/
│   └── personal_whatsapp_ai_agent.json
│
├── knowledge_base/
│   ├── azhar_profile.md
│   └── uploads/                 # Uploaded documents (kept out of Git)
│
├── docs/
│   └── assets/
│       └── dashboard-preview.svg
│
├── tests/
│   └── test_sentiment.py
│
├── Dockerfile.backend
├── Dockerfile.dashboard
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

## 🚀 Quick Start

### 1. Prerequisites

Install the following:

- [Git](https://git-scm.com/downloads)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- A [Google AI Studio](https://aistudio.google.com/) API key
- An account/device for WhatsApp Linked Devices pairing

### 2. Clone the repository

**Windows PowerShell:**

```powershell
git clone https://github.com/azhar-data/whatsapp-ai-agent.git
cd whatsapp-ai-agent
```

### 3. Configure environment variables

Create your local environment file:

```powershell
Copy-Item .env.example .env
notepad .env
```

Update the following values in `.env`:

| Variable | Description |
|---|---|
| `GEMINI_API_KEY` | Your Google Gemini API key |
| `GEMINI_MODEL` | Gemini model name |
| `EVOLUTION_API_KEY` | Strong Evolution API authentication key |
| `POSTGRES_PASSWORD` | Strong PostgreSQL password |
| `BACKEND_API_KEY` | Separate shared secret for backend/dashboard API access |
| `SERVER_URL` | Public/base Evolution API URL when deploying |

Generate unique, strong secrets for the Evolution API key, database password, and backend API key. Never commit your real `.env` file.

### 4. Build and launch services

```powershell
docker compose up -d --build
```

Check container status:

```powershell
docker compose ps
```

View logs:

```powershell
docker compose logs -f backend
```

### 5. Open the applications

| Service | Local address | Purpose |
|---|---|---|
| 📊 Streamlit | [localhost:8501](http://localhost:8501) | Dashboard |
| 🐍 FastAPI | [localhost:8000/docs](http://localhost:8000/docs) | API documentation |
| ❤️ Health | [localhost:8000/health](http://localhost:8000/health) | Backend health |
| ⚙️ n8n | [localhost:5678](http://localhost:5678) | Workflow editor |
| 🔗 Evolution API | [localhost:8080](http://localhost:8080) | WhatsApp integration |

### 6. Connect WhatsApp and n8n

1. Open the Evolution API manager/API and create an instance named `personal-bot`.
2. Pair the WhatsApp account by scanning the QR code through WhatsApp → Linked Devices.
3. Configure the Evolution webhook to send `MESSAGES_UPSERT` events to:

   `http://n8n:5678/webhook/personal-whatsapp-ai-incoming`

   This is the internal Docker network URL. Configure the appropriate externally reachable webhook URL if your deployment requires it.

4. Import `workflows/personal_whatsapp_ai_agent.json` into n8n.
5. Confirm the workflow's backend URL is `http://backend:8000/v1/chat/completions`.
6. Confirm `BACKEND_API_KEY` and `EVOLUTION_API_KEY` are available to the n8n container.
7. Activate the workflow and test with a separate WhatsApp account.

**Important:** Importing a workflow does not automatically configure the Evolution webhook or pair WhatsApp. Complete those integration steps before expecting messages to flow.

## 🔌 API Reference

The backend exposes the following endpoints:

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Service health check |
| `POST` | `/v1/chat/completions` | OpenAI-compatible chat endpoint for n8n |
| `GET` | `/api/metrics` | Message and sentiment metrics |
| `GET` | `/api/contacts` | Contact list and handoff states |
| `POST` | `/api/contacts/{contact_id}/handoff` | Enable/disable human handoff |
| `GET` | `/api/logs?limit=30` | Recent application events |
| `POST` | `/api/knowledge/upload` | Upload and index a knowledge document |

When `BACKEND_API_KEY` is configured, protected endpoints accept:

```http
X-API-Key: YOUR_BACKEND_API_KEY
```

Interactive API documentation is available at [http://localhost:8000/docs](http://localhost:8000/docs).

## 🧪 Run Tests

Create a Python virtual environment:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
```

Run the included unit tests:

```powershell
python -m unittest discover -s tests -v
```

## 💻 Local Development (Without Docker)

Install backend and dashboard dependencies:

```powershell
pip install -r backend/requirements.txt
pip install -r dashboard/requirements.txt
```

Start FastAPI:

```powershell
$env:DATABASE_PATH = "data/whatsapp_ai.db"
uvicorn backend.main:app --reload
```

In a separate terminal, start Streamlit:

```powershell
$env:BACKEND_URL = "http://localhost:8000"
streamlit run dashboard/app.py
```

For AI responses, configure `GEMINI_API_KEY` in the environment before starting the backend.

## 🔐 Security & Privacy Notes

- Keep API keys and database passwords in local environment variables, not source files.
- Do not commit `.env`, uploaded private documents, or runtime database files.
- Restrict public access to FastAPI and Streamlit; use HTTPS, authentication, firewall rules, and rate limiting for internet-facing deployments.
- Conversation content is stored in the local SQLite database volume. Set a retention and backup policy that fits your privacy needs.
- Use a secondary WhatsApp account while testing automation.
- Human handoff is an operator workflow; it does not itself send a notification to a human or guarantee that a manual response has been sent.
- The included sentiment analysis is a keyword heuristic. It may misclassify Roman Urdu, sarcasm, mixed-language text, and context-dependent messages.
- RAG currently uses TF-IDF lexical similarity. It is not a neural embedding model or a vector database.

## 🛠️ Troubleshooting

**Check running containers**

```powershell
docker compose ps
```

**Inspect backend logs**

```powershell
docker compose logs -f backend
```

**Inspect n8n logs**

```powershell
docker compose logs -f n8n
```

**Restart the application services**

```powershell
docker compose restart backend dashboard n8n
```

If Gemini responses fail, verify the API key, model availability, quota, and backend logs. If the WhatsApp workflow does not run, check the Evolution webhook URL, event subscription, n8n activation state, and Docker service connectivity.

## 🗺️ Roadmap

- [x] FastAPI backend foundation
- [x] SQLite conversation memory
- [x] Sentiment and urgency heuristics
- [x] TF-IDF knowledge retrieval
- [x] Streamlit analytics dashboard
- [x] Per-contact human handoff
- [x] Docker Compose integration
- [ ] Automated end-to-end WhatsApp integration tests
- [ ] PostgreSQL-backed conversation memory option
- [ ] Semantic embeddings and vector database
- [ ] Role-based dashboard authentication
- [ ] Configurable conversation retention and backup tooling

## 👨‍💻 Author

<div align="center">

### Muhammad Azhar

**AI / ML Enthusiast · Python Developer · Generative AI & Automation**

[![GitHub](https://img.shields.io/badge/GitHub-azhar--data-181717?style=for-the-badge&logo=github)](https://github.com/azhar-data)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Muhammad%20Azhar-0A66C2?style=for-the-badge&logo=linkedin)](https://www.linkedin.com/in/muhammad-azhar-ai-engineer)

</div>

## 📄 License

This project is distributed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

<div align="center">

**If this project interests you, consider giving the repository a ⭐**

Made with ❤️ and Python by **Muhammad Azhar**

</div>
