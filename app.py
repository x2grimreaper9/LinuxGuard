from flask_wtf.csrf import CSRFProtect
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo
from flask import Flask, render_template, request, redirect, url_for, flash
from database import (
    get_connection,
    get_app_settings,
    update_app_settings,
    initialize_database,
    initialize_collector_state
)
from system_audit import run_system_audit

import os

app = Flask(__name__)
csrf = CSRFProtect(app)
app.secret_key = os.environ.get("ARGUS_SECRET_KEY") or os.urandom(32)
initialize_database()
initialize_collector_state()


@app.context_processor
def inject_collector_status():
    with get_connection() as connection:
        row = connection.execute(
            "SELECT collector_heartbeat FROM collector_state WHERE id = 1"
        ).fetchone()

    collector_running = False

    if row and row["collector_heartbeat"]:
        try:
            heartbeat = datetime.strptime(
                row["collector_heartbeat"],
                "%Y-%m-%d %H:%M:%S"
            ).replace(tzinfo=timezone.utc)

            collector_running = (
                datetime.now(timezone.utc) - heartbeat
                <= timedelta(seconds=90)
            )
        except ValueError:
            collector_running = False

    settings = get_app_settings()

    return {
        "collector_running": collector_running,
        "current_theme": settings.get("theme", "dark")
}


@app.route("/")
def home():

    with get_connection() as connection:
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

    return render_template(
        "index.html",
        total_events=total_events,
        high_events=high_events,
        recent_events=recent_events,
    )


@app.route("/security-events")
def security_events():
    search = request.args.get("search", "").strip()
    severity = request.args.get("severity", "").strip().lower()

    with get_connection() as connection:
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

    display_timezone = ZoneInfo(get_app_settings().get("timezone", "Asia/Kolkata"))

    events = [
        {
            **dict(event),
            "timestamp": datetime.fromtimestamp(
                int(event["timestamp"]) / 1_000_000,
                tz=timezone.utc
            ).astimezone(display_timezone).strftime("%d %b %Y, %H:%M:%S")
        }
        for event in events
    ]

    return render_template(
        "security_events.html",
        events=events,
        search=search,
        severity=severity
    )


@app.route("/alerts")
def alerts():
    with get_connection() as connection:
        alerts = connection.execute("""
            SELECT timestamp, source, message, category, severity
            FROM events
            WHERE severity IN ('medium', 'high', 'critical')
            ORDER BY id DESC
            LIMIT 200
        """).fetchall()

    display_timezone = ZoneInfo(get_app_settings().get("timezone", "Asia/Kolkata"))

    alerts = [
        {
            **dict(alert),
            "timestamp": datetime.fromtimestamp(
                int(alert["timestamp"]) / 1_000_000,
                tz=timezone.utc
            ).astimezone(display_timezone).strftime("%d %b %Y, %H:%M:%S")
        }
        for alert in alerts
    ]

    return render_template("alerts.html", alerts=alerts)


@app.route("/system-audit")
def system_audit():
    audit_results = run_system_audit()

    return render_template(
        "system_audit.html",
        audit_results=audit_results
    )


@app.route("/settings", methods=["GET", "POST"])
def settings():
    if request.method == "POST":
        interval = request.form.get("collector_interval", type=int)
        batch_limit = request.form.get("batch_limit", type=int)
        theme = request.form.get("theme", "").strip().lower()
        timezone_name = request.form.get("timezone", "").strip()

        try:
            ZoneInfo(timezone_name)
            valid_timezone = True
        except (KeyError, ValueError):
            valid_timezone = False

        if interval is None or not 5 <= interval <= 300:
            flash("Collection interval must be between 5 and 300 seconds.", "error")
        elif batch_limit is None or not 10 <= batch_limit <= 1000:
            flash("Batch limit must be between 10 and 1000.", "error")
        elif theme not in ["dark", "light"]:
            flash("Invalid theme selected.", "error")
        elif not valid_timezone:
            flash("Invalid timezone selected.", "error")
        else:
            categories = [
                "critical_system_event",
                "failed_authentication",
                "apparmor_denial",
                "privilege_activity",
                "user_session",
                "system_activity"
            ]

            enabled = [
                category for category in categories
                if request.form.get(f"category_{category}") == "on"
            ]

            if not enabled:
                flash("Enable at least one event detection category.", "error")
                return redirect(url_for("settings"))

            update_app_settings({
                "collector_interval": interval,
                "batch_limit": batch_limit,
                "theme": theme,
                "timezone": timezone_name,
                "enabled_categories": ",".join(enabled)
            })

            flash("Settings saved successfully.", "success")

        return redirect(url_for("settings"))

    settings = get_app_settings()
    settings["enabled_categories"] = settings["enabled_categories"].split(",")

    return render_template("settings.html", settings=settings)


if __name__ == "__main__":
    app.run(debug=False)
