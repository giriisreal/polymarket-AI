import time
import requests

GAMMA = "https://gamma-api.polymarket.com"
DATA = "https://data-api.polymarket.com/v2"


def get(url, params=None, tries=4):
    for i in range(tries):
        try:
            r = requests.get(url, params=params, timeout=30)
            if r.status_code == 429:
                time.sleep(3 * (i + 1))
                continue
            r.raise_for_status()
            return r.json()
        except requests.RequestException:
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"Request failed: {url}")


def pick(df, *names):
    """Return the first column name that exists (field names vary)."""
    for n in names:
        if n in df.columns:
            return n
    raise KeyError(f"None of {names} in columns: {list(df.columns)}")