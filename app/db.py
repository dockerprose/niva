"""SQLite persistence (coded). Per-user isolation is enforced
in every query by user_id from the verified JWT — the coded equivalent of
RLS for a single-node deployment. Postgres can replace this layer later;
schema mirrors the synopsis tables."""
import sqlite3, json, threading
from pathlib import Path
from .config import db_path

SCHEMA="""
PRAGMA journal_mode=WAL; PRAGMA foreign_keys=ON; PRAGMA busy_timeout=5000; PRAGMA synchronous=NORMAL;
CREATE TABLE IF NOT EXISTS users(
 id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT UNIQUE, password_hash TEXT,
 name TEXT, provider TEXT NOT NULL DEFAULT 'email', provider_id TEXT,
 role TEXT NOT NULL DEFAULT 'user', created_at TEXT DEFAULT CURRENT_TIMESTAMP,
 UNIQUE(provider,provider_id));
CREATE TABLE IF NOT EXISTS revoked_tokens(jti TEXT PRIMARY KEY, revoked_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS password_resets(
 id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
 token_hash TEXT UNIQUE, expires_at INTEGER, used INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS documents(
 id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 title TEXT, spoken_name TEXT, pages INTEGER, status TEXT, file_path TEXT,
 size_bytes INTEGER, error TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS chunks(
 id INTEGER PRIMARY KEY AUTOINCREMENT, document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
 user_id INTEGER NOT NULL, page INTEGER, line_start INTEGER, line_end INTEGER,
 text TEXT, bbox TEXT, embedding TEXT, embedding_model TEXT);
CREATE INDEX IF NOT EXISTS idx_chunks_doc ON chunks(document_id,user_id);
CREATE TABLE IF NOT EXISTS messages(
 id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, document_id INTEGER,
 role TEXT, content TEXT, citations TEXT DEFAULT '[]', mode TEXT,
 created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS api_keys(
 user_id INTEGER NOT NULL, provider TEXT NOT NULL, cipher TEXT, hint TEXT,
 PRIMARY KEY(user_id,provider));
CREATE TABLE IF NOT EXISTS reminders(
 id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, document_id INTEGER,
 label TEXT, remind_on TEXT, page INTEGER, status TEXT DEFAULT 'proposed',
 UNIQUE(user_id,document_id,label,remind_on));
CREATE TABLE IF NOT EXISTS audit_logs(
 id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, action TEXT, target TEXT,
 provider TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
"""
class DB:
    def __init__(self,path=None):
        self.path=path or db_path()
        Path(self.path).parent.mkdir(parents=True,exist_ok=True)
        self.lock=threading.RLock()
        self.conn=sqlite3.connect(self.path,check_same_thread=False)
        self.conn.row_factory=sqlite3.Row
        with self.lock: self.conn.executescript(SCHEMA); self.conn.commit()
    def q(self,sql,params=()):
        with self.lock: return [dict(r) for r in self.conn.execute(sql,params).fetchall()]
    def one(self,sql,params=()):
        rows=self.q(sql,params); return rows[0] if rows else None
    def run(self,sql,params=()):
        with self.lock:
            cur=self.conn.execute(sql,params); self.conn.commit(); return cur.lastrowid
    def audit(self,user_id,action,target=None,provider=None):
        self.run("INSERT INTO audit_logs(user_id,action,target,provider) VALUES(?,?,?,?)",
                 (user_id,action,str(target) if target is not None else None,provider))
