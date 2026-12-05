#!/bin/bash
set -e

cd /evolution

# If DATABASE_CONNECTION_URI is missing (first boot before configuring HF Secrets),
# serve a clear setup page on port 7860 instead of crash-looping.
if [ -z "$DATABASE_CONNECTION_URI" ]; then
  echo "[start.sh] DATABASE_CONNECTION_URI is not set. Serving setup instructions on port 7860..."
  exec node -e "
    const http = require('http');
    const port = Number(process.env.SERVER_PORT || 7860);
    const html = \`<!DOCTYPE html>
<html>
<head><meta charset='utf-8'><title>WhatsApp AI Agent - Setup Required</title>
<style>body{font-family:system-ui,sans-serif;max-width:680px;margin:48px auto;padding:0 20px;line-height:1.6;color:#111}code{background:#f3f4f6;padding:2px 6px;border-radius:4px}li{margin:8px 0}</style>
</head>
<body>
<h2>🤖 Personal WhatsApp AI Agent — Setup Required</h2>
<p>Configure these <b>Secrets</b> in your Hugging Face Space (<b>Settings → Variables and secrets</b>) and restart the Space:</p>
<ul>
  <li><code>DATABASE_CONNECTION_URI</code> — Free PostgreSQL connection string from <b>Neon.tech</b> or <b>Supabase</b></li>
  <li><code>GEMINI_API_KEY</code> — Your Google AI Studio Gemini API key</li>
  <li><code>EVOLUTION_API_KEY</code> — Password/API key for Evolution Manager (e.g. <code>my_secret_key_123</code>)</li>
  <li><code>ALERT_WHATSAPP_NUMBER</code> — Optional emergency alert number (e.g. <code>923366958012</code>)</li>
</ul>
</body></html>\`;
    http.createServer((req, res) => {
      res.writeHead(200, {'Content-Type': 'text/html; charset=utf-8'});
      res.end(html);
    }).listen(port, '0.0.0.0', () => console.log('Setup info server listening on', port));
  "
fi

# Configure Evolution API environment defaults for Hugging Face Spaces (single container, port 7860)
export DOCKER_ENV="true"
export SERVER_TYPE="${SERVER_TYPE:-http}"
export SERVER_PORT="${SERVER_PORT:-${PORT:-7860}}"

if [ -z "$SERVER_URL" ]; then
  if [ -n "$RENDER_EXTERNAL_URL" ]; then
    export SERVER_URL="$RENDER_EXTERNAL_URL"
  elif [ -n "$SPACE_HOST" ]; then
    export SERVER_URL="https://${SPACE_HOST}"
  else
    export SERVER_URL="http://localhost:${SERVER_PORT}"
  fi
fi

export AUTHENTICATION_TYPE="apikey"
export AUTHENTICATION_API_KEY="${EVOLUTION_API_KEY:-${AUTHENTICATION_API_KEY:-my_secret_key_123}}"
export AUTHENTICATION_EXPOSE_IN_FETCH_INSTANCES="true"

export DATABASE_PROVIDER="${DATABASE_PROVIDER:-postgresql}"
export DATABASE_CLIENT_NAME="${DATABASE_CLIENT_NAME:-evolution_exchange}"
export DATABASE_SAVE_DATA_INSTANCE="true"
export DATABASE_SAVE_DATA_NEW_MESSAGE="true"
export DATABASE_SAVE_MESSAGE_UPDATE="true"
export DATABASE_SAVE_DATA_CONTACTS="true"
export DATABASE_SAVE_DATA_CHATS="true"

# Use built-in local memory cache so no external Redis server is needed
export CACHE_REDIS_ENABLED="false"
export CACHE_LOCAL_ENABLED="true"

# Route incoming WhatsApp messages automatically to the built-in AI Agent
export WEBHOOK_GLOBAL_ENABLED="true"
export WEBHOOK_GLOBAL_URL="http://127.0.0.1:3001/webhook/personal-whatsapp-ai-incoming"
export WEBHOOK_GLOBAL_WEBHOOK_BY_EVENTS="false"
export WEBHOOK_EVENTS_MESSAGES_UPSERT="true"
export WEBHOOK_EVENTS_QRCODE_UPDATED="false"
export WEBHOOK_EVENTS_MESSAGES_SET="false"
export WEBHOOK_EVENTS_MESSAGES_EDITED="false"
export WEBHOOK_EVENTS_MESSAGES_UPDATE="false"
export WEBHOOK_EVENTS_MESSAGES_DELETE="false"
export WEBHOOK_EVENTS_SEND_MESSAGE="false"
export WEBHOOK_EVENTS_SEND_MESSAGE_UPDATE="false"
export WEBHOOK_EVENTS_CONTACTS_SET="false"
export WEBHOOK_EVENTS_CONTACTS_UPSERT="false"
export WEBHOOK_EVENTS_CONTACTS_UPDATE="false"
export WEBHOOK_EVENTS_PRESENCE_UPDATE="false"
export WEBHOOK_EVENTS_CHATS_SET="false"
export WEBHOOK_EVENTS_CHATS_UPSERT="false"
export WEBHOOK_EVENTS_CHATS_UPDATE="false"
export WEBHOOK_EVENTS_CHATS_DELETE="false"
export WEBHOOK_EVENTS_GROUPS_UPSERT="false"
export WEBHOOK_EVENTS_GROUPS_UPDATE="false"
export WEBHOOK_EVENTS_GROUP_PARTICIPANTS_UPDATE="false"
export WEBHOOK_EVENTS_CONNECTION_UPDATE="false"
export WEBHOOK_EVENTS_LABELS_EDIT="false"
export WEBHOOK_EVENTS_LABELS_ASSOCIATION="false"
export WEBHOOK_EVENTS_CALL="false"

# Start lightweight Node.js AI Agent webhook server in background
node /evolution/hf_agent/agent.js &

# Deploy Prisma migrations and start Evolution API on port 7860
. ./Docker/scripts/deploy_database.sh
exec npm run start:prod
