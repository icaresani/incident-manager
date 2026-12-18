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

CREATE_NOTES_TABLE = """
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    incident_id INTEGER NOT NULL REFERENCES incidents(id),
    text TEXT NOT NULL,
    created_at TEXT NOT NULL
)
"""


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db():
    with get_connection() as connection:
        connection.execute(CREATE_TABLE)
        connection.execute(CREATE_NOTES_TABLE)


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
    query = """
        SELECT incidents.*, COUNT(notes.id) AS note_count
        FROM incidents
        LEFT JOIN notes ON notes.incident_id = incidents.id
    """
    if only_active:
        query += " WHERE incidents.status != 'closed'"
    query += " GROUP BY incidents.id ORDER BY incidents.id"
    with get_connection() as connection:
        return connection.execute(query).fetchall()


def update_status(incident_id, status):
    with get_connection() as connection:
        cursor = connection.execute(
            "UPDATE incidents SET status = ?, updated_at = ? WHERE id = ?",
            (status, now(), incident_id),
        )
    if cursor.rowcount > 0:
        add_note(incident_id, f"Status changed to {status}")
    return cursor.rowcount


def update_title(incident_id, new_title):
    incident = get_incident(incident_id)
    if incident is None:
        return False
    with get_connection() as connection:
        connection.execute(
            "UPDATE incidents SET title = ?, updated_at = ? WHERE id = ?",
            (new_title, now(), incident_id),
        )
    add_note(incident_id, f"Title changed from '{incident['title']}' to '{new_title}'")
    return True


def get_incident(incident_id):
    with get_connection() as connection:
        return connection.execute(
            "SELECT * FROM incidents WHERE id = ?", (incident_id,)
        ).fetchone()


def add_note(incident_id, text):
    with get_connection() as connection:
        connection.execute(
            "INSERT INTO notes (incident_id, text, created_at) VALUES (?, ?, ?)",
            (incident_id, text, now()),
        )


def list_notes(incident_id):
    with get_connection() as connection:
        return connection.execute(
            "SELECT * FROM notes WHERE incident_id = ? ORDER BY id", (incident_id,)
        ).fetchall()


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
            f"{incident['title']} ({incident['note_count']} notes)"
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


def menu_add_note():
    incident_id = ask_id()
    if get_incident(incident_id) is None:
        print(f"Incident #{incident_id} does not exist.")
        return
    text = input("Note: ").strip()
    if not text:
        print("The note cannot be empty.")
        return
    add_note(incident_id, text)
    print(f"Note added to incident #{incident_id}.")


def menu_show_details():
    incident_id = ask_id()
    incident = get_incident(incident_id)
    if incident is None:
        print(f"Incident #{incident_id} does not exist.")
        return
    print(f"\nIncident #{incident['id']}: {incident['title']}")
    print(f"  Severity:    {incident['severity']}")
    print(f"  Status:      {incident['status']}")
    print(f"  Source IP:   {incident['source_ip'] or '-'}")
    print(f"  Description: {incident['description'] or '-'}")
    print(f"  Created:     {incident['created_at']}")
    print(f"  Updated:     {incident['updated_at']}")
    notes = list_notes(incident_id)
    print(f"  Notes ({len(notes)}):")
    for note in notes:
        print(f"    [{note['created_at']}] {note['text']}")


def menu_edit_title():
    incident_id = ask_id()
    new_title = input("New title: ").strip()
    if not new_title:
        print("The title cannot be empty.")
        return
    if update_title(incident_id, new_title):
        print(f"Incident #{incident_id} updated.")
    else:
        print(f"Incident #{incident_id} does not exist.")


init_db()

while True:
    print("\n1. Create incident")
    print("2. List active incidents")
    print("3. List all incidents")
    print("4. Change incident status")
    print("5. Add note to incident")
    print("6. Show incident details")
    print("7. Edit incident title")
    print("8. Exit")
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
        menu_add_note()
    elif option == "6":
        menu_show_details()
    elif option == "7":
        menu_edit_title()
    elif option == "8":
        print("Goodbye!")
        break
    else:
        print("Invalid option")
