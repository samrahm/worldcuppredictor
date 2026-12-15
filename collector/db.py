import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "raw" / "events.db"

COLUMNS = ["session_id", "participant_id", "task_id", "screen", "event_type",
           "target", "x", "y", "viewport_w", "viewport_h", "ts"]


def connect(path=DB_PATH):
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT, participant_id TEXT, task_id TEXT, screen TEXT,
            event_type TEXT, target TEXT, x REAL, y REAL,
            viewport_w INTEGER, viewport_h INTEGER, ts INTEGER
        )""")
    return con


def insert_events(con, events):
    placeholders = ",".join("?" * len(COLUMNS))
    con.executemany(
        f"INSERT INTO events ({','.join(COLUMNS)}) VALUES ({placeholders})",
        [[e.get(c) for c in COLUMNS] for e in events],
    )
    con.commit()