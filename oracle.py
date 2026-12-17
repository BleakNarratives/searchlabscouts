#!/usr/bin/env python3
import hashlib, json, os, re, shutil, subprocess, sys, urllib.request
from datetime import datetime, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(BASE, "SKILL.md")
BACKUPS = os.path.join(BASE, "backups")
LEDGER = os.path.join(BASE, "ledger", "ce_ledger.jsonl")

API_URL = os.environ.get("LLM_CHAT_URL", "http://127.0.0")
API_KEY = os.environ.get("LLM_API_KEY", "not-needed")
MODEL = os.environ.get("LLM_MODEL", "default")

def tier_for(xp, rate):
    if xp >= 100 and rate >= 95.0: return "Master"
    if xp >= 40 and rate >= 88.0: return "Journeyman"
    if xp >= 10 and rate >= 75.0: return "Associate"
    return "Apprentice"

def last_hash():
    if not os.path.exists(LEDGER): return "0" * 64
    lines = [l.strip() for l in open(LEDGER, encoding="utf-8") if l.strip()]
    return hashlib.sha256(lines[-1].encode()).hexdigest() if lines else "0" * 64

def log_ledger(rec):
    rec["prev_hash"] = last_hash()
    rec["entry_hash"] = hashlib.sha256(json.dumps(rec, sort_keys=True).encode()).hexdigest()
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")

def git_commit(msg):
    try:
        subprocess.run(["git", "-C", BASE, "add", "SKILL.md", "ledger/ce_ledger.jsonl"], check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["git", "-C", BASE, "commit", "-m", msg], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass

def query_oracle(skill_md, telemetry, outcome):
    sys_msg = (
        "You are the Oracle Engine for an autonomous SKILL.md. Output the COMPLETE updated SKILL.md.\n"
        "Preserve --- YAML frontmatter. Set exact numbers from outcome for xp_runs, successful_runs, certified_seconds, license_tier, last_evolved, and bump version.\n"
        "Refine active_heuristics and Learned Edge-Case Rules using ONLY real facts in telemetry and outcome. Output raw Markdown only, no code fences."
    )
    body = json.dumps({
        "model": MODEL, "temperature": 0.2,
        "messages": [
            {"role": "system", "content": sys_msg},
            {"role": "user", "content": json.dumps({"skill_md": skill_md, "telemetry": telemetry, "outcome": outcome})}
        ]
    }).encode()
    req = urllib.request.Request(API_URL, data=body, headers={"Content-Type": "application/json", "Authorization": f"Bearer {API_KEY}"})
    with urllib.request.urlopen(req, timeout=90) as r:
        txt = json.loads(r.read().decode())["choices"][0]["message"]["content"].strip()
        f = chr(96) * 3
        txt = re.sub(rf"^{f}(?:markdown|md)?\s*\n", "", txt)
        return re.sub(rf"\n{f}\s*$", "", txt)

def evolve(telemetry, prompt, succ, dur, err=""):
    cur = open(SKILL, encoding="utf-8").read()
    xp = int((re.search(r"^xp_runs:\s*(\d+)", cur, re.M) or [0, 0])[1]) + 1
    ok = int((re.search(r"^successful_runs:\s*(\d+)", cur, re.M) or [0, 0])[1]) + (1 if succ else 0)
    sec = round(float((re.search(r"^certified_seconds:\s*([0-9.]+)", cur, re.M) or [0, 0])[1]) + dur, 2)
    rate = round((ok / xp) * 100.0, 2)
    tier = tier_for(xp, rate)
    ts = datetime.now(timezone.utc).isoformat()
    out = {"timestamp": ts, "prompt": prompt[:140], "success": succ, "duration_sec": round(dur, 3),
           "new_xp_runs": xp, "new_successful_runs": ok, "new_success_rate_pct": rate,
           "new_certified_seconds": sec, "computed_license_tier": tier, "error": err or None}
    log_ledger(out)
    shutil.copy2(SKILL, os.path.join(BACKUPS, f"SKILL_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.bak"))
    try:
        new_md = query_oracle(cur, telemetry, out)
        if not new_md.startswith("---") or "skill_id:" not in new_md: raise ValueError("Bad YAML")
    except Exception as e:
        print(f"[ORACLE FALLBACK] {e}", file=sys.stderr)
        new_md = re.sub(r"^xp_runs:\s*\d+", f"xp_runs: {xp}", cur, flags=re.M)
        new_md = re.sub(r"^successful_runs:\s*\d+", f"successful_runs: {ok}", new_md, flags=re.M)
        new_md = re.sub(r"^certified_seconds:\s*[0-9.]+", f"certified_seconds: {sec}", new_md, flags=re.M)
        new_md = re.sub(r"^license_tier:\s*\S+", f"license_tier: {tier}", new_md, flags=re.M)
        new_md = re.sub(r'^last_evolved:\s*".*"', f'last_evolved: "{ts}"', new_md, flags=re.M)
    tmp = SKILL + ".tmp"
    open(tmp, "w", encoding="utf-8").write(new_md.rstrip() + "\n")
    os.replace(tmp, SKILL)
    git_commit(f"Oracle evolution: Run #{xp} [{tier}] ({sec}s CE)")
    print(f"[ORACLE] Evolved SKILL.md -> Run #{xp} | Tier: {tier} | CE: {sec}s")

if __name__ == "__main__":
    tel = json.load(open(sys.argv[1], encoding="utf-8"))
    evolve(tel, sys.argv[2], sys.argv[3].lower() == "true", float(sys.argv[4]), sys.argv[5] if len(sys.argv) > 5 else "")
