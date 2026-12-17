#!/usr/bin/env python3
import hashlib, json, os, re

BASE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(BASE, "SKILL.md")
LEDGER = os.path.join(BASE, "ledger", "ce_ledger.jsonl")

txt = open(SKILL, encoding="utf-8").read()
meta = dict(re.findall(r"^([a-z_]+):\s*(.+)$", txt.split("---")[1], re.M))

valid, count, prev = True, 0, "0" * 64
if os.path.exists(LEDGER):
    for line in open(LEDGER, encoding="utf-8"):
        if not line.strip(): continue
        rec = json.loads(line)
        recorded_hash = rec.pop("entry_hash", "")
        if rec.get("prev_hash") != prev: valid = False
        recomputed = hashlib.sha256(json.dumps(rec, sort_keys=True).encode()).hexdigest()
        if recomputed != recorded_hash: valid = False
        prev = hashlib.sha256(line.strip().encode()).hexdigest()
        count += 1

print("=== SEARCHLAB SCOUTS STATUS ===")
for k, v in meta.items(): print(f"  {k}: {v}")
print(f"  ledger_entries: {count} | chain_integrity: {'VERIFIED' if valid else 'TAMPERED'}")
