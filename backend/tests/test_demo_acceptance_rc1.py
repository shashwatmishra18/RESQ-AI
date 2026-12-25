"""Exercise the documented CLI, including failures before the worker emits JSON."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

import demo_acceptance_rc1 as acceptance


@pytest.mark.parametrize("stdout,code", [
    ("", 1), ("null", 1), ('{"status":"PASS"}', 0),
    ('{"status":"PASS","checks":[],"environment":{}}', 1),
])
def test_worker_failure_writes_readable_reports(monkeypatch, tmp_path, stdout, code):
    def crash(command, **kwargs):
        return subprocess.CompletedProcess(command, code, stdout, "Missing demo dependency")

    monkeypatch.setattr(sys, "argv", ["demo_acceptance_rc1.py", "--output-dir", str(tmp_path)])
    monkeypatch.setattr(acceptance.subprocess, "run", crash)
    assert acceptance.main() == 1
    report = json.loads((tmp_path / "acceptance-report.json").read_text(encoding="utf-8"))
    assert report["status"] == "FAIL"
    assert report["error"]["category"] == "invalid_worker_output"
    assert report["environment"]["storage"] == "disposable SQLite"
    assert "Missing demo dependency" in (tmp_path / "acceptance-report.md").read_text(encoding="utf-8")


def test_clean_checkout_reproduces_both_scenarios(tmp_path, monkeypatch):
    original = tmp_path / "existing.sqlite3"
    original.write_bytes(b"do not use this database")
    monkeypatch.setenv("RESQ_DB_PATH", str(original))
    out = tmp_path / "acceptance reports"
    result = subprocess.run(
        [sys.executable, str(Path(acceptance.__file__).resolve()), "--output-dir", str(out)],
        cwd=tmp_path, capture_output=True, text=True, timeout=150, check=False,
    )
    assert result.returncode == 0, result.stderr + result.stdout
    report = json.loads((out / "acceptance-report.json").read_text(encoding="utf-8"))
    assert report["status"] == "PASS"
    mission = report["missions"]["demo_a"]
    assert mission["closed_road_id"] not in mission["replacement_road_ids"]
    assert mission["resource_after_return"] == "available"
    closed = report["scenarios"]["demo_b"]
    assert closed["affected_buildings"] > 0
    assert closed["assignments"] == closed["mission_records"] == 0
    assert original.read_bytes() == b"do not use this database"
