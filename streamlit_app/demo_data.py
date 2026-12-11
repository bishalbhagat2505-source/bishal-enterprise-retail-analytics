"""Small, repeatable demo data for app preview and local checks."""

import numpy as np
import pandas as pd


def load_demo_data(seed: int = 42) -> dict[str, pd.DataFrame]:
    """Create linked practice tables with the same columns the app expects."""
    rng = np.random.default_rng(seed)
    products = pd.DataFrame(
        {
            "product_id": range(1, 9),
            "product_name": [
                "Vivo V40", "Samsung A55", "Redmi Note 14", "iPhone 15",
                "OnePlus Nord", "Realme 13", "Wireless Earbuds", "Fast Charger",
            ],
            "category": ["Smartphone"] * 6 + ["Accessory"] * 2,
            "selling_price": [32000, 38000, 18000, 72000, 28000, 22000, 2500, 1200],
            "brand_id": [1, 2, 3, 4, 5, 6, 2, 1],
        }
    )
    customers = pd.DataFrame(
        {
            "customer_id": range(1001, 1201),
            "customer_type": np.where(np.arange(200) % 4 == 0, "Wholesale", "Retail"),
            "city": np.resize(["Siliguri", "Islampur", "Kolkata", "Jalpaiguri"], 200),
        }
    )

    n_sales = 960
    dates = pd.Timestamp("2025-01-01") + pd.to_timedelta(
        rng.integers(0, 365, size=n_sales), unit="D"
    )
    sales = pd.DataFrame(
        {
            "sale_id": np.arange(1, n_sales + 1),
            "customer_id": rng.choice(customers["customer_id"], size=n_sales),
            "sale_date": dates,
        }
    )
    lines = []
    prices = products.set_index("product_id")["selling_price"]
    for sale_id in sales["sale_id"]:
        for product_id in rng.choice(products["product_id"], size=2, replace=False):
            quantity = int(rng.integers(1, 4))
            lines.append(
                {
                    "sale_id": int(sale_id),
                    "product_id": int(product_id),
                    "quantity": quantity,
                    "unit_price": float(prices.loc[product_id]),
                    "subtotal": float(quantity * prices.loc[product_id]),
                }
            )
    sale_items = pd.DataFrame(lines)
    totals = sale_items.groupby("sale_id")["subtotal"].sum()
    sales["net_amount"] = sales["sale_id"].map(totals).astype(float)
    sales["total_amount"] = sales["net_amount"]

    ratings = rng.choice([1, 2, 3, 4, 5], size=220, p=[0.04, 0.07, 0.16, 0.36, 0.37])
    comments = {
        1: ["Terrible experience; the phone arrived damaged.", "Very disappointed with the poor service.",
            "The device stopped working and nobody helped.", "Awful quality and a frustrating purchase.",
            "I would not recommend this product.", "The order was wrong and support was unhelpful.",
            "Completely dissatisfied with this unreliable phone.", "The screen failed immediately; a terrible purchase.",
            "Customer service ignored my complaint.", "The product is defective and the experience was awful.",
            "Late delivery and no help when the phone broke.", "I regret this purchase; the quality is unacceptable."],
        2: ["The battery life is poor and I regret buying it.", "Slow service and several problems with the phone.",
            "Not happy with the quality; it feels unreliable.", "The repair took too long and did not fix the issue.",
            "The product is below expectations.", "I had a disappointing experience with this order.",
            "The phone freezes often and the support was unhelpful.", "Disappointed by the weak battery and slow delivery.",
            "The device feels cheap and does not work properly.", "Poor value; I expected much better quality.",
            "The replacement arrived late and still has problems.", "I am unhappy with the service and product."],
        3: ["The phone is okay, but nothing special.", "Average experience; it works as expected.",
            "The product is acceptable for the price.", "Service was neither good nor bad.",
            "It does the basic job, with some room to improve.", "An ordinary purchase overall.",
            "The phone is fine for everyday use.", "Delivery was on time and the product is average.",
            "It meets the basic requirements.", "A reasonable product with typical service.",
            "The quality and service were about what I expected.", "No major problems, but nothing stood out."],
        4: ["Good phone and friendly service.", "The product works well and arrived on time.",
            "Happy with the quality and the helpful staff.", "A smooth purchase with good value.",
            "The device is reliable and easy to use.", "Very good experience, with only a small delay.",
            "Good battery life and quick delivery.", "The staff answered my questions clearly.",
            "A solid phone at a fair price.", "Satisfied with the purchase and service.",
            "The phone performs well and feels dependable.", "Helpful team and a straightforward order."],
        5: ["Excellent phone and outstanding service.", "Absolutely love the quality and performance.",
            "Fast delivery and a great experience from start to finish.", "Perfect purchase; I am completely satisfied.",
            "Fantastic value and very helpful staff.", "The best service I have received; highly recommend.",
            "Wonderful product with excellent battery life.", "The team was kind and solved my question quickly.",
            "Brilliant phone, smooth setup, and great value.", "I am delighted with the purchase.",
            "Everything was excellent from ordering to delivery.", "Top quality device and outstanding customer care."],
    }
    feedback = pd.DataFrame(
        {
            "feedback_id": np.arange(1, len(ratings) + 1),
            "rating": ratings,
            "feedback_text": [rng.choice(comments[int(r)]) for r in ratings],
            "feedback_date": pd.Timestamp("2025-01-01")
            + pd.to_timedelta(rng.integers(0, 365, size=len(ratings)), unit="D"),
        }
    )
    inventory = products[["product_id", "product_name"]].copy()
    inventory["current_stock"] = rng.integers(8, 90, size=len(inventory))

    return {
        "sales": sales,
        "sale_items": sale_items,
        "products": products,
        "customers": customers,
        "feedback": feedback,
        "inventory": inventory,
    }
