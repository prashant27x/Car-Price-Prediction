"""
=============================================================================
Model Training, Benchmarking & Selection Pipeline
Module: train_model.py
=============================================================================
Trains and rigorously benchmarks 4 ML Regression Models:
1. Linear Regression
2. Random Forest Regressor
3. Gradient Boosting Regressor
4. Extra Trees Regressor

Evaluates on R², MAE, RMSE and Cross-Validation.
Extracts Feature Importances, saves the best model, preprocessor, metadata JSON,
and generates performance charts into charts/ directory.
=============================================================================
"""

import sys
import os
import json
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

try:
    if sys.stdout.encoding.lower() != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor, ExtraTreesRegressor
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from sklearn.pipeline import Pipeline

from preprocessing import (
    FeatureEngineer,
    build_preprocessor,
    clean_raw_dataframe,
    CATEGORICAL_FEATURES,
    NUMERICAL_FEATURES,
    ENGINEERED_NUMERICAL_FEATURES,
    ALL_RAW_FEATURES,
    TARGET_COLUMN
)
from data_generator import generate_dataset


def train_and_evaluate_models(data_path: str = "data/indian_cars.csv", charts_dir: str = "charts/", models_dir: str = "models/"):
    """
    Complete ML pipeline: loads data, cleans, trains 4 models, evaluates, saves best model & charts.
    """
    os.makedirs(models_dir, exist_ok=True)
    os.makedirs(charts_dir, exist_ok=True)

    # 1. Load or generate data
    if not os.path.exists(data_path):
        print(f"[*] Dataset not found at {data_path}. Generating realistic dataset...")
        df = generate_dataset(num_samples=2600, output_path=data_path)
    else:
        print(f"[+] Loading dataset from {data_path}...")
        df = pd.read_csv(data_path)

    # 2. Clean data
    df = clean_raw_dataframe(df)
    print(f"[+] Cleaned dataset shape: {df.shape}")

    # 3. Feature Engineering & Split
    fe = FeatureEngineer()
    df_engineered = fe.fit_transform(df)

    X = df_engineered.drop(columns=[TARGET_COLUMN], errors="ignore")
    y = df_engineered[TARGET_COLUMN].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42
    )
    print(f"[+] Training samples: {len(X_train):,}, Testing samples: {len(X_test):,}")

    # 4. Fit Preprocessor
    preprocessor = build_preprocessor()
    X_train_transformed = preprocessor.fit_transform(X_train)
    X_test_transformed = preprocessor.transform(X_test)

    # 5. Define candidate models
    models = {
        "Linear Regression": LinearRegression(),
        "Random Forest Regressor": RandomForestRegressor(
            n_estimators=180,
            max_depth=16,
            min_samples_split=4,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        ),
        "Gradient Boosting Regressor": GradientBoostingRegressor(
            n_estimators=180,
            learning_rate=0.08,
            max_depth=5,
            subsample=0.85,
            random_state=42
        ),
        "Extra Trees Regressor": ExtraTreesRegressor(
            n_estimators=180,
            max_depth=18,
            min_samples_split=3,
            min_samples_leaf=1,
            random_state=42,
            n_jobs=-1
        )
    }

    # 6. Benchmark Models
    results = {}
    best_model_name = None
    best_r2 = -float("inf")
    best_estimator = None

    print("\n" + "=" * 70)
    print(f"{'Model Name':<30} | {'R2 Score':<10} | {'MAE (INR)':<14} | {'RMSE (INR)':<14}")
    print("=" * 70)

    for name, model in models.items():
        # Train model
        model.fit(X_train_transformed, y_train)
        y_pred = model.predict(X_test_transformed)

        # Metrics
        r2 = r2_score(y_test, y_pred)
        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))

        # 5-Fold Cross Validation on train subset
        cv_scores = cross_val_score(model, X_train_transformed, y_train, cv=5, scoring="r2")
        cv_mean = cv_scores.mean()

        results[name] = {
            "r2": round(float(r2), 4),
            "mae": round(float(mae), 2),
            "rmse": round(float(rmse), 2),
            "cv_r2_mean": round(float(cv_mean), 4),
            "cv_r2_std": round(float(cv_scores.std()), 4),
        }

        print(f"{name:<30} | {r2:<10.4f} | Rs. {mae:<10,.0f} | Rs. {rmse:<10,.0f}")

        # Check for best model (prioritize tree-based with highest R²)
        if r2 > best_r2:
            best_r2 = r2
            best_model_name = name
            best_estimator = model

    print("=" * 70)
    print(f"[*] BEST PERFORMING MODEL: {best_model_name} (R2 = {best_r2:.4f})\n")

    # 7. Extract Feature Importances
    try:
        # Get feature names from ColumnTransformer
        cat_encoder = preprocessor.named_transformers_["cat"]
        cat_feature_names = cat_encoder.get_feature_names_out(CATEGORICAL_FEATURES).tolist()
        num_feature_names = NUMERICAL_FEATURES + ENGINEERED_NUMERICAL_FEATURES
        all_feature_names = cat_feature_names + num_feature_names

        # Get importances from tree model
        if hasattr(best_estimator, "feature_importances_"):
            importances = best_estimator.feature_importances_
        else:
            rf = models["Random Forest Regressor"]
            importances = rf.feature_importances_

        feature_importance_df = pd.DataFrame({
            "Feature": all_feature_names,
            "Importance": importances
        }).sort_values("Importance", ascending=False)

        top_features = feature_importance_df.head(15).to_dict(orient="records")
    except Exception as e:
        print(f"[!] Warning extracting feature names: {e}")
        top_features = []

    # 8. Build End-to-End Pipeline
    full_pipeline = Pipeline([
        ("feature_engineer", FeatureEngineer()),
        ("preprocessor", build_preprocessor()),
        ("regressor", best_estimator)
    ])
    # Fit the full pipeline on raw X_train
    full_pipeline.fit(X_train, y_train)

    # 9. Save Models & Metadata
    model_path = os.path.join(models_dir, "best_model.pkl")
    prep_path = os.path.join(models_dir, "preprocessing.pkl")
    pipeline_path = os.path.join(models_dir, "full_pipeline.pkl")
    meta_path = os.path.join(models_dir, "model_metadata.json")

    joblib.dump(best_estimator, model_path)
    joblib.dump({"preprocessor": preprocessor, "feature_engineer": fe}, prep_path)
    joblib.dump(full_pipeline, pipeline_path)

    metadata = {
        "best_model": best_model_name,
        "best_r2": round(float(best_r2), 4),
        "models_benchmarking": results,
        "top_feature_importances": top_features,
        "total_samples": len(df),
        "train_samples": len(X_train),
        "test_samples": len(X_test),
        "features_used": ALL_RAW_FEATURES
    }

    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=4)

    print(f"[+] Saved best model to: {model_path}")
    print(f"[+] Saved preprocessing to: {prep_path}")
    print(f"[+] Saved full pipeline to: {pipeline_path}")
    print(f"[+] Saved metadata to: {meta_path}")

    # 10. Generate & Save Performance Charts
    generate_training_charts(
        results=results,
        top_features=top_features,
        y_test=y_test,
        y_pred=best_estimator.predict(X_test_transformed),
        best_model_name=best_model_name,
        charts_dir=charts_dir
    )

    return metadata


