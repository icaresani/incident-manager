# Incident Manager

A command-line security incident tracker written in Python and SQLite. It records
incidents with their severity and status, keeps investigation notes, and builds an
automatic audit trail of every change.

## Features

- Create incidents with title, description, severity and source IP
- List active or all incidents, with the number of notes of each one
- Change the status of an incident: open, investigating or closed
- Edit the title of an incident
- Add investigation notes to an incident
- Automatic audit trail: every status or title change is recorded as a note with its timestamp
- Show the full details and history of an incident
- Input validation in the program and constraints in the database (`CHECK`, `NOT NULL`, foreign keys)
- Parameterized queries to prevent SQL injection

## Requirements

- Python 3.10 or higher (only the standard library is used)

## Usage

```
python main.py
```

The SQLite database (`incidents.db`) is created automatically the first time the program
runs. It is excluded from Git because it contains data, not code.

## Database schema

**incidents**

| Column | Type | Notes |
| --- | --- | --- |
| id | INTEGER | Primary key |
| title | TEXT | Required |
| description | TEXT | Optional |
| severity | TEXT | low, medium, high or critical |
| status | TEXT | open, investigating or closed (default: open) |
| source_ip | TEXT | Optional |
| created_at | TEXT | ISO 8601 timestamp |
| updated_at | TEXT | ISO 8601 timestamp |

**notes**

| Column | Type | Notes |
| --- | --- | --- |
| id | INTEGER | Primary key |
| incident_id | INTEGER | Foreign key to incidents.id |
| text | TEXT | Required |
| created_at | TEXT | ISO 8601 timestamp |

Each incident can have many notes (one-to-many relationship).

## What I learned

- Relational database design: tables, primary keys, foreign keys and constraints
- SQL: CREATE TABLE, INSERT, SELECT, UPDATE, LEFT JOIN, COUNT and GROUP BY
- Using SQLite from Python with the `sqlite3` module
- Preventing SQL injection with parameterized queries
- Transactions: committing changes and rolling back on errors
- Why an audit trail matters in incident response

## Disclaimer

This tool is for educational purposes.