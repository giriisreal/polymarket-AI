import json
import pandas as pd
from api import get, DATA

ev = json.load(open("data/event.json"))
rows = []

for m in ev["markets"]:
    cond = m["conditionId"]
    cursor = None
    while True:
        params = {"condition": cond, "limit": 1000}
        if cursor:
            params["cursor"] = cursor
        res = get(f"{DATA}/trades", params)
        batch = res.get("data") or []
        for t in batch:
            t["question"] = m.get("question")
            t["condition"] = cond
        rows += batch
        pg = res.get("pagination") or {}
        cursor = pg.get("next_cursor")
        if not batch or not pg.get("has_more"):
            break
    print(m.get("question"), len(rows))

df = pd.DataFrame(rows)
df.to_csv("data/trades.csv", index=False)
print(df.columns.tolist())
print(df.head())