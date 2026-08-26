# Used Car Price Prediction

Machine Learning Regression Project — predicting used car selling prices using EDA, feature engineering, and Linear Regression.

## Overview

This project analyzes a used-car dataset end-to-end: exploring the data, cleaning it, engineering features, training a Linear Regression model, and evaluating its performance.

**Dataset:** `Used_Car_Prices.csv`

## Workflow

| Task | What's done |
|---|---|
| 1. Data Loading & Understanding | Load CSV, inspect shape/dtypes/info |
| 2. Exploratory Data Analysis | Summary stats, price bar chart, box plot, histogram, brand distribution, per-column distributions |
| 3. Outlier Detection | IQR method on `selling_price` |
| 4. Data Cleaning | Missing values, invalid values (negative numerics, price/km_driven <= 0), duplicates, correlation |
| 5. Categorical Feature Processing | One-hot encode `brand`, `fuel`, `owner` |
| 6. Feature/Target Prep | `X` = all columns except `selling_price`, `y` = `selling_price` |
| 7. Train-Test Split | 80/20 split, `random_state=42` |
| 8. Model Training | Linear Regression (`sklearn`) |
| 9. Model Evaluation | R² score |

## Key Findings

- **Outliers:** flagged using IQR bounds (`Q1 - 1.5xIQR`, `Q3 + 1.5xIQR`) on `selling_price`. Not removed, since high-priced cars can be legitimate listings.
- **Missing values:** checked across all columns.
- **Invalid values:** checked for negative numerics, and specifically for `selling_price <= 0` and `km_driven <= 0`.
- **Duplicates:** checked via `df.duplicated().sum()`.
- **Correlation:** computed between numeric features and `selling_price`.
- **Distributions:** histogram + KDE plotted for every column to get a quick sense of each feature's shape.

## Feature Engineering

- Encoded: `brand`, `fuel`, `owner` via one-hot encoding (`pd.get_dummies`)
- Target: `selling_price`
- Features: all remaining columns after encoding

## Model

**Algorithm:** Linear Regression — chosen because `selling_price` is a continuous target.

```python
from sklearn.linear_model import LinearRegression

model = LinearRegression()
model.fit(X_train, y_train)
y_pred = model.predict(X_test)
```

**Evaluation metric:** R² score (`sklearn.metrics.r2_score`)

## Tech Stack

- Python, Pandas, NumPy
- Matplotlib, Seaborn (visualization)
- Scikit-learn (`train_test_split`, `LinearRegression`, `r2_score`)

## How to Run

```bash
pip install pandas numpy matplotlib seaborn scikit-learn
```

Place `Used_Car_Prices.csv` in the project directory, then run the notebook/script top to bottom.

#  Insights

- **Price is right-skewed:** The mean price (₹6.38 lakh) is higher than the median (₹4.5 lakh) because of some expensive cars.

- **Many outliers:** 600 cars (7.4%) are above the IQR upper limit. These are mostly genuine premium cars, so they should not be removed blindly.

- **KM has a weak effect:** `km_driven` has a correlation of **-0.23** with price, so distance alone is not a strong predictor.

- **Maruti dominates:** Maruti has around **30%** of the listings, while a few brands have very few records.

- **Fuel and owner categories are uneven:** Diesel and Petrol dominate, while LPG/CNG and some owner categories have fewer records.

## Notes

- MAE and RMSE are computed in the code but currently commented out — uncomment if a fuller error breakdown is needed alongside R².
- Outliers are flagged, not dropped, to avoid discarding valid high-value listings.
- `X` still contains any leftover non-numeric columns not covered by the `brand`/`fuel`/`owner` encoding (e.g. `name`, if present) — these should be dropped or encoded before model training, since `LinearRegression.fit()` requires numeric input.