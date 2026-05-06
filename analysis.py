"""
analysis.py — Модуль аналізу даних та прийняття рішень.
Реалізує EDA (Exploratory Data Analysis), статистичний аналіз
та скоринговий алгоритм вибору найвигіднішого товару.
"""

import logging
import numpy as np
import pandas as pd
from tabulate import tabulate

logger = logging.getLogger(__name__)

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    logger.info("=== Очищення та обробка даних ===")
    if df.empty:
        return df

    initial_count = len(df)
    df = df.drop_duplicates(subset=["title"], keep="first").copy()
    logger.info(f"Видалено дублікатів: {initial_count - len(df)}")

    # Обчислення знижки у відсотках
    df["discount_percent"] = np.where(
        df["has_promo"],
        ((df["old_price"] - df["new_price"]) / df["old_price"] * 100).round(1),
        0.0,
    )

    # Абсолютна економія (грн)
    df["savings"] = np.where(
        df["has_promo"],
        (df["old_price"] - df["new_price"]).round(0),
        0.0,
    )

    return df.reset_index(drop=True)

def run_eda(df: pd.DataFrame) -> dict:
    logger.info("\n=== Exploratory Data Analysis (EDA) ===")
    if df.empty:
        return {}

    total = len(df)
    promo_df = df[df["has_promo"]]
    promo_count = len(promo_df)
    no_promo_count = total - promo_count

    stats = {
        "total_products": total,
        "promo_count": promo_count,
        "promo_share_percent": round(promo_count / total * 100, 1) if total > 0 else 0,
    }

    print("\n" + "=" * 60)
    print("📊 ЗАГАЛЬНА СТАТИСТИКА")
    print("=" * 60)
    print(f"  Всього товарів:            {total}")
    print(f"  З акційною ціною:          {promo_count} ({stats['promo_share_percent']}%)")
    print(f"  Без акції:                 {no_promo_count}")

    print("\n📈 Статистика цін (describe):")
    desc = df[["old_price", "new_price"]].describe().round(1)
    print(tabulate(desc, headers="keys", tablefmt="pretty", floatfmt=".1f"))

    if promo_count > 0:
        disc = promo_df["discount_percent"]
        print("\n💰 Статистика знижок (акційні товари):")
        print(f"  Середня знижка:           {round(disc.mean(), 1)}%")
        print(f"  Макс. знижка:             {round(disc.max(), 1)}%")
        print(f"  Макс. економія:           {round(promo_df['savings'].max(), 0)} грн")

    print("=" * 60)
    return stats

def find_best_deal(df: pd.DataFrame, top_n: int = 5, w_discount: float = 0.5, w_rating: float = 0.3, w_reviews: float = 0.2) -> pd.DataFrame:
    logger.info("\n=== Алгоритм вибору найвигіднішої пропозиції ===")
    promo_df = df[df["has_promo"]].copy()

    if promo_df.empty:
        return pd.DataFrame()

    def normalize(series: pd.Series) -> pd.Series:
        min_val, max_val = series.min(), series.max()
        if max_val == min_val:
            return pd.Series(0.5, index=series.index)
        return (series - min_val) / (max_val - min_val)

    promo_df["norm_discount"] = normalize(promo_df["discount_percent"])
    promo_df["norm_rating"] = normalize(promo_df["rating"])
    promo_df["norm_reviews"] = normalize(promo_df["reviews"].astype(float))

    promo_df["score"] = (
        w_discount * promo_df["norm_discount"] +
        w_rating * promo_df["norm_rating"] +
        w_reviews * promo_df["norm_reviews"]
    ).round(3)

    top = promo_df.sort_values("score", ascending=False).head(top_n)

    print("\n" + "=" * 60)
    print(f"🏆 ТОП-{min(top_n, len(top))} НАЙВИГІДНІШИХ ПРОПОЗИЦІЙ")
    print("=" * 60)
    
    display_df = top[["title", "new_price", "discount_percent", "rating", "reviews", "score"]].copy()
    display_df.columns = ["Назва", "Ціна (грн)", "Знижка (%)", "Рейтинг", "Відгуки", "Скор"]
    print(tabulate(display_df, headers="keys", tablefmt="pretty", floatfmt=".1f", showindex=False))

    return top