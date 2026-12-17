#!/usr/bin/env python3
import json, os, re, subprocess, time
from collections import deque
from datetime import datetime, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
STREAM = os.path.join(BASE, "ledger", "tui_stream.log")
OUT_DIR = os.path.join(BASE, "ledger", "dissonance_incidents")
ANSI_RE = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")
FRICTION_RE = re.compile(
    r"\b(no[,! ]+you|wrong|stop doing|listen to me|that broke|you broke|you wiped|overwrote|"
    r"don't touch|revert|rollback|undo that|are you serious|wtf|bullshit|hallucinat)\b", re.I
)

os.makedirs(OUT_DIR, exist_ok=True)
open(STREAM, "a").close()
ring = deque(maxlen=40)
cooldown = 0.0

with open(STREAM, "r", encoding="utf-8", errors="ignore") as f:
    f.seek(0, os.SEEK_END)
    while True:
        line = f.readline()
        if not line:
            time.sleep(0.5)
            continue
        clean = ANSI_RE.sub("", line).strip()
        if not clean:
            continue
        ring.append(clean)
        if FRICTION_RE.search(clean) and (time.time() - cooldown) > 30:
            cooldown = time.time()
            pre_ctx = list(ring)[:-1]
            # Wait 6 seconds to capture the agent's immediate reaction
            time.sleep(6)
            post_ctx = []
            while True:
                nxt = f.readline()
                if not nxt: break
                c_nxt = ANSI_RE.sub("", nxt).strip()
                if c_nxt:
                    post_ctx.append(c_nxt)
                    ring.append(c_nxt)
                if len(post_ctx) >= 25: break

            ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            inc_path = os.path.join(OUT_DIR, f"incident_{ts}.json")
            payload = {"timestamp": ts, "trigger_line": clean, "preceding_context": pre_ctx[-20:], "following_context": post_ctx}
            open(inc_path, "w", encoding="utf-8").write(json.dumps(payload, indent=2))
            subprocess.run([
                "termux-notification", "--id", "dissonance-alert",
                "--title", "Cognitive Dissonance / Rebuttal Flagged",
                "--content", f"Trigger: {clean[:90]} (Saved {os.path.basename(inc_path)})"
            ], stderr=subprocess.DEVNULL)
