import sqlite3
from datetime import datetime

DB_PATH = "incidents.db"
SEVERITIES = ("low", "medium", "high", "critical")
STATUSES = ("open", "investigating", "closed")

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


def list_incidents(only_active=False):
    query = "SELECT * FROM incidents"
    if only_active:
        query += " WHERE status != 'closed'"
    query += " ORDER BY id"
    with get_connection() as connection:
        return connection.execute(query).fetchall()


def update_status(incident_id, status):
    with get_connection() as connection:
        cursor = connection.execute(
            "UPDATE incidents SET status = ?, updated_at = ? WHERE id = ?",
            (status, now(), incident_id),
        )
        return cursor.rowcount


def ask_choice(prompt, options):
    while True:
        value = input(f"{prompt} ({'/'.join(options)}): ").strip().lower()
        if value in options:
            return value
        print("Invalid option, try again.")


def ask_id():
    while True:
        value = input("Incident ID: ").strip()
        try:
            return int(value)
        except ValueError:
            print("The ID must be a number.")


def show_incidents(incidents):
    if not incidents:
        print("No incidents found.")
        return
    for incident in incidents:
        print(
            f"#{incident['id']} [{incident['severity']}] {incident['status']} - "
            f"{incident['title']} (created {incident['created_at']})"
        )


def menu_create():
    title = input("Title: ").strip()
    if not title:
        print("The title is required.")
        return
    description = input("Description (optional): ").strip() or None
    severity = ask_choice("Severity", SEVERITIES)
    source_ip = input("Source IP (optional): ").strip() or None
    new_id = create_incident(title, description, severity, source_ip)
    print(f"Incident #{new_id} created.")


def menu_change_status():
    incident_id = ask_id()
    status = ask_choice("New status", STATUSES)
    if update_status(incident_id, status) == 0:
        print(f"Incident #{incident_id} does not exist.")
    else:
        print(f"Incident #{incident_id} is now {status}.")


init_db()

while True:
    print("\n1. Create incident")
    print("2. List active incidents")
    print("3. List all incidents")
    print("4. Change incident status")
    print("5. Exit")
    option = input("Choose an option: ").strip()

    if option == "1":
        menu_create()
    elif option == "2":
        show_incidents(list_incidents(only_active=True))
    elif option == "3":
        show_incidents(list_incidents())
    elif option == "4":
        menu_change_status()
    elif option == "5":
        print("Goodbye!")
        break
    else:
        print("Invalid option")