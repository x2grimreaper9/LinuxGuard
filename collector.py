import time
from monitor import collect_new_events
from database import (
    initialize_collector_state,
    update_collector_heartbeat,
    clear_collector_heartbeat,
    update_collection_error,
    get_app_settings
)



def main():
    initialize_collector_state()
    settings = get_app_settings()
    interval = int(settings["collector_interval"])
    batch_limit = int(settings["batch_limit"])

    print("ARGUS Background Collector started.")
    print(f"Collection interval: {interval} seconds")

    try:
        while True:
            try:
                events = collect_new_events(batch_limit)
                print(f"Collected {len(events)} events.")

            except Exception as error:
                update_collection_error(error)
                print(f"Collection failed: {error}")
            finally:
                update_collector_heartbeat()
                time.sleep(interval)

    except KeyboardInterrupt:
        print("\nARGUS Background Collector stopped.")

    finally:
        clear_collector_heartbeat()


if __name__ == "__main__":
    main()
