
import sqlite3
from pathlib import Path
from contextlib import contextmanager


DATABASE = Path(__file__).resolve().parent / "argus.db"


@contextmanager
def get_connection():
    connection = sqlite3.connect(DATABASE, timeout=10)
    connection.row_factory = sqlite3.Row

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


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

        connection.execute("""
            CREATE TABLE IF NOT EXISTS app_settings (
                setting_key TEXT PRIMARY KEY,
                setting_value TEXT NOT NULL
            )
        """)

        defaults = {
            "collector_interval": "30",
            "batch_limit": "100",
            "theme": "dark",
            "timezone": "Asia/Kolkata",
            "enabled_categories": (
                "critical_system_event,failed_authentication,"
                "apparmor_denial,privilege_activity,"
                "user_session,system_activity"
            )
        }

        for key, value in defaults.items():
            connection.execute("""
                INSERT OR IGNORE INTO app_settings
                (setting_key, setting_value)
                VALUES (?, ?)
            """, (key, value))

def get_app_settings():
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT setting_key, setting_value FROM app_settings"
        ).fetchall()

    return {row["setting_key"]: row["setting_value"] for row in rows}


def update_app_setting(key, value):
    with get_connection() as connection:
        connection.execute("""
            INSERT INTO app_settings (setting_key, setting_value)
            VALUES (?, ?)
            ON CONFLICT(setting_key)
            DO UPDATE SET setting_value = excluded.setting_value
        """, (key, str(value)))


def update_app_settings(settings):
    with get_connection() as connection:
        for key, value in settings.items():
            connection.execute("""
                INSERT INTO app_settings (setting_key, setting_value)
                VALUES (?, ?)
                ON CONFLICT(setting_key)
                DO UPDATE SET setting_value = excluded.setting_value
            """, (key, str(value)))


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
def initialize_collector_state():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS collector_state (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                last_cursor TEXT,
                last_successful_collection TEXT,
                last_error TEXT,
                collector_heartbeat TEXT
            )
        """)

        columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(collector_state)"
            ).fetchall()
        }

        if "collector_heartbeat" not in columns:
            connection.execute("""
                ALTER TABLE collector_state
                ADD COLUMN collector_heartbeat TEXT
            """)

        connection.execute("""
            INSERT OR IGNORE INTO collector_state (id, last_cursor)
            VALUES (1, NULL)
        """)

        connection.execute("""
            UPDATE collector_state
            SET last_cursor = COALESCE(
                last_cursor,
                (
                    SELECT cursor
                    FROM events
                    ORDER BY CAST(timestamp AS INTEGER) DESC
                    LIMIT 1
                )
            )
            WHERE id = 1
        """)
def save_events_and_update_cursor(events, last_cursor):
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

        connection.execute("""
            UPDATE collector_state
            SET last_cursor = ?,
                last_successful_collection = datetime('now'),
                last_error = NULL
            WHERE id = 1
        """, (last_cursor,))
def update_collection_success():
    with get_connection() as connection:
        connection.execute("""
            UPDATE collector_state
            SET last_successful_collection = datetime('now'),
                last_error = NULL
            WHERE id = 1
        """)
def update_collector_heartbeat():
    with get_connection() as connection:
        connection.execute("""
            UPDATE collector_state
            SET collector_heartbeat = datetime('now')
            WHERE id = 1
        """)


def clear_collector_heartbeat():
    with get_connection() as connection:
        connection.execute("""
            UPDATE collector_state
            SET collector_heartbeat = NULL
            WHERE id = 1
        """)
def update_collection_error(error):
    with get_connection() as connection:
        connection.execute("""
            UPDATE collector_state
            SET last_error = ?
            WHERE id = 1
        """, (str(error),))
