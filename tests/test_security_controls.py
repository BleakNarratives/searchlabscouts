import io
import os
import subprocess
import threading
import tempfile
import unittest
import urllib.error
import urllib.request
from types import SimpleNamespace
from unittest.mock import patch
from http.server import BaseHTTPRequestHandler, HTTPServer

from provider_security import open_provider_request, validate_provider_url
from redact_stream import main as redact_stream, redact_text
from searchlabscouts_cli import main as cli_main
from vault_storage import backup_vault, write_vault


class CLITests(unittest.TestCase):
    @patch("searchlabscouts_cli.subprocess.run")
    def test_run_forwards_prompt_and_returns_exit_status(self, run):
        run.return_value.returncode = 7
        self.assertEqual(cli_main(["run", "make", "a", "plan"]), 7)
        command = run.call_args.args[0]
        self.assertTrue(command[-2].endswith("scout_runner.py"))
        self.assertEqual(command[-1], "make a plan")

    @patch("searchlabscouts_cli.subprocess.run")
    def test_harvest_forwards_only_explicit_paths(self, run):
        run.return_value.returncode = 0
        self.assertEqual(cli_main(["harvest", "one.env", "two.env"]), 0)
        command = run.call_args.args[0]
        self.assertTrue(command[-3].endswith("harvest_local_secrets.py"))
        self.assertEqual(command[-2:], ["one.env", "two.env"])

    def test_launcher_works_through_a_path_symlink(self):
        launcher = os.path.join(os.path.dirname(os.path.dirname(__file__)), "searchlabscouts")
        with tempfile.TemporaryDirectory() as root:
            link = os.path.join(root, "searchlabscouts")
            os.symlink(launcher, link)
            result = subprocess.run([link, "--help"], capture_output=True, text=True, check=True)
            self.assertIn("Run SearchLabScouts tools", result.stdout)


class ProviderURLTests(unittest.TestCase):
    def test_https_is_allowed(self):
        self.assertEqual(validate_provider_url("https://api.example.test/v1"), "https://api.example.test/v1")

    def test_cleartext_http_is_loopback_only(self):
        self.assertEqual(validate_provider_url("http://127.0.0.1:8080/v1"), "http://127.0.0.1:8080/v1")
        for url in ("http://api.example.test/v1", "https://user:pass@api.example.test", "https://api.example.test/?token=x"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                validate_provider_url(url)

    def test_authenticated_requests_do_not_follow_redirects(self):
        class RedirectHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(302)
                self.send_header("Location", "/elsewhere")
                self.end_headers()

            def log_message(self, *_):
                pass

        server = HTTPServer(("127.0.0.1", 0), RedirectHandler)
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        try:
            request = urllib.request.Request(
                f"http://127.0.0.1:{server.server_port}/", headers={"Authorization": "Bearer x"}
            )
            with self.assertRaises(urllib.error.HTTPError):
                open_provider_request(request, timeout=2)
        finally:
            server.shutdown()
            thread.join()
            server.server_close()


class RedactionTests(unittest.TestCase):
    def test_common_credentials_are_removed(self):
        text = "Authorization: Bearer abc api_key='xyz'"
        redacted = redact_text(text)
        self.assertNotIn("Bearer abc", redacted)
        self.assertNotIn("xyz", redacted)
        self.assertEqual(redacted.count("[REDACTED]"), 2)

    def test_stream_redacts_persisted_output_but_preserves_terminal_output(self):
        raw = b"api_key='xyz'\n"
        terminal = io.BytesIO()
        with tempfile.TemporaryDirectory() as root:
            path = os.path.join(root, "private", "stream.log")
            stdin = SimpleNamespace(buffer=io.BytesIO(raw))
            stdout = SimpleNamespace(buffer=terminal)
            with patch("sys.stdin", stdin), patch("sys.stdout", stdout):
                redact_stream(path)
            with open(path, encoding="utf-8") as log:
                self.assertNotIn("xyz", log.read())
            self.assertEqual(os.stat(path).st_mode & 0o777, 0o600)
            self.assertEqual(terminal.getvalue(), raw)


class VaultStorageTests(unittest.TestCase):
    def test_vault_and_backup_are_private_and_valid_json(self):
        with tempfile.TemporaryDirectory() as root:
            path = os.path.join(root, "private", "vault.json")
            write_vault(path, {"providers": []})
            backup = backup_vault(path)
            self.assertEqual(os.stat(os.path.dirname(path)).st_mode & 0o777, 0o700)
            self.assertEqual(os.stat(path).st_mode & 0o777, 0o600)
            self.assertEqual(os.stat(backup).st_mode & 0o777, 0o600)
            with open(path, encoding="utf-8") as source:
                self.assertEqual(source.read().strip(), '{\n  "providers": []\n}')


if __name__ == "__main__":
    unittest.main()
