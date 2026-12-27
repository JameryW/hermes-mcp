import subprocess
import unittest
from unittest.mock import patch

from src import server


class HermesChatTest(unittest.TestCase):
    def setUp(self):
        self.chat = getattr(server.hermes_chat, "fn", server.hermes_chat)

    @patch("src.server.shutil.which", return_value=None)
    def test_missing(self, lookup):
        self.assertIn("not found", self.chat("test"))

    @patch.dict("os.environ", HERMES_CLI="custom", HERMES_TIMEOUT_SECONDS="5")
    @patch("src.server.shutil.which", return_value="/mock/hermes")
    @patch("src.server.subprocess.run")
    def test_bounded_and_redacted(self, run, lookup):
        run.return_value.stdout = "ok\n"
        with self.assertLogs("hermes_mcp", level="INFO") as captured:
            self.assertEqual(self.chat("private"), "ok")
            lookup.assert_called_with("custom")
            self.assertEqual(run.call_args.kwargs["timeout"], 5)
            run.side_effect = subprocess.TimeoutExpired("private", 5)
            self.assertIn("timed out", self.chat("private"))
            run.side_effect = subprocess.CalledProcessError(1, "private", stderr="private")
            self.assertNotIn("private", self.chat("private"))
        self.assertNotIn("private", str(captured.output))
