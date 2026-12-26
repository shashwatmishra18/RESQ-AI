"""Supervise local Uvicorn and Vite processes on Linux and macOS."""
import argparse
import http.client
import json
import os
from pathlib import Path
import shutil
import signal
import socket
import sqlite3
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
FRONTEND = ROOT / "frontend"
VITE = FRONTEND / "node_modules/vite/bin/vite.js"
HOST = "127.0.0.1"
SETUP = "Run bash scripts/setup-resq-ai.sh first."


# A launcher may inherit an ignored SIGINT from a non-interactive parent.
# Record the request instead of raising asynchronously inside Popen, HTTP
# parsing or cleanup, so every started process has a handle we can stop.
stopping = False


def request_stop(signum, frame):
    global stopping
    stopping = True


def preflight(port):
    if sys.version_info[:2] != (3, 12):
        sys.exit("The virtual environment must use Python 3.12. " + SETUP)
    node = shutil.which("node")
    if not node or subprocess.run(
        [node, "-e", "const v=process.versions.node.split('.').map(Number);"
         "process.exit(v[0]>22 || (v[0]===22 && v[1]>=12) ? 0 : 1)"]
    ).returncode:
        sys.exit("Install Node.js 22.12 or newer and put node on PATH.")
    if not VITE.is_file() or not shutil.which("npm"):
        sys.exit("Missing npm or Vite. Install npm. " + SETUP)
    if not (BACKEND / "ml_artifacts/flood_exposure_v1.joblib").is_file():
        sys.exit("Restore the bundled model in backend/ml_artifacts before starting.")
    db = Path(os.getenv("RESQ_DB_PATH") or BACKEND / "data/resq.sqlite3").resolve()
    os.environ["RESQ_DB_PATH"] = str(db)
    if db.exists():
        try:
            conn = sqlite3.connect(db.as_uri() + "?mode=ro", uri=True, timeout=2)
            try:
                if conn.execute("PRAGMA quick_check").fetchone() != ("ok",):
                    raise sqlite3.DatabaseError()
            finally:
                conn.close()
        except sqlite3.Error:
            sys.exit("SQLite check failed. Preserve the database and inspect it before starting.")
    for number in (8000, port):
        with socket.socket() as probe:
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                probe.bind((HOST, number))
            except OSError as error:
                sys.exit(f"Port {number} is unavailable. Free it and retry. {error}")
    return node


def check_running(services):
    if stopping:
        raise KeyboardInterrupt
    for name, process in services.items():
        if process.poll() is not None:
            sys.exit(f"{name} exited with code {process.returncode}. Check the log above. {SETUP}")


def wait_ready(services, port, path):
    deadline = time.monotonic() + 40
    while time.monotonic() < deadline:
        check_running(services)
        conn = http.client.HTTPConnection(HOST, port, timeout=2)
        try:
            conn.request("GET", path)
            response = conn.getresponse()
            if response.status == 200 and (path == "/" or json.load(response).get("status") == "ok"):
                check_running(services)
                return
        except (OSError, ValueError, http.client.HTTPException):
            pass
        finally:
            conn.close()
        time.sleep(0.25)
    sys.exit(f"Timed out waiting for http://{HOST}:{port}{path}. Check the service logs.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("development", "production"), default="development")
    parser.add_argument("--check-only", action="store_true", help="Stop after both health checks")
    args = parser.parse_args()
    production = args.mode == "production"
    port = 4173 if production else 5173
    node = preflight(port)
    vite = [node, str(VITE)]
    if production:
        if subprocess.run(["npm", "run", "build"], cwd=FRONTEND).returncode:
            sys.exit("Frontend build failed. See the build log above.")
        vite.append("preview")
    vite.extend(["--strictPort", "--host", HOST, "--port", str(port)])
    services = {}
    signal.signal(signal.SIGINT, request_stop)
    signal.signal(signal.SIGTERM, request_stop)
    try:
        services["API"] = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "app.main:app", "--host", HOST, "--port", "8000"],
            cwd=BACKEND, start_new_session=True,
        )
        wait_ready(services, 8000, "/api/v1/health")
        check_running(services)
        services["UI"] = subprocess.Popen(vite, cwd=FRONTEND, start_new_session=True)
        wait_ready(services, port, "/")
        wait_ready(services, port, "/api/v1/health")
        print(f"RESQ-AI is ready at http://{HOST}:{port}. Press Ctrl+C to stop.", flush=True)
        while not args.check_only and not stopping:
            check_running(services)
            time.sleep(0.25)
    except KeyboardInterrupt:
        pass
    finally:
        print("Stopping RESQ-AI.", flush=True)
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        for process in reversed(list(services.values())):
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()


if __name__ == "__main__":
    main()
