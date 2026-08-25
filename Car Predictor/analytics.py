"""
=============================================================================
Market Analytics & Visualization Generator
Module: analytics.py
=============================================================================
Generates Matplotlib and Seaborn charts based on live dataset and model outputs:
1. Brand vs Average Price
2. Engine CC vs Price (with polynomial/linear trendline)
3. Year / Age vs Price
4. Kilometers Driven vs Price
5. Fuel Type vs Average Price
6. Transmission vs Average Price
7. Feature Importance Ranking
8. Model Comparison (R² & MAE)
9. Actual vs Predicted Price Scatter Plot
Supports Dark/Light theme styling for CustomTkinter GUI integration.
=============================================================================
"""

import os
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.figure import Figure


def set_plot_theme(fig: Figure, ax, is_dark: bool = True):
    """
    Applies modern dark/light styling to Matplotlib figures.
    """
    bg_color = "#1a1c23" if is_dark else "#f8f9fa"
    card_color = "#24283b" if is_dark else "#ffffff"
    text_color = "#e2e8f0" if is_dark else "#1a202c"
    grid_color = "#333a4d" if is_dark else "#e2e8f0"

    fig.patch.set_facecolor(bg_color)
    if isinstance(ax, np.ndarray) or isinstance(ax, list):
        for a in ax:
            a.set_facecolor(card_color)
            a.tick_params(colors=text_color, labelsize=9)
            a.xaxis.label.set_color(text_color)
            a.yaxis.label.set_color(text_color)
            a.title.set_color(text_color)
            for spine in a.spines.values():
                spine.set_color(grid_color)
            a.grid(True, linestyle="--", alpha=0.4, color=grid_color)
    else:
        ax.set_facecolor(card_color)
        ax.tick_params(colors=text_color, labelsize=9)
        ax.xaxis.label.set_color(text_color)
        ax.yaxis.label.set_color(text_color)
        ax.title.set_color(text_color)
        for spine in ax.spines.values():
            spine.set_color(grid_color)
        ax.grid(True, linestyle="--", alpha=0.4, color=grid_color)


def plot_brand_vs_price(df: pd.DataFrame, is_dark: bool = True) -> Figure:
    """
    Brand vs Average Market Price bar chart.
    """
    fig = Figure(figsize=(8, 4.5), dpi=100)
    ax = fig.add_subplot(111)

    brand_avg = df.groupby("Brand")["Selling_Price"].mean().reset_index()
    brand_avg["Selling_Price_Lakhs"] = brand_avg["Selling_Price"] / 100000.0
    brand_avg = brand_avg.sort_values("Selling_Price_Lakhs", ascending=True)

    colors = sns.color_palette("mako", len(brand_avg))
    bars = ax.barh(brand_avg["Brand"], brand_avg["Selling_Price_Lakhs"], color=colors)

    for bar in bars:
        w = bar.get_width()
        ax.text(w + 0.5, bar.get_y() + bar.get_height() / 2, f"₹{w:.1f}L",
                va="center", ha="left", color="#38bdf8" if is_dark else "#0284c7", fontsize=8.5, fontweight="bold")

    ax.set_xlabel("Average Selling Price (₹ in Lakhs)", fontweight="bold")
    ax.set_title("Brand vs Average Resale Valuation", fontweight="bold", fontsize=12)
    ax.set_xlim(0, brand_avg["Selling_Price_Lakhs"].max() * 1.15)
    set_plot_theme(fig, ax, is_dark)
    fig.tight_layout()
    return fig


def plot_engine_vs_price(df: pd.DataFrame, is_dark: bool = True) -> Figure:
    """
    Engine CC vs Price scatter plot with trendline.
    """
    fig = Figure(figsize=(8, 4.5), dpi=100)
    ax = fig.add_subplot(111)

    # Filter non-zero engines (exclude EV for CC plot)
    valid_df = df[df["Engine_CC"] > 0].copy()
    valid_df["Price_Lakhs"] = valid_df["Selling_Price"] / 100000.0

    ax.scatter(valid_df["Engine_CC"], valid_df["Price_Lakhs"], alpha=0.45,
               color="#38bdf8" if is_dark else "#0284c7", edgecolors="none", s=28)

    # Add trendline
    z = np.polyfit(valid_df["Engine_CC"], valid_df["Price_Lakhs"], 2)
    p = np.poly1d(z)
    x_line = np.linspace(valid_df["Engine_CC"].min(), valid_df["Engine_CC"].max(), 200)
    ax.plot(x_line, p(x_line), color="#f43f5e", linewidth=2.5, label="Market Valuation Trend")

    ax.set_xlabel("Engine Capacity (CC)", fontweight="bold")
    ax.set_ylabel("Selling Price (₹ in Lakhs)", fontweight="bold")
    ax.set_title("Engine Displacement (CC) vs Market Price", fontweight="bold", fontsize=12)
    ax.legend(facecolor="#24283b" if is_dark else "#ffffff", edgecolor="none", labelcolor="#e2e8f0" if is_dark else "#1a202c")
    set_plot_theme(fig, ax, is_dark)
    fig.tight_layout()
    return fig


