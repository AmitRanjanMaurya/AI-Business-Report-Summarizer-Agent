import os
import json
import pandas as pd
from datetime import timedelta
from sqlalchemy import create_engine
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
TABLE_NAME = "sales_data"   # apni table ka naam do

def load_data():
    engine = create_engine(DATABASE_URL)
    df = pd.read_sql(f"SELECT * FROM {TABLE_NAME}", engine)
    df["order_date"] = pd.to_datetime(df["order_date"])
    engine.dispose()
    return df

def compute_stats(df, current_start, current_end, previous_start, previous_end):
    current = df[(df["order_date"] >= current_start) & (df["order_date"] <= current_end)]
    previous = df[(df["order_date"] >= previous_start) & (df["order_date"] <= previous_end)]

    total_revenue = round(current["sales"].sum(), 2)
    prev_revenue = round(previous["sales"].sum(), 2)
    revenue_change_pct = round(((total_revenue - prev_revenue) / prev_revenue) * 100, 2) if prev_revenue else 0

    # category level
    cat_current = current.groupby("category")["sales"].sum().sort_values(ascending=False)
    cat_previous = previous.groupby("category")["sales"].sum()

    top_categories = [
        {"name": name, "revenue": round(val, 2)}
        for name, val in cat_current.head(3).items()
    ]
    if len(cat_current) > 3:
        bottom_categories = [
            {"name": name, "revenue": round(val, 2)}
            for name, val in cat_current.tail(3).items()
        ]
    else:
        bottom_categories = []

    # anomaly detection: koi category jo >20% gir gayi
    anomalies = []
    for cat in cat_current.index:
        if cat in cat_previous.index and cat_previous[cat] > 0:
            change = ((cat_current[cat] - cat_previous[cat]) / cat_previous[cat]) * 100
            if change <= -20:
                anomalies.append(f"{cat} revenue dropped {abs(round(change,1))}% vs last period")
            elif change >= 30:
                anomalies.append(f"{cat} revenue spiked {round(change,1)}% vs last period")

    # region level
    region_current = current.groupby("region")["sales"].sum().sort_values(ascending=False)
    top_regions = [
        {"name": name, "revenue": round(val, 2)}
        for name, val in region_current.head(3).items()
    ]

    # profit margin
    total_profit = round(current["profit"].sum(), 2)
    profit_margin = round((total_profit / total_revenue) * 100, 2) if total_revenue else 0
    print("DEBUG total_profit:", total_profit)

    # order volume
    order_count_current = len(current)
    order_count_previous = len(previous)
    order_change_pct = round(((order_count_current - order_count_previous) / order_count_previous) * 100, 2) if order_count_previous else 0

    west_pct = round((top_regions[0]["revenue"] / total_revenue) * 100, 2) if top_regions else 0

    stats = {
    "period": f"{current_start.date()} to {current_end.date()}",
    "total_revenue": total_revenue,
    "revenue_change_pct": revenue_change_pct,
    "top_categories": top_categories,
    "bottom_categories": bottom_categories,
    "top_regions": top_regions,
    "top_region_pct_of_total": west_pct,
    "anomalies": anomalies,
    "profit_margin_pct": profit_margin,
    "order_volume": order_count_current,
    "order_volume_change_pct": order_change_pct,
}
    return stats

if __name__ == "__main__":
    df = load_data()

    # example: pichle 7 din vs uske pehle 7 din
    current_end = df["order_date"].max()
    current_start = current_end - timedelta(days=6)
    previous_end = current_start - timedelta(days=1)
    previous_start = previous_end - timedelta(days=6)
    

    stats = compute_stats(df, current_start, current_end, previous_start, previous_end)
    print("Current:", current_start, "to", current_end)
    print("Previous:", previous_start, "to", previous_end)

    print(json.dumps(stats, indent=2))

    with open("sample_outputs/stats_output.json", "w") as f:
        json.dump(stats, f, indent=2)