# Local Demo Quickstart

## Requirements

- Linux or macOS with Bash 3.2 or newer, or Windows with PowerShell 5.1 or newer.
- Python 3.12 with venv support. On Linux and macOS use `python3.12`, `python3` or `python` on PATH. On Windows use `py -3.12` or `python.exe` when the launcher is absent.
- Node.js 22.12 or newer and npm.
- The repository's locally trained model artifact under `backend/ml_artifacts/`.

Internet is needed for first-time package installation. Runtime app assets, fonts, maps, model inference and API calls are local. This project is a fictional prototype and is not approved for real emergency operations.

## Linux and macOS

Run these commands in the project root. Prefix the scripts with `bash` if a ZIP extraction removed executable permissions.

```bash
./scripts/setup-resq-ai.sh
./scripts/start-resq-ai.sh
```

Setup creates `backend/.venv`, installs pinned Python packages there and runs `npm ci` in `frontend`. The optional `--skip-install` flag only prepares the environment. Keep a separate virtual environment per platform. If a different Python version created the environment, move that directory aside first.

Open http://127.0.0.1:5173. The launcher waits for the API on port 8000, then starts Vite and checks its API proxy. Press Ctrl+C in the launcher terminal to stop both services. If a port is occupied, stop the conflicting process before retrying. The launcher checks an existing SQLite database in read-only mode before startup. Use an absolute `RESQ_DB_PATH` to choose a separate database.

| Task | Command |
| --- | --- |
| Start, verify and stop | `./scripts/start-resq-ai.sh --check-only` |
| Build and preview on port 4173 | `./scripts/start-resq-ai.sh --mode production` |
| Check the running development demo | `backend/.venv/bin/python scripts/demo_preflight.py` |
| Run both recorded experiments with a disposable database | `backend/.venv/bin/python backend/demo_acceptance_rc1.py` |

## Windows

### First-time setup

From the repository root:

```powershell
.\scripts\setup-resq-ai.ps1
```

This creates `backend/.venv` if missing, installs the pinned backend requirements there, and runs `npm ci` under `frontend`. It does not change global Python packages. To only verify/create environments without installing packages, use `-SkipInstall`.

### Everyday development startup

```powershell
.\scripts\start-resq-ai.ps1
```

Open http://127.0.0.1:5173. FastAPI is at http://127.0.0.1:8000. The launcher verifies its health before starting the frontend. Ctrl+C stops both child services. If port 8000 or 5173 is occupied, close the existing local service and rerun. The launcher never removes or resets SQLite data.

### Production-built local demo

```powershell
.\scripts\start-resq-ai.ps1 -Mode production
```

This runs the production build first, then serves it locally at http://127.0.0.1:4173 while using the same local backend. `vite preview` is a local demonstration server, not a public deployment configuration.

### Preflight and diagnostics

With the services running:

```powershell
.\scripts\demo-preflight.ps1
.\scripts\demo-preflight.ps1 --export .\artifacts\demo-preflight.json
```

The preflight endpoint probes are GET-only. Its SQLite check opens an existing database in read-only mode. See [Demo Preflight](DEMO_PREFLIGHT.md).

### Reproduce the browser replay

The [interactive replay](https://shashwatmishra18.github.io/RESQ-AI/) shows recorded cases on a schematic map. After local setup you can run the two cases against the full backend without starting the UI.

```powershell
.\backend\.venv\Scripts\python.exe .\backend\demo_acceptance_rc1.py
```

Look for `PASS` in the output. Inspect `artifacts/part14-rc1-acceptance/acceptance-report.md` from the repository root. A successful run checks a detour after one closure and zero missions after all roads close. This run uses a disposable database. The interactive Guided Demo below uses different timing.

For a quick startup check, `.\scripts\start-resq-ai.ps1 -CheckOnly` launches both services, probes their local URLs and stops the processes it started.

### Longer acceptance run

```powershell
.\backend\.venv\Scripts\python.exe .\backend\demo_acceptance_part10.py --test-commander-actions
```

It uses a disposable SQLite database, real FastAPI routes and explicit simulated commander approval/dispatch. Reports are saved under `artifacts/part10-acceptance/`. It does not point at the normal operational database. See [End-to-End Acceptance](END_TO_END_ACCEPTANCE.md).

## Low-graphics contingency

If WebGL is unavailable or slow, switch on the app's low-graphics setting and use the scenario, model, agent, rescue and mission panels as the primary demonstration. Follow the browser checklist when a browser session is available; build/test checks do not verify rendered 3D output.

## Repeatable Guided Demo sequence

Open **Guided Demo** and select **Initialize demo scenario**. It creates a separate scenario with seed `2026` and a mild initial preset, leaving other scenarios untouched. Confirm the local model is ready before presenting its prediction stage. The walkthrough applies 90 mm/h rainfall, a 1.4 m river stage and 20% drainage, then advances 12 five-minute ticks. Read actual physical exposure counts and the persisted six-agent trace. See [Hackathon Demo Guide](HACKATHON_DEMO_GUIDE.md) for the full stage-by-stage script.

Next, review the computed rescue proposal and explicitly approve it. Dispatch a ready mission in Mission Operations, advance the separate mission clock, and close a road listed in that unit's current route. The app should show the blocked mission. Request a route revision and approve the proposed route explicitly when reachable; if the service returns an unreachable result, keep the unit blocked. Continue the approved route to arrival, explicitly complete it, then use return-to-service to release the unit. Inspect the mission replay and AI decision trace, then run the documented A/B comparison stage.

To repeat, use the Guided Demo's **Reset and run again** action. It resets only its separate demo scenario, starts a new epoch, and keeps earlier trace/mission history. The Part 10 acceptance command is an alternate reset-safe demonstration: every run creates a temporary database and removes it with the worker process. Never delete the local SQLite file to prepare a demo. Mission details are in [Mission Demo Guide](MISSION_DEMO_GUIDE.md).
