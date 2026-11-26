import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from api import pick

T = pd.Timestamp("2025-08-07 17:00", tz="UTC")   # announcement: EDIT
H = pd.Timestamp("2025-08-05 20:00", tz="UTC")   # first public hint: EDIT
WINNER = "7 August"                              # text found in the winning market's question: EDIT

df = pd.read_csv("data/trades.csv")
tcol = pick(df, "timestamp", "time", "created_at", "matchTime")
pcol = pick(df, "price")
scol = pick(df, "size", "amount", "shares")

ts = df[tcol]
df["t"] = pd.to_datetime(ts, unit="s", utc=True) if np.issubdtype(ts.dtype, np.number) \
    else pd.to_datetime(ts, utc=True)

m = df[df["question"].str.contains(WINNER, na=False)].sort_values("t")
m = m.set_index("t")

# volume-weighted hourly price
w = (m[pcol] * m[scol]).resample("1h").sum() / m[scol].resample("1h").sum()
price = w.ffill()

p0, pT = price.iloc[0], price.loc[:T].iloc[-1]
pH = price.loc[:H].iloc[-1]
total_move = pT - p0
before_hint = (pH - p0) / total_move if total_move else np.nan

print(f"Start {p0:.2f}  at hint {pH:.2f}  at announcement {pT:.2f}")
print(f"Share of the move that happened BEFORE the first public hint: {before_hint:.0%}")

# jump detection: hours with unusually large price changes
r = price.diff().dropna()
mad = np.median(np.abs(r - r.median()))
jumps = r[np.abs(r - r.median()) > 5 * mad]
print("\nJump hours (|move| > 5 MADs):")
print(jumps)

ax = price.plot(figsize=(9, 4), title=f"{WINNER} contract price")
ax.axvline(H, color="orange", ls="--", label="first public hint")
ax.axvline(T, color="red", ls="--", label="announcement")
ax.legend()
plt.savefig("data/price_event.png", dpi=150, bbox_inches="tight")
plt.show()