---
title: Personal WhatsApp AI Agent
emoji: 🤖
colorFrom: blue
colorTo: green
sdk: docker
app_port: 7860
pinned: false
---

# 🤖 Personal WhatsApp AI Agent

An intelligent, low-latency **Personal WhatsApp AI Agent** powered by **Evolution API v2**, **n8n**, and **Google Gemini** (via OpenAI-compatible API). 

This agent automatically handles incoming personal WhatsApp messages on your behalf with natural, human-like responses, strict privacy guards, anti-hallucination rules, and zero unsolicited counter-questions.

---

## 🚀 Key Features

- **⚡ Fast & Natural Conversation:** Speaks politely in natural Roman Urdu (or English) without annoying robotic intros (*e.g., stops saying "Main Azhar ka AI assistant hoon..."*).
- **🛡️ Strict Salam Recognition:** Only responds with *"Walaikum Assalam"* when the sender actually sends an Islamic greeting (*Salam, Assalam o Alaikum, AoA*). Ignores Salam for casual greetings like *"Hi"*, *"Hello"*, or *"Wadiya"*.
- **🚫 No-Question Policy:** Delivers direct, accurate statements without asking unsolicited counter-questions (*e.g., no "Aap sunayein, kaise hain?"*).
- **🔒 Anti-Hallucination Guard:** Protects privacy and never fabricates real-time whereabouts, meetings, or availability. Directs contacts to leave a message.
- **📁 Personal Knowledge Base:** Accurately shares profile details, GitHub/LinkedIn links, and professional skill sets only when specifically requested.
- **🎙️ Multimodal Placeholder Support:** Gracefully acknowledges voice notes, stickers, images, and documents.
- **🐳 Self-Hosted & Containerized:** Entirely run locally or on a cloud VPS using Docker Compose.

---

## 🏗️ Architecture

```mermaid
flowchart LR
    A[WhatsApp Sender] -->|Message| B[Evolution API v2]
    B -->|Webhook Event| C[n8n Workflow]
    C -->|Normalize & Filter| D[Safety & Profile Context]
    D -->|Chat Completion| E[Google Gemini LLM]
    E -->|Clean Response| F[Programmatic Guard]
    F -->|Send Text API| B
    B -->|Delivery| A
```

### Workflow Pipeline in n8n:
1. **Incoming WhatsApp Webhook:** Receives `messages.upsert` events from Evolution API.
2. **Normalize & Safety Filter:** Filters out group chats and self-messages; prepares system prompt and context.
3. **Generate Reply:** Calls Google Gemini with tuned temperature and max tokens.
4. **Prepare Reply (Guards):** Strips surrounding quotes, eliminates rogue salams, and ensures no counter-questions.
5. **Send Reply (Baileys Bridge):** Dispatches the message back to the sender via Evolution API.

---

## 📦 Project Structure

```text
whatsapp-ai-agent/
├── Dockerfile                      # Single-container setup for Hugging Face Spaces (Port 7860)
├── docker-compose.yml              # Local multi-container setup (Evolution API + PostgreSQL + Redis + n8n)
├── .dockerignore                   # Excludes local volumes and secrets from Docker build
├── .env.example                    # Environment variables template
├── .gitignore                      # Git ignore rules
├── README.md                       # Documentation & Hugging Face Space metadata
├── hf_agent/
│   ├── agent.js                    # Lightweight Node.js AI Agent + Emergency Alert server
│   └── start.sh                    # Hugging Face container startup script
├── knowledge_base/
│   └── azhar_profile.md            # Persona & knowledge base guidelines
└── workflows/
    └── personal_whatsapp_ai_agent.json  # Complete exportable n8n workflow
```

---

## 🛠️ Quick Start Guide