def plot_year_vs_price(df: pd.DataFrame, is_dark: bool = True) -> Figure:
    """
    Manufacturing Year vs Selling Price box/strip distribution.
    """
    fig = Figure(figsize=(8, 4.5), dpi=100)
    ax = fig.add_subplot(111)

    df_copy = df.copy()
    df_copy["Price_Lakhs"] = df_copy["Selling_Price"] / 100000.0

    year_stats = df_copy.groupby("Year")["Price_Lakhs"].mean().reset_index()

    ax.plot(year_stats["Year"], year_stats["Price_Lakhs"], marker="o", linewidth=3,
            color="#10b981", markersize=7, label="Average Resale Price")
    ax.fill_between(year_stats["Year"], 0, year_stats["Price_Lakhs"], alpha=0.2, color="#10b981")

    for _, row in year_stats.iterrows():
        ax.text(row["Year"], row["Price_Lakhs"] + 0.6, f"₹{row['Price_Lakhs']:.1f}L",
                ha="center", va="bottom", color="#10b981", fontsize=8, fontweight="bold")

    ax.set_xlabel("Manufacturing Year", fontweight="bold")
    ax.set_ylabel("Average Price (₹ in Lakhs)", fontweight="bold")
    ax.set_title("Manufacturing Year vs Resale Price (Depreciation Trend)", fontweight="bold", fontsize=12)
    ax.set_ylim(0, year_stats["Price_Lakhs"].max() * 1.25)
    set_plot_theme(fig, ax, is_dark)
    fig.tight_layout()
    return fig


def plot_km_vs_price(df: pd.DataFrame, is_dark: bool = True) -> Figure:
    """
    Kilometers Driven vs Price scatter plot.
    """
    fig = Figure(figsize=(8, 4.5), dpi=100)
    ax = fig.add_subplot(111)

    df_copy = df.copy()
    df_copy["Price_Lakhs"] = df_copy["Selling_Price"] / 100000.0
    df_copy["KM_Thousands"] = df_copy["Kilometers_Driven"] / 1000.0

    ax.scatter(df_copy["KM_Thousands"], df_copy["Price_Lakhs"], alpha=0.45,
               color="#a855f7" if is_dark else "#7c3aed", edgecolors="none", s=25)

    # Trendline
    z = np.polyfit(df_copy["KM_Thousands"], df_copy["Price_Lakhs"], 1)
    p = np.poly1d(z)
    x_line = np.linspace(df_copy["KM_Thousands"].min(), df_copy["KM_Thousands"].max(), 100)
    ax.plot(x_line, p(x_line), color="#eab308", linewidth=2.5, label="Odometer Depreciation Slope")

    ax.set_xlabel("Kilometers Driven (in Thousands km)", fontweight="bold")
    ax.set_ylabel("Selling Price (₹ in Lakhs)", fontweight="bold")
    ax.set_title("Odometer Reading vs Market Valuation", fontweight="bold", fontsize=12)
    ax.legend(facecolor="#24283b" if is_dark else "#ffffff", edgecolor="none", labelcolor="#e2e8f0" if is_dark else "#1a202c")
    set_plot_theme(fig, ax, is_dark)
    fig.tight_layout()
    return fig


