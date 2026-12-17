#!/usr/bin/env python3
"""The video-production scripts handle API keys. These cover what must hold
for that to be safe: a key reaches only the command it was requested for and
never appears in anything the scripts print."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / ".agents/skills/video-production/scripts"
SECRET = "sk-test-do-not-print-7f3a"


class KeyHandling(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: subprocess.run(["rm", "-rf", str(self.home)], check=False))
        self.environ = {
            "XDG_CONFIG_HOME": str(self.home / "config"),
            "XDG_DATA_HOME": str(self.home / "data"),
            "PATH": os.environ["PATH"],
            "PYTHONDONTWRITEBYTECODE": "1",
        }
        self.config = self.home / "config/video-production/config.env"

    def run_script(self, name, *args, stdin=None, extra=None):
        return subprocess.run(
            [sys.executable, str(SCRIPTS / name), *args],
            input=stdin,
            capture_output=True,
            text=True,
            env={**self.environ, **(extra or {})},
            check=False,
        )

    def store_key(self, provider="fal"):
        result = self.run_script("config.py", "set-key", provider, stdin=SECRET)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def test_stored_key_is_private_and_never_echoed(self):
        result = self.store_key()
        self.assertNotIn(SECRET, result.stdout + result.stderr)
        self.assertIn(f"FAL_KEY={SECRET}", self.config.read_text())
        self.assertEqual(self.config.stat().st_mode & 0o777, 0o600)

    def test_report_names_the_provider_without_the_key(self):
        self.store_key()
        result = self.run_script("capabilities.py")
        self.assertNotIn(SECRET, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertIn("fal", report["capabilities"]["video"]["providers"])
        self.assertEqual(report["capabilities"]["stock"]["providers"], [])

    def test_command_receives_only_the_keys_it_named(self):
        self.store_key("fal")
        self.store_key("elevenlabs")
        show = [sys.executable, "-c", "import os; print(os.environ.get('FAL_KEY'), os.environ.get('ELEVENLABS_API_KEY'))"]
        result = self.run_script("with_keys.py", "fal", "--", *show)
        self.assertEqual(result.stdout.split(), [SECRET, "None"])

    def test_environment_overrides_the_file(self):
        self.store_key()
        show = [sys.executable, "-c", "import os; print(os.environ['FAL_KEY'])"]
        result = self.run_script("with_keys.py", "fal", "--", *show, extra={"FAL_KEY": "from-env"})
        self.assertEqual(result.stdout.strip(), "from-env")

    def test_missing_key_stops_before_running_the_command(self):
        marker = self.home / "ran"
        result = self.run_script("with_keys.py", "runway", "--", "touch", str(marker))
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(marker.exists())


if __name__ == "__main__":
    unittest.main()
