#!/usr/bin/env python3
import json, os
from datetime import datetime, timezone

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(BASE, "ledger", "ce_ledger.jsonl")
SKILL = os.path.join(BASE, "SKILL.md")

runs = []
if os.path.exists(LEDGER):
    with open(LEDGER, "r", encoding="utf-8") as f:
        runs = [json.loads(l) for l in f if l.strip()]

total = len(runs)
succ = sum(1 for r in runs if r.get("success") is True)
ce_sec = sum(float(r.get("duration_sec", 0.0)) for r in runs)
errs = [r.get("error") for r in runs[-5:] if r.get("error")]

print(json.dumps({
    "spark": "spark_history_python",
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "ledger_entries": total,
    "success_rate": round((succ / total) * 100, 2) if total else 0.0,
    "cumulative_ce_hours": round(ce_sec / 3600.0, 4),
    "skill_doc_bytes": os.path.getsize(SKILL) if os.path.exists(SKILL) else 0,
    "recent_errors": errs
}))
