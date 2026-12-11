# Project workflow

This guide explains how the data, notebooks, models and Streamlit pages fit together.

## 1. Database layer

The MySQL database is named `smartphone_wholesale_retail_db`. SQL scripts create the schema, add master and transaction data, check data quality and provide business analysis queries/views.

| Table | Use in the app |
| --- | --- |
| `sales` | Sale date, customer and net/total amount. Dashboard totals and monthly revenue. |
| `sale_items` | Product, quantity, unit price and subtotal. Units and product demand. |
| `products` | Product name, category and selling price. Product picker and model features. |
| `customers` | Customer type and city; joined to sales for customer features. |
| `customer_feedback` | Rating, text and date. Average rating and NLP training. |
| `inventory` | Current stock available for business analysis. |

The Streamlit data layer uses SELECT queries only. It converts dates to pandas datetime values, opens a connection to read tables, and disposes the database engine afterward.

## 2. Startup and data source

1. Start the app using the project's virtual environment and `streamlit run`.
2. `app_config.py` reads optional Streamlit secrets.
3. `data_access.py` loads MySQL data if a password is present. If no password is configured, or a connection fails, it returns demo data from `demo_data.py`.
4. The sidebar shows `MYSQL` or `DEMO`; check it before interpreting any result.
5. The `st.cache_data` loader has a ten-minute TTL. Restart or wait for expiry to load changed records.

## 3. Streamlit pages

`streamlit_app/streamlit_app.py` is the entry point. It shows a sidebar with five sections. Streamlit reruns the script after widget changes.

- **Dashboard:** filters sales by date, calculates revenue, transactions, average order value, units, active customers and average rating, then displays monthly revenue and top products. Power BI embedding is optional.
- **Sales forecast:** selects a forecast horizon, plots history and displays future revenue estimates.
- **Product demand:** selects a product, month and price, then passes the selected features to the fitted demand model.
- **Customer segments:** shows cluster sizes and profile averages for frequency, spend and recency.
- **Feedback NLP:** accepts a comment and displays a predicted rating group.

## 4. Model fitting and artifacts

`streamlit_app/modeling.py` defines features, estimators and evaluation routines. `get_model()` loads a saved artifact only when the source matches and the artifact includes current evaluation metadata; otherwise it refits. Demo and MySQL artifacts use separate file names. The retrain button forces a new fit. `train_models.py` batch-trains all four models from configured MySQL data.

Artifacts are local Joblib caches, not source data. They are excluded from Git and can be recreated.

## 5. Model data flow

### Sales forecast

Sum `sales.net_amount` by calendar month. Use month order as the sole feature, standardize it and fit linear regression. Predict 1-6 future months. A walk-forward evaluation fits on earlier months and predicts later ones, comparing MAE with a previous-month baseline.

### Product demand

Join sale items to sales dates, keep the latest year, sum quantity by product and month, create a full 12-month product calendar, and fill absent combinations with zero. The random forest uses month number, product category and selling price. The final three months are held out and compared with a training-mean baseline.

### Customer segments

Aggregate distinct transaction count, total net spending and days since last purchase. Fill missing counts/spending with zero and assign a large recency to never-purchased customers. Standardize the three features and apply K-Means with three clusters. Cluster numbers are arbitrary IDs; review group profiles.

### Feedback NLP

Map ratings 1-2 to negative, 3 to neutral, and 4-5 to positive. The original feedback seed assigned ratings and canned wording from independent counters, creating contradictions. The app corrects twelve known seed phrases in memory, drops exact text conflicts, removes duplicate comments before cross-validation, joins word and character TF-IDF features and fits LinearSVC with balanced class weights. Ratings are still an imperfect proxy for sentiment. See [Model metrics](MODEL_METRICS.md).

## 6. SQL and notebook order

Run SQL scripts numerically: schema, master data, products, purchases, inventory, sales, payments, repairs/feedback, quality checks, analysis, and business views. The notebooks build on this data in order:

1. `Python/Notebooks/01_SQL_Connection.ipynb`
2. `Python/Notebooks/02_Exploratory_Data_Analysis.ipynb`
3. `Python/Notebooks/03_Machine_Learning.ipynb`

Review notebook outputs and configure MySQL credentials locally before running database cells.
