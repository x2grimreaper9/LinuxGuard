import unittest
from event_classifier import classify_event


class TestEventClassifier(unittest.TestCase):

    def test_critical_system_event(self):
        result = classify_event({
            "source": "kernel",
            "message": "System failure",
            "priority": "2"
        })
        self.assertEqual(result["category"], "critical_system_event")
        self.assertEqual(result["severity"], "critical")

    def test_ssh_failed_password(self):
        result = classify_event({
            "source": "sshd",
            "message": "Failed password for admin",
            "priority": "6"
        })
        self.assertEqual(result["category"], "failed_authentication")
        self.assertEqual(result["severity"], "high")

    def test_sudo_authentication_failure(self):
        result = classify_event({
            "source": "sudo",
            "message": "pam_unix(sudo:auth): authentication failure",
            "priority": "6"
        })
        self.assertEqual(result["category"], "failed_authentication")

    def test_unrelated_source_not_authentication_alert(self):
        result = classify_event({
            "source": "random-app",
            "message": "Failed password for admin",
            "priority": "6"
        })
        self.assertEqual(result["category"], "system_activity")

    def test_apparmor_denial(self):
        result = classify_event({
            "source": "kernel",
            "message": 'apparmor="DENIED" operation="open"',
            "priority": "4"
        })
        self.assertEqual(result["category"], "apparmor_denial")
        self.assertEqual(result["severity"], "medium")

    def test_privilege_activity(self):
        result = classify_event({
            "source": "pkexec",
            "message": "Authorization granted",
            "priority": "6"
        })
        self.assertEqual(result["category"], "privilege_activity")

    def test_user_session(self):
        result = classify_event({
            "source": "systemd",
            "message": "pam_unix(gdm-password:session): session opened",
            "priority": "6"
        })
        self.assertEqual(result["category"], "user_session")

    def test_general_system_activity(self):
        result = classify_event({
            "source": "some-service",
            "message": "Service started",
            "priority": "6"
        })
        self.assertEqual(result["category"], "system_activity")


if __name__ == "__main__":
    unittest.main()
