import time
from monitor import collect_new_events
from database import (
    initialize_collector_state,
    update_collector_heartbeat,
    clear_collector_heartbeat,
    update_collection_error
)

INTERVAL = 30
BATCH_LIMIT = 100


def main():
    initialize_collector_state()

    print("ARGUS Background Collector started.")
    print(f"Collection interval: {INTERVAL} seconds")

    try:
        while True:
            try:
                events = collect_new_events(BATCH_LIMIT)
                print(f"Collected {len(events)} events.")

            except Exception as error:
                update_collection_error(error)
                print(f"Collection failed: {error}")
            finally:
                update_collector_heartbeat()
                time.sleep(INTERVAL)

    except KeyboardInterrupt:
        print("\nARGUS Background Collector stopped.")

    finally:
        clear_collector_heartbeat()


if __name__ == "__main__":
    main()
