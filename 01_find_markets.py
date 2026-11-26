import json
import os
from api import get, GAMMA

os.makedirs("data", exist_ok=True)
QUERY = "GPT-5 release"          # try also: "Gemini release", "Claude release"

res = get(f"{GAMMA}/public-search", {"q": QUERY})
events = res.get("events", [])

for i, ev in enumerate(events[:15]):
    print(i, ev.get("title"), "| closed:", ev.get("closed"), "| markets:", len(ev.get("markets", [])))

pick = int(input("Choose event number: "))
ev = events[pick]
json.dump(ev, open("data/event.json", "w"), indent=2)

for m in ev["markets"]:
    print(m.get("question"), "|", m.get("conditionId"))
print("\nKeys on a market:", list(ev["markets"][0].keys()))