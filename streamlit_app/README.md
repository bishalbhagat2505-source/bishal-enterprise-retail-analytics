# Streamlit application

The parent [README](../README.md) describes the full Bishal Enterprise Retail Analytics project.

## Run locally

Create the repository-root `.venv` and install the root `requirements.txt`, then run:

```powershell
Set-Location .\streamlit_app
..\.venv\Scripts\python.exe -m streamlit run .\streamlit_app.py
```

For MySQL setup and troubleshooting, see [docs/SETUP_AND_RUN.md](../docs/SETUP_AND_RUN.md). For workflow and model interpretation, see [docs/PROJECT_WORKFLOW.md](../docs/PROJECT_WORKFLOW.md) and [docs/MODEL_METRICS.md](../docs/MODEL_METRICS.md).

Feedback NLP uses word/character TF-IDF features with LinearSVC. Its score on synthetic demo comments is modest and is not a production performance claim.
