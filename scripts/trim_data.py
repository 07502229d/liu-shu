#!/usr/bin/env python3
"""Trim the raw on.cc fetch to the app's verified range (02/053 onwards) and
patch 24/115, which on.cc lacks, from data/patch_24115.json (app record).
Writes site/data/draws.json used by the site builder and the apps."""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
raw = json.load(open(os.path.join(ROOT, "site/data/draws_raw.json"), encoding="utf-8"))
patch = json.load(open(os.path.join(ROOT, "data/patch_24115.json"), encoding="utf-8"))
draws = [d for d in raw["draws"] if d["drawId"] >= 2002053]
ids = {d["id"] for d in draws}
if patch["id"] not in ids:
    draws.append(patch)
draws.sort(key=lambda r: r["drawId"])
out = {"meta": {"source": "on.cc 東網查績王 public API; range aligned with the 六叔 apps (02/053 onwards); 24/115 patched from app record. All results subject to HKJC official records.",
                "count": len(draws), "earliest": draws[0]["id"], "earliest_date": draws[0]["date"],
                "latest": draws[-1]["id"], "latest_date": draws[-1]["date"]},
       "draws": draws}
json.dump(out, open(os.path.join(ROOT, "site/data/draws.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("trimmed:", out["meta"])
