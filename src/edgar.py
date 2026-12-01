import json
from pathlib import Path
import requests

HEADERS = {"User-Agent": "Sebastian Anderson sebastiananderson2027@u.northwestern.edu"}
RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"


def get_cik(ticker):
    """Return the SEC CIK (an int) for a ticker like 'MH'."""
    tickers = requests.get("https://www.sec.gov/files/company_tickers.json", headers=HEADERS).json()
    for entry in tickers.values():
        if entry["ticker"] == ticker.upper():
            return int(entry["cik_str"])
    raise ValueError(f"Ticker {ticker} not found")


def get_company_facts(cik):
    """Return company facts for a CIK, using a cached copy in data/raw/ if one exists."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    path = RAW_DIR / f"CIK{cik:010d}.json"

    if path.exists():
        with open(path) as f:
            return json.load(f)

    url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"
    facts = requests.get(url, headers=HEADERS).json()
    with open(path, "w") as f:
        json.dump(facts, f)
    return facts