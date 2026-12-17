#!/usr/bin/env python3
import json, os, re, subprocess, sys
from vault_storage import backup_vault, prepare_vault, write_vault

VAULT = os.path.expanduser("~/.concierge/vault.json")
KEY_MAP = {
    "GEMINI": ["gemini-2.5-flash", "gemini-2.5-pro"],
    "GOOGLE": ["gemini-2.5-flash", "gemini-2.5-pro"],
    "CEREBRAS": ["cerebras-gpt-oss-120b", "cerebras-qwen-3.8-27b"],
    "OPENROUTER": ["openrouter-nemotron-550b-moe", "openrouter-glm-5.3", "openrouter-auto-free"],
    "GROQ": ["groq-gpt-oss-120b-moe", "groq-llama4-scout-moe"],
    "ZHIPU": ["zhipu-direct-glm-flash"],
    "BIGMODEL": ["zhipu-direct-glm-flash"],
    "SAMBANOVA": ["sambanova-free"]
}

def get_raw_input():
    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
        return open(sys.argv[1], encoding="utf-8").read()
    try:
        return subprocess.run(["termux-clipboard-get"], capture_output=True, text=True, timeout=5).stdout
    except Exception:
        return sys.stdin.read()

raw = get_raw_input().strip()
if not raw:
    print("No input found. Copy secrets to clipboard or pass a file path: ./import_secrets.py secrets.txt")
    sys.exit(1)

extracted = {}
try:
    parsed = json.loads(raw)
    if isinstance(parsed, dict):
        extracted = {k.upper(): str(v) for k, v in parsed.items() if isinstance(v, (str, int))}
except Exception:
    for line in raw.splitlines():
        m = re.match(r"^\s*(?:export\s+)?([A-Za-z0-9_-]+)\s*[:=]\s*['\"]?([^'\"\s]+)['\"]?", line)
        if m: extracted[m.group(1).upper()] = m.group(2)

prepare_vault(VAULT)
backup_vault(VAULT)
if os.path.exists(VAULT):
    with open(VAULT, encoding="utf-8") as source:
        vault = json.load(source)
else:
    vault = {"providers": []}

updated = 0
for env_name, secret_val in extracted.items():
    if not secret_val or secret_val.startswith("PASTE_"): continue
    for prefix, targets in KEY_MAP.items():
        if prefix in env_name:
            for p in vault.get("providers", []):
                if p.get("name") in targets:
                    p["api_key"] = secret_val
                    updated += 1

write_vault(VAULT, vault)
print(f"[VAULT MERGE] Parsed {len(extracted)} secrets -> updated {updated} provider slots safely.")
