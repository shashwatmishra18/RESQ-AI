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
    assert (mission["unit_id"], mission["destination_id"]) == ("unit-2", "building-1-2-1")
    # Keep the public recording reproducible to the precision shown in the browser.
    assert mission["seconds_before_closure"] == 29
    assert round(mission["original_distance_m"], 1) == 606.0
    assert round(mission["distance_before_closure_m"], 1) == 91.7
    assert round(mission["replacement_distance_m"], 1) == 1053.6
    assert mission["closed_road_id"] == "road-ns-0"
    assert mission["replacement_road_ids"] == ["road-ew-1", "road-ns-5", "road-ew-2"]
    assert mission["closed_road_id"] not in mission["replacement_road_ids"]
    assert mission["resource_after_return"] == "available"
    closed = report["scenarios"]["demo_b"]
    assert closed["affected_buildings"] == closed["current_destination_count"] == 10
    assert closed["future_only_destination_count"] == 2
    assert closed["unreachable_count"] == 12
    assert closed["assignments"] == closed["mission_records"] == 0
    assert original.read_bytes() == b"do not use this database"


def test_replay_uses_the_documented_mission_in_either_order():
    route = {"road_ids": ["road-ew-1", "road-ns-0", "road-ew-2"]}
    medic = {"unit_id": "unit-2", "destination_id": "building-1-2-1", "route": route}
    other = {**medic, "unit_id": "unit-1"}
    assert acceptance.replay_mission([other, medic]) is medic
    assert acceptance.replay_mission([medic, other]) is medic
    assert acceptance.replay_mission([other]) is None
