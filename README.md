# AMOS AXER · Workflow Intelligence

A local-first personal workflow analysis and automation planning dashboard. Track recurring work, estimate where time may be recovered, design reviewable workflow plans, and record measured automation outcomes. This application uses Flask, SQLite, HTML/CSS/JavaScript, and Chart.js.

> **Estimates are not measurements.** Task time and opportunity scores are estimates based on the inputs you provide. Actual time saved appears only after you enter measured savings in an automation record or time log. Example starter tasks are marked **DEMO** and can be edited or deleted.

## What it does

- **Dashboard:** task inventory, estimated weekly time at stake, estimated automation potential, measured savings, opportunity ranking, and charts populated from your local database.
- **Task inventory:** add, edit, search, filter, and remove tasks; track category, frequency, duration, frustration, difficulty, monthly cost, reliability needs, and expected maintenance.
- **Opportunity analysis:** recommend **AUTOMATE**, **SIMPLIFY**, **DELEGATE**, or **ELIMINATE**, with a score and rationale. Customize factor weights in Settings. Weights are normalized before scoring.
- **Workflow studio:** save structured plans from 14 editable blueprints or create a custom plan. Plans specify purpose, trigger, inputs, steps, tools, outputs, human approval, error handling, difficulty, and estimated weekly savings.
- **Automation tracker:** record implementation status, date, maintenance, errors, estimated savings, and actual savings.
- **Reports:** see estimates separately from recorded outcomes, log time spent or saved, and export a CSV report.
- **Local preferences:** add or remove task categories and use the light/dark theme toggle.

Workflow blueprints are plans only; saving one does not run code, access files, call external services, or publish anything. Integrations such as calendars, GitHub checks, email, OCR, and AI tools require their own tools, credentials, and explicit configuration. No paid API or external service is required to run the core app. Chart.js is used when its public CDN is available; local canvas charts render from the same database data when it is offline. Typography falls back to system fonts.

## Time and scoring model

Weekly task estimates use:

| Frequency | Occurrences per week |
| --- | ---: |
| Daily | 7 |
| Weekly | 1 |
| Monthly | 12 / 52 |
| Occasional | 0.25 (roughly once per month) |

Potential recovery uses 70% of a task's estimated weekly time for tasks recommended for automation. The dashboard's “time at stake” is an estimate weighted by the frustration rating, not a time log. The analyzer weighs weekly time, frustration, ease, monthly cost, reliability flexibility, and maintenance. Automation is ruled out when expected weekly benefit does not cover the modeled maintenance plus setup amortized over 12 weeks. Setup is approximated from difficulty, so treat the score and recommendation as decision support rather than a guarantee.

Estimated savings are weekly for active automation records only; the monthly estimate is weekly × 52 / 12. Actual savings are the sum of actual-savings values and saved-time logs; maintenance is the sum of maintenance values entered on automation records. Net measured savings = actual saved − recorded maintenance. Avoid entering the same measurement in both places if you do not want it counted twice. Log dates power the weekly activity chart.

## Requirements

- Python 3.10 or later (Python 3.12 recommended)
- pip and Python's built-in `venv`
- A modern browser

SQLite is included with Python. The app binds to `127.0.0.1` and does not expose a network listener to other devices.

## Fedora Linux installation

From a terminal:

```bash
sudo dnf install python3 python3-pip
git clone https://github.com/amosaxer/Amos-Workflow-Intelligence.git
cd Amos-Workflow-Intelligence
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m flask --app app init-db
python app.py
```

Open <http://127.0.0.1:5000> in your browser. The database is initialized automatically on first startup; `flask --app app init-db` is included when you want to initialize it explicitly.

**Simple Fedora startup:** after cloning, run `chmod +x run.sh` once, then `./run.sh`. It creates `.venv` if needed, installs the listed dependencies, and starts the app.

## Windows 11 installation

In PowerShell:

```powershell
py -3 --version
git clone https://github.com/amosaxer/Amos-Workflow-Intelligence.git
cd Amos-Workflow-Intelligence
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m flask --app app init-db
python app.py
```

If PowerShell prevents environment activation, either use `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` and `.\.venv\Scripts\python.exe app.py`, or run `run.bat` from Command Prompt. Open <http://127.0.0.1:5000>.

## Tests

Run the standard-library test suite from the project directory (with Flask installed):

```bash
python -m unittest discover -s tests -v
```

Tests use temporary SQLite databases and do not change your personal records.

## Data, safety, and privacy

- By default, data is stored in `database/amos_workflow.sqlite3`. Set `DATABASE_PATH` to choose another file before starting.
- The database is excluded from Git. Back it up by stopping the app and copying the database file.
- Starter categories and one task are labelled as demo data; the task is editable or removable. No historical performance metrics or active automations are fabricated.
- Mutating forms use a session CSRF token; database access is parameterized; input bounds and allowed values are validated.
- Destructive actions ask for browser confirmation. Deleting a task also removes its derived opportunity record. Categories with tasks cannot be deleted.
- The workflow designer never runs generated or user-entered commands. File cleanup and backup templates are safety-reviewed plans only; they do not manipulate files.
- The default Flask secret is generated locally when `SECRET_KEY` is not set. For a stable local session key, set a private `SECRET_KEY` environment variable; do not commit it.

## Troubleshooting

- **`python` not found:** Fedora: use `python3`; Windows: use `py -3` or the virtual environment's Python executable.
- **`ModuleNotFoundError: flask`:** activate `.venv`, then run `python -m pip install -r requirements.txt`.
- **Port 5000 already in use:** close the other local service or change the `port=5000` value in the final `app.run(...)` line of `app.py`.
- **Chart.js does not load offline:** the dashboard uses its local canvas chart fallback with the same actual database values. No chart data is fabricated; system fonts are used locally.
- **Database permission or path error:** verify that the user can write to the directory containing `database/amos_workflow.sqlite3`, or set `DATABASE_PATH` to a writable location.
- **Form token error:** reload the page to receive a fresh session token.

## Project layout

```text
app.py                  Flask app factory, security headers, CLI
config.py               Local configuration
database/               SQLite schema, initialization, demo seed
engine/                 Time and recommendation calculations
routes/                 Dashboard, tasks, workflows, automations, reports, settings
templates/              Responsive server-rendered pages
static/css/              Product UI and responsive theme
static/js/               Search, theme, confirmation, and charts
tests/                  Calculation, route, persistence, and report tests
run.sh / run.bat         Local startup helpers
```
