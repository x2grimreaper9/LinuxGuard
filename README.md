# ARGUS — Linux Security Monitor

**WATCH. DETECT. PROTECT.**

ARGUS is a local-first Linux security monitoring and auditing application developed using Python, Flask, and SQLite.

It collects system log entries from the Linux systemd journal, analyzes them using predefined detection rules, categorizes security-related events according to their severity, and presents the results through a web-based dashboard.

ARGUS also performs basic system security audits, allowing users to review important SSH server configurations and firewall status from one interface.

The project aims to make Linux security monitoring more accessible while demonstrating practical concepts in system administration, log analysis, event classification, database management, and web application development.

---

## Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [How ARGUS Works](#how-argus-works)
- [Event Classification](#event-classification)
- [System Security Audit](#system-security-audit)
- [Dashboard](#dashboard)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Requirements](#requirements)
- [Installation](#installation)
- [Running ARGUS](#running-argus)
- [Running Tests](#running-tests)
- [Security Considerations](#security-considerations)
- [Current Limitations](#current-limitations)
- [Future Improvements](#future-improvements)

---

## Overview

Linux systems generate a large amount of information through system logs. These logs contain details about authentication attempts, service activity, permission violations, and other system events.

Manually reviewing these logs can be difficult, particularly when trying to identify security-related activity.

ARGUS addresses this problem by providing a centralized interface that:

1. Collects recent system journal entries.
2. Extracts relevant information from each log entry.
3. Classifies events using predefined detection rules.
4. Assigns categories and severity levels.
5. Stores collected events in an SQLite database.
6. Displays events and alerts through a Flask dashboard.
7. Performs basic security configuration checks.

ARGUS operates locally and does not require a cloud service or external monitoring server.

## Key Features

### 1. Linux System Log Collection

- Collects log entries using `journalctl`.
- Reads structured journal data in JSON format.
- Tracks journal cursors to identify previously processed entries.
- Supports configurable collection intervals and batch sizes.
- Runs as a separate background process.

### 2. Rule-Based Event Classification

- Analyzes log messages using predefined patterns.
- Identifies authentication failures and privilege-related activity.
- Detects AppArmor access denials.
- Categorizes general system activity.
- Assigns severity levels to classified events.

### 3. Security Events Dashboard

- Displays collected security events.
- Supports searching and filtering events.
- Shows event categories, severity levels, timestamps, and related information.

### 4. Alert Management

- Highlights medium, high, and critical severity events.
- Separates potentially important security events from ordinary system activity.
- Provides a centralized view for reviewing detected events.

### 5. System Security Auditing

ARGUS checks selected Linux security configurations, including:

- SSH service status.
- OpenSSH server installation.
- Root login configuration.
- Password authentication settings.
- Empty-password authentication.
- Public-key authentication.
- UFW firewall status.

Audit results indicate whether a configuration matches the application's defined security expectations.

### 6. Configurable Settings

Users can configure:

- Background collection interval.
- Maximum collection batch size.
- Dashboard theme.
- Display timezone.
- Enabled event categories.

Settings are stored in SQLite and applied by the relevant application components.

---

## How ARGUS Works

ARGUS uses a modular architecture in which log collection, event classification, database storage, and dashboard presentation are handled by separate components.

### Processing Workflow

```text
Linux System
     |
     v
systemd Journal
     |
     v
journal_reader.py
     |
     v
monitor.py
     |
     v
event_classifier.py
     |
     v
database.py
     |
     v
SQLite Database
     |
     v
Flask Application
     |
     v
ARGUS Dashboard
```

The system security audit is handled separately through `system_audit.py`.

### Component Explanation

**1. Journal Reader — `journal_reader.py`**

Responsible for retrieving structured log entries from the Linux systemd journal.

It uses `journalctl` to retrieve entries in JSON format and extracts relevant fields such as:

- Timestamp
- Source
- Message
- Priority
- Journal cursor

Journal cursors help ARGUS track collection progress and avoid repeatedly processing the same entries during normal incremental collection.

**2. Monitoring Module — `monitor.py`**

Coordinates the collection and processing workflow.

It retrieves journal entries, passes them to the classifier, and stores processed events in the database.

It also maintains collection state and records collection errors.

**3. Event Classifier — `event_classifier.py`**

Analyzes individual log entries using predefined rules and patterns.

Each event is assigned a category and severity level based on the matching rule.

**4. Database Module — `database.py`**

Handles SQLite database operations.

It manages event storage, application settings, and collector state.

SQLite provides persistent local storage without requiring a separate database server.

**5. Background Collector — `collector.py`**

Runs independently of the Flask web application.

It periodically invokes the monitoring module to collect and process new journal entries.

The collection interval and batch size are loaded from application settings when the collector starts.

**6. Flask Application — `app.py`**

Provides the web interface and handles application routes.

It retrieves stored information from SQLite and renders the dashboard pages.

**7. System Audit Module — `system_audit.py`**

Checks selected Linux security configurations and returns structured audit results for the dashboard.

---

## Event Classification

ARGUS currently uses rule-based classification rather than machine learning.

Each journal entry is evaluated against predefined conditions.

### Supported Event Categories

| Category | Description |
|---|---|
| Critical System Event | Events associated with critical journal priorities |
| Failed Authentication | Recognized authentication failure patterns from selected sources |
| AppArmor Denial | Access-denial events reported by AppArmor |
| Privilege Activity | Activity associated with sudo or pkexec |
| User Session | Recognized desktop login session activity |
| System Activity | General system events that do not match other rules |

### Severity Levels

| Severity | Meaning |
|---|---|
| Critical | Critical-priority system event |
| High | Recognized authentication failure |
| Medium | AppArmor access denial |
| Info | General activity and informational events |

These classifications are based on predefined rules. A detected event is an indicator that may require investigation, not definitive proof of malicious activity.

---

## System Security Audit

The system audit module checks selected security-related configurations on the local Linux machine.

### SSH Configuration

ARGUS examines:

- Whether the SSH service is active.
- Whether the OpenSSH server executable is installed.
- Whether root login is configured to prevent password-based root access.
- Whether password authentication is enabled.
- Whether empty-password authentication is disabled.
- Whether public-key authentication is enabled.

### Firewall Status

ARGUS checks whether UFW is installed and whether its firewall status is active.

If the application cannot retrieve the necessary configuration because of missing permissions or unavailable tools, it reports that the result could not be determined.

The audit is intended as a basic configuration review, not a complete security assessment.

---

## Dashboard

ARGUS provides a web-based interface for viewing monitoring results and configuring the application.

The dashboard includes:

- **Security Overview:** A summary of monitoring activity and collector status.
- **Security Events:** A searchable view of collected journal events.
- **Alerts:** A filtered view of higher-severity events.
- **System Audit:** A summary of selected SSH and firewall configurations.
- **Settings:** Controls for collection behavior, event categories, theme, and timezone.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic and monitoring |
| Flask | Web application framework |
| Flask-WTF | CSRF protection |
| SQLite | Local database |
| HTML | Dashboard structure |
| CSS | Dashboard styling |
| systemd Journal | Linux log source |
| journalctl | Journal retrieval |
| unittest | Automated classifier tests |

---

## Project Structure

```text
ARGUS/
│
├── app.py
├── collector.py
├── database.py
├── event_classifier.py
├── journal_reader.py
├── monitor.py
├── system_audit.py
├── requirements.txt
├── README.md
│
├── tests/
│   └── test_event_classifier.py
│
├── templates/
│
├── static/
│   └── images/
│
└── argus.db
```

---

## Requirements

- Linux distribution using systemd.
- Python 3.10 or newer.
- pip.
- `journalctl` utility.
- OpenSSH server tools for SSH configuration auditing.
- UFW for firewall auditing (optional).

The application is designed for Linux environments and relies on systemd journal functionality.

---

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/x2grimreaper9/LinuxGuard.git
cd LinuxGuard
```

### 2. Create a Virtual Environment

```bash
python3 -m venv .venv
```

Activate it:

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Running ARGUS

ARGUS consists of two independently running
