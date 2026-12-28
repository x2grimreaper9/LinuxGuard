from journal_reader import read_events_after_cursor, read_latest_events
from event_classifier import classify_event
from database import (
    initialize_database,
    initialize_collector_state,
    save_events_and_update_cursor,
    update_collection_success,
    get_connection,
    get_app_settings
)


def collect_new_events(limit=100):
    initialize_database()
    initialize_collector_state()

    with get_connection() as connection:
        state = connection.execute(
            "SELECT last_cursor FROM collector_state WHERE id = 1"
        ).fetchone()

    cursor = state["last_cursor"]

    if cursor:
        events = read_events_after_cursor(cursor, limit)
    else:
        events = read_latest_events(limit)

    if not events:
        update_collection_success()
        return []

    settings = get_app_settings()
    enabled_categories = settings["enabled_categories"].split(",")

    for event in events:
        classification = classify_event(event)
        event.update(classification)

    new_cursor = events[-1]["cursor"]

    filtered_events = [
        event for event in events
        if event["category"] in enabled_categories
    ]

    if filtered_events:
        save_events_and_update_cursor(filtered_events, new_cursor)
    else:
        with get_connection() as connection:
            connection.execute("""
                UPDATE collector_state
                SET last_cursor = ?,
                    last_successful_collection = datetime('now'),
                    last_error = NULL
                WHERE id = 1
            """, (new_cursor,))

    return filtered_events
