"""Hotel booking cancellation analysis. Run: python analysis.py"""
import sqlite3, re
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

raw = pd.read_csv("data/hotels.csv")

# Cleaning
df = raw.copy()
df["children"] = df["children"].fillna(0)
df["country"] = df["country"].fillna("Unknown")
guests = df[["adults", "children", "babies"]].sum(axis=1)
df = df[(guests > 0) & df["adr"].between(0, 1000)]   # drop empty / impossible rows
df["nights"] = df["stays_in_week_nights"] + df["stays_in_weekend_nights"]
print(f"Rows: {len(raw):,} raw -> {len(df):,} clean")

# Exact duplicates are kept: there is no booking ID, so they may be group bookings.
# Sensitivity check:
print(f"Cancel rate: {df.is_canceled.mean():.1%} (all), "
      f"{df.drop_duplicates().is_canceled.mean():.1%} (deduplicated)")

con = sqlite3.connect(":memory:")
df.to_sql("bookings", con, index=False)
results = {}
for block in open("sql/queries.sql").read().split("-- name: ")[1:]:
    name, query = block.split("\n", 1)
    results[name] = pd.read_sql(query, con)
    print(f"\n== {name} ==\n{results[name].to_string(index=False)}")

def chart(name, x, title):
    r = results[name]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.barh(r[x].astype(str), r["cancel_pct"], color="#2a6f97")
    ax.bar_label(bars, fmt="%.0f%%", padding=3)
    ax.invert_yaxis()
    ax.set(title=title, xlabel="Cancellation rate (%)")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(f"charts/{name}.png", dpi=150)
    plt.close(fig)

chart("lead_time", "lead_band", "Cancellation rate by lead time")
chart("segment", "market_segment", "Cancellation rate by market segment")
chart("special_requests", "requests_3_means_3plus", "Cancellation rate by special requests")
