# Model metrics, validation and limitations

Scores below were reproduced using the synthetic demo data. They are useful for understanding the code, but they do not establish performance on real customers or future sales.

## Evaluation summary

| Task | Evaluation | Demo result |
| --- | --- | --- |
| Sales forecast | Six-month walk-forward MAE versus previous-month baseline | 944,841 versus 1,663,683 revenue units |
| Product demand | Hold out months 10-12; compare MAE/R-squared with training-mean MAE | MAE 7.90 units versus 8.14; R-squared -0.06 |
| Customer segments | Silhouette score | 0.37 |
| Feedback NLP | Five-fold stratified CV on distinct comments | 49 unique comments; accuracy 59%; macro F1 0.54 |

## Classification metrics: feedback NLP

The target is rating-derived sentiment: rating 1-2 is negative, 3 neutral, 4-5 positive. The app displays accuracy and macro F1; a confusion matrix and per-class precision/recall are useful next views.

### Accuracy

`accuracy = correct predictions / total predictions`

It is easy to explain but can hide poor results on a small class if most records belong to one class.

### Precision and recall

For a selected class such as negative:

- `precision = TP / (TP + FP)`: among comments predicted negative, how many truly have the negative target label? Low precision means false alarms.
- `recall = TP / (TP + FN)`: among all comments truly labeled negative, how many did the model find? Low recall means missed cases.

TP is a true positive, FP a false positive, and FN a false negative for the selected class. The trade-off depends on the cost of false alarms versus missed cases.

### F1, macro F1 and weighted F1

`F1 = 2 * (precision * recall) / (precision + recall)`

F1 balances precision and recall for one class. Macro F1 averages class-specific F1 values equally, so a minority class matters as much as a majority class. Weighted F1 weights each class by its sample count. The app reports macro F1 alongside accuracy to make weak class performance easier to notice.

### Confusion matrix

Rows are actual classes and columns are predictions. Diagonal cells are correct; off-diagonal cells show errors.

| Actual / predicted | Negative | Neutral | Positive |
| --- | ---: | ---: | ---: |
| Negative | 8 | 1 | 1 |
| Neutral | 2 | 5 | 3 |
| Positive | 0 | 1 | 9 |

These counts are illustrative, not measured project results. A matrix shows which labels are confused, identifies issues such as neutral reviews predicted as positive, supports class-level precision/recall, and guides review of weak classes. It is especially useful when classes are imbalanced. The app does not currently render a matrix; calculate it from out-of-fold or held-out predictions, not predictions on the training rows.

### NLP validation details

The pipeline removes exact duplicate comments and drops identical text with conflicting labels before stratified cross-validation. That prevents a repeated template from appearing in both training and validation. A feature union combines word unigrams/bigrams with character 3-5-grams. LinearSVC works well with sparse, high-dimensional text features; balanced class weights reduce majority-class bias but cannot repair bad labels or supply missing examples.

The demo has 49 distinct comments. Five-fold validation returned 59% accuracy and 0.54 macro F1, which is modest. Ratings are weak proxy labels. Sarcasm, mixed feedback, spelling variation and language differences need more varied human-reviewed examples.

## Regression metrics: sales and demand

### Mean absolute error (MAE)

`MAE = mean(abs(actual - predicted))`

MAE is the average absolute miss in the original target units. A demand MAE of 7.90 means a prediction missed by about 7.9 units per product-month on average in the held-out demo months. Lower is better for the same target and test period.

### Mean squared error (MSE) and root mean squared error (RMSE)

`MSE = mean((actual - predicted) ** 2)`

`RMSE = sqrt(MSE)`

Squaring gives large misses more influence. RMSE returns to the target units; the app does not currently report MSE or RMSE.

### R-squared

`R-squared = 1 - sum((actual - predicted) ** 2) / sum((actual - mean(actual)) ** 2)`

R-squared compares the model with predicting the evaluation-set mean. A negative value means the model did worse than that reference on that test subset; it is not negative accuracy. Demand's -0.06 result indicates weak held-out fit.

### Baselines and time-aware validation

Sales is evaluated with a walk-forward check and compared with a previous-month baseline. Demand trains on months 1-9 and holds out months 10-12, compared with the training mean. The sales demo favored linear trend on one synthetic year, but there is not enough history to establish seasonality. Chronological validation better represents a future prediction than randomly mixing past and future months.

## Clustering metric: customer segments

For each point, `silhouette = (b - a) / max(a, b)`, where `a` is average distance to its own cluster and `b` is average distance to the nearest other cluster.

Scores closer to 1 generally mean more separation, near 0 indicate overlapping clusters, and below 0 may indicate poor assignment. The demo score is 0.37. There are no ground-truth segment labels, so this is not accuracy and does not prove business usefulness. Review cluster profiles and stability.

K-Means uses distances. StandardScaler keeps spending (large currency numbers) from dominating frequency and recency just because of scale. K-Means can be sensitive to outliers, favors roughly round clusters and requires a selected cluster count.

## Validation principles

- Fit text vectorizers, encoders and scalers within each training fold through a pipeline.
- Keep duplicates or related records together to prevent leakage.
- Use chronological splits for future sales forecasts.
- Tune on validation data, then reserve an untouched test set for a final estimate.
- Report the baseline, sample size, class mix, source and target units with each metric.
- Recheck after data changes; demo metrics cannot guarantee deployed performance.
