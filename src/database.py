import sqlite3
from datetime import datetime

DB_NAME = "fish_feeding.db"

def connect_db():
    return sqlite3.connect(DB_NAME)

def init_db():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS feeding_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            start_time TEXT,
            end_time TEXT,
            avg_mei REAL,
            avg_sad REAL,
            avg_tcs REAL,
            avg_rbp REAL,
            final_decision TEXT
        )
    """)

    conn.commit()
    conn.close()

def log_feeding_session(
    start_time,
    end_time,
    avg_mei,
    avg_sad,
    avg_tcs,
    avg_rbp,
    final_decision
):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO feeding_sessions (
            date,
            start_time,
            end_time,
            avg_mei,
            avg_sad,
            avg_tcs,
            avg_rbp,
            final_decision
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().strftime("%Y-%m-%d"),
        start_time,
        end_time,
        avg_mei,
        avg_sad,
        avg_tcs,
        avg_rbp,
        final_decision
    ))

    conn.commit()
    conn.close()
