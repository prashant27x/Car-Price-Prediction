"""
=============================================================================
Machine Learning Preprocessing & Feature Engineering Pipeline
Module: preprocessing.py
=============================================================================
Defines modular data preprocessing, feature engineering transformers,
and Scikit-learn ColumnTransformer configurations for training and inference.
Handles unseen categorical variables gracefully (handle_unknown='ignore').
=============================================================================
"""

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, RobustScaler

CURRENT_VALUATION_YEAR = 2026

# Feature Column Definitions
CATEGORICAL_FEATURES = [
    "Brand",
    "Model",
    "Fuel_Type",
    "Transmission",
    "Body_Type",
    "Variant",
    "Service_History",
    "Accident_History",
    "Sunroof",
    "State"
]

NUMERICAL_FEATURES = [
    "Year",
    "Kilometers_Driven",
    "Owners",
    "Mileage_kmpl",
    "Engine_CC",
    "Power_BHP",
    "Seating_Capacity",
    "Safety_Rating",
    "Airbags",
    "Ex_Showroom_Price"
]

ENGINEERED_NUMERICAL_FEATURES = [
    "Age",
    "km_per_year",
    "power_to_engine",
    "safety_score",
    "is_luxury_brand"
]

ALL_RAW_FEATURES = CATEGORICAL_FEATURES + NUMERICAL_FEATURES
TARGET_COLUMN = "Selling_Price"

LUXURY_BRANDS = {"BMW", "Mercedes-Benz", "Audi", "Jeep"}


class FeatureEngineer(BaseEstimator, TransformerMixin):
    """
    Custom Scikit-Learn transformer to engineer domain-specific automobile features.
    """

    def __init__(self, valuation_year: int = CURRENT_VALUATION_YEAR):
        self.valuation_year = valuation_year

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        # Create a deep copy to avoid mutating original DataFrame
        if isinstance(X, pd.DataFrame):
            df = X.copy()
        else:
            df = pd.DataFrame(X, columns=ALL_RAW_FEATURES)

        # Compute vehicle age
        if "Year" in df.columns:
            df["Age"] = self.valuation_year - df["Year"].astype(int)
            df["Age"] = df["Age"].clip(lower=0)
        else:
            df["Age"] = 0

        # Compute average kilometers driven per year
        safe_age = df["Age"].replace(0, 0.5)
        df["km_per_year"] = (df["Kilometers_Driven"].astype(float) / safe_age).round(1)

        # Power to engine displacement ratio (BHP / CC * 1000)
        safe_cc = df["Engine_CC"].astype(float).replace(0, 1000.0)
        df["power_to_engine"] = (df["Power_BHP"].astype(float) / safe_cc * 1000.0).round(2)

        # Safety composite score
        df["safety_score"] = (df["Safety_Rating"].astype(float) * 2.0 + df["Airbags"].astype(float)).round(1)

        # Luxury brand indicator
        df["is_luxury_brand"] = df["Brand"].apply(lambda b: 1.0 if str(b) in LUXURY_BRANDS else 0.0)

        return df


def build_preprocessor() -> ColumnTransformer:
    """
    Builds a ColumnTransformer that encodes categorical features with OneHotEncoder
    and scales numerical features with RobustScaler.
    """
    total_numerical = NUMERICAL_FEATURES + ENGINEERED_NUMERICAL_FEATURES

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                CATEGORICAL_FEATURES
            ),
            (
                "num",
                RobustScaler(),
                total_numerical
            )
        ],
        remainder="drop"
    )

    return preprocessor


def clean_raw_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cleans raw dataframe, drops duplicate rows, removes invalid numeric rows.
    """
    cleaned = df.copy()

    # Drop exact duplicates
    cleaned = cleaned.drop_duplicates()

    # Remove impossible values
    cleaned = cleaned[cleaned["Ex_Showroom_Price"] > 10000]
    cleaned = cleaned[cleaned["Kilometers_Driven"] >= 0]
    cleaned = cleaned[cleaned["Year"] >= 2000]
    if "Selling_Price" in cleaned.columns:
        cleaned = cleaned[cleaned["Selling_Price"] > 10000]

    # Fill missing values if any
    for cat in CATEGORICAL_FEATURES:
        if cat in cleaned.columns:
            cleaned[cat] = cleaned[cat].fillna("Unknown").astype(str)

    for num in NUMERICAL_FEATURES:
        if num in cleaned.columns:
            cleaned[num] = pd.to_numeric(cleaned[num], errors="coerce").fillna(0)

    return cleaned.reset_index(drop=True)


def prepare_input_dataframe(input_dict: dict) -> pd.DataFrame:
    """
    Prepares a single-row DataFrame from a dictionary for prediction.
    """
    # Ensure all required keys exist
    row = {}
    for col in ALL_RAW_FEATURES:
        row[col] = [input_dict.get(col, 0 if col in NUMERICAL_FEATURES else "Unknown")]

    df = pd.DataFrame(row)
    return df
