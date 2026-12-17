#!/usr/bin/env python3
import json, os, re, subprocess, time
from collections import deque
from datetime import datetime, timezone
from redact_stream import redact_text

BASE = os.path.dirname(os.path.abspath(__file__))
STREAM = os.path.join(BASE, "ledger", "tui_stream.log")
OUT_DIR = os.path.join(BASE, "ledger", "dissonance_incidents")
if os.environ.get("SEARCHLABSCOUTS_ENABLE_SESSION_CAPTURE") != "1":
    raise SystemExit("Session capture is disabled; set SEARCHLABSCOUTS_ENABLE_SESSION_CAPTURE=1 to opt in.")

os.makedirs(os.path.dirname(STREAM), mode=0o700, exist_ok=True)
os.chmod(os.path.dirname(STREAM), 0o700)
os.makedirs(OUT_DIR, mode=0o700, exist_ok=True)
os.chmod(OUT_DIR, 0o700)
ANSI_RE = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")
FRICTION_RE = re.compile(
    r"\b(no[,! ]+you|wrong|stop doing|listen to me|that broke|you broke|you wiped|overwrote|"
    r"don't touch|revert|rollback|undo that|are you serious|wtf|bullshit|hallucinat)\b", re.I
)

if not os.path.exists(STREAM):
    fd = os.open(STREAM, os.O_CREAT | os.O_WRONLY, 0o600)
    os.close(fd)
os.chmod(STREAM, 0o600)
ring = deque(maxlen=40)
cooldown = 0.0

with open(STREAM, "r", encoding="utf-8", errors="ignore") as f:
    f.seek(0, os.SEEK_END)
    while True:
        line = f.readline()
        if not line:
            time.sleep(0.5)
            continue
        clean = redact_text(ANSI_RE.sub("", line)).strip()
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
                c_nxt = redact_text(ANSI_RE.sub("", nxt)).strip()
                if c_nxt:
                    post_ctx.append(c_nxt)
                    ring.append(c_nxt)
                if len(post_ctx) >= 25: break

            ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            inc_path = os.path.join(OUT_DIR, f"incident_{ts}.json")
            payload = {"timestamp": ts, "trigger_line": clean, "preceding_context": pre_ctx[-20:], "following_context": post_ctx}
            fd = os.open(inc_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as incident:
                json.dump(payload, incident, indent=2)
            subprocess.run([
                "termux-notification", "--id", "dissonance-alert",
                "--title", "Cognitive Dissonance / Rebuttal Flagged",
                "--content", f"Session event saved as {os.path.basename(inc_path)}"
            ], stderr=subprocess.DEVNULL)
