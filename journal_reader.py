import json
import subprocess


def read_events_after_cursor(cursor, limit=100):
    if not isinstance(cursor, str) or not cursor.strip():
        raise ValueError("Cursor must be a non-empty string")

    if type(limit) is not int or limit < 1:
        raise ValueError("Limit must be a positive integer")

    try:
        result = subprocess.run(
            [
                "journalctl",
                f"--after-cursor={cursor}",
                "-n", f"+{limit}",
                "--no-pager",
                "-o", "json",
            ],
            capture_output=True,
            text=True,
            check=True,
            timeout=10
        )
    except FileNotFoundError as error:
        raise RuntimeError("journalctl command was not found") from error
    except subprocess.TimeoutExpired as error:
        raise RuntimeError("journalctl timed out after 10 seconds") from error
    except subprocess.CalledProcessError as error:
        raise RuntimeError(
            f"journalctl failed: {error.stderr.strip()}"
        ) from error

    events = []

    for line in result.stdout.splitlines():
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue

        if not isinstance(entry, dict):
            continue

        message = entry.get("MESSAGE", "")

        if isinstance(message, list):
            message = " ".join(str(part) for part in message)
        elif not isinstance(message, str):
            message = str(message)

        if not entry.get("__REALTIME_TIMESTAMP") or not entry.get("__CURSOR"):
            continue

        events.append({
            "timestamp": entry.get("__REALTIME_TIMESTAMP"),
            "source": entry.get("SYSLOG_IDENTIFIER", "unknown"),
            "message": message,
            "priority": entry.get("PRIORITY"),
            "cursor": entry.get("__CURSOR")
        })

    return events[:limit]
def read_latest_events(limit=100):
    if type(limit) is not int or limit < 1:
        raise ValueError("Limit must be a positive integer")

    try:
        result = subprocess.run(
            [
                "journalctl",
                "-n", str(limit),
                "--no-pager",
                "-o", "json",
            ],
            capture_output=True,
            text=True,
            check=True,
            timeout=10
        )
    except FileNotFoundError as error:
        raise RuntimeError("journalctl command was not found") from error
    except subprocess.TimeoutExpired as error:
        raise RuntimeError("journalctl timed out after 10 seconds") from error
    except subprocess.CalledProcessError as error:
        raise RuntimeError(
            f"journalctl failed: {error.stderr.strip()}"
        ) from error

    events = []

    for line in result.stdout.splitlines():
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue

        if not isinstance(entry, dict):
            continue

        message = entry.get("MESSAGE", "")

        if isinstance(message, list):
            message = " ".join(str(part) for part in message)
        elif not isinstance(message, str):
            message = str(message)

        if not entry.get("__REALTIME_TIMESTAMP") or not entry.get("__CURSOR"):
            continue

        events.append({
            "timestamp": entry.get("__REALTIME_TIMESTAMP"),
            "source": entry.get("SYSLOG_IDENTIFIER", "unknown"),
            "message": message,
            "priority": entry.get("PRIORITY"),
            "cursor": entry.get("__CURSOR")
        })

    return events[-limit:]
