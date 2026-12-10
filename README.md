# ARGUS

**WATCH. DETECT. PROTECT.**

ARGUS is a local-first Linux security monitoring and auditing dashboard built with Python and Flask.

It collects recent system journal entries, classifies security-related events, stores them in SQLite, and provides a dashboard to review events, alerts, and system security configurations.

## Features

- System journal event collection using `journalctl`
- Event classification by category and severity
- SQLite database for event storage
- Security event search and filtering
- Alert dashboard for medium, high, and critical events
- SSH configuration and firewall auditing
- Dark-themed web dashboard

## Technology Stack

- Python
- Flask
- SQLite
- HTML
- CSS
- Linux systemd journal

## Requirements

- Linux system with systemd
- Python 3
- pip
- Flask

## Run Locally

Clone the repository:

```bash
git clone https://github.com/x2grimreaper9/LinuxGuard.git
cd LinuxGuard
