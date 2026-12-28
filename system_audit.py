import shutil
import subprocess


def run_command(command):
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=10
        )
        return result.stdout.strip(), result.returncode
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        return "", 1


def run_system_audit():
    audit_results = []

    # SSH service check
    ssh_status, _ = run_command(
        ["systemctl", "is-active", "ssh"]
    )

    audit_results.append({
        "name": "SSH Service",
        "status": ssh_status or "Unknown",
        "severity": "info" if ssh_status == "active" else "warning",
        "details": "Checks whether the SSH service is running."
    })

    # SSH server check
    sshd_path = shutil.which("sshd")

    audit_results.append({
        "name": "SSH Server",
        "status": "Installed" if sshd_path else "Not installed",
        "severity": "info" if sshd_path else "warning",
        "details": sshd_path or "OpenSSH server executable not found."
    })

    # SSH configuration checks
    if sshd_path:
        ssh_config, return_code = run_command(
            ["sudo", "-n", sshd_path, "-T"]
        )
    else:
        ssh_config, return_code = "", 1

    if return_code == 0:
        settings = {}

        for line in ssh_config.splitlines():
            parts = line.split(maxsplit=1)
            if len(parts) == 2:
                settings[parts[0]] = parts[1]

        checks = [
            (
                "Root Login",
                settings.get("permitrootlogin", "unknown"),
                {"no", "prohibit-password", "without-password"},
                "Root password login should be disabled."
            ),
            (
                "Password Authentication",
                settings.get("passwordauthentication", "unknown"),
                {"no"},
                "Password authentication should be disabled."
            ),
            (
                "Empty Passwords",
                settings.get("permitemptypasswords", "unknown"),
                {"no"},
                "Empty-password authentication should be disabled."
            ),
            (
                "Public Key Authentication",
                settings.get("pubkeyauthentication", "unknown"),
                {"yes"},
                "Public-key authentication should be enabled."
            )
        ]

        for name, value, expected, details in checks:
            audit_results.append({
                "name": name,
                "status": value,
                "severity": "info" if value in expected else "warning",
                "details": details
            })

    else:
        for name in [
            "Root Login",
            "Password Authentication",
            "Empty Passwords",
            "Public Key Authentication"
        ]:
            audit_results.append({
                "name": name,
                "status": "Unable to determine",
                "severity": "warning",
                "details": "Could not read SSH configuration. Check permissions."
            })

    # Firewall check
    if shutil.which("ufw"):
        firewall_status, return_code = run_command(
            ["sudo", "-n", "ufw", "status"]
        )

        if return_code == 0:
            active = firewall_status.lower().startswith("status: active")

            audit_results.append({
                "name": "UFW Firewall",
                "status": "Active" if active else "Inactive",
                "severity": "info" if active else "warning",
                "details": firewall_status
            })
        else:
            audit_results.append({
                "name": "UFW Firewall",
                "status": "Unable to determine",
                "severity": "warning",
                "details": "Could not read firewall status."
            })
    else:
        audit_results.append({
            "name": "UFW Firewall",
            "status": "Not installed",
            "severity": "warning",
            "details": "UFW firewall tool was not found."
        })

    return audit_results
