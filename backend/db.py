# backend/db.py
import sqlite3
import json
import os
from typing import Optional, Dict, Any

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "career_advisor.db")

def ensure_data_dir():
    d = os.path.dirname(DB_PATH)
    os.makedirs(d, exist_ok=True)

def get_conn():
    ensure_data_dir()
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT UNIQUE,
        name TEXT,
        age INTEGER,
        created_at TEXT,
        input_json TEXT,
        output_json TEXT
    )
    """)
    c.execute("""
    CREATE TABLE IF NOT EXISTS feedback (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT,
        timestamp TEXT,
        thumbs_up INTEGER,
        comment TEXT,
        payload_json TEXT
    )
    """)
    conn.commit()
    conn.close()

def save_student_input(student_id: str, name: str, age: int, input_obj: Dict[str, Any]):
    conn = get_conn()
    c = conn.cursor()
    import datetime
    now = datetime.datetime.utcnow().isoformat()
    input_blob = json.dumps(input_obj)
    # try insert; if student_id exists, update
    try:
        c.execute("INSERT INTO students (student_id, name, age, created_at, input_json) VALUES (?,?,?,?,?)",
                  (student_id, name, age, now, input_blob))
    except sqlite3.IntegrityError:
        c.execute("UPDATE students SET name=?, age=?, input_json=?, created_at=? WHERE student_id=?",
                  (name, age, input_blob, now, student_id))
    conn.commit()
    conn.close()

def save_student_output(student_id: str, output_obj: Dict[str, Any]):
    conn = get_conn()
    c = conn.cursor()
    output_blob = json.dumps(output_obj)
    c.execute("UPDATE students SET output_json=? WHERE student_id=?", (output_blob, student_id))
    conn.commit()
    conn.close()

def fetch_student_latest() -> Optional[Dict[str, Any]]:
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM students ORDER BY id DESC LIMIT 1")
    row = c.fetchone()
    conn.close()
    if row:
        return {k: row[k] for k in row.keys()}
    return None

def fetch_student_by_id(student_id: str) -> Optional[Dict[str, Any]]:
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM students WHERE student_id=? LIMIT 1", (student_id,))
    row = c.fetchone()
    conn.close()
    if row:
        return {k: row[k] for k in row.keys()}
    return None

def save_feedback(student_id: str, thumbs_up: int, comment: str, payload: Dict[str, Any]):
    conn = get_conn()
    c = conn.cursor()
    import datetime
    now = datetime.datetime.utcnow().isoformat()
    c.execute("INSERT INTO feedback (student_id, timestamp, thumbs_up, comment, payload_json) VALUES (?,?,?,?,?)",
              (student_id, now, thumbs_up, comment or "", json.dumps(payload or {})))
    conn.commit()
    conn.close()
