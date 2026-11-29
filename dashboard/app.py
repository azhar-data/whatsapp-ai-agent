"""Streamlit monitoring dashboard for the WhatsApp AI Agent."""
import os
import requests
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Azhar AI WhatsApp Dashboard", page_icon="💬", layout="wide")
API_URL = os.getenv("BACKEND_URL", "http://localhost:8000").rstrip("/")
API_KEY = os.getenv("BACKEND_API_KEY", "")
HEADERS = {"X-API-Key": API_KEY} if API_KEY else {}


def api_get(path):
    response = requests.get(f"{API_URL}{path}", headers=HEADERS, timeout=10)
    response.raise_for_status()
    return response.json()


def api_post(path, payload):
    response = requests.post(f"{API_URL}{path}", json=payload, headers=HEADERS, timeout=15)
    response.raise_for_status()
    return response.json()


st.title("💬 Azhar AI WhatsApp Assistant")
st.caption("Live monitoring • Conversation intelligence • Human handoff • Knowledge base")
try:
    health = api_get("/health")
    if health.get("status") != "ok":
        st.error("Backend is not healthy.")
        st.stop()
    data = api_get("/api/metrics")
except requests.RequestException as exc:
    st.error(f"Cannot connect to the Python backend at {API_URL}. Start Docker services and check the backend logs. Details: {exc}")
    st.stop()

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total messages", data["total_messages"])
c2.metric("Incoming", data["incoming_messages"])
c3.metric("AI replies", data["outgoing_messages"])
c4.metric("Contacts", data["total_contacts"])
c5.metric("Human handoffs", data["active_handoffs"])

left, right = st.columns([1.6, 1])
with left:
    st.subheader("Message activity")
    daily = pd.DataFrame(data.get("daily_messages", []))
    if not daily.empty:
        daily["day"] = pd.to_datetime(daily["day"])
        st.plotly_chart(px.bar(daily, x="day", y="count", title="Messages per day"), use_container_width=True)
    else:
        st.info("Message activity will appear after the first conversation.")
with right:
    st.subheader("Incoming sentiment")
    sentiments = pd.DataFrame(data.get("sentiments", []))
    if not sentiments.empty:
        st.plotly_chart(px.pie(sentiments, names="sentiment", values="count", hole=0.55), use_container_width=True)
    else:
        st.info("Sentiment data will appear after messages are processed.")

st.divider()
st.subheader("Contact management & human handoff")
try:
    contacts = api_get("/api/contacts")
    if contacts:
        for contact in contacts:
            col1, col2, col3 = st.columns([3, 1, 1])
            col1.write(f"**{contact['sender_name']}**")
            col1.caption(f"{contact['contact_id']} · {contact['message_count']} messages")
            col2.write("🟠 Human mode" if contact["handoff"] else "🟢 AI mode")
            if col3.button("Resume AI" if contact["handoff"] else "Pause AI", key=f"handoff-{contact['contact_id']}"):
                api_post(f"/api/contacts/{contact['contact_id']}/handoff", {"enabled": not bool(contact["handoff"])})
                st.rerun()
    else:
        st.info("No contacts recorded yet.")
except requests.RequestException as exc:
    st.warning(f"Contact list unavailable: {exc}")

st.divider()
st.subheader("Add documents to the RAG knowledge base")
uploaded = st.file_uploader("Upload PDF, DOCX, TXT, MD or CSV (maximum 10 MB)", type=["pdf", "docx", "txt", "md", "csv"])
if uploaded and st.button("Index document", type="primary"):
    try:
        response = requests.post(
            f"{API_URL}/api/knowledge/upload",
            files={"file": (uploaded.name, uploaded.getvalue(), uploaded.type or "application/octet-stream")},
            headers=HEADERS,
            timeout=60,
        )
        response.raise_for_status()
        st.success(f"Indexed {response.json()['chunks_indexed']} text chunks from {uploaded.name}.")
    except requests.RequestException as exc:
        st.error(f"Document indexing failed: {exc}")

st.divider()
st.subheader("Recent backend events")
try:
    logs = pd.DataFrame(api_get("/api/logs?limit=30"))
    if not logs.empty:
        st.dataframe(logs[["created_at", "level", "event", "detail"]], use_container_width=True, hide_index=True)
    else:
        st.info("No backend events yet.")
except requests.RequestException as exc:
    st.warning(f"Logs unavailable: {exc}")

st.caption("Tip: use the refresh button in your browser to refresh the dashboard. Do not expose this dashboard publicly without authentication and HTTPS.")
