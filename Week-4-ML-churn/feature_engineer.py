import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin


class ChurnFeatureEngineer(BaseEstimator, TransformerMixin):

    def fit(self, X, y=None):
        # Transform training data to learn the feature columns
        X_transformed = self.transform(X)
        # Store the column names from training
        self.feature_columns_ = X_transformed.columns.tolist()
        return self

    def transform(self, X):
        df = X.copy()

        # 1. Convert TotalCharges to numbers
        df["TotalCharges"] = pd.to_numeric(
            df["TotalCharges"], errors="coerce"
        ).fillna(0)

        # 2. Convert Yes/No columns to 1/0
        yes_no_cols = [
            "Partner",
            "Dependents",
            "PhoneService",
            "PaperlessBilling"
        ]

        for col in yes_no_cols:
            df[col] = df[col].map({
                "Yes": 1,
                "No": 0
            })

        # Gender
        df["gender"] = df["gender"].map({
            "Male": 1,
            "Female": 0
        })

        # 3. Convert service columns to 1/0
        service_cols = [
            "OnlineSecurity",
            "OnlineBackup",
            "DeviceProtection",
            "TechSupport",
            "StreamingTV",
            "StreamingMovies"
        ]

        for col in service_cols:
            df[col] = df[col].replace(
                "No internet service", "No"
            )

            df[col] = df[col].map({
                "Yes": 1,
                "No": 0
            })

        # 4. Create useful features
        df["TotalServices"] = df[service_cols].sum(axis=1)

        df["HasStreamingServices"] = (
            (df["StreamingTV"] == 1) |
            (df["StreamingMovies"] == 1)
        ).astype(int)

        df["HasSecurityServices"] = (
            (df["OnlineSecurity"] == 1) |
            (df["OnlineBackup"] == 1)
        ).astype(int)

        # 5. Create tenure groups
        df["TenureGroup"] = pd.cut(
            df["tenure"],
            bins=[-1, 12, 36, 72],
            labels=[0, 1, 2]
        ).astype(int)

        # 6. One-hot encode categorical columns
        df = pd.get_dummies(
            df,
            columns=[
                "InternetService",
                "Contract",
                "PaymentMethod",
                "MultipleLines"
            ],
            drop_first=False
        )

        # 7. Align columns with training data (if fitted)
        if hasattr(self, 'feature_columns_'):
            # Add missing columns with value 0
            for col in self.feature_columns_:
                if col not in df.columns:
                    df[col] = 0
            # Reorder to match training column order
            df = df[self.feature_columns_]

        return df