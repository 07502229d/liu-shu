#!/usr/bin/env python3
"""Fetch full Mark Six history from the on.cc (東網查績王) public JSON API
and write a normalized draws.json for the static site / apps.
Source page: https://win.on.cc/marksix/database.html
API: https://win.on.cc/api/marksix/v1/list/result?fromDate=YYYY0101&toDate=YYYY1231
"""
import json, sys, time, urllib.request
from datetime import datetime, timezone, timedelta

API = "https://win.on.cc/api/marksix/v1/list/result"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
HKT = timezone(timedelta(hours=8))

def fetch_year(year):
    url = f"{API}?fromDate={year}0101&toDate={year}1231"
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r).get("result", [])

def fmt_id(draw_id):
    year, seq = divmod(int(draw_id), 1000)
    return f"{year % 100:02d}/{seq:03d}"

def main():
    draws = {}
    for year in range(2002, 2027):
        rows = fetch_year(year)
        for row in rows:
            nums = [int(x) for x in str(row["numbers"]).split(",")]
            if len(nums) != 7:
                continue
            d = str(row["drawDate"])
            rec = {
                "id": fmt_id(row["drawId"]),
                "drawId": int(row["drawId"]),
                "date": f"{d[0:4]}-{d[4:6]}-{d[6:8]}",
                "numbers": nums[:6],
                "special": nums[6],
                "firstPrize": row.get("firstPrize") or 0,
                "winUnit": str(row.get("winUnit", "")),
                "snowball": row.get("snowballName") or "",
            }
            draws[rec["id"]] = rec
        print(f"{year}: {len(rows)} rows, total so far {len(draws)}", file=sys.stderr)
        time.sleep(0.3)
    ordered = sorted(draws.values(), key=lambda r: r["drawId"])
    out = {
        "meta": {
            "source": "on.cc 東網查績王 (win.on.cc) public API; results subject to HKJC official records",
            "fetched_at": datetime.now(HKT).isoformat(timespec="seconds"),
            "count": len(ordered),
            "earliest": ordered[0]["id"] if ordered else None,
            "earliest_date": ordered[0]["date"] if ordered else None,
            "latest": ordered[-1]["id"] if ordered else None,
            "latest_date": ordered[-1]["date"] if ordered else None,
        },
        "draws": ordered,
    }
    path = "site/data/draws_raw.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    print(json.dumps(out["meta"], ensure_ascii=False, indent=2))
    missing_24115 = "24/115" not in draws
    print("24/115 present:", not missing_24115)

if __name__ == "__main__":
    main()
