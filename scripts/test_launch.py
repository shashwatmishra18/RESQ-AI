"""Smoke-test a real first run, Ctrl+C, port conflicts and cleanup in CI."""
import http.client
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
START = [str(ROOT / "scripts/start-resq-ai.sh")]


def ready():
    conn = http.client.HTTPConnection("127.0.0.1", 5173, timeout=2)
    try:
        conn.request("GET", "/api/v1/health")
        response = conn.getresponse()
        return response.status == 200 and json.load(response)["status"] == "ok"
    except (OSError, ValueError, http.client.HTTPException):
        return False
    finally:
        conn.close()


def stopped(port):
    with socket.socket() as probe:
        probe.settimeout(1)
        return probe.connect_ex(("127.0.0.1", port)) != 0


with tempfile.TemporaryDirectory(prefix="RESQ test ") as directory:
    db = Path(directory) / "isolated.sqlite3"
    env = dict(os.environ, RESQ_DB_PATH=str(db))
    server = subprocess.Popen(START, cwd=directory, env=env)
    try:
        deadline = time.monotonic() + 75
        while not ready():
            assert server.poll() is None, "Launcher stopped before the UI was ready"
            assert time.monotonic() < deadline, "Vite did not proxy the backend health check"
            time.sleep(0.5)
        assert db.is_file()
        conflict = subprocess.run(START + ["--check-only"], env=env, capture_output=True, text=True, timeout=15)
        assert conflict.returncode and "Port 8000" in conflict.stderr, conflict.stderr
        assert ready(), "Second launch interfered with the first"
        server.send_signal(signal.SIGINT)
        assert server.wait(timeout=18) == 0
    finally:
        if server.poll() is None:
            server.terminate()
            server.wait(timeout=18)
    assert stopped(8000) and stopped(5173), "Ctrl+C left a port open"
    subprocess.run(START + ["--mode", "production", "--check-only"], env=env, check=True, timeout=180)
    assert stopped(8000) and stopped(4173), "Production check left a port open"
    assert db.is_file(), "The launcher must preserve existing data"
