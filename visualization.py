"""
visualization.py — Модуль візуалізації даних.
"""

import os
import logging
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

logger = logging.getLogger(__name__)

sns.set_theme(style="whitegrid", palette="muted", font_scale=1.1)
plt.rcParams["figure.figsize"] = (10, 6)
plt.rcParams["figure.dpi"] = 120

RESULTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")

def _ensure_results_dir():
    os.makedirs(RESULTS_DIR, exist_ok=True)

def plot_discount_distribution(df: pd.DataFrame) -> str:
    _ensure_results_dir()
    promo = df[df["has_promo"]]
    if promo.empty: return ""

    fig, ax = plt.subplots()
    ax.hist(promo["discount_percent"], bins=15, color="#4CAF50", edgecolor="white", alpha=0.85)
    ax.axvline(promo["discount_percent"].mean(), color="#F44336", linestyle="--", linewidth=2, label=f'Середня: {promo["discount_percent"].mean():.1f}%')
    ax.set_xlabel("Знижка (%)")
    ax.set_ylabel("Кількість товарів")
    ax.set_title("Розподіл знижок серед акційних товарів")
    ax.legend()
    plt.tight_layout()

    path = os.path.join(RESULTS_DIR, "discount_distribution.png")
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path

def plot_price_vs_discount(df: pd.DataFrame) -> str:
    _ensure_results_dir()
    promo = df[df["has_promo"]]
    if promo.empty: return ""

    fig, ax = plt.subplots()
    scatter = ax.scatter(promo["new_price"], promo["discount_percent"], c=promo["discount_percent"], cmap="RdYlGn", s=60, alpha=0.7, edgecolors="gray")
    plt.colorbar(scatter, ax=ax, label="Знижка (%)")

    if len(promo) > 2:
        z = np.polyfit(promo["new_price"], promo["discount_percent"], 1)
        p = np.poly1d(z)
        x_line = np.linspace(promo["new_price"].min(), promo["new_price"].max(), 100)
        ax.plot(x_line, p(x_line), "--", color="#FF5722", linewidth=2, label="Тренд")
        ax.legend()

    ax.set_xlabel("Ціна (грн)")
    ax.set_ylabel("Знижка (%)")
    ax.set_title("Залежність знижки від ціни товару")
    plt.tight_layout()

    path = os.path.join(RESULTS_DIR, "price_vs_discount.png")
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path

def build_all_charts(df: pd.DataFrame) -> list[str]:
    logger.info("\n=== Побудова графіків ===")
    paths = []
    charts = [
        ("Розподіл знижок", plot_discount_distribution),
        ("Ціна vs Знижка", plot_price_vs_discount)
    ]

    for name, func in charts:
        path = func(df)
        if path:
            paths.append(path)
            print(f"  ✅ {name} → {os.path.basename(path)}")
            
    return paths