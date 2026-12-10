from journal_reader import read_recent_events
from event_classifier import classify_event
from database import initialize_database, save_events


def collect_and_store(limit=100):
    initialize_database()

    events = read_recent_events(limit)

    for event in events:
        classification = classify_event(event)
        event.update(classification)

    save_events(events)

    return events
