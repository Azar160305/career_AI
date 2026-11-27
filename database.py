"""Local SQLite persistence for resume analysis history."""
from __future__ import annotations
import json, sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH=Path(__file__).with_name("resume_history.db")

def _connect():
    conn=sqlite3.connect(DB_PATH); conn.row_factory=sqlite3.Row; return conn

def init_db():
    with _connect() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT NOT NULL, file_name TEXT NOT NULL,
            skills_count INTEGER NOT NULL, top_role TEXT, payload TEXT NOT NULL)""")

def save_analysis(result):
    safe=dict(result)
    with _connect() as c:
        c.execute("INSERT INTO analyses(created_at,file_name,skills_count,top_role,payload) VALUES(?,?,?,?,?)",
          (datetime.now().astimezone().strftime("%Y-%m-%d %H:%M"),result.get("file_name","resume.pdf"),len(result.get("skills",[])),result.get("roles",[{}])[0].get("title",""),json.dumps(safe)))

def list_analyses(limit=100):
    with _connect() as c: return [dict(r) for r in c.execute("SELECT id,created_at,file_name,skills_count,top_role FROM analyses ORDER BY id DESC LIMIT ?",(limit,))]

def get_analysis(analysis_id):
    with _connect() as c:
        row=c.execute("SELECT payload FROM analyses WHERE id=?",(analysis_id,)).fetchone()
    return json.loads(row["payload"]) if row else None
