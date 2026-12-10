import sqlite3


DATABASE = "argus.db"


def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                source TEXT,
                message TEXT,
                priority TEXT,
                cursor TEXT UNIQUE,
                category TEXT,
                severity TEXT
            )
        """)



def save_events(events):
    with get_connection() as connection:
        for event in events:
            connection.execute("""
                INSERT INTO events
                (timestamp, source, message, priority, cursor,
                 category, severity)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(cursor) DO UPDATE SET
                    category = excluded.category,
                    severity = excluded.severity
            """, (
                event.get("timestamp"),
                event.get("source"),
                event.get("message"),
                event.get("priority"),
                event.get("cursor"),
                event.get("category"),
                event.get("severity")
            ))

