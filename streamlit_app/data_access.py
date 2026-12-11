"""Read business tables used by the dashboard and model pages."""

import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

from demo_data import load_demo_data


def load_mysql_data(settings: dict) -> dict[str, pd.DataFrame]:
    """Load required tables from MySQL without changing the database."""
    url = URL.create(
        "mysql+mysqlconnector",
        username=settings["username"],
        password=settings["password"],
        host=settings.get("host", "localhost"),
        port=int(settings.get("port", 3306)),
        database=settings.get("database", "smartphone_wholesale_retail_db"),
    )
    engine = create_engine(url, pool_pre_ping=True)
    queries = {
        "sales": "SELECT sale_id, customer_id, sale_date, net_amount, total_amount FROM sales",
        "sale_items": "SELECT sale_id, product_id, quantity, unit_price, subtotal FROM sale_items",
        "products": "SELECT product_id, product_name, category, selling_price, brand_id FROM products",
        "customers": "SELECT customer_id, customer_type, city FROM customers",
        "feedback": "SELECT rating, feedback_text, feedback_date FROM customer_feedback",
        "inventory": "SELECT product_id, current_stock FROM inventory",
    }
    try:
        with engine.connect() as connection:
            data = {name: pd.read_sql(query, connection) for name, query in queries.items()}
    finally:
        engine.dispose()

    data["sales"]["sale_date"] = pd.to_datetime(data["sales"]["sale_date"], errors="coerce")
    data["feedback"]["feedback_date"] = pd.to_datetime(
        data["feedback"]["feedback_date"], errors="coerce"
    )
    return data


def load_business_data(mysql_settings: dict | None) -> tuple[dict[str, pd.DataFrame], str, str | None]:
    """Use MySQL when credentials are configured; otherwise label demo data clearly."""
    if not mysql_settings or not mysql_settings.get("password"):
        return load_demo_data(), "demo", None
    try:
        return load_mysql_data(dict(mysql_settings)), "mysql", None
    except Exception as exc:
        # Do not show the connection string or password in the user interface.
        return load_demo_data(), "demo", f"MySQL could not be reached ({type(exc).__name__})."
