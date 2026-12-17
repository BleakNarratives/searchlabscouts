#!/usr/bin/env python3
import glob, json, os, re, shutil
from datetime import datetime, timezone

HOME = os.path.expanduser("~")
VAULT = os.path.join(HOME, ".concierge", "vault.json")

PATTERNS = {
    "GEMINI": (re.compile(r"\b(AIzaSy[A-Za-z0-9_-]{30,})\b"), ["gemini-2.5-flash", "gemini-2.5-pro"]),
    "OPENROUTER": (re.compile(r"\b(sk-or-v1-[a-f0-9]{48,})\b"), ["openrouter-nemotron-550b-moe", "openrouter-glm-5.3", "openrouter-auto-free"]),
    "CEREBRAS": (re.compile(r"\b(csk-[A-Za-z0-9]{32,})\b"), ["cerebras-gpt-oss-120b", "cerebras-qwen-3.8-27b"]),
    "GROQ": (re.compile(r"\b(gsk_[A-Za-z0-9]{40,})\b"), ["groq-gpt-oss-120b-moe", "groq-llama4-scout-moe"]),
    "ZHIPU": (re.compile(r"\b([a-f0-9]{32}\.[A-Za-z0-9]{16})\b"), ["zhipu-direct-glm-flash"]),
    "SAMBANOVA": (re.compile(r"\b([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\b"), ["sambanova-free"])
}

SCAN_GLOBS = [
    os.path.join(HOME, ".bashrc"),
    os.path.join(HOME, ".zshrc"),
    os.path.join(HOME, ".profile"),
    os.path.join(HOME, ".env*"),
    os.path.join(HOME, "*", ".env*"),
    os.path.join(HOME, ".concierge", "*"),
    os.path.join(HOME, ".config", "*", "*"),
    os.path.join(HOME, ".gemini", "*"),
    os.path.join(HOME, ".openrouter", "*")
]

found = {}

# 1. Scan active environment variables
for k, v in os.environ.items():
    for label, (rx, _) in PATTERNS.items():
        if label in k.upper() or rx.search(v):
            m = rx.search(v)
            if m and label not in found:
                found[label] = (m.group(1), f"env:{k}")

# 2. Scan local config, dotfile, and backup paths (skipping large files > 256KB)
checked_files = set()
for pattern in SCAN_GLOBS:
    for path in glob.glob(pattern):
        if not os.path.isfile(path) or path in checked_files or path == VAULT:
            continue
        checked_files.add(path)
        try:
            if os.path.getsize(path) > 262144:
                continue
            content = open(path, "r", encoding="utf-8", errors="ignore").read()
            for label, (rx, _) in PATTERNS.items():
                if label in found:
                    continue
                if label == "SAMBANOVA" and "sambanova" not in content.lower():
                    continue
                m = rx.search(content)
                if m:
                    found[label] = (m.group(1), os.path.basename(path))
        except Exception:
            continue

if not found:
    print("[HARVEST] No existing API keys found in environment or local dotfiles.")
    raise SystemExit(0)

os.makedirs(os.path.dirname(VAULT), mode=0o700, exist_ok=True)
if os.path.exists(VAULT):
    shutil.copy2(VAULT, f"{VAULT}.{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.bak")
    vault = json.load(open(VAULT, encoding="utf-8"))
else:
    vault = {"providers": []}

updated_slots = 0
for label, (secret, src) in found.items():
    masked = secret[:6] + "..." + secret[-4:]
    print(f"[FOUND] {label} ({masked}) from {src}")
    targets = PATTERNS[label][1]
    for p in vault.get("providers", []):
        if p.get("name") in targets:
            p["api_key"] = secret
            updated_slots += 1

with open(VAULT, "w", encoding="utf-8") as f:
    json.dump(vault, f, indent=2)
os.chmod(VAULT, 0o600)
print(f"[HARVEST COMPLETE] Restored {len(found)} key(s) across {updated_slots} vault slots.")
