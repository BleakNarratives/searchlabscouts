#!/usr/bin/env python3
import os, shutil, subprocess, sys
from datetime import datetime, timezone
from vault_router import chat_with_failover

if len(sys.argv) < 2 or not os.path.isfile(sys.argv[1]):
    print("Usage: ./mend.py <path/to/broken_script>"); sys.exit(1)

target = os.path.abspath(sys.argv[1])
proc = subprocess.run([target] if os.access(target, os.X_OK) else ["python3", target], capture_output=True, text=True)
if proc.returncode == 0:
    print(f"[MEND] {target} exited cleanly (code 0). No mend needed."); sys.exit(0)

code = open(target, encoding="utf-8").read()
prompt = (
    f"Fix this broken script. Return ONLY the complete, valid, fixed source code with no markdown fences.\n"
    f"FILE: {target}\nEXIT CODE: {proc.returncode}\nSTDERR:\n{proc.stderr[-3000:]}\nSOURCE:\n{code}"
)
fixed, prov, mod = chat_with_failover([{"role": "user", "content": prompt}], temperature=0.1, preferred_tier="heavy")
f = chr(96) * 3
fixed = "\n".join(l for l in fixed.strip().splitlines() if not l.strip().startswith(f))

bak = f"{target}.{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.bak"
shutil.copy2(target, bak)
open(target, "w", encoding="utf-8").write(fixed.rstrip() + "\n")
print(f"[MEND] Patched {target} via {prov} ({mod}) | Backup: {bak}")
