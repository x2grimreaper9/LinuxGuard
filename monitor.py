from journal_reader import read_events_after_cursor
from event_classifier import classify_event
from database import (
    initialize_database,
    initialize_collector_state,
    save_events_and_update_cursor,
    update_collection_success,
    get_connection
)


def collect_new_events(limit=100):
    initialize_database()
    initialize_collector_state()

    with get_connection() as connection:
        state = connection.execute(
            "SELECT last_cursor FROM collector_state WHERE id = 1"
        ).fetchone()

    cursor = state["last_cursor"]

    if not cursor:
        update_collection_success()
        return []

    events = read_events_after_cursor(cursor, limit)

    if not events:
        update_collection_success()
        return []

    for event in events:
        classification = classify_event(event)
        event.update(classification)

    new_cursor = events[-1]["cursor"]

    save_events_and_update_cursor(events, new_cursor)

    return events
