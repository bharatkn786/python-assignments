# Model Comparison & Selection

## How the Models Were Compared

All three models were evaluated on the **same validation set**, using the same features and the same random seed. The test set was kept untouched until the very end — it was not used to pick the model.

**Primary metric: Recall.** Missing a real churner (false negative) is more costly than wrongly flagging a happy customer (false positive), so the model that catches the most churners is preferred. F1, Precision, and ROC-AUC were tracked alongside it, mainly to make sure high Recall wasn't coming at the cost of way too many false alarms.

## Validation Results

| Model | Recall | Precision | F1 | ROC-AUC |
|---|---|---|---|---|
| Baseline (Logistic Regression) | 0.422 | 0.648 | 0.511 | 0.797 |
| Random Forest (tuned) | 0.484 | 0.683 | 0.567 | 0.837 |
| **XGBoost (tuned)** | **0.487** | 0.650 | 0.557 | 0.831 |

**Cross-validated Recall during tuning** (5-fold, on training data only):
- Random Forest: 0.513
- XGBoost: 0.522

## What the Numbers Show

- **Baseline → Random Forest:** Recall jumps from 0.422 to 0.484 (+6.2 points). This is a big improvement and shows the feature engineering and a real model (vs. two raw numeric columns) clearly help.
- **Random Forest → XGBoost:** Recall only moves from 0.484 to 0.487 (+0.3 points) — a very small gap. Random Forest actually has a slightly higher F1 (0.567 vs 0.557) and ROC-AUC (0.837 vs 0.831), meaning it's a bit more balanced overall.
- So the two tuned models are close. The choice between them comes down to which metric matters most for this business problem.

## Final Choice: XGBoost

**Why XGBoost, even though the gap is small:**
- Recall is the metric the business cares about most (catching churners before they leave), and XGBoost wins on Recall — even if only by a small margin.
- The cross-validated Recall during tuning also favors XGBoost (0.522 vs 0.513), suggesting the edge isn't just noise from one validation split.

**Why this isn't a clear-cut win:**
- Random Forest is simpler to explain to non-technical stakeholders and has a better F1/ROC-AUC.
- If the business valued overall balance (fewer false alarms) more than pure Recall, Random Forest would be the better pick.

**Decision:** XGBoost was selected as the final model, prioritizing Recall since the stated business goal is retention — catching as many at-risk customers as possible is worth a small trade-off in Precision.

## Final Test Evaluation

The test set was evaluated exactly once, using the selected XGBoost model:

| Metric | Validation | Test |
|---|---|---|
| Recall | 0.487 | **0.521** |
| F1 | 0.557 | 0.570 |
| ROC-AUC | 0.831 | 0.834 |
| PR-AUC | — | 0.632 |

Test Recall (0.521) came in *higher* than validation Recall (0.487). This is a good sign — it means the model generalizes well to unseen data rather than being overfit to the validation set.

## Error Pattern Found

Looking at false negatives (churners the model missed) on the test set, most of them had **1–4 months of tenure**. The model is weaker at catching churn among brand-new customers, likely because there's less usage/billing history for the engineered features to draw on. A useful next step would be adding early-signal features specific to new customers (e.g. first-bill amount, sign-up channel).

## Summary

- XGBoost was chosen over Random Forest for its higher Recall, both on validation and during cross-validated tuning.
- The gap between the two models is small — Random Forest remains a solid, more interpretable alternative.
- The final model clears the baseline by a wide margin and holds up on the untouched test set, confirming it's ready for use in Notebook 2.