def plot_fuel_and_transmission(df: pd.DataFrame, is_dark: bool = True) -> Figure:
    """
    Fuel Type and Transmission average price bar charts.
    """
    fig = Figure(figsize=(8, 4.5), dpi=100)
    axes = fig.subplots(1, 2)

    df_copy = df.copy()
    df_copy["Price_Lakhs"] = df_copy["Selling_Price"] / 100000.0

    # Fuel type
    fuel_avg = df_copy.groupby("Fuel_Type")["Price_Lakhs"].mean().reset_index().sort_values("Price_Lakhs", ascending=False)
    bars1 = axes[0].bar(fuel_avg["Fuel_Type"], fuel_avg["Price_Lakhs"], color=["#38bdf8", "#10b981", "#f59e0b", "#a855f7", "#ec4899"][:len(fuel_avg)])
    axes[0].set_title("Average Price by Fuel Type", fontweight="bold", fontsize=11)
    axes[0].set_ylabel("Average Price (₹ Lakhs)", fontweight="bold")
    axes[0].tick_params(axis="x", rotation=25)
    for b in bars1:
        h = b.get_height()
        axes[0].text(b.get_x() + b.get_width() / 2, h + 0.3, f"₹{h:.1f}L", ha="center", va="bottom", fontsize=8.5, fontweight="bold")

    # Transmission
    trans_avg = df_copy.groupby("Transmission")["Price_Lakhs"].mean().reset_index()
    bars2 = axes[1].bar(trans_avg["Transmission"], trans_avg["Price_Lakhs"], color=["#6366f1", "#14b8a6"])
    axes[1].set_title("Manual vs Automatic Resale", fontweight="bold", fontsize=11)
    axes[1].set_ylabel("Average Price (₹ Lakhs)", fontweight="bold")
    for b in bars2:
        h = b.get_height()
        axes[1].text(b.get_x() + b.get_width() / 2, h + 0.3, f"₹{h:.1f}L", ha="center", va="bottom", fontsize=8.5, fontweight="bold")

    set_plot_theme(fig, axes, is_dark)
    fig.tight_layout()
    return fig


def plot_feature_importance_figure(top_features: list, is_dark: bool = True) -> Figure:
    """
    Feature Importance Bar Chart.
    """
    fig = Figure(figsize=(8, 4.5), dpi=100)
    ax = fig.add_subplot(111)

    if not top_features:
        ax.text(0.5, 0.5, "Feature importance data not available.\nPlease train model first.",
                ha="center", va="center", color="#94a3b8")
        set_plot_theme(fig, ax, is_dark)
        return fig

    # Take top 10
    feats = [f["Feature"].replace("cat__", "").replace("num__", "") for f in reversed(top_features[:10])]
    imps = [f["Importance"] for f in reversed(top_features[:10])]

    colors = sns.color_palette("viridis", len(feats))
    bars = ax.barh(feats, imps, color=colors)

    for bar in bars:
        w = bar.get_width()
        ax.text(w + 0.003, bar.get_y() + bar.get_height() / 2, f"{w:.3f}",
                va="center", ha="left", color="#38bdf8" if is_dark else "#0284c7", fontsize=8.5, fontweight="bold")

    ax.set_xlabel("Relative Feature Importance", fontweight="bold")
    ax.set_title("Top 10 Factors Influencing Car Valuation", fontweight="bold", fontsize=12)
    ax.set_xlim(0, max(imps) * 1.2)
    set_plot_theme(fig, ax, is_dark)
    fig.tight_layout()
    return fig


def plot_model_comparison_figure(metadata: dict, is_dark: bool = True) -> Figure:
    """
    Model Benchmarking R² & MAE chart.
    """
    fig = Figure(figsize=(8, 4.5), dpi=100)
    axes = fig.subplots(1, 2)

    benchmarking = metadata.get("models_benchmarking", {})
    if not benchmarking:
        axes[0].text(0.5, 0.5, "No benchmarking data.", ha="center")
        set_plot_theme(fig, axes, is_dark)
        return fig

    model_names = list(benchmarking.keys())
    short_names = [m.replace(" Regressor", "") for m in model_names]
    r2_scores = [benchmarking[m]["r2"] for m in model_names]
    mae_lakhs = [benchmarking[m]["mae"] / 100000.0 for m in model_names]

    best_name = metadata.get("best_model", "")
    colors = ["#10b981" if m == best_name else "#38bdf8" for m in model_names]

    # R2 Subplot
    bars1 = axes[0].barh(short_names, r2_scores, color=colors)
    axes[0].set_title("Model R² Score (Higher is Better)", fontweight="bold", fontsize=11)
    axes[0].set_xlim(0, 1.1)
    for b in bars1:
        w = b.get_width()
        axes[0].text(w + 0.02, b.get_y() + b.get_height() / 2, f"{w:.4f}", va="center", fontsize=8.5, fontweight="bold")

    # MAE Subplot
    bars2 = axes[1].barh(short_names, mae_lakhs, color="#f43f5e")
    axes[1].set_title("Mean Absolute Error (Lower is Better)", fontweight="bold", fontsize=11)
    axes[1].set_xlabel("MAE (₹ in Lakhs)")
    for b in bars2:
        w = b.get_width()
        axes[1].text(w + 0.02, b.get_y() + b.get_height() / 2, f"₹{w:.2f}L", va="center", fontsize=8.5, fontweight="bold")

    set_plot_theme(fig, axes, is_dark)
    fig.tight_layout()
    return fig
