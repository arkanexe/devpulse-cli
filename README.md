# DevPulse CLI

A resilient Python CLI tool that queries the GitHub REST API to inspect repository health, handles timeouts and HTTP errors cleanly, manages secrets via `.env`, uses structured logging and type hints, and exports reports to JSON or CSV.

Built as the **Stage A0 Solo Capstone** (`CE Master Roadmap`).

## Architecture

![DevPulse CLI Flowchart](devpulse-flowchart.svg)

| Module | Role | Responsibility |
|---|---|---|
| `models.py` | Data & Errors | `RepoPulse` `@dataclass` and custom exception hierarchy (`DevPulseError`, `RepoNotFoundError`, `RateLimitError`) |
| `github_client.py` | API Client | Calls `api.github.com/repos/{owner}/{repo}` with Bearer auth & timeouts, handles `404`/`403`/`429`/`401`/network errors, calculates `days_since_push` & health status |
| `exporter.py` | Exporter | Serializes `list[RepoPulse]` via `dataclasses.asdict` into UTF-8 JSON or CSV (`csv.DictWriter`), auto-creating parent folders |
| `main.py` | CLI Entrypoint | Parses CLI args with `argparse`, loads optional `.env` token, logs execution, prints terminal summary, and returns OS exit codes (`0`/`1`) |

### Health Status Rules
- `ACTIVE` — pushed within the last `30` days (`<= 30`)
- `SLOW` — pushed `31–90` days ago (`<= 90`)
- `STALE` — pushed more than `90` days ago (`> 90`)

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and optionally add a read-only `GITHUB_TOKEN`:
- **Without token:** works up to `60` requests/hour
- **With token:** increases rate limit to `5,000` requests/hour

## Usage

```powershell
# Show help
python main.py --help

# Check repositories and export default JSON (exports/devpulse.json)
python main.py tiangolo/fastapi psf/requests

# Export CSV to a custom path
python main.py tiangolo/fastapi pallets/flask --format csv --output exports/frameworks.csv

# Sort results by stars, issues, or most recent push
python main.py pallets/flask tiangolo/fastapi --sort recent

# Mix valid and missing repos (warns on 404, still exports valid results)
python main.py tiangolo/fastapi fakeowner/does-not-exist-999 --format json --output exports/mixed.json
```

### Sample Output

```text
fastapi/fastapi | Python | Stars: 105350 | Issues: 44 | Last Push: 0d ago | ACTIVE
pallets/flask | Python | Stars: 74614 | Issues: 4 | Last Push: 43d ago | SLOW
2026-12-12 17:52:35,459 - INFO - Saved exports\frameworks.csv
```

### Exit Codes
- `0` — At least one repository fetched and report exported successfully
- `1` — No repositories succeeded or export failed
