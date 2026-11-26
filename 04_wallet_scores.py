import numpy as np
import pandas as pd
from scipy.stats import binomtest
from statsmodels.stats.multitest import multipletests
from api import pick

T = pd.Timestamp("2025-08-07 17:00", tz="UTC")   # same as before: EDIT
H = pd.Timestamp("2025-08-05 20:00", tz="UTC")
WINNER = "7 August"

df = pd.read_csv("data/trades.csv")
tcol = pick(df, "timestamp", "time", "created_at", "matchTime")
wcol = pick(df, "proxyWallet", "wallet", "user", "taker", "maker")
scol_side = pick(df, "side")
pcol = pick(df, "price")
zcol = pick(df, "size", "amount", "shares")

ts = df[tcol]
df["t"] = pd.to_datetime(ts, unit="s", utc=True) if np.issubdtype(ts.dtype, np.number) \
    else pd.to_datetime(ts, utc=True)

# a "bullish on the winner" trade: BUY on the winning market, before the hint
df["on_winner"] = df["question"].str.contains(WINNER, na=False)
early = df[(df["t"] < H) & (df[scol_side].str.upper() == "BUY")].copy()
early["hit"] = early["on_winner"]

base_rate = early["hit"].mean()
print(f"Base rate of early buys landing on the winner: {base_rate:.1%}")

res = []
for wallet, g in early.groupby(wcol):
    if len(g) < 5:                       # need enough trades to test
        continue
    k, n = int(g["hit"].sum()), len(g)
    p = binomtest(k, n, base_rate, alternative="greater").pvalue
    res.append({"wallet": wallet, "n": n, "hits": k, "p": p,
                "usd": float((g[pcol] * g[zcol]).sum())})

out = pd.DataFrame(res)
if out.empty:
    raise SystemExit("No wallets with 5+ early trades. Lower the threshold.")
out["q"] = multipletests(out["p"], method="fdr_bh")[1]   # Benjamini-Hochberg

print(f"\nWallets tested: {len(out)}")
print(f"Significant at 10% FDR: {(out['q'] < 0.10).sum()}")
print(f"Share of early volume from those wallets: "
      f"{out.loc[out['q'] < 0.10, 'usd'].sum() / out['usd'].sum():.1%}")
# Report AGGREGATES only. Never name or publish a wallet as an "insider".