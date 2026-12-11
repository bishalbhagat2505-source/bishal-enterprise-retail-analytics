# Bishal Enterprise Retail Analytics

A portfolio project for analyzing a smartphone wholesale and retail business. It combines a MySQL data model and SQL analysis with a locally developed Streamlit dashboard and four machine learning examples.

> **Repository status:** The GitHub `main` branch currently contains the SQL project. The Python notebooks and Streamlit application are present in the local development checkout, but have not yet been added to this GitHub repository. The app run commands below apply to that local project until the app source is pushed.

## Project goals

- Track sales, revenue, products, customers, inventory and customer feedback.
- Explore operational questions with SQL and Python.
- Demonstrate forecasting, demand estimation, customer segmentation and feedback text classification.
- Present business summaries and model outputs in a beginner-friendly Streamlit app.

## Project workflow

```mermaid
flowchart LR
    A[MySQL schema and sample data] --> B[SQL quality checks and analysis]
    B --> C[Python data loading and exploration]
    C --> D[Streamlit dashboard]
    C --> E[Feature preparation]
    E --> F[Sales forecast]
    E --> G[Product demand]
    E --> H[Customer segments]
    E --> I[Feedback NLP]
    F --> J[Validation and baseline checks]
    G --> J
    H --> J
    I --> J
    J --> K[Business review]
```

The Streamlit app reads business tables from MySQL when credentials are configured. If credentials are absent or MySQL cannot be reached, it uses clearly labelled synthetic demo data. Model artifacts are saved locally with Joblib and separated by data source.

## Streamlit app sections

| Section | Business question | Model or method |
| --- | --- | --- |
| Dashboard | How are revenue, transactions, units, customers and feedback changing? | SQL data, pandas summaries and Streamlit charts |
| Sales forecast | What is a simple trend estimate for future monthly sales? | StandardScaler and linear regression over month order |
| Product demand | How many units might sell by month, category and price? | One-hot encoding and a random forest regressor |
| Customer segments | Which customers have similar purchase frequency, spend and recency? | StandardScaler and K-Means with three clusters |
| Feedback NLP | Does a comment resemble a negative, neutral or positive rating group? | Word and character TF-IDF with LinearSVC |

## Data and SQL

The database is named `smartphone_wholesale_retail_db`. The SQL scripts create the schema, load sample entities and transactions, run data quality checks, and provide analysis queries and business views.

Run the scripts in numerical order in MySQL Workbench:

1. `SQL/1-smartphone_wholesale_retail_schema.sql`
2. `SQL/2-master_data.sql`
3. `SQL/3-Product_data.sql`
4. `SQL/4-purchase_data.sql`
5. `SQL/5-inventory_data.sql`
6. `SQL/6-sales_data.sql`
7. `SQL/7-Payment_data.sql`
8. `SQL/8-repairs_feedback.sql`
9. `SQL/9-data_quality_checks.sql`
10. `SQL/10-data_analysis.sql`
11. `SQL/11-Business_views.sql`

The app reads the `sales`, `sale_items`, `products`, `customers`, `customer_feedback` and `inventory` tables with SELECT queries. Review each SQL script before running it against a database you care about.

## Run the Streamlit app locally

The app is currently in the local `streamlit_app/` folder. It uses the project virtual environment in the parent folder.

From PowerShell or the PyCharm Terminal:

```powershell
Set-Location .\streamlit_app
..\.venv\Scripts\python.exe -m streamlit run .\streamlit_app.py
```

Keep the terminal open while using the app. Open the local URL printed by Streamlit (usually `http://localhost:8501`). Stop the server with `Ctrl+C`.

### Connect MySQL

1. Copy `streamlit_app\.streamlit\secrets.toml.example` to `streamlit_app\.streamlit\secrets.toml`.
2. Enter your host, port, database, username and password in the `[mysql]` section.
3. Restart Streamlit. Check the sidebar data source: `MYSQL` means the connection worked; `DEMO` means credentials are missing or the connection failed.
4. Keep the real `secrets.toml` private. Never commit passwords or real customer data.

To train all four models from MySQL after configuring secrets, run this from the project root:

```powershell
..\.venv\Scripts\python.exe .\streamlit_app\train_models.py
```

You can also open a model section and choose **Retrain and save model** after the selected source data changes.

## Models and evaluation

The values below were reproduced using the generated demo data. They are examples for understanding the evaluation code, not claims about real business performance.

| Model | Evaluation | Demo result | How to read it |
| --- | --- | --- | --- |
| Sales forecast | Six-month walk-forward MAE versus previous-month baseline | MAE about 944,841 versus baseline 1,663,683 revenue units | Lower MAE is better; this single synthetic year favored the linear trend. |
| Product demand | Hold out months 10-12; compare MAE with training-mean baseline | MAE 7.90 units versus baseline 8.14; R-squared -0.06 | The gain is small and negative R-squared signals weak fit on the held-out period. |
| Customer segments | Silhouette score | 0.37 | Describes cluster separation; it is not classification accuracy. Review segment profiles too. |
| Feedback NLP | Five-fold stratified cross-validation on distinct comments | 49 unique comments; accuracy 59%; macro F1 0.54 | Modest demo performance only. More varied, human-reviewed comments are needed. |

### What the metrics mean

