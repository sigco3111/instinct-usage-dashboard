#!/usr/bin/env python3
"""Append or replace one day's record in data/usage.json (or usage_i2.json).

Usage:
    python3 scripts/append_day.py day.json                    # i1 -> data/usage.json
    python3 scripts/append_day.py day.json --instinct i2 # i2 (COMPANY) -> data/usage_i2.json

day.json shape:
    {
      "date": "2026-10-17",
      "total_percent": 7.2,
      "agents": [{"name": "...", "percent": 1.2}, ...]
    }

A record with an existing date is replaced, not duplicated.
"""
import argparse
import json
import pathlib
from datetime import datetime, timezone, timedelta

ROOT = pathlib.Path(__file__).resolve().parent.parent
FILES = {"i1": "usage.json", "i2": "usage_i2.json"}
KST = timezone(timedelta(hours=9))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("day_json")
    ap.add_argument("--instinct", choices=sorted(FILES), default="i1")
    args = ap.parse_args()
    data_file = ROOT / "data" / FILES[args.instinct]

    new_day = json.loads(pathlib.Path(args.day_json).read_text(encoding="utf-8"))
    keys = ("date", "total_percent") if args.instinct == "i2" else ("date", "total_percent", "agents")
    if args.instinct == "i2" and set(new_day) != set(keys):
        raise SystemExit("COMPANY accepts only date and total_percent")
    for key in keys:
        if key not in new_day:
            raise SystemExit(f"missing required key: {key}")

    payload = json.loads(data_file.read_text(encoding="utf-8"))
    days = [d for d in payload.get("days", []) if d.get("date") != new_day["date"]]
    days.append(new_day)
    days.sort(key=lambda d: d["date"])
    payload["days"] = days
    if args.instinct == "i2":
        payload = {"days": [{k: d[k] for k in keys} for d in payload["days"]]}
    else:
        payload.setdefault("meta", {})["status"] = "live"
        payload["meta"]["updated_at"] = datetime.now(KST).isoformat(timespec="seconds")

    data_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[{args.instinct}] recorded {new_day['date']} ({new_day['total_percent']}%) - {len(days)} day(s) total")


if __name__ == "__main__":
    main()
