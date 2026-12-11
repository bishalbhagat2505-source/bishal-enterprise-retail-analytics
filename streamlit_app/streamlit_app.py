"""Simple Streamlit app for Bishal Enterprise."""

import numpy as np
import pandas as pd
import streamlit as st

from app_config import secret_section
from data_access import load_business_data
from modeling import get_model, retrain_model


st.set_page_config(page_title="Bishal Enterprise", page_icon="🏪", layout="wide")
st.title("Bishal Enterprise")
st.caption("Business dashboard and four beginner-friendly machine learning examples")


@st.cache_data(ttl=600)
def get_data(mysql_settings):
    """Load MySQL data, or the clearly labelled demo data when unavailable."""
    return load_business_data(mysql_settings)


mysql_settings = secret_section("mysql")
data, data_source, data_warning = get_data(mysql_settings or None)

with st.sidebar:
    st.header("Sections")
    section = st.radio(
        "Choose a section",
        ["Dashboard", "Sales forecast", "Product demand", "Customer segments", "Feedback NLP"],
    )
    st.caption(f"Data source: {data_source.upper()}")
    if data_warning:
        st.warning(
            f"MySQL connection failed ({data_warning}). The app is showing demo data. "
            "Check that MySQL is running, the database exists, and your credentials are correct."
        )
    elif data_source == "demo":
        st.info(
            "Demo data is shown because MySQL credentials were not found. "
            "Copy .streamlit/secrets.toml.example to .streamlit/secrets.toml, "
            "add your password, then restart the app."
        )


def get_page_model(name):
    """Load a saved model or fit it once from the data shown in this app."""
    if st.button("Retrain and save model", key=f"retrain_{name}"):
        artifact = retrain_model(name, data, data_source)
        st.success("Model retrained and saved with joblib.")
        return artifact
    return get_model(name, data, data_source)


if section == "Dashboard":
    st.header("Business dashboard")
    st.caption("Important business measures, sales trends and optional Power BI reports.")

    sales = data["sales"].copy()
    sales["sale_date"] = pd.to_datetime(sales["sale_date"], errors="coerce")
    if sales.empty or sales["sale_date"].notna().sum() == 0:
        st.warning("No dated sales are available.")
    else:
        first_date = sales["sale_date"].min().date()
        last_date = sales["sale_date"].max().date()
        chosen_dates = st.date_input("Sales date range", value=(first_date, last_date))
        if isinstance(chosen_dates, tuple) and len(chosen_dates) == 2:
            start_date, end_date = chosen_dates
        else:
            start_date = end_date = chosen_dates

        filtered = sales[
            sales["sale_date"].dt.date.between(start_date, end_date)
        ]
        if filtered.empty:
            st.warning("No sales are available for this date range.")
        else:
            items = data["sale_items"].merge(filtered[["sale_id"]], on="sale_id", how="inner")
            feedback = data["feedback"].copy()
            if "feedback_date" in feedback:
                feedback["feedback_date"] = pd.to_datetime(feedback["feedback_date"], errors="coerce")
                feedback = feedback[feedback["feedback_date"].dt.date.between(start_date, end_date)]
            ratings = pd.to_numeric(feedback["rating"], errors="coerce")

            revenue = float(filtered["net_amount"].sum())
            transactions = int(filtered["sale_id"].nunique())
            average_order = revenue / transactions if transactions else 0
            units = int(items["quantity"].sum())
            active_customers = int(filtered["customer_id"].nunique())
            average_rating = float(ratings.mean()) if ratings.notna().any() else 0

            row_one = st.columns(3)
            row_one[0].metric("Net revenue", f"{revenue:,.0f}")
            row_one[1].metric("Transactions", f"{transactions:,}")
            row_one[2].metric("Average order value", f"{average_order:,.0f}")
            row_two = st.columns(3)
            row_two[0].metric("Units sold", f"{units:,}")
            row_two[1].metric("Active customers", f"{active_customers:,}")
            row_two[2].metric("Average feedback rating", f"{average_rating:.2f} / 5")

            monthly = filtered.assign(
                month=filtered["sale_date"].dt.to_period("M").dt.to_timestamp()
            ).groupby("month", as_index=False)["net_amount"].sum()
            monthly = monthly.rename(columns={"net_amount": "revenue"})
            product_sales = items.groupby("product_id", as_index=False)["quantity"].sum()
            top_products = product_sales.merge(
                data["products"][["product_id", "product_name"]], on="product_id", how="left"
            ).sort_values("quantity", ascending=False).head(8)

            left, right = st.columns(2)
            with left:
                st.subheader("Monthly revenue")
                st.line_chart(monthly, x="month", y="revenue", alt="Monthly net revenue trend")
            with right:
                st.subheader("Top products by units")
                st.bar_chart(top_products, x="product_name", y="quantity", alt="Top products by units sold")

    st.subheader("Power BI reports")
    reports = secret_section("powerbi").get("reports", [])
    if reports:
        report_names = [report["title"] for report in reports]
        selected_name = st.selectbox("Choose a report", report_names)
        selected_report = next(report for report in reports if report["title"] == selected_name)
        report_url = str(selected_report.get("url", ""))
        if report_url.startswith("https://app.powerbi.com/"):
            st.iframe(report_url, height=650, alt=f"Power BI report: {selected_name}")
        else:
            st.info("Add an authorized Power BI report URL in .streamlit/secrets.toml.")
    else:
        st.info("Add an authorized Power BI report URL in .streamlit/secrets.toml to show a report here.")