### 1. Prerequisites
- [Docker & Docker Desktop](https://www.docker.com/) installed and running.
- [Google AI Studio API Key](https://aistudio.google.com/) (Gemini).

### 2. Clone the Repository
```bash
git clone https://github.com/azhar-data/whatsapp-ai-agent.git
cd whatsapp-ai-agent
```

### 3. Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Adjust the API keys and passwords as needed.

### 4. Start Docker Containers
```bash
docker compose up -d
```
This spins up:
- **Evolution API:** `http://localhost:8080`
- **n8n Automation:** `http://localhost:5678`
- **PostgreSQL Database:** Internal (Port 5432)
- **Redis Cache:** Internal (Port 6379)

---

## 📲 WhatsApp & n8n Setup

### Step 1: Connect WhatsApp
1. Open Evolution Manager at `http://localhost:8080/manager` (or use the API).
2. Create an instance named `personal-bot`.
3. Scan the QR code using your WhatsApp (Linked Devices).

### Step 2: Configure Webhook
Set the Evolution instance webhook destination:
- **URL:** `http://n8n:5678/webhook/personal-whatsapp-ai-incoming` (or `http://host.docker.internal:5678/webhook/personal-whatsapp-ai-incoming`)
- **Event:** `MESSAGES_UPSERT`

### Step 3: Import Workflow in n8n
1. Open n8n at `http://localhost:5678`.
2. Go to **Workflows** > **Import from File**.
3. Select `workflows/personal_whatsapp_ai_agent.json`.
4. Open the node **Generate Reply (OpenRouter)**:
   - In Header `Authorization`, replace `YOUR_GEMINI_API_KEY` with your actual Gemini API key:
     `Bearer <YOUR_ACTUAL_KEY>`
5. In **Send Reply via Baileys Bridge**, ensure the `apikey` header matches your Evolution API key.
6. Toggle the workflow to **Active / Published**.

---

## ☁️ Deploy on Hugging Face Spaces (Free, No Credit Card)

This repository includes a `Dockerfile` and built-in Node.js AI agent (`hf_agent/`) tailored for **Hugging Face Spaces (Docker SDK, port 7860)**.

### Step 1: Create a Free PostgreSQL Database
1. Sign up on [Neon.tech](https://neon.tech/) or [Supabase](https://supabase.com/) (no credit card required).
2. Create a PostgreSQL project and copy the connection string (`postgresql://...`).

### Step 2: Create a Hugging Face Space
1. Go to [huggingface.co/new-space](https://huggingface.co/new-space).
2. Choose **Docker** as the Space SDK (**Blank** template) and **CPU Basic (Free - 16 GB RAM)**.
3. Push this repository to your Hugging Face Space:
   ```bash
   git remote add hf https://huggingface.co/spaces/<YOUR_HF_USERNAME>/<SPACE_NAME>
   git push hf main
   ```

### Step 3: Add Hugging Face Space Secrets
In your Space go to **Settings → Variables and secrets** and add these **Secrets**:
- `DATABASE_CONNECTION_URI` — Your Neon/Supabase PostgreSQL connection URL
- `GEMINI_API_KEY` — Your Google AI Studio Gemini API key
- `EVOLUTION_API_KEY` — Password for Evolution Manager (e.g. `my_secret_key_123`)
- `ALERT_WHATSAPP_NUMBER` — WhatsApp number for urgent/emergency alerts (e.g. `923366958012`)

### Step 4: Connect WhatsApp & Keep Awake
1. Restart the Space and open `https://<YOUR_SPACE>.hf.space/manager` (log in with `EVOLUTION_API_KEY`).
2. Create an instance named `personal-bot` and scan the QR code from WhatsApp **Linked Devices**.
3. *(Optional)* Add a free monitor on [UptimeRobot](https://uptimerobot.com/) pinging your Space URL every 12 hours so the Space stays awake past the 48-hour idle timer.

---

## 🎯 Response Examples

| Incoming Message | Agent Response |
| :--- | :--- |
| **`Hi`** | *"Hi!"* |
| **`Assalam o Alaikum`** | *"Walaikum Assalam."* |
| **`Kaise ho?`** | *"Alhamdulillah, bilkul theek."* |
| **`Wadiya`** | *"Zabardast!"* |
| **`Azhar bhai kahan ho?`** | *"Azhar bhai abhi masroof hain. Aap apna paighaam chhor dein, wo free hotay hi aapse rabta karenge."* |
| **`Azhar ka GitHub profile?`** | *"Ye raha Azhar ka GitHub profile: https://github.com/azhar-data"* |

---

## 👤 Author

**Muhammad Azhar**
- **GitHub:** [@azhar-data](https://github.com/azhar-data)
- **LinkedIn:** [Muhammad Azhar](https://www.linkedin.com/in/muhammad-azhar-ai-engineer)

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).
