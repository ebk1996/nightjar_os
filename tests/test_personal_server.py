import importlib.util
import http.client
import os
import threading
import tempfile
import unittest
from pathlib import Path

MODULE = Path(__file__).resolve().parents[1] / "tools" / "personal-server" / "nova_personal_server.py"
spec = importlib.util.spec_from_file_location("nova_personal_server", MODULE)
server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)


class PersonalServerTests(unittest.TestCase):
    def test_host_status_has_expected_shape(self):
        result = server.host_status()
        self.assertEqual(result["service"], "nova-personal-server")
        self.assertIn("hostname", result)
        self.assertIn("home_disk", result)
        self.assertFalse(result["capabilities"]["terminal"])
        self.assertFalse(result["capabilities"]["remote_access"])

    def test_token_is_created_with_private_permissions(self):
        old_home = os.environ.get("HOME")
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["HOME"] = tmp
            try:
                # Module paths are computed at import time, so patch both.
                old_app, old_token = server.APP_DIR, server.TOKEN_FILE
                server.APP_DIR = Path(tmp) / ".config" / "nova"
                server.TOKEN_FILE = server.APP_DIR / "personal-server.token"
                token = server.load_or_create_token()
                self.assertGreaterEqual(len(token), 32)
                self.assertEqual(server.TOKEN_FILE.stat().st_mode & 0o777, 0o600)
                self.assertEqual(server.load_or_create_token(), token)
                server.APP_DIR, server.TOKEN_FILE = old_app, old_token
            finally:
                if old_home is None:
                    os.environ.pop("HOME", None)
                else:
                    os.environ["HOME"] = old_home

    def test_http_routes_require_auth_for_status(self):
        with server.LocalServer(("127.0.0.1", 0), server.Handler) as httpd:
            httpd.token = "test-token-that-is-long-enough-for-tests"
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            try:
                conn = http.client.HTTPConnection("127.0.0.1", httpd.server_port, timeout=2)
                conn.request("GET", "/health")
                response = conn.getresponse()
                self.assertEqual(response.status, 200)
                response.read()

                conn.request("GET", "/v1/status")
                response = conn.getresponse()
                self.assertEqual(response.status, 401)
                response.read()

                conn.request("GET", "/v1/status", headers={"Authorization": "Bearer " + httpd.token})
                response = conn.getresponse()
                self.assertEqual(response.status, 200)
                self.assertEqual(response.getheader("Cache-Control"), "no-store")
                response.read()
                conn.close()
            finally:
                httpd.shutdown()
                thread.join(timeout=2)

    def test_api_only_binds_loopback_by_design(self):
        import inspect
        source = inspect.getsource(server.serve)
        self.assertIn('("127.0.0.1", port)', source)


if __name__ == "__main__":
    unittest.main()
