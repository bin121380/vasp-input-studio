import unittest
from unittest.mock import patch

from app import main


class InstallationAuditTests(unittest.TestCase):
    @staticmethod
    def _item_by_title(audit: dict, title: str) -> dict:
        return next(item for item in audit["items"] if item["title"] == title)

    def test_optional_config_does_not_fail_input_only_install(self) -> None:
        with patch.object(main, "aiida_backend_enabled", return_value=False):
            audit = main.installation_audit({"available": False})
        self.assertEqual(self._item_by_title(audit, "Runtime configuration")["status"], "pass")

    def test_daemon_failure_note_includes_aiida_probe_detail(self) -> None:
        with patch.object(main, "aiida_backend_enabled", return_value=True):
            audit = main.installation_audit(
                {
                    "available": True,
                    "profile": "vasp_studio_pg",
                    "profile_exists": True,
                    "has_broker": True,
                    "daemon_running": False,
                    "daemon_status": "The daemon could not be reached because of a stale PID file.",
                    "codes": [{"label": "vasp_std_localhost"}],
                    "potcar_families": [{"label": "PBE_64"}],
                }
            )

        daemon_item = self._item_by_title(audit, "AiiDA daemon")
        self.assertEqual(daemon_item["status"], "fail")
        self.assertIn("vasp_studio_pg", daemon_item["note"])
        self.assertIn("stale PID file", daemon_item["note"])


if __name__ == "__main__":
    unittest.main()
