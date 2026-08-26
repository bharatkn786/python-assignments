# 🏠 House Price Prediction

Machine Learning Regression Project — predicting house prices using EDA, feature engineering, and Linear Regression.

## 📌 Overview

This project analyzes a house-price dataset end-to-end: exploring the data, cleaning it, engineering features, training a Linear Regression model, and evaluating its performance.

**Dataset:** `modified_data.csv` — 4,600 rows × 18 columns

## 🗂️ Workflow

| Task | What's done |
|---|---|
| 1. Data Loading & Understanding | Load CSV, inspect shape/dtypes/info |
| 2. Exploratory Data Analysis | Summary stats, price bar chart, price histogram, bedroom distribution, boxplots |
| 3. Outlier Detection | IQR method on `price` |
| 4. Data Cleaning | Missing values, correlation heatmap, duplicates, invalid (negative) values |
| 5. Categorical Feature Processing | Combine `city` + `statezip` → `location`, one-hot encode |
| 6. Date Feature Engineering | Extract `year`, `month`, `day` from `date` |
| 7. Feature/Target Prep | `X` = all columns except `price`, `y` = `price` |
| 8. Train-Test Split | 80/20 split, `random_state=5` |
| 9. Model Training | Linear Regression (`sklearn`) |
| 10. Model Evaluation | R² score |

## 📊 Key Findings

- **Outliers:** 240 potential price outliers detected via IQR bounds (`Q1 - 1.5×IQR`, `Q3 + 1.5×IQR`). Not removed — some high-priced houses are legitimate, not data errors.
- **Duplicates:** checked via `df.duplicated().sum()`.
- **Invalid values:** checked for negatives across all numeric columns.
- **Correlation:** visualized with a Seaborn heatmap to see which features relate most to `price`.

## 🧹 Feature Engineering

- Dropped: `street`, `price_per_sqft`, original `city`/`statezip` (after combining), original `date` (after extracting year/month/day)
- Created: `location` (city + statezip combined, then one-hot encoded)
- Created: `year`, `month`, `day` from `date`

## 🤖 Model

**Algorithm:** Linear Regression — chosen because `price` is a continuous target.

```python
from sklearn.linear_model import LinearRegression

model = LinearRegression()
model.fit(X_train, y_train)
y_pred = model.predict(X_test)
```

**Evaluation metric:** R² score (`sklearn.metrics.r2_score`)

## 🛠️ Tech Stack

- Python, Pandas, NumPy
- Matplotlib, Seaborn (visualization)
- Scikit-learn (`train_test_split`, `LinearRegression`, `r2_score`)

## 📁 How to Run

```bash
pip install pandas numpy matplotlib seaborn scikit-learn
```

Place `modified_data.csv` in the project directory, then run the notebook/script top to bottom.

## 📝 Notes

- MAE and RMSE are computed in the code but currently commented out — uncomment if you want a fuller error breakdown alongside R².
- Outliers are flagged, not dropped, to avoid discarding valid high-value listings.