- **Accuracy** is the fraction of all classification predictions that are correct. It can hide poor performance on a small class.
- **Precision** asks: among comments predicted as a class, how many truly belong to it? Low precision means false alarms.
- **Recall** asks: among comments truly in a class, how many did the model find? Low recall means misses.
- **Macro F1** computes F1 separately for each class and averages the class scores equally. It is useful when class counts are uneven.
- **Confusion matrix** puts actual labels in rows and predicted labels in columns. Diagonal cells are correct; off-diagonal cells show which classes are being confused. It helps explain errors hidden by one score and supports per-class precision and recall. The app currently reports accuracy and macro F1, but does not render the matrix.
- **MAE** is the average absolute prediction error in the target's original units. For demand, 7.90 means an average miss of about 7.9 units per product-month on that holdout.
- **R-squared** compares the model with predicting the evaluation-set mean. A negative value means the model did worse than that reference on the evaluated data.
- **Silhouette** compares within-cluster distance with distance to the nearest other cluster. Values closer to 1 generally indicate better separation; it is not a measure of business usefulness.

### Feedback data correction

The original synthetic SQL feedback batch assigned comment wording and rating from separate row-number patterns. Some positive comments could therefore have low ratings and some negative comments high ratings, which taught the NLP model contradictory labels. The current local app corrects twelve known seeded phrases in memory, removes exact duplicate comments before cross-validation, drops identical text with conflicting labels, and uses a corrected generator for future seed data. Ratings remain an imperfect proxy for sentiment; human-reviewed labels are preferable for a real customer-facing classifier.

## Strengths and limitations

### Strengths

- Connects relational database work, Python analysis, machine learning and an interactive dashboard.
- Includes a demo fallback so the UI can be explored without an active MySQL connection.
- Uses scikit-learn pipelines to keep preprocessing with model estimators.
- Separates saved model artifacts for demo and MySQL data.
- Includes validation summaries and simple baseline comparisons.
- Keeps database access read-only in the app.

### Limitations

- Demo records and comments are synthetic and do not represent real customer behavior.
- The demo NLP set has only 49 distinct comments and modest validation performance. Sarcasm, mixed comments, spelling variation and rating-text disagreement remain difficult.
- A year of sales history is not enough to establish robust seasonality or long-term forecasting accuracy.
- Product demand holdout results are weak. The model omits stockouts, promotions, product identity and other business drivers.
- K-Means cluster IDs are arbitrary. Three clusters is a chosen setting and should be checked for stability and usefulness.
- Always verify whether the app is showing `MYSQL` or `DEMO` before interpreting its outputs.
- Before hosting real data, configure access controls, secure database connectivity and deployment secrets.

## Repository structure

The GitHub `main` branch currently contains:

```text
bishal-enterprise-retail-analytics/
├── README.md
└── SQL/
    ├── 1-smartphone_wholesale_retail_schema.sql
    ├── 2-master_data.sql
    ├── 3-Product_data.sql
    ├── 4-purchase_data.sql
    ├── 5-inventory_data.sql
    ├── 6-sales_data.sql
    ├── 7-Payment_data.sql
    ├── 8-repairs_feedback.sql
    ├── 9-data_quality_checks.sql
    ├── 10-data_analysis.sql
    ├── 11-Business_views.sql
    ├── smartphone_wholesale_ERD.pdf
    └── smartphone_wholesale_retail_db.png
```

The local development project also includes `Python/Notebooks/` and `streamlit_app/` with the application, model code and dependency list. Those folders have not yet been pushed to GitHub `main`.

## Interview talking points

A concise project summary:

> I built a business analytics project for a smartphone wholesale and retail dataset. It combines MySQL and SQL analysis with a Streamlit dashboard and four ML examples: sales forecasting, demand regression, customer segmentation and rating-based feedback classification. I added validation and baseline comparisons and found that the original synthetic feedback data mismatched some comments and ratings. The current demo scores are modest, so I would collect more representative, human-reviewed data before using the models for business decisions.

Likely follow-up questions:

1. **Why use macro F1 as well as accuracy?** Accuracy is an overall score; macro F1 gives each sentiment class equal weight and can expose weak minority-class performance.
2. **Why use a confusion matrix?** It shows the exact actual-versus-predicted class mistakes and helps identify whether, for example, neutral feedback is often classified as positive.
3. **Why use time-aware validation for sales?** A forecast must predict future periods. Randomly mixing months can leak future information into training.
4. **Why standardize before K-Means?** K-Means uses distances, and spend values are much larger numerically than counts or recency.
5. **What would improve the NLP model?** Collect varied comments, use human-reviewed labels, keep duplicates grouped, reserve an untouched test set, inspect a confusion matrix and analyze misclassified examples.
6. **What does negative R-squared mean?** On that holdout, the model's squared error was worse than predicting the evaluation-set mean.
7. **What would you improve in demand forecasting?** Add multiple years, product-level features, stock availability and promotions, then compare with seasonal and product baselines over several time-based holdouts.
8. **What is the most important project limitation?** The current metrics come from synthetic data; they do not establish performance on real customers or future sales.

## Technology

MySQL, SQL, Python, pandas, NumPy, scikit-learn, Joblib and Streamlit.

## Project note

This is a learning and portfolio project. Synthetic data and model predictions should not be treated as actual customer or business records or used as the sole basis for operational decisions.


