import json
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from winrepro.cli import main
from winrepro.core import Probe, doctor


class DoctorTests(unittest.TestCase):
    def test_native_candidate_without_execution_or_paths(self):
        with patch("winrepro.core.platform.system", return_value="Windows"), \
             patch("winrepro.core.executable", return_value=r"C:\private\codex.exe"), \
             patch("winrepro.core.probes", return_value=[Probe("ready", ("private",)), Probe("missing", None)]), \
             patch("winrepro.core.subprocess.run") as run:
            data = doctor()
        run.assert_not_called()
        self.assertEqual(data["codex_adapter"], "opt_in_available")
        self.assertEqual(data["host_probes"], {"ready": True, "missing": False})
        self.assertNotIn("private", json.dumps(data))

    def test_cli_linux_does_not_execute_anything(self):
        out = StringIO()
        with patch("winrepro.core.platform.system", return_value="Linux"), \
             patch("winrepro.core.subprocess.run") as run, redirect_stdout(out):
            self.assertEqual(main(["doctor"]), 0)
        run.assert_not_called()
        self.assertEqual(json.loads(out.getvalue())["codex_adapter"], "unavailable")
