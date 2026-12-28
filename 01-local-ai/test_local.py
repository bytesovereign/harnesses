"""Run with python3 -B test_local.py after installing the RAG requirements."""

import os
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


class LocalTests(unittest.TestCase):
    def test_cache(self):
        from runpy import run_path

        cache = run_path(str(ROOT / "kv-cache-calculator/kv_calc.py"))["cache_bytes"]
        self.assertEqual(cache(1, 1, 1, 32), (128, 68))
        self.assertEqual(cache(8192, 32, 8, 128), (2**30, 17 * 2**25))
        with self.assertRaises(ValueError):
            cache(8192, 32, 8, 127)

    def test_retrieval(self):
        with tempfile.TemporaryDirectory() as temp:

            def rag(*args):
                return subprocess.check_output(
                    [sys.executable, str(ROOT / "sqlite-local-rag/rag.py"), *args],
                    cwd=temp,
                    text=True,
                )

            first = Path(temp, "one.txt")
            first.write_text("cache memory", encoding="utf-8")
            Path(temp, "two.txt").write_text("database storage", encoding="utf-8")
            rag("ingest", "one.txt", "two.txt")
            self.assertIn("one.txt#1", rag("query", "memory", "--limit", "1"))
            first.write_text("socket audit", encoding="utf-8")
            rag("ingest", "one.txt")
            self.assertIn("No matching", rag("query", "memory"))
            self.assertIn("two.txt#1", rag("query", "storage"))

    def test_loopback(self):
        backends = [tool for tool in ("ss", "lsof") if shutil.which(tool)]
        if not backends:
            self.skipTest("install ss or lsof")
        script = ROOT / "airplane-mode-audit/audit_egress.sh"
        with (
            socket.socket() as server,
            socket.socket() as client,
            socket.socket(type=socket.SOCK_DGRAM) as dns,
        ):
            server.bind(("127.0.0.1", 0))
            server.listen()
            client.connect(server.getsockname())
            dns.connect(("127.0.0.1", 53))  # no datagram is sent
            with server.accept()[0]:
                for tool in backends:
                    with self.subTest(backend=tool):
                        output = subprocess.check_output(
                            ["sh", str(script), str(os.getpid()), "1"],
                            text=True,
                            env=dict(os.environ, BACKEND=tool),
                        )
                        self.assertIn(f"127.0.0.1:{server.getsockname()[1]}\n", output)
                        self.assertNotIn(
                            f"127.0.0.1:{client.getsockname()[1]}\n", output
                        )
                        self.assertIn("DNS/UDP ", output)
                        self.assertIn("127.0.0.1:53", output)


if __name__ == "__main__":
    unittest.main()
