# Customer Churn Prediction — Week 4

This project predicts which customers are likely to cancel their subscription (churn), so the business can try to keep them. It has 3 notebooks: one to train the model, one to make predictions with it, and one that redoes a couple of steps in Spark.

## The Problem

- **Goal:** Predict if a customer will churn (Yes/No → 1/0)
- **Type:** Binary classification

## The Dataset

**IBM Telco Customer Churn** (from Kaggle). It has customer info like contract type, services used, billing, and whether they churned.

- About 7,000 customers
- About 27% churned, 73% didn't (imbalanced)
- **TotalCharges** had 11 blank values — all belonged to brand-new customers (tenure = 0`), so they were filled with 0 instead of a random average

## Repository Structure

```
week4-churn/
  README.md
  requirements.txt
  train_model.ipynb                 # Notebook 1 — Train & Save
  predict_model.ipynb               # Notebook 2 — Load & Predict
  spark_feature_engineering.ipynb   # Notebook 3 — Spark version
  feature_engineer.py               # Shared preprocessing class
  comparison.md                     # Model comparison notes
  churn_pipeline.joblib             # Saved model
```
## How to Run

1. Download the Telco Churn CSV from Kaggle and put it where the notebooks expect it.
2. Run **train_model.ipynb** first. It does the EDA, splits the data, builds features, trains the models, and saves the final pipeline.
3. Run **predict_model.ipynb** to load that saved pipeline and predict on new customers.
4. **spark_feature_engineering.ipynb** is optional — it just shows two of the same steps done in PySpark.

I have kept feature_engineer.py in the same folder as the notebooks — it's needed to load the saved model.


**Note: Built for Databricks**

These notebooks were developed and run in Databricks, so a few things won't work as-is outside that environment:
- **File paths** — train_model.ipynb and predict_model.ipynb read the CSV and the saved pipeline from Databricks paths (/Volumes/..., /Workspace/...) instead of the local files sitting in this repo. To run locally, swap these for relative paths, e.g. "Telco-Customer-Churn.csv" and "churn_pipeline.joblib".
- **display()** — used in predict_model.ipynb to show the results table. It's a Databricks-only function. Locally, replace it with print(results...) or just leave the DataFrame as the last line of the cell in Jupyter.
- **spark session** — spark_feature_engineering.ipynb uses a spark variable that Databricks provides automatically. Running it elsewhere needs a SparkSession created first: from pyspark.sql import SparkSession; spark = SparkSession.builder.getOrCreate().
- **MLflow experiment path** — train_model.ipynb logs to a Databricks workspace path (/Users/.../churn-prediction-experiment). Outside Databricks, either remove the MLflow section or point it at a local tracking URL

## Notebook 1 — Train & Save

- **Split:** 60% train, 20% validation, 20% test — stratified so churn stays at ~27% in each part
- **Main metric: Recall.** Missing a real churner costs more than wrongly flagging a happy customer, so catching as many churners as possible matters most. F1, Precision, and ROC-AUC are tracked too. Accuracy isn't used — a model that just guesses "No Churn" every time would still look 73% accurate.
- **Baseline:** simple Logistic Regression using only **tenure** and **MonthlyCharges**, no feature engineering. This is the number every other model has to beat.
- **Feature engineering:** explained below.
- **Models:** Random Forest and XGBoost, both tuned with **RandomizedSearchCV** on the training data only.
- **Bagging vs Boosting:** Random Forest (bagging) trains many trees separately and averages them. XGBoost (boosting) trains trees one after another, each one fixing the last one's mistakes.
- **Final step:** the feature-engineering code and the tuned XGBoost model are combined into one Pipeline and saved with joblib.

## Notebook 2 — Load & Predict

- Loads the saved pipeline (no retraining).
- Loads new customer data.
- Runs **predict() and predict_proba()** directly — the pipeline handles all the preprocessing on its own.
- Shows tenure, contract, predicted churn, and churn probability in a table.

**Why save the whole pipeline instead of just the model?** So there's only one file to load, the same preprocessing is always used, and Notebook 2 can predict straight from raw data without repeating any code.

## Notebook 3 — Spark Version

Redoes 2 of the Notebook 1 steps in PySpark, just to show how it would work at scale:

| Step | Pandas (Notebook 1) | PySpark (Notebook 3) |
|---|---|---|
| TotalServices | Add up 6 service columns | Same idea using withColumn + when() |
| Contract-encoding | pd.get_dummies |StringIndexer + OneHotEncoder |

**Why Spark matters:** Spark can spread the work across many machines, so it keeps working even when the data is too big to fit on one computer.

## Feature Engineering Concepts

### One-Hot Encoding
Turns a category column into separate 0/1 columns, one per category. Good for categories with no order — like **Contract or InternetService**. Risk: too many categories create too many columns.

### Ordinal / Label Encoding
Turns each category into a single number (0, 1, 2...). Good when there's a real order, or for tree models that don't care about distance between numbers. Risk: using it on categories with no real order can trick the model into thinking one is "bigger" than another.

### Target / Mean Encoding
Replaces a category with the average churn rate for that category. Good for columns with too many categories for one-hot encoding. Risk: it uses the target to build the feature, so done wrong it leaks answers and makes results look better than they are. Not needed in this project.

### Scaling / Standardization
Puts numeric columns on the same scale (e.g. mean 0, std 1). Good for models like Logistic Regression that are sensitive to number size — **tenure and TotalCharges** are on very different scales. Risk: not needed for tree models like Random Forest/XGBoost, and scaling on the full dataset instead of just training data can leak information.

### Missing-Value Imputation
Fills in missing values with something reasonable — a mean, median, or a fixed value. Needed because most models can't handle blanks. Here, missing **TotalCharges** only happened for brand-new customers, so it made sense to fill with 0. Risk: filling blindly with a mean can hide useful information about why the value was missing in the first place.

### Binning
Groups a number into ranges — like turning tenure into "New," "Medium-term," and "Long-term." Good for spotting patterns tied to a stage rather than an exact number. Risk: picking bin edges randomly can lose detail or create unfair cutoffs.

### Interaction Features
Combines two columns into one new feature — like **HasStreamingServices from StreamingTV OR StreamingMovies**. Good when the combination matters more than either column alone. Risk: adding too many can add noise and cause overfitting.

### Target Leakage
When a feature accidentally includes information the model shouldn't have at prediction time — like using the target itself, or fitting something on data it shouldn't see. In this project, **Churn and customerID** are dropped before training, and the train/val/test splits are kept separate from the start. Risk: it's easy to do by accident and makes results look better than they really are.

## Results

Compared on the validation set, same conditions for all models.

| Model | Recall | Precision | F1 | ROC-AUC |
|---|---|---|---|---|
| Baseline (Logistic Regression) | 0.422 | 0.648 | 0.511 | 0.797 |
| Random Forest (tuned) | 0.484 | 0.683 | 0.567 | 0.837 |
| **XGBoost (tuned, final choice)** | **0.487** | 0.650 | 0.557 | 0.831 |

**Final test results (XGBoost, checked only once):**

| Metric | Validation | Test |
|---|---|---|
| Recall | 0.487 | **0.521** |
| F1 | 0.557 | 0.570 |
| ROC-AUC | 0.831 | 0.834 |
| PR-AUC | — | 0.632 |

Test scores came out slightly better than validation, which is a good sign — the model isn't overfitting. Full comparison details are in `comparison.md`.

## Model Choice

**Final model: XGBoost.**

- It has the best Recall, which matters most here since missing a churner is costly.
- Random Forest is close behind and has a slightly better F1, so it's a fair alternative — but XGBoost wins on the metric that matters most.
- Both models beat the baseline by a good margin, so the feature engineering and tuning clearly helped.

## Error Analysis

- Most missed churners (false negatives) were **customers with only 1–4 months of tenure**.
- The model struggles more with new customers, probably because there's less history for it to learn from.
- **Next step:** try adding early-signal features for new customers — like first bill amount or how they signed up.

## What I Learned

- **Recall vs Accuracy matters a lot for imbalanced data.** Early on it was tempting to look at accuracy, but a model that just says "No Churn" every time looks great on accuracy and useless in real life. Picking the right metric before building anything saved a lot of confusion later.
- **Feature engineering gave a bigger boost than fancy models.** Going from the baseline to a properly encoded, feature-engineered dataset improved Recall more than switching from Random Forest to XGBoost did. Good features mattered more than model choice.
- **Leakage is easy to introduce without noticing.** Saving the raw train/val/test splits *before* doing any feature engineering was the safest way to make sure nothing from validation or test leaked into training.
- **Tree models don't need scaling, but I still had to know why.** Understanding *why* Random Forest/XGBoost don't care about feature scale (they split on thresholds, not distances) made it easier to decide when scaling actually matters (Logistic Regression) and when it's wasted effort.
- **A single saved Pipeline is much easier to work with than separate files.** Bundling **ChurnFeatureEngineer** and the model together meant Notebook 2 didn't need to duplicate any preprocessing code — one file in, predictions out.
- **Error analysis reveals blind spots metrics alone don't show.** Recall and F1 said the model was "decent," but only looking at false negatives by tenure showed *where* it was actually weak — new customers. That's a much more useful, specific insight than the overall score.
- **Bagging vs boosting is a real trade-off, not just jargon.** Random Forest was easier to reason about and slightly better on F1; XGBoost won on Recall. Seeing that trade-off on real numbers made the concept stick more than any textbook explanation.

## Conclusion

Starting from a simple baseline (Recall 0.422), feature engineering and model tuning got the final XGBoost model to a **test Recall of 0.521**, with F1 of 0.570 and ROC-AUC of 0.834 — checked only once on data the model never saw during training or tuning. The full pipeline (preprocessing + model) is saved as one file, so Notebook 2 can load it and predict without redoing any of the preprocessing steps. Two of the same feature-engineering steps are also shown in PySpark in Notebook 3, to show how they'd scale to bigger data.