elif section == "Sales forecast":
    st.header("Sales forecast")
    st.caption("Linear regression uses the order of monthly revenue to make a short forecast.")
    artifact = get_page_model("sales_forecast")
    history = artifact["history"]
    evaluation = artifact.get("evaluation", {})
    if evaluation.get("backtest_months"):
        st.caption(
            f"Walk-forward check on {evaluation['backtest_months']} historical months: "
            f"mean absolute error {evaluation['mae']:,.0f}; "
            f"previous-month baseline {evaluation['naive_mae']:,.0f}."
        )
    months_ahead = st.number_input("Months ahead", min_value=1, max_value=6, value=3)
    next_months = np.arange(
        artifact["month_count"] + 1,
        artifact["month_count"] + months_ahead + 1,
    ).reshape(-1, 1)
    forecast = pd.DataFrame({
        "month": [history["month"].max() + pd.offsets.MonthBegin(i) for i in range(1, months_ahead + 1)],
        "predicted_revenue": artifact["model"].predict(next_months),
    })
    st.line_chart(history.set_index("month")["net_amount"], alt="Monthly revenue history")
    st.dataframe(forecast, hide_index=True, alt="Forecasted monthly revenue")
    st.caption("This simple model does not learn seasonal patterns or business events.")


elif section == "Product demand":
    st.header("Product demand")
    st.caption("Random forest estimates monthly units from product category, month and price.")
    artifact = get_page_model("product_demand")
    evaluation = artifact.get("evaluation", {})
    if evaluation.get("holdout_months"):
        st.caption(
            f"Held out months 10–12: mean absolute error {evaluation['mae']:.1f} units "
            f"versus {evaluation['baseline_mae']:.1f} for a training-mean baseline "
            f"(R² {evaluation['r2']:.2f})."
        )
    products = data["products"].sort_values("product_name")
    selected_name = st.selectbox("Product", products["product_name"].tolist())
    product = products.loc[products["product_name"] == selected_name].iloc[0]
    month = st.selectbox(
        "Month", list(range(1, 13)),
        format_func=lambda value: pd.Timestamp(2025, value, 1).strftime("%B"),
    )
    price = st.number_input("Selling price", min_value=0.0, value=float(product["selling_price"]), step=100.0)
    features = pd.DataFrame({
        "month_number": [month], "category": [product["category"]], "selling_price": [price]
    })
    estimate = max(0.0, float(artifact["model"].predict(features)[0]))
    st.metric("Estimated units for the month", f"{estimate:.1f}")
    st.caption("The model uses the latest data year; promotions and stockouts are not included.")


elif section == "Customer segments":
    st.header("Customer segments")
    st.caption("K-Means groups customers using purchase frequency, spending and recency.")
    artifact = get_page_model("customer_segments")
    customers = artifact["customers"]
    profiles = customers.groupby("segment", as_index=False).agg(
        customers=("customer_id", "count"),
        average_transactions=("frequency", "mean"),
        average_spend=("spending", "mean"),
        average_recency_days=("recency_days", "mean"),
    )
    if artifact.get("evaluation", {}).get("silhouette") is not None:
        st.caption(f"Clustering silhouette score: {artifact['evaluation']['silhouette']:.2f} (higher is more separated; this is not classification accuracy).")
    st.dataframe(profiles.round(1), hide_index=True, alt="Customer segment profiles")
    st.bar_chart(profiles, x="segment", y="customers", alt="Customers in each segment")
    st.caption("Segment numbers are labels. Review each group before giving it a business name.")


elif section == "Feedback NLP":
    st.header("Feedback NLP")
    st.caption("Word and character TF-IDF features with a linear SVM predict a rating-based sentiment group.")
    artifact = get_page_model("feedback_nlp")
    evaluation = artifact.get("evaluation", {})
    if evaluation.get("cv_folds"):
        st.info(
            f"Validation on {evaluation['unique_comments']} distinct comments, "
            f"{evaluation['cv_folds']}-fold stratified cross-validation: "
            f"accuracy {evaluation['cv_accuracy']:.0%}, macro F1 {evaluation['cv_macro_f1']:.0%}. "
            "Repeated identical comments are held out together by deduplicating before validation."
        )
    else:
        st.warning("There are too few examples in at least one class for cross-validation. Add more varied, correctly rated feedback.")
    comment = st.text_area("Customer comment", placeholder="Type a short review...")
    if st.button("Classify comment", type="primary"):
        if comment.strip():
            label = artifact["model"].predict([comment.strip()])[0]
            st.metric("Predicted rating group", str(label).title())
        else:
            st.warning("Enter a comment first.")
    st.caption("Training labels come from ratings: 1–2 negative, 3 neutral and 4–5 positive. Validation scores describe this dataset only; varied real comments are needed to estimate performance on new customer language.")
