def classify_event(event):
    message = str(event.get("message", "")).lower()
    source = str(event.get("source", "")).lower()
    priority = str(event.get("priority", "")).strip()

    # Critical system events
    if priority in ["0", "1", "2"]:
        return {
            "category": "critical_system_event",
            "severity": "critical"
        }

    # Failed authentication from recognized sources
    authentication_sources = [
        "sshd",
        "sudo",
        "su",
        "login",
        "systemd-logind"
    ]

    failure_patterns = [
        "authentication failure",
        "failed password",
        "failure; logname=",
        "invalid user"
    ]

    if (
        source in authentication_sources
        and any(pattern in message for pattern in failure_patterns)
    ):
        return {
            "category": "failed_authentication",
            "severity": "high"
        }

    # AppArmor access denials
    if 'apparmor="denied"' in message:
        return {
            "category": "apparmor_denial",
            "severity": "medium"
        }

    # Privileged activity
    if source in ["sudo", "pkexec"]:
        return {
            "category": "privilege_activity",
            "severity": "info"
        }

    # Desktop login sessions
    if "pam_unix(gdm-password:session)" in message:
        return {
            "category": "user_session",
            "severity": "info"
        }

    return {
        "category": "system_activity",
        "severity": "info"
    }
