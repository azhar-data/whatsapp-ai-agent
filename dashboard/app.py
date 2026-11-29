"""Premium Streamlit control centre for the WhatsApp AI Agent."""
from __future__ import annotations

import os
from datetime import datetime

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st

st.set_page_config(
    page_title="Azhar AI • Command Center",
    page_icon="💠",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_URL = os.getenv("BACKEND_URL", "http://localhost:8000").rstrip("/")
API_KEY = os.getenv("BACKEND_API_KEY", "")
HEADERS = {"X-API-Key": API_KEY} if API_KEY else {}
ACCENT = "#7C8CFF"
CHART_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", color="#AAB4CC", size=12),
    margin=dict(l=8, r=8, t=34, b=8),
    xaxis=dict(showgrid=False, zeroline=False, color="#78839D"),
    yaxis=dict(showgrid=True, gridcolor="rgba(148,163,184,.10)", zeroline=False, color="#78839D"),
    hoverlabel=dict(bgcolor="#171F32", bordercolor="#303B55", font_color="#F4F7FF"),
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');
    :root { --bg:#0A0F1B; --panel:#111A2B; --panel2:#151F33; --line:rgba(148,163,184,.14); --muted:#8D9AB4; --text:#F2F5FC; }
    html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
    .stApp { background:radial-gradient(ellipse at 78% -12%,rgba(92,105,220,.16),transparent 35%),#0A0F1B; color:var(--text); }
    [data-testid="stHeader"] { background:rgba(10,15,27,.72); }
    [data-testid="stSidebar"] { background:linear-gradient(180deg,#10182A 0%,#0D1422 100%); border-right:1px solid var(--line); }
    [data-testid="stSidebar"] > div { padding-top:1.2rem; }
    .block-container { padding-top:2rem; padding-bottom:3rem; max-width:1500px; }
    h1,h2,h3 { color:#F4F6FC !important; font-family:'Space Grotesk',sans-serif !important; letter-spacing:-.035em; }
    h1 { font-size:2rem !important; }
    h2 { font-size:1.35rem !important; }
    h3 { font-size:1.02rem !important; }
    p, label, .stCaption { color:#AAB4CC; }
    .brand { display:flex; align-items:center; gap:12px; padding:7px 4px 24px; }
    .brand-mark { width:42px;height:42px;border-radius:14px;display:grid;place-items:center;background:linear-gradient(135deg,#7888FF,#9B72F2);color:white;font-size:21px;box-shadow:0 8px 28px rgba(124,140,255,.28); }
    .brand-name { color:#F4F6FC;font:700 17px 'Space Grotesk'; }
    .brand-sub { color:#7F8BA5;font-size:10px;letter-spacing:.15em;text-transform:uppercase;margin-top:2px; }
    .eyebrow { color:#8794B0;text-transform:uppercase;letter-spacing:.16em;font-size:10px;font-weight:700;margin-bottom:8px; }
    .page-sub { color:#8996B0;font-size:13px;margin-top:-8px;margin-bottom:22px; }
    .top-chip { display:inline-flex;align-items:center;gap:8px;border:1px solid rgba(52,211,153,.22);background:rgba(16,185,129,.08);color:#6EE7B7;border-radius:30px;padding:7px 12px;font-size:11px;font-weight:700; }
    .dot { width:7px;height:7px;background:#34D399;border-radius:50%;box-shadow:0 0 10px #34D399; }
    .metric-card { background:linear-gradient(145deg,rgba(24,35,56,.98),rgba(16,25,42,.98));border:1px solid var(--line);border-radius:17px;padding:17px 18px 15px;min-height:122px;box-shadow:0 10px 30px rgba(0,0,0,.12); }
    .metric-label { color:#8F9BB4;font-size:11px;font-weight:600;letter-spacing:.04em; }
    .metric-value { color:#F4F6FC;font:700 29px 'Space Grotesk';margin-top:9px;line-height:1.1; }
    .metric-foot { color:#72809B;font-size:10px;margin-top:9px; }
    .panel { background:linear-gradient(145deg,rgba(20,30,49,.96),rgba(15,24,40,.96));border:1px solid var(--line);border-radius:18px;padding:19px 20px; }
    .panel-title { color:#EEF2FB;font:600 15px 'Space Grotesk';margin-bottom:3px; }
    .panel-note { color:#8290AA;font-size:11px;margin-bottom:15px; }
    .contact-card { background:#131E31;border:1px solid var(--line);border-radius:14px;padding:14px 15px;margin-bottom:10px; }
    .contact-name { color:#F1F4FC;font-weight:700;font-size:13px; }
    .contact-id { color:#8491AB;font-size:10px;margin-top:3px; }
    .status-ai { color:#6EE7B7;background:rgba(16,185,129,.10);border:1px solid rgba(16,185,129,.20);border-radius:30px;padding:5px 9px;font-size:10px;font-weight:700; }
    .status-human { color:#FBBF24;background:rgba(245,158,11,.10);border:1px solid rgba(245,158,11,.20);border-radius:30px;padding:5px 9px;font-size:10px;font-weight:700; }
    div.stButton > button { border-radius:10px;border:1px solid rgba(124,140,255,.35);background:rgba(124,140,255,.12);color:#DCE2FF;font-weight:700;transition:all .18s ease; }
    div.stButton > button:hover { border-color:#8C9AFF;background:rgba(124,140,255,.22);color:white; }
    div.stButton > button[kind="primary"] { background:linear-gradient(110deg,#6678F5,#8B6FE8);border:0;color:white; }
    .stTextInput input,.stTextArea textarea,.stSelectbox div[data-baseweb="select"] { background:#111B2D !important;color:#EDF1FC !important;border-color:#2B3852 !important;border-radius:10px !important; }
    [data-testid="stFileUploader"] { background:#111B2D;border:1px dashed #3A4968;border-radius:14px;padding:12px; }
    [data-testid="stDataFrame"] { border:1px solid var(--line);border-radius:12px;overflow:hidden; }
    hr { border-color:var(--line) !important; }
    .footer { color:#66738D;font-size:10px;border-top:1px solid var(--line);padding-top:16px;margin-top:30px; }
    </style>
    """,
    unsafe_allow_html=True,
)


def api_get(path: str):
    response = requests.get(f"{API_URL}{path}", headers=HEADERS, timeout=12)
    response.raise_for_status()
    return response.json()


def api_post(path: str, payload: dict):
    response = requests.post(f"{API_URL}{path}", json=payload, headers=HEADERS, timeout=20)
    response.raise_for_status()
    return response.json()


def panel_heading(title: str, note: str = ""):
    st.markdown(
        f'<div class="panel-title">{title}</div><div class="panel-note">{note}</div>',
        unsafe_allow_html=True,
    )


def metric_card(label: str, value, foot: str, symbol: str):
    st.markdown(
        f"""
        <div class="metric-card">
          <div style="display:flex;justify-content:space-between;align-items:center">
            <div class="metric-label">{label}</div>
            <div style="font-size:17px;opacity:.9">{symbol}</div>
          </div>
          <div class="metric-value">{value:,}</div>
          <div class="metric-foot">{foot}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_error(exc: Exception, area: str = "backend"):
    st.error(f"Could not load {area}. Check that the services are running and the API key is correct. Details: {exc}")


# Sidebar navigation
with st.sidebar:
    st.markdown(
        '<div class="brand"><div class="brand-mark">✦</div><div><div class="brand-name">AZHAR AI</div><div class="brand-sub">WhatsApp intelligence</div></div></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="eyebrow">WORKSPACE</div>', unsafe_allow_html=True)
    page = st.radio(
        "Navigation",
        ["Overview", "Contacts & Handoff", "Knowledge Base", "Activity Logs"],
        label_visibility="collapsed",
        format_func=lambda x: {
            "Overview": "◫   Overview",
            "Contacts & Handoff": "◉   Contacts & Handoff",
            "Knowledge Base": "▤   Knowledge Base",
            "Activity Logs": "≋   Activity Logs",
        }[x],
    )
    st.divider()
    st.markdown('<div class="eyebrow">SYSTEM</div>', unsafe_allow_html=True)
    st.caption(f"Backend · {API_URL}")
    if st.button("↻  Refresh dashboard", use_container_width=True):
        st.rerun()
    st.markdown('<div class="footer">AZHAR AI CONTROL CENTER<br/>Personal automation workspace</div>', unsafe_allow_html=True)

# Header and backend connection
head_left, head_right = st.columns([4, 1])
with head_left:
    st.markdown('<div class="eyebrow">WHATSAPP AI AGENT / CONTROL CENTER</div>', unsafe_allow_html=True)
    st.title(page)
    st.markdown(
        {
            "Overview": '<div class="page-sub">A clear picture of conversations, automation activity and assistant performance.</div>',
            "Contacts & Handoff": '<div class="page-sub">Manage contacts and decide when the AI should pause for a human.</div>',
            "Knowledge Base": '<div class="page-sub">Add trusted documents to give your assistant better context.</div>',
            "Activity Logs": '<div class="page-sub">Review system events and troubleshoot your automation pipeline.</div>',
        }[page],
        unsafe_allow_html=True,
    )

try:
    health = api_get("/health")
    if health.get("status") != "ok":
        raise RuntimeError("Backend health check did not return status=ok")
    data = api_get("/api/metrics")
    backend_online = True
except (requests.RequestException, RuntimeError) as exc:
    backend_online = False
    data = {}
    with head_right:
        st.markdown('<div style="height:12px"></div><span class="top-chip" style="color:#FCA5A5;border-color:#7F3038;background:#351B28"><span class="dot" style="background:#F87171"></span> OFFLINE</span>', unsafe_allow_html=True)
    st.error(f"Backend connection failed at {API_URL}. Start the Docker services and check backend logs. Details: {exc}")
    st.stop()

with head_right:
    st.markdown('<div style="height:12px"></div><span class="top-chip"><span class="dot"></span> ALL SYSTEMS NORMAL</span>', unsafe_allow_html=True)

if page == "Overview":
    cols = st.columns(5, gap="medium")
    metrics_to_show = [
        ("TOTAL MESSAGES", data.get("total_messages", 0), "All processed messages", "✉"),
        ("INCOMING", data.get("incoming_messages", 0), "Messages from contacts", "↙"),
        ("AI REPLIES", data.get("outgoing_messages", 0), "Assistant responses", "✦"),
        ("CONTACTS", data.get("total_contacts", 0), "Unique conversations", "◉"),
        ("HUMAN HANDOFFS", data.get("active_handoffs", 0), "AI paused for review", "⚑"),
    ]
    for col, item in zip(cols, metrics_to_show):
        with col:
            metric_card(*item)

    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
    chart_left, chart_right = st.columns([1.65, 1], gap="large")
    with chart_left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_heading("Conversation activity", "Daily message volume · latest available 14 days")
        daily = pd.DataFrame(data.get("daily_messages", []))
        if not daily.empty:
            daily["day"] = pd.to_datetime(daily["day"], errors="coerce")
            daily = daily.dropna(subset=["day"]).sort_values("day")
            fig = px.area(daily, x="day", y="count", markers=True)
            fig.update_traces(line=dict(color=ACCENT, width=2.5), fillcolor="rgba(124,140,255,.13)", marker=dict(size=6))
            fig.update_layout(**CHART_LAYOUT, height=285, showlegend=False)
            fig.update_yaxes(title=None, rangemode="tozero")
            fig.update_xaxes(title=None)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Your activity chart will appear here after the first WhatsApp conversation.")
        st.markdown("</div>", unsafe_allow_html=True)

    with chart_right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_heading("Incoming sentiment", "Tone detected in incoming messages")
        sentiments = pd.DataFrame(data.get("sentiments", []))
        if not sentiments.empty:
            fig = px.pie(sentiments, names="sentiment", values="count", hole=.72)
            fig.update_traces(textposition="outside", textinfo="percent", marker=dict(line=dict(color="#111A2B", width=3)))
            fig.update_layout(**CHART_LAYOUT, height=285, showlegend=True, legend=dict(orientation="h", y=-.08, x=0), margin=dict(l=5,r=5,t=18,b=30))
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Sentiment insights will appear after messages are processed.")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    panel_heading("Automation snapshot", "A quick operational summary")
    snap1, snap2, snap3 = st.columns(3)
    total = max(int(data.get("total_messages", 0)), 1)
    snap1.metric("AI response share", f"{int(data.get('outgoing_messages', 0) / total * 100)}%", "Outgoing / all messages")
    snap2.metric("Active human reviews", int(data.get("active_handoffs", 0)), "Contacts currently paused")
    snap3.metric("Average messages / contact", f"{data.get('total_messages', 0) / max(data.get('total_contacts', 0), 1):.1f}", "Across all recorded contacts")
    st.markdown("</div>", unsafe_allow_html=True)

elif page == "Contacts & Handoff":
    try:
        contacts = api_get("/api/contacts")
    except requests.RequestException as exc:
        show_error(exc, "contacts")
        contacts = []

    active = sum(1 for c in contacts if c.get("handoff"))
    total_messages = sum(int(c.get("message_count", 0)) for c in contacts)
    a, b, c = st.columns(3)
    with a: metric_card("TOTAL CONTACTS", len(contacts), "Known WhatsApp contacts", "◉")
    with b: metric_card("HUMAN REVIEW", active, "AI paused for these contacts", "⚑")
    with c: metric_card("MESSAGES", total_messages, "Messages across listed contacts", "✉")
    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
    search = st.text_input("Search contacts", placeholder="Search by name or phone / contact ID…")
    filtered = [x for x in contacts if search.lower() in (str(x.get("sender_name","")) + " " + str(x.get("contact_id",""))).lower()]
    if not filtered:
        st.info("No contacts found yet. New contacts appear after your WhatsApp workflow processes a message.")
    else:
        for contact in filtered:
            with st.container():
                left, middle, right = st.columns([3.4, 1.25, 1.25], vertical_alignment="center")
                with left:
                    st.markdown(f'<div class="contact-name">{contact.get("sender_name","Contact")}</div><div class="contact-id">{contact.get("contact_id","")} &nbsp;·&nbsp; {int(contact.get("message_count",0))} messages</div>', unsafe_allow_html=True)
                with middle:
                    if contact.get("handoff"):
                        st.markdown('<span class="status-human">● HUMAN REVIEW</span>', unsafe_allow_html=True)
                    else:
                        st.markdown('<span class="status-ai">● AI ACTIVE</span>', unsafe_allow_html=True)
                with right:
                    enabled = bool(contact.get("handoff"))
                    if st.button("Resume AI" if enabled else "Pause AI", key=f"handoff-{contact.get('contact_id')}"):
                        try:
                            api_post(f"/api/contacts/{contact['contact_id']}/handoff", {"enabled": not enabled})
                            st.success("Contact mode updated.")
                            st.rerun()
                        except requests.RequestException as exc:
                            show_error(exc, "handoff update")
                st.divider()

elif page == "Knowledge Base":
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    panel_heading("Upload knowledge documents", "Give your assistant accurate information from your own files.")
    st.markdown("Supported formats: **PDF · DOCX · TXT · Markdown · CSV** &nbsp; | &nbsp; Maximum file size: **10 MB**")
    uploaded = st.file_uploader("Choose a document to index", type=["pdf", "docx", "txt", "md", "csv"], label_visibility="collapsed")
    if uploaded:
        st.caption(f"Selected: {uploaded.name} · {uploaded.size / 1024:.1f} KB")
        if st.button("✦  Add to knowledge base", type="primary"):
            try:
                response = requests.post(
                    f"{API_URL}/api/knowledge/upload",
                    files={"file": (uploaded.name, uploaded.getvalue(), uploaded.type or "application/octet-stream")},
                    headers=HEADERS,
                    timeout=90,
                )
                response.raise_for_status()
                result = response.json()
                st.success(f"Successfully indexed {result.get('chunks_indexed', 0)} text chunks from {result.get('filename', uploaded.name)}.")
            except requests.RequestException as exc:
                show_error(exc, "document indexing")
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    panel_heading("Knowledge base tips", "Get better answers from your assistant")
    st.markdown("- Upload concise, up-to-date documents.
- Use clear headings and remove duplicate or outdated information.
- Avoid uploading passwords, API keys, private credentials or sensitive personal data.
- Re-upload a revised document when its information changes.")
    st.markdown("</div>", unsafe_allow_html=True)

elif page == "Activity Logs":
    try:
        logs = pd.DataFrame(api_get("/api/logs?limit=100"))
    except requests.RequestException as exc:
        show_error(exc, "activity logs")
        logs = pd.DataFrame()
    if not logs.empty:
        f1, f2 = st.columns([1, 2])
        with f1:
            levels = sorted(logs["level"].dropna().unique().tolist()) if "level" in logs else []
            selected_levels = st.multiselect("Filter by level", levels, default=levels)
        with f2:
            query = st.text_input("Search events", placeholder="Search event name or details…")
        filtered = logs.copy()
        if selected_levels and "level" in filtered:
            filtered = filtered[filtered["level"].isin(selected_levels)]
        if query:
            mask = filtered.astype(str).apply(lambda col: col.str.contains(query, case=False, na=False)).any(axis=1)
            filtered = filtered[mask]
        st.caption(f"Showing {len(filtered)} of {len(logs)} recent events")
        display_cols = [col for col in ["created_at", "level", "event", "detail"] if col in filtered.columns]
        st.dataframe(filtered[display_cols], use_container_width=True, hide_index=True, height=460)
    else:
        st.info("No backend events have been recorded yet.")

st.markdown(
    '<div class="footer">AZHAR AI · WHATSAPP INTELLIGENCE &nbsp; / &nbsp; Dashboard data is served by your private FastAPI backend. Secure this interface with authentication and HTTPS before exposing it publicly.</div>',
    unsafe_allow_html=True,
)
