import datetime
import logging
from contextlib import contextmanager
from typing import List, Dict, Any, Optional
try:
    from .config import DB_PATH, DATABASE_URL
except ImportError:
    from config import DB_PATH, DATABASE_URL

logger = logging.getLogger("openwa.database")

# Check if PostgreSQL is enabled via DATABASE_URL
USE_POSTGRES = bool(DATABASE_URL and ("postgres://" in DATABASE_URL or "postgresql://" in DATABASE_URL))
_initialized = False

def _format_sql(query: str) -> str:
    """Format parameter placeholders for the active database engine."""
    if USE_POSTGRES:
        return query.replace("?", "%s")
    return query

def _init_tables(conn):
    cursor = conn.cursor()
    if USE_POSTGRES:
        logger.info("Initialisation du schÃ©ma PostgreSQL...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id VARCHAR(255) PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                status VARCHAR(50) NOT NULL DEFAULT 'DISCONNECTED',
                phone_number VARCHAR(50),
                qr_code TEXT,
                created_at VARCHAR(100) NOT NULL,
                updated_at VARCHAR(100) NOT NULL
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id VARCHAR(255) PRIMARY KEY,
                session_id VARCHAR(255) NOT NULL,
                to_number VARCHAR(50),
                from_number VARCHAR(50),
                content TEXT,
                media_url TEXT,
                direction VARCHAR(10) NOT NULL,
                status VARCHAR(50) NOT NULL DEFAULT 'PENDING',
                created_at VARCHAR(100) NOT NULL
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS webhooks (
                id SERIAL PRIMARY KEY,
                url TEXT NOT NULL,
                events VARCHAR(255) NOT NULL DEFAULT '*',
                secret VARCHAR(255),
                active INT NOT NULL DEFAULT 1,
                created_at VARCHAR(100) NOT NULL
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS api_keys (
                id SERIAL PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                key VARCHAR(255) UNIQUE NOT NULL,
                active INT NOT NULL DEFAULT 1,
                created_at VARCHAR(100) NOT NULL
            )
        """)
    else:
        logger.info("Initialisation du schÃ©ma SQLite...")
        import sqlite3
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'DISCONNECTED',
                phone_number TEXT,
                qr_code TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                to_number TEXT,
                from_number TEXT,
                content TEXT,
                media_url TEXT,
                direction TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'PENDING',
                created_at TEXT NOT NULL
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS webhooks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                events TEXT NOT NULL DEFAULT '*',
                secret TEXT,
                active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS api_keys (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                key TEXT UNIQUE NOT NULL,
                active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL
            )
        """)
    conn.commit()

@contextmanager
def get_db():
    global _initialized
    if USE_POSTGRES:
        import psycopg
        from psycopg.rows import dict_row
        conn = psycopg.connect(DATABASE_URL, row_factory=dict_row)
    else:
        import sqlite3
        conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        conn.row_factory = sqlite3.Row

    if not _initialized:
        _init_tables(conn)
        _initialized = True

    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db():
    with get_db():
        pass

# --- Session Operations ---

def save_session(session_id: str, name: str = "WhatsApp", status: str = "DISCONNECTED",
                 phone_number: Optional[str] = None, qr_code: Optional[str] = None):
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    sql = _format_sql("""
        INSERT INTO sessions (id, name, status, phone_number, qr_code, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            status = excluded.status,
            phone_number = COALESCE(excluded.phone_number, sessions.phone_number),
            qr_code = excluded.qr_code,
            updated_at = excluded.updated_at
    """)
    with get_db() as conn:
        conn.execute(sql, (session_id, name, status, phone_number, qr_code, now, now))

def update_session_status(session_id: str, status: str, qr_code: Optional[str] = None, phone_number: Optional[str] = None):
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    sql = _format_sql("""
        UPDATE sessions 
        SET status = ?, 
            qr_code = ?,
            phone_number = COALESCE(?, phone_number),
            updated_at = ?
        WHERE id = ?
    """)
    with get_db() as conn:
        conn.execute(sql, (status, qr_code, phone_number, now, session_id))

def get_session(session_id: str) -> Optional[Dict[str, Any]]:
    sql = _format_sql("SELECT * FROM sessions WHERE id = ?")
    with get_db() as conn:
        cur = conn.execute(sql, (session_id,))
        row = cur.fetchone()
        return dict(row) if row else None

def list_sessions() -> List[Dict[str, Any]]:
    sql = "SELECT * FROM sessions ORDER BY created_at DESC"
    with get_db() as conn:
        cur = conn.execute(sql)
        rows = cur.fetchall()
        return [dict(r) for r in rows]

def delete_session(session_id: str) -> bool:
    sql = _format_sql("DELETE FROM sessions WHERE id = ?")
    with get_db() as conn:
        cur = conn.execute(sql, (session_id,))
        return (cur.rowcount or 0) > 0

# --- Message Operations ---

def save_message(msg_id: str, session_id: str, to_number: Optional[str], from_number: Optional[str], 
                 content: str, direction: str = "OUT", status: str = "SENT", media_url: Optional[str] = None):
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    sql = _format_sql("""
        INSERT INTO messages (id, session_id, to_number, from_number, content, media_url, direction, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """)
    with get_db() as conn:
        conn.execute(sql, (msg_id, session_id, to_number, from_number, content, media_url, direction, status, now))

def list_messages(session_id: Optional[str] = None, limit: int = 50) -> List[Dict[str, Any]]:
    with get_db() as conn:
        if session_id:
            sql = _format_sql("SELECT * FROM messages WHERE session_id = ? ORDER BY created_at DESC LIMIT ?")
            cur = conn.execute(sql, (session_id, limit))
        else:
            sql = _format_sql("SELECT * FROM messages ORDER BY created_at DESC LIMIT ?")
            cur = conn.execute(sql, (limit,))
        return [dict(r) for r in cur.fetchall()]

# --- Webhook Operations ---

def save_webhook(url: str, events: str = "*", secret: Optional[str] = None) -> int:
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    with get_db() as conn:
        if USE_POSTGRES:
            sql = _format_sql("""
                INSERT INTO webhooks (url, events, secret, active, created_at)
                VALUES (?, ?, ?, 1, ?) RETURNING id
            """)
            cur = conn.execute(sql, (url, events, secret, now))
            row = cur.fetchone()
            return row["id"] if isinstance(row, dict) else row[0]
        else:
            sql = """
                INSERT INTO webhooks (url, events, secret, active, created_at)
                VALUES (?, ?, ?, 1, ?)
            """
            cur = conn.execute(sql, (url, events, secret, now))
            return cur.lastrowid

def list_webhooks() -> List[Dict[str, Any]]:
    sql = "SELECT * FROM webhooks WHERE active = 1"
    with get_db() as conn:
        cur = conn.execute(sql)
        return [dict(r) for r in cur.fetchall()]

def delete_webhook(webhook_id: int) -> bool:
    sql = _format_sql("DELETE FROM webhooks WHERE id = ?")
    with get_db() as conn:
        cur = conn.execute(sql, (webhook_id,))
        return (cur.rowcount or 0) > 0

# --- API Keys Operations ---

def create_api_key(name: str) -> Dict[str, Any]:
    import secrets
    key = f"pwg_{secrets.token_hex(20)}"
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    with get_db() as conn:
        if USE_POSTGRES:
            sql = _format_sql("INSERT INTO api_keys (name, key, active, created_at) VALUES (?, ?, 1, ?) RETURNING id")
            cur = conn.execute(sql, (name, key, now))
            row = cur.fetchone()
            key_id = row["id"] if isinstance(row, dict) else row[0]
        else:
            sql = "INSERT INTO api_keys (name, key, active, created_at) VALUES (?, ?, 1, ?)"
            cur = conn.execute(sql, (name, key, now))
            key_id = cur.lastrowid
        return {"id": key_id, "name": name, "key": key, "active": 1, "created_at": now}

def list_api_keys() -> List[Dict[str, Any]]:
    sql = "SELECT id, name, key, active, created_at FROM api_keys ORDER BY id DESC"
    with get_db() as conn:
        cur = conn.execute(sql)
        return [dict(r) for r in cur.fetchall()]

def revoke_api_key(key_id: int) -> bool:
    sql = _format_sql("DELETE FROM api_keys WHERE id = ?")
    with get_db() as conn:
        cur = conn.execute(sql, (key_id,))
        return (cur.rowcount or 0) > 0

def validate_key(api_key: str) -> bool:
    if not api_key:
        return False
    try:
        from .config import API_KEY as MASTER_KEY, ADMIN_PASSWORD
    except ImportError:
        from config import API_KEY as MASTER_KEY, ADMIN_PASSWORD
    if MASTER_KEY and api_key == MASTER_KEY:
        return True
    if ADMIN_PASSWORD and api_key == ADMIN_PASSWORD:
        return True
    sql = _format_sql("SELECT id FROM api_keys WHERE key = ? AND active = 1")
    with get_db() as conn:
        cur = conn.execute(sql, (api_key,))
        row = cur.fetchone()
        return row is not None

