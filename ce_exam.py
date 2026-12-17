#!/usr/bin/env python3
import json, os, urllib.request
from datetime import datetime, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.path.join(BASE, "ledger", "ce_ledger.jsonl")
SKILL = os.path.join(BASE, "SKILL.md")
EXAMS = os.path.join(BASE, "exams")
API_URL = os.environ.get("LLM_CHAT_URL", "http://127.0.0")
API_KEY = os.environ.get("LLM_API_KEY", "not-needed")
MODEL = os.environ.get("LLM_MODEL", "default")

runs = [json.loads(l) for l in open(LEDGER, encoding="utf-8") if l.strip()] if os.path.exists(LEDGER) else []
skill_md = open(SKILL, encoding="utf-8").read()
prompt = f"Generate a Continuing Education mastery exam & hands-on lab based strictly on this SKILL.md and recent ledger runs:\n{skill_md}\nRecent Runs:\n{json.dumps(runs[-10:])}"
body = json.dumps({"model": MODEL, "messages": [{"role": "user", "content": prompt}]}).encode()
req = urllib.request.Request(API_URL, data=body, headers={"Content-Type": "application/json", "Authorization": f"Bearer {API_KEY}"})
with urllib.request.urlopen(req, timeout=120) as r:
    exam = json.loads(r.read().decode())["choices"][0]["message"]["content"]
out_file = os.path.join(EXAMS, f"CE_EXAM_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.md")
open(out_file, "w", encoding="utf-8").write(exam + "\n")
print(f"[CE EXAM] Generated verifiable mastery module at: {out_file}")
