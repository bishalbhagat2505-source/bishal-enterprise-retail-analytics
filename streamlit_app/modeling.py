"""Plain model-building functions shared by the app and batch trainer."""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, mean_absolute_error, r2_score, silhouette_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import LinearSVC


ARTIFACT_DIR = Path(__file__).parent / "artifacts"
FEEDBACK_MODEL_VERSION = 3


def monthly_sales(data: dict[str, pd.DataFrame]) -> pd.DataFrame:
    sales = data["sales"].dropna(subset=["sale_date"]).copy()
    sales["month"] = pd.to_datetime(sales["sale_date"]).dt.to_period("M").dt.to_timestamp()
    return sales.groupby("month", as_index=False)["net_amount"].sum().sort_values("month")


def fit_sales_forecast(data: dict[str, pd.DataFrame]) -> dict:
    history = monthly_sales(data)
    if len(history) < 2:
        raise ValueError("At least two months of sales are needed for the forecast model.")
    x = np.arange(1, len(history) + 1).reshape(-1, 1)
    model = make_pipeline(StandardScaler(), LinearRegression())
    model.fit(x, history["net_amount"])
    evaluation = {"backtest_months": 0}
    if len(history) >= 8:
        actual, predicted, naive = [], [], []
        for index in range(6, len(history)):
            backtest = make_pipeline(StandardScaler(), LinearRegression())
            backtest.fit(np.arange(index).reshape(-1, 1), history["net_amount"].iloc[:index])
            predicted.append(float(backtest.predict([[index]])[0]))
            actual.append(float(history["net_amount"].iloc[index]))
            naive.append(float(history["net_amount"].iloc[index - 1]))
        evaluation = {"backtest_months": len(actual),
                      "mae": float(mean_absolute_error(actual, predicted)),
                      "naive_mae": float(mean_absolute_error(actual, naive))}
    return {"model": model, "history": history, "month_count": len(history), "evaluation": evaluation}


def product_demand_table(data: dict[str, pd.DataFrame]) -> pd.DataFrame:
    sales = data["sales"].dropna(subset=["sale_date"])[["sale_id", "sale_date"]].copy()
    sales["sale_date"] = pd.to_datetime(sales["sale_date"])
    latest_year = int(sales["sale_date"].dt.year.max())
    item_sales = data["sale_items"].merge(sales, on="sale_id", how="inner")
    item_sales = item_sales[item_sales["sale_date"].dt.year == latest_year].copy()
    item_sales["month_number"] = item_sales["sale_date"].dt.month
    monthly = item_sales.groupby(["product_id", "month_number"], as_index=False)["quantity"].sum()
    calendar = pd.MultiIndex.from_product(
        [data["products"]["product_id"].drop_duplicates(), range(1, 13)],
        names=["product_id", "month_number"],
    ).to_frame(index=False)
    demand = calendar.merge(monthly, on=["product_id", "month_number"], how="left")
    demand["quantity"] = demand["quantity"].fillna(0)
    return demand.merge(data["products"], on="product_id", how="left")


def fit_product_demand(data: dict[str, pd.DataFrame]) -> dict:
    demand = product_demand_table(data)
    if demand.empty:
        raise ValueError("Product sales are required to train the demand model.")
    prepare = ColumnTransformer(
        [
            ("category", OneHotEncoder(handle_unknown="ignore"), ["category"]),
            ("number", "passthrough", ["month_number", "selling_price"]),
        ]
    )
    feature_columns = ["month_number", "category", "selling_price"]
    model = Pipeline(
        [
            ("prepare", prepare),
            ("model", RandomForestRegressor(n_estimators=200, min_samples_leaf=12, random_state=42)),
        ]
    )
    evaluation = {"holdout_months": 0}
    if demand["month_number"].nunique() >= 12 and len(demand) >= 36:
        train = demand[demand["month_number"] <= 9]
        holdout = demand[demand["month_number"] >= 10]
        validator = Pipeline([
            ("prepare", prepare),
            ("model", RandomForestRegressor(n_estimators=200, min_samples_leaf=12, random_state=42)),
        ])
        validator.fit(train[feature_columns], train["quantity"])
        predictions = validator.predict(holdout[feature_columns])
        evaluation = {
            "holdout_months": 3,
            "mae": float(mean_absolute_error(holdout["quantity"], predictions)),
            "baseline_mae": float(mean_absolute_error(holdout["quantity"], np.repeat(train["quantity"].mean(), len(holdout)))),
            "r2": float(r2_score(holdout["quantity"], predictions)),
        }
    model.fit(demand[feature_columns], demand["quantity"])
    return {"model": model, "trained_year": int(pd.to_datetime(data["sales"]["sale_date"]).dt.year.max()), "evaluation": evaluation}