def generate_training_charts(results, top_features, y_test, y_pred, best_model_name, charts_dir):
    """
    Plots and exports training analysis graphs.
    """
    sns.set_theme(style="whitegrid", palette="muted")
    plt.rcParams.update({"font.family": "sans-serif", "font.size": 10})

    # Chart 1: Model Comparison (R² & MAE)
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    model_names = list(results.keys())
    r2_scores = [results[m]["r2"] for m in model_names]
    mae_scores = [results[m]["mae"] / 100000 for m in model_names]  # In Lakhs

    colors = ["#3498db" if m != best_model_name else "#2ecc71" for m in model_names]

    axes[0].barh(model_names, r2_scores, color=colors)
    axes[0].set_xlim(0, 1.05)
    axes[0].set_xlabel("R² Score (Higher is Better)")
    axes[0].set_title("Model R² Performance Comparison", fontweight="bold")
    for i, v in enumerate(r2_scores):
        axes[0].text(v + 0.02, i, f"{v:.4f}", va="center", fontweight="bold")

    axes[1].barh(model_names, mae_scores, color="#e74c3c")
    axes[1].set_xlabel("MAE in ₹ Lakhs (Lower is Better)")
    axes[1].set_title("Model Mean Absolute Error (MAE)", fontweight="bold")
    for i, v in enumerate(mae_scores):
        axes[1].text(v + 0.02, i, f"₹{v:.2f}L", va="center", fontweight="bold")

    plt.tight_layout()
    comp_path = os.path.join(charts_dir, "model_comparison.png")
    plt.savefig(comp_path, dpi=150)
    plt.close()
    print(f"[+] Saved chart: {comp_path}")

    # Chart 2: Top Feature Importance
    if top_features:
        fig, ax = plt.subplots(figsize=(10, 6))
        feats = [f["Feature"].replace("cat__", "").replace("num__", "") for f in reversed(top_features[:10])]
        imps = [f["Importance"] for f in reversed(top_features[:10])]

        ax.barh(feats, imps, color="#1abc9c")
        ax.set_xlabel("Relative Importance Weight")
        ax.set_title(f"Top 10 Feature Importances ({best_model_name})", fontweight="bold")
        for i, v in enumerate(imps):
            ax.text(v + 0.002, i, f"{v:.3f}", va="center", fontsize=9)

        plt.tight_layout()
        fi_path = os.path.join(charts_dir, "feature_importance.png")
        plt.savefig(fi_path, dpi=150)
        plt.close()
        print(f"[+] Saved chart: {fi_path}")

    # Chart 3: Actual vs Predicted Scatter Plot
    fig, ax = plt.subplots(figsize=(8, 6))
    y_test_lakhs = y_test / 100000
    y_pred_lakhs = y_pred / 100000

    ax.scatter(y_test_lakhs, y_pred_lakhs, alpha=0.5, color="#2980b9", edgecolors="none", s=25)
    max_val = max(y_test_lakhs.max(), y_pred_lakhs.max())
    ax.plot([0, max_val], [0, max_val], "r--", linewidth=2, label="Perfect Prediction Line (y = x)")

    ax.set_xlabel("Actual Selling Price (₹ Lakhs)", fontweight="bold")
    ax.set_ylabel("Predicted Selling Price (₹ Lakhs)", fontweight="bold")
    ax.set_title(f"Actual vs Predicted Valuation ({best_model_name})", fontweight="bold")
    ax.legend()
    plt.tight_layout()
    avp_path = os.path.join(charts_dir, "actual_vs_predicted.png")
    plt.savefig(avp_path, dpi=150)
    plt.close()
    print(f"[+] Saved chart: {avp_path}")


if __name__ == "__main__":
    train_and_evaluate_models()
