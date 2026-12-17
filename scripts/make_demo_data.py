"""Generate a realistic demo dataset for screenshots and testing."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 300

dates = pd.date_range("2026-01-01", "2026-06-30", freq="D")
df = pd.DataFrame(
    {
        "order_date": rng.choice(dates, n),
        "region": rng.choice(["North", "South", "East", "West"], n, p=[0.35, 0.25, 0.2, 0.2]),
        "category": rng.choice(["Electronics", "Clothing", "Grocery", "Furniture"], n),
        "units": rng.integers(1, 30, n),
        "unit_price": rng.uniform(5, 500, n).round(2),
    }
)
df["sales"] = (df["units"] * df["unit_price"]).round(2)
df["order_date"] = pd.to_datetime(df["order_date"]).dt.strftime("%Y-%m-%d")

# A few missing values and duplicates so the cleaning tab has something to do
df.loc[rng.choice(n, 12, replace=False), "region"] = None
df.loc[rng.choice(n, 8, replace=False), "unit_price"] = None
df = pd.concat([df, df.sample(5, random_state=1)])

df.sort_values("order_date").to_csv("sample_data/demo_sales.csv", index=False)
print(f"Saved {len(df)} rows to sample_data/demo_sales.csv")