def customer_features(data: dict[str, pd.DataFrame]) -> pd.DataFrame:
    sales = data["sales"].dropna(subset=["sale_date"]).copy()
    sales["sale_date"] = pd.to_datetime(sales["sale_date"])
    summary = sales.groupby("customer_id", as_index=False).agg(
        frequency=("sale_id", "nunique"), spending=("net_amount", "sum"),
        last_purchase=("sale_date", "max"),
    )
    result = data["customers"].merge(summary, on="customer_id", how="left")
    result["frequency"] = result["frequency"].fillna(0)
    result["spending"] = result["spending"].fillna(0)
    reference = sales["sale_date"].max()
    never_purchase = result["last_purchase"].isna()
    result["recency_days"] = (reference - result["last_purchase"]).dt.days
    result["never_purchased"] = never_purchase
    result["recency_days"] = result["recency_days"].fillna(
        int((reference - sales["sale_date"].min()).days) + 1
    )
    return result


def fit_customer_segments(data: dict[str, pd.DataFrame]) -> dict:
    features = customer_features(data)
    columns = ["frequency", "spending", "recency_days"]
    model = Pipeline(
        [("scale", StandardScaler()), ("cluster", KMeans(n_clusters=3, random_state=42, n_init=10))]
    )
    features["segment"] = model.fit_predict(features[columns])
    evaluation = {}
    if features["segment"].nunique() > 1 and len(features) > features["segment"].nunique():
        scaled = model.named_steps["scale"].transform(features[columns])
        evaluation["silhouette"] = float(silhouette_score(scaled, features["segment"]))
    return {"model": model, "customers": features, "feature_columns": columns, "evaluation": evaluation}


def feedback_training_data(data: dict[str, pd.DataFrame]) -> tuple[pd.Series, pd.Series]:
    feedback = data["feedback"].dropna(subset=["feedback_text"]).copy()
    feedback["feedback_text"] = feedback["feedback_text"].astype(str).str.strip()
    feedback = feedback[feedback["feedback_text"] != ""]
    feedback["sentiment"] = pd.cut(
        feedback["rating"], bins=[0, 2, 3, 5], labels=["negative", "neutral", "positive"]
    )
    feedback = feedback.dropna(subset=["sentiment"])
    # The original SQL seed script assigned the canned comment and rating from
    # separate counters. Correct those known demo phrases in memory so stale
    # databases containing that seed do not teach contradictory labels.
    seeded_labels = {
        "Excellent service and smooth experience.": "positive",
        "Good product and helpful staff.": "positive",
        "Satisfied with the purchase.": "positive",
        "Quick service and reasonable pricing.": "positive",
        "Product quality was very good.": "positive",
        "Staff explained the product properly.": "positive",
        "Delivery and billing process was smooth.": "positive",
        "Average experience, could be improved.": "neutral",
        "Had to wait longer than expected.": "negative",
        "Product was good but service was average.": "neutral",
        "Not fully satisfied with the experience.": "negative",
        "Poor experience. Needs improvement.": "negative",
    }
    known_seed = feedback["feedback_text"].isin(seeded_labels)
    feedback.loc[known_seed, "sentiment"] = feedback.loc[known_seed, "feedback_text"].map(seeded_labels)

    # Exact repeated templates add no new language signal. If the same exact
    # text has conflicting labels, remove it rather than teach both answers.
    label_counts = feedback.groupby("feedback_text", observed=True)["sentiment"].nunique()
    conflicts = label_counts[label_counts > 1].index
    feedback = feedback[~feedback["feedback_text"].isin(conflicts)]
    feedback = feedback.drop_duplicates(subset=["feedback_text", "sentiment"])
    if feedback["sentiment"].nunique() < 2:
        raise ValueError("At least two rating groups with feedback text are needed for NLP.")
    return feedback["feedback_text"].reset_index(drop=True), feedback["sentiment"].astype(str).reset_index(drop=True)


