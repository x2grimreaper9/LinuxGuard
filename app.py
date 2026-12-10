from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from flask import Flask, render_template, request
from monitor import collect_and_store
from database import get_connection
from system_audit import run_system_audit

app = Flask(__name__)


@app.route("/")
def home():
    collect_and_store(100)

    connection = get_connection()

    total_events = connection.execute(
        "SELECT COUNT(*) FROM events"
    ).fetchone()[0]

    high_events = connection.execute(
        "SELECT COUNT(*) FROM events WHERE severity = 'high'"
    ).fetchone()[0]

    recent_events = connection.execute(
        """
        SELECT timestamp, source, message, category, severity
        FROM events
        ORDER BY id DESC
        LIMIT 10
        """
    ).fetchall()

    connection.close()

    return render_template(
        "index.html",
        total_events=total_events,
        high_events=high_events,
        recent_events=recent_events
    )


@app.route("/security-events")
def security_events():
    search = request.args.get("search", "").strip()
    severity = request.args.get("severity", "").strip().lower()

    connection = get_connection()

    query = """
        SELECT timestamp, source, message, category, severity
        FROM events
        WHERE 1=1
    """

    parameters = []

    if search:
        query += """
            AND (
                source LIKE ?
                OR message LIKE ?
                OR category LIKE ?
            )
        """
        term = f"%{search}%"
        parameters.extend([term, term, term])

    if severity in ["info", "medium", "high", "critical"]:
        query += " AND severity = ?"
        parameters.append(severity)

    query += " ORDER BY id DESC LIMIT 200"

    events = connection.execute(
        query, parameters
    ).fetchall()

    events = [
        {
            **dict(event),
            "timestamp": datetime.fromtimestamp(
                int(event["timestamp"]) / 1_000_000,
                tz=timezone.utc
            ).astimezone(ZoneInfo("Asia/Kolkata")).strftime("%d %b %Y, %H:%M:%S")
        }
        for event in events
    ]

    connection.close()

    return render_template(
        "security_events.html",
        events=events,
        search=search,
        severity=severity
    )


@app.route("/alerts")
def alerts():
    connection = get_connection()

    alerts = connection.execute("""
        SELECT timestamp, source, message, category, severity
        FROM events
        WHERE severity IN ('medium', 'high', 'critical')
        ORDER BY id DESC
        LIMIT 200
    """).fetchall()

    alerts = [
        {
            **dict(alert),
            "timestamp": datetime.fromtimestamp(
                int(alert["timestamp"]) / 1_000_000,
                tz=timezone.utc
            ).astimezone(ZoneInfo("Asia/Kolkata")).strftime("%d %b %Y, %H:%M:%S")
        }
        for alert in alerts
    ]

    connection.close()

    return render_template("alerts.html", alerts=alerts)


@app.route("/system-audit")
def system_audit():
    audit_results = run_system_audit()

    return render_template(
        "system_audit.html",
        audit_results=audit_results
    )


@app.route("/settings")
def settings():
    return render_template("settings.html")


if __name__ == "__main__":
    app.run(debug=True)
