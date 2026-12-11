# Bishal Enterprise Retail Analytics

An end-to-end portfolio project for a smartphone wholesale and retail business. This repository combines the MySQL schema and SQL analysis, Python notebooks, a Streamlit dashboard, four machine learning examples, and guides for setup, evaluation, workflow and interview preparation.

> **Data note:** Included records and demo comments are synthetic learning data. The model scores below describe this sample only and do not establish performance on real customers or future sales.

## Project at a glance

- **SQL:** relational schema, sample master and transaction data, quality checks, analysis queries and business views.
- **Python notebooks:** SQL connection, exploratory analysis and machine learning walkthroughs.
- **Streamlit:** business dashboard with sales forecast, demand estimation, customer segmentation and feedback NLP pages.
- **Documentation:** setup/run guide, workflow explanation, metric reference and interview questions with sample answers.

Notebook outputs are cleared in the committed copies. Run the notebooks in your own environment to regenerate results.

## Workflow

```mermaid
flowchart LR
    A[MySQL schema and seed data] --> B[SQL quality checks and analysis]
    B --> C[Python notebooks and data loading]
    C --> D[Streamlit dashboard]
    C --> E[Feature pipelines]
    E --> F[Sales forecast]
    E --> G[Product demand]
    E --> H[Customer segments]
    E --> I[Feedback NLP]
    F --> J[Validation and baseline checks]
    G --> J
    H --> J
    I --> J
    J --> K[Review with business context]
```

## Repository layout

```text
.
├── README.md
├── requirements.txt
├── .gitignore
├── SQL/                         # Schema, seed data, checks and business analysis
├── Python/Notebooks/            # SQL connection, EDA and ML notebooks
├── streamlit_app/               # Streamlit UI, data access and model pipelines
│   ├── .streamlit/              # Safe config and secrets template
│   ├── artifacts/               # Local model caches; Joblib files are ignored by Git
│   └── requirements.txt
└── docs/
    ├── SETUP_AND_RUN.md
    ├── PROJECT_WORKFLOW.md
    ├── MODEL_METRICS.md
    ├── INTERVIEW_PREP.md
    └── guides/                  # Existing EDA and ML PDF references
```

## Quick start

### Install

Use Python 3.11 or newer. From the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Run Streamlit

```powershell
Set-Location .\streamlit_app
..\.venv\Scripts\python.exe -m streamlit run .\streamlit_app.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`. Leave the terminal open while using the app; stop the server with `Ctrl+C`. See [Setup and run](docs/SETUP_AND_RUN.md) for MySQL setup and troubleshooting.

Without database credentials, the app loads reproducible demo data and labels the source `DEMO`. To use MySQL, copy `streamlit_app/.streamlit/secrets.toml.example` to `streamlit_app/.streamlit/secrets.toml`, set the connection details and restart. Keep the real secrets file and all real customer data out of Git.

## App pages and models

| Page | Purpose | Method |
| --- | --- | --- |
| Dashboard | Revenue, transactions, average order value, units, active customers, rating summary, monthly trend and top products | Pandas summaries and Streamlit charts |
| Sales forecast | Estimate the next 1-6 monthly revenue values | StandardScaler and linear regression on month order |
| Product demand | Estimate product-month units from month, category and price | One-hot preprocessing and random forest regression |
| Customer segments | Group customers by frequency, spending and recency | StandardScaler and K-Means (3 clusters) |
| Feedback NLP | Predict negative, neutral or positive rating group from text | Word and character TF-IDF with LinearSVC |

## Evaluation snapshot

All values are from the generated demo data, for learning and code review only.

| Model | Validation | Demo result | Interpretation |
| --- | --- | --- | --- |
| Sales forecast | Six-month walk-forward MAE vs previous-month baseline | 944,841 vs 1,663,683 revenue units | Trend beat this baseline on one synthetic year only. |
| Product demand | Months 10-12 held out | MAE 7.90 vs 8.14 baseline; R-squared -0.06 | Small MAE gain; held-out fit is weak. |
| Customer segments | Silhouette | 0.37 | Cluster separation, not accuracy or business value. |
| Feedback NLP | Five-fold stratified CV on distinct comments | 49 comments; accuracy 59%; macro F1 0.54 | Modest performance on a small synthetic text set. |

Read [model metrics and limitations](docs/MODEL_METRICS.md) for formulas, interpretation and a confusion matrix example. The app reports NLP accuracy and macro F1 but does not currently render a confusion matrix.

## Feedback data correction

The original SQL seed assigned comment wording and rating with separate counters, which created contradictory training labels. The current app remaps twelve known seed phrases in memory, removes repeated exact comments before cross-validation, drops identical text with conflicting labels, and the updated SQL generator pairs future generated text with the rating group. Ratings remain an imperfect proxy for sentiment; human-reviewed labels are preferable for real customer feedback.

## Strengths and limitations

**Strengths:** end-to-end SQL-to-app workflow; demo fallback; scikit-learn pipelines; source-specific saved model caches; basic validation and baselines; read-only database queries.

**Limitations:** synthetic data; one year of sales; weak demand holdout; a chosen K-Means cluster count; and only 49 distinct NLP demo comments with modest scores. Check the `MYSQL`/`DEMO` sidebar source before interpreting outputs. Review privacy, secrets, database network access and user controls before hosting real customer data.

## More documentation

- [Setup and run](docs/SETUP_AND_RUN.md)
- [Project workflow](docs/PROJECT_WORKFLOW.md)
- [Model metrics and limitations](docs/MODEL_METRICS.md)
- [Interview questions and sample answers](docs/INTERVIEW_PREP.md)
- [EDA guide PDF](docs/guides/Bishal_Enterprise_EDA_Guide.pdf)
- [Machine learning guide PDF](docs/guides/Bishal_Enterprise_Machine_Learning_Guide.pdf)
