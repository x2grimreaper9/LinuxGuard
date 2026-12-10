import json
import subprocess


def read_recent_events(limit=100):
    if not isinstance(limit, int) or limit < 1:
        raise ValueError("Limit must be a positive integer")

    result = subprocess.run(
        [
            "journalctl",
            "-n", str(limit),
            "--no-pager",
            "-o", "json"
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=10
    )

    events = []

    for line in result.stdout.splitlines():
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue

        message = entry.get("MESSAGE", "")

        if isinstance(message, list):
            message = " ".join(str(part) for part in message)
        elif not isinstance(message, str):
            message = str(message)

        events.append({
            "timestamp": entry.get("__REALTIME_TIMESTAMP"),
            "source": entry.get("SYSLOG_IDENTIFIER", "unknown"),
            "message": message,
            "priority": entry.get("PRIORITY"),
            "cursor": entry.get("__CURSOR")
        })

    return events
