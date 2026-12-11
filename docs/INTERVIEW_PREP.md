# Interview preparation

Use these as speaking prompts. When giving a score, say what data it used, how it was split, and whether it was demo or MySQL data. Current example scores are from synthetic demo data.

## Project and architecture

1. **Summarize the project.** I built a business analytics project for a smartphone wholesale/retail dataset. It combines MySQL and SQL with Python notebooks and a Streamlit dashboard. It demonstrates revenue forecasting, demand regression, customer segments and rating-based text classification. I added evaluation/baselines and fixed a synthetic feedback label bug.
2. **Explain the workflow.** SQL defines and seeds relational tables. `data_access.py` loads them to pandas or selects demo data. Streamlit routes to a dashboard or model page. `modeling.py` prepares features, fits/loads pipelines and saves Joblib artifacts; the UI displays results.
3. **Why Streamlit?** It gives a quick Python-first interactive app without a separate frontend, suitable for an analytics learning project.
4. **What happens if MySQL is unavailable?** The app falls back to deterministic synthetic data and marks the source `DEMO`. I check the label before interpreting metrics.
5. **How do you protect credentials?** Keep `secrets.toml` out of Git and use a deployment host's secret store for hosted credentials. Never commit passwords or real customer data.

## Models and evaluation

6. **Why linear regression for sales?** It is an explainable trend baseline with limited history. Walk-forward MAE is compared with the previous month's revenue.
7. **Why time-aware validation?** Forecasts predict future periods. Randomly mixing months can put future information in training and inflate the result.
8. **What is MAE?** The average absolute difference between predicted and actual values, in the target's units. A demand MAE of 7.90 means an average miss of about 7.9 units per product-month on the demo holdout.
9. **What does negative R-squared mean?** On the held-out subset the model's squared error was worse than predicting the evaluation-set mean. It is not negative accuracy.
10. **Why scale features before K-Means?** K-Means uses distances; spending is a much larger numeric scale than frequency or recency, so scaling stops currency units from dominating.
11. **Is silhouette accuracy?** No. There are no true segment labels. It measures cluster separation; business usefulness needs separate review.
12. **Why word and character TF-IDF?** Word n-grams represent useful terms and short phrases; character n-grams can share evidence across spelling variants and word endings.
13. **Why LinearSVC?** It works well with sparse, high-dimensional TF-IDF features. It did slightly better than the previous logistic regression on this small validation set, but it is not universally best.
14. **What does balanced class weighting do?** It increases penalties for errors on underrepresented classes. It may reduce majority-class bias but cannot fix incorrect or missing data.
15. **Why macro F1 as well as accuracy?** Accuracy is overall correctness. Macro F1 averages each class equally, so poor performance on a small neutral or negative class is easier to notice.
16. **What does a confusion matrix show?** Actual classes in rows, predicted classes in columns. The diagonal is correct; off-diagonal cells show exact mistakes. It helps explain whether neutral is often predicted positive, and supports class-level precision and recall. The app does not currently display one.

## Data quality and improvements

17. **What was the NLP data bug?** The seed SQL assigned rating and phrase through separate counters, so positive wording could have low ratings and negative wording high ratings. The app corrects twelve known phrases, and the seed generator now aligns wording to rating group.
18. **Are ratings ground truth for sentiment?** No. They are weak proxy labels; a rating can reflect delivery or price rather than the comment's wording. Human-reviewed text labels are preferable.
19. **Why deduplicate before validation?** The same canned phrase on both sides lets the model memorize it and inflates validation. The app evaluates unique comments and removes exact text conflicts.
20. **Explain the NLP result.** Five-fold validation on 49 unique synthetic comments gave about 59% accuracy and 0.54 macro F1. That is modest and not a measure of real customer performance.
21. **How would you improve NLP?** Gather varied human-labelled comments, audit rating/text disagreements, preserve an untouched test set, inspect the confusion matrix and review misclassified examples before comparing more models.
22. **How would you improve demand forecasting?** Add multiple years, product-level history, stock/stockout signals, promotions and prices. Compare product and seasonal baselines across several time-based holdouts.
23. **What is data leakage?** Training sees information unavailable at prediction time or validation data affects fitting. Examples include training on later months for a past-month test or duplicate comments crossing folds.
24. **What is overfitting?** The model learns training noise and performs worse on unseen examples. Use validation, simple baselines, sensible complexity and representative data.
25. **Why compare to a baseline?** It shows what a simple rule can already do. A complex model should add measurable value over that rule.
26. **What are the project's strengths?** It connects SQL, pandas, scikit-learn and an interactive app; includes a labelled demo fallback, pipelines, source-specific artifacts and validation summaries.
27. **What are the main limits?** Synthetic data, one year of sales, weak demand holdout, only 49 unique NLP demo comments and a chosen K-Means count. These scores are not production guarantees.
28. **Why fill missing product-months with zero?** It makes a complete calendar for modeling. But a missing sale might mean a stockout, not zero demand, so availability flags should be added.
29. **How are models saved?** Joblib stores local artifacts split by data source. Stale/missing artifacts are refit, but artifacts are caches rather than source data.
30. **What before business use?** Validate data, gather more history and human labels, use time-aware tests and baselines, review errors, secure access and monitor data drift with human oversight.

## Short presentation checklist

- State the business task and intended user.
- Identify whether results came from `MYSQL` or `DEMO`.
- Explain the sample size, target and validation split.
- Report metrics in context and compare with a baseline.
- Acknowledge one limitation and one concrete next improvement.
