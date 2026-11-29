"""Small SQLite persistence layer; no external database server required."""
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from .config import DATABASE_PATH


def now_iso():
    return datetime.now(timezone.utc).isoformat()


@contextmanager
def connect():
    Path(DATABASE_PATH).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DATABASE_PATH, timeout=20)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("PRAGMA foreign_keys=ON")
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def init_db():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            contact_id TEXT NOT NULL,
            sender_name TEXT NOT NULL DEFAULT 'Contact',
            direction TEXT NOT NULL CHECK(direction IN ('incoming','outgoing')),
            body TEXT NOT NULL,
            sentiment TEXT,
            created_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_messages_contact_time
            ON messages(contact_id, created_at);
        CREATE TABLE IF NOT EXISTS contacts (
            contact_id TEXT PRIMARY KEY,
            sender_name TEXT NOT NULL DEFAULT 'Contact',
            handoff INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS app_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            level TEXT NOT NULL,
            event TEXT NOT NULL,
            detail TEXT,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS knowledge_chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT NOT NULL,
            chunk_text TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """)


def save_message(contact_id, sender_name, direction, body, sentiment=None):
    with connect() as db:
        db.execute(
            "INSERT INTO messages(contact_id,sender_name,direction,body,sentiment,created_at) VALUES(?,?,?,?,?,?)",
            (contact_id, sender_name or "Contact", direction, body, sentiment, now_iso()),
        )
        db.execute(
            """INSERT INTO contacts(contact_id,sender_name,updated_at) VALUES(?,?,?)
               ON CONFLICT(contact_id) DO UPDATE SET sender_name=excluded.sender_name, updated_at=excluded.updated_at""",
            (contact_id, sender_name or "Contact", now_iso()),
        )


def recent_messages(contact_id, limit=12):
    with connect() as db:
        rows = db.execute(
            "SELECT direction,body FROM messages WHERE contact_id=? ORDER BY id DESC LIMIT ?",
            (contact_id, limit),
        ).fetchall()
    return list(reversed([dict(row) for row in rows]))


def list_contacts():
    with connect() as db:
        rows = db.execute("""
            SELECT c.contact_id,c.sender_name,c.handoff,c.updated_at,
              COUNT(m.id) AS message_count,
              MAX(m.created_at) AS last_message_at
            FROM contacts c LEFT JOIN messages m ON m.contact_id=c.contact_id
            GROUP BY c.contact_id ORDER BY last_message_at DESC
        """).fetchall()
    return [dict(row) for row in rows]


def set_handoff(contact_id, enabled):
    with connect() as db:
        db.execute(
            """INSERT INTO contacts(contact_id,sender_name,handoff,updated_at) VALUES(?,?,?,?)
               ON CONFLICT(contact_id) DO UPDATE SET handoff=excluded.handoff,updated_at=excluded.updated_at""",
            (contact_id, contact_id, int(enabled), now_iso()),
        )


def handoff_enabled(contact_id):
    with connect() as db:
        row = db.execute("SELECT handoff FROM contacts WHERE contact_id=?", (contact_id,)).fetchone()
    return bool(row["handoff"]) if row else False


def metrics():
    with connect() as db:
        total = db.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
        incoming = db.execute("SELECT COUNT(*) FROM messages WHERE direction='incoming'").fetchone()[0]
        outgoing = db.execute("SELECT COUNT(*) FROM messages WHERE direction='outgoing'").fetchone()[0]
        contacts = db.execute("SELECT COUNT(*) FROM contacts").fetchone()[0]
        active_handoffs = db.execute("SELECT COUNT(*) FROM contacts WHERE handoff=1").fetchone()[0]
        sentiments = db.execute(
            "SELECT COALESCE(sentiment,'unknown') AS sentiment,COUNT(*) AS count FROM messages WHERE direction='incoming' GROUP BY sentiment"
        ).fetchall()
        daily = db.execute("""
            SELECT substr(created_at,1,10) AS day, COUNT(*) AS count
            FROM messages GROUP BY day ORDER BY day DESC LIMIT 14
        """).fetchall()
    return {
        "total_messages": total, "incoming_messages": incoming,
        "outgoing_messages": outgoing, "total_contacts": contacts,
        "active_handoffs": active_handoffs,
        "sentiments": [dict(row) for row in sentiments],
        "daily_messages": list(reversed([dict(row) for row in daily])),
    }


def log_event(level, event, detail=""):
    with connect() as db:
        db.execute(
            "INSERT INTO app_logs(level,event,detail,created_at) VALUES(?,?,?,?)",
            (level, event, str(detail)[:2000], now_iso()),
        )


def recent_logs(limit=100):
    with connect() as db:
        rows = db.execute("SELECT * FROM app_logs ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [dict(row) for row in rows]


def save_chunks(source, chunks):
    with connect() as db:
        db.execute("DELETE FROM knowledge_chunks WHERE source=?", (source,))
        db.executemany(
            "INSERT INTO knowledge_chunks(source,chunk_text,created_at) VALUES(?,?,?)",
            [(source, chunk, now_iso()) for chunk in chunks],
        )


def all_chunks():
    with connect() as db:
        rows = db.execute("SELECT source,chunk_text FROM knowledge_chunks").fetchall()
    return [dict(row) for row in rows]