def fit_feedback_model(data: dict[str, pd.DataFrame]) -> dict:
    texts, labels = feedback_training_data(data)
    model = Pipeline(
        [
            ("features", FeatureUnion([
                ("word", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, strip_accents="unicode")),
                ("character", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=1, sublinear_tf=True)),
            ])),
            ("model", LinearSVC(C=0.5, class_weight="balanced", random_state=42)),
        ]
    )
    class_counts = labels.value_counts()
    folds = min(5, int(class_counts.min()))
    evaluation = {"unique_comments": len(texts), "class_counts": class_counts.to_dict(), "cv_folds": 0}
    if folds >= 2:
        cv = StratifiedKFold(n_splits=folds, shuffle=True, random_state=42)
        predicted = cross_val_predict(model, texts, labels, cv=cv)
        evaluation.update({
            "cv_folds": folds,
            "cv_accuracy": float(accuracy_score(labels, predicted)),
            "cv_macro_f1": float(f1_score(labels, predicted, average="macro", zero_division=0)),
        })
    model.fit(texts, labels)
    return {"model": model, "classes": sorted(labels.unique()), "evaluation": evaluation, "version": FEEDBACK_MODEL_VERSION}


TRAINERS = {
    "sales_forecast": fit_sales_forecast,
    "product_demand": fit_product_demand,
    "customer_segments": fit_customer_segments,
    "feedback_nlp": fit_feedback_model,
}


def train_and_save_models(data: dict[str, pd.DataFrame], source: str) -> dict:
    """Fit all four model pipelines and save source-specific joblib artifacts."""
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    outputs = {}
    for name, trainer in TRAINERS.items():
        artifact = trainer(data)
        artifact["source"] = source
        joblib.dump(artifact, ARTIFACT_DIR / f"{source}_{name}.joblib")
        outputs[name] = artifact
    return outputs


def get_model(name: str, data: dict[str, pd.DataFrame], source: str) -> dict:
    """Load a saved pipeline or fit it once from the currently selected data."""
    if name not in TRAINERS:
        raise ValueError(f"Unknown model: {name}")
    path = ARTIFACT_DIR / f"{source}_{name}.joblib"
    if path.exists():
        try:
            artifact = joblib.load(path)
            is_current = "evaluation" in artifact
            if name == "feedback_nlp":
                is_current = is_current and artifact.get("version") == FEEDBACK_MODEL_VERSION
            if artifact.get("source") == source and is_current:
                return artifact
        except Exception:
            # A stale or unreadable local artifact is replaced with a fresh fit.
            pass
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    artifact = TRAINERS[name](data)
    artifact["source"] = source
    joblib.dump(artifact, path)
    return artifact


def retrain_model(name: str, data: dict[str, pd.DataFrame], source: str) -> dict:
    """Force a fresh fit and replace this source-specific artifact."""
    if name not in TRAINERS:
        raise ValueError(f"Unknown model: {name}")
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    artifact = TRAINERS[name](data)
    artifact["source"] = source
    joblib.dump(artifact, ARTIFACT_DIR / f"{source}_{name}.joblib")
    return artifact
