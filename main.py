import sqlite3
from datetime import datetime

DB_PATH = "incidents.db"

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS incidents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    severity TEXT NOT NULL CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'investigating', 'closed')),
    source_ip TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
)
"""


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_connection() as connection:
        connection.execute(CREATE_TABLE)


def now():
    return datetime.now().isoformat(timespec="seconds")


def create_incident(title, description, severity, source_ip):
    timestamp = now()
    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO incidents (title, description, severity, source_ip, created_at, updated_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (title, description, severity, source_ip, timestamp, timestamp),
        )
        return cursor.lastrowid


def list_incidents():
    with get_connection() as connection:
        return connection.execute("SELECT * FROM incidents ORDER BY id").fetchall()


init_db()

new_id = create_incident(
    "SSH compromise of deploy account",
    "198.51.100.23 logged in as deploy after 74 failed attempts",
    "critical",
    "198.51.100.23",
)
print(f"Created incident #{new_id}")

for incident in list_incidents():
    print(
        f"#{incident['id']} [{incident['severity']}] {incident['status']} - "
        f"{incident['title']} ({incident['created_at']})"
    )
