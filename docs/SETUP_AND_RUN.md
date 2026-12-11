# Setup and run guide

## Requirements

- Python 3.11 or newer.
- Windows 10/11 for the commands below (adjust virtual-environment paths for other systems).
- MySQL Server and MySQL Workbench only when connecting to MySQL. Demo mode works without a database.
- Packages listed in the repository-root `requirements.txt`.

## Install dependencies

Run from the repository root:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Activation is optional. Use the virtual environment's Python executable in the commands below so the correct Streamlit installation is selected.

## Start the app

```powershell
Set-Location .\streamlit_app
..\.venv\Scripts\python.exe -m streamlit run .\streamlit_app.py
```

Open the local URL printed by Streamlit (usually `http://localhost:8501`). Leave the terminal open while using the app. Stop it with `Ctrl+C`.

## Demo data

Without MySQL credentials, the app creates reproducible synthetic pandas DataFrames and labels the source `DEMO` in the sidebar. This lets you explore the pages without a database. The records are not real business data and do not prove model performance on real customers.

## Connect to MySQL

1. Run the SQL scripts under `SQL/` in numerical order in MySQL Workbench: schema first, then data batches, then checks and analysis.
2. Copy `streamlit_app/.streamlit/secrets.toml.example` to `streamlit_app/.streamlit/secrets.toml`.
3. Fill in `host`, `port`, `username`, `password` and `database` under `[mysql]`.
4. Restart Streamlit and confirm the sidebar says `MYSQL`.
5. If it says `DEMO`, check that MySQL is running, the database/tables exist and the credentials are correct.

The app uses SELECT queries and falls back to demo data after a connection error. Never commit the real `secrets.toml`, database passwords or real customer records. Hosted apps should use the hosting platform's secret store.

## Train all models

Open a model page and click **Retrain and save model**, or train all four after configuring MySQL:

```powershell
# Run from the repository root
.\.venv\Scripts\python.exe .\streamlit_app\train_models.py
```

Joblib artifacts in `streamlit_app/artifacts/` are local caches, excluded from Git. Missing or stale artifacts are refit for the active source.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| `streamlit` is not recognized | Run `.\.venv\Scripts\python.exe -m streamlit ...` rather than a global command. |
| Sidebar says `DEMO` | Check the secrets filename, credentials, server status, database name and required tables; then restart. |
| Missing table or column | Run SQL scripts in order and compare names with `streamlit_app/data_access.py`. |
| Changes do not appear | Save files, refresh the browser, restart Streamlit and verify the intended repository copy. |
| Weak model output | Check data source, sample size, duplicate/conflicting labels, missing dates and the displayed baseline. |

See [Project workflow](PROJECT_WORKFLOW.md) and [Model metrics](MODEL_METRICS.md) for more detail.
