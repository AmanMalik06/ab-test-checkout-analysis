"""
Simulated data for a checkout A/B test.

The story: an online shop tested a one-page checkout (variant B) against the
existing three-step checkout (A) for 4 weeks. Users were randomised 50/50 at
their first visit during the test.

Things I built in so the analysis has something to find:
  - a small true lift in conversion overall (~+0.9pp on a ~11% base)
  - the lift is mostly on mobile; desktop is roughly flat
  - B slightly lowers average order value (fewer upsell prompts on one page)
  - pre-experiment spend that correlates with in-test spend (for CUPED)
  - a novelty bump in week 1

Run: python data/generate_data.py
"""
import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(11)
OUT = Path(__file__).parent
N = 48000

start = pd.Timestamp("2025-03-03")
first_seen = start + pd.to_timedelta(rng.integers(0, 28 * 24 * 60, N), unit="m")
device = rng.choice(["mobile", "desktop", "tablet"], N, p=[0.58, 0.36, 0.06])
country = rng.choice(["UK", "DE", "FR", "NL", "IE"], N, p=[0.5, 0.2, 0.14, 0.09, 0.07])
returning = rng.random(N) < 0.38
variant = rng.choice(["A", "B"], N)

# pre-period spend (last 90 days before test) - only returning users have any
pre_spend = np.where(returning, rng.gamma(1.4, 45, N) * (rng.random(N) < 0.7), 0).round(2)

base = 0.085 + 0.05 * returning + 0.03 * (device == "desktop") + 0.0006 * np.minimum(pre_spend, 300)
lift = np.select([device == "mobile", device == "tablet"], [0.016, 0.006], default=0.001)
week = ((first_seen - start).days // 7) + 1
novelty = np.where(week == 1, 0.006, 0.0)
p = base + (variant == "B") * (lift + novelty * (device == "mobile"))
converted = rng.random(N) < p

aov_mu = 55 + 0.6 * np.minimum(pre_spend, 400) + 10 * (device == "desktop")
aov = rng.gamma(6, aov_mu / 6) * np.where(variant == "B", 0.97, 1.0)
revenue = np.where(converted, aov, 0).round(2)
sessions = 1 + rng.poisson(1.2 + 1.5 * returning)

df = pd.DataFrame({
    "user_id": [f"U{1000000 + i}" for i in range(N)],
    "first_seen": first_seen.floor("s"),
    "variant": variant,
    "device": device,
    "country": country,
    "is_returning": returning.astype(int),
    "pre_period_spend": pre_spend,
    "sessions": sessions,
    "converted": converted.astype(int),
    "revenue": revenue,
}).sort_values("first_seen")

# a handful of internal/bot rows that should be filtered out
bots = df.sample(60, random_state=3).copy()
bots["user_id"] = [f"QA{i:04d}" for i in range(60)]
bots["sessions"] = rng.integers(40, 200, 60)
df = pd.concat([df, bots]).sort_values("first_seen")
df.to_csv(OUT / "experiment_users.csv", index=False)
print(df.shape, df.groupby("variant")[["converted", "revenue"]].mean())
