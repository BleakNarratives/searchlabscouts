#!/usr/bin/env python3
import json, os, urllib.error, urllib.request

VAULT_PATH = os.path.expanduser("~/.concierge/vault.json")

def load_active_providers():
    if not os.path.exists(VAULT_PATH):
        return []
    data = json.load(open(VAULT_PATH, encoding="utf-8"))
    active = []
    for p in data.get("providers", []):
        key = (p.get("api_key") or "").strip()
        if p.get("no_key_required") or (key and not key.startswith("PASTE_")):
            active.append(p)
    return active

def chat_with_failover(messages, temperature=0.3, timeout=90):
    providers = load_active_providers()
    if not providers:
        raise RuntimeError("No active API keys in ~/.concierge/vault.json (replace PASTE_KEY_HERE).")
    errors = []
    for p in providers:
        url = p["base_url"].rstrip("/") + "/chat/completions"
        body = json.dumps({"model": p["model"], "temperature": temperature, "messages": messages}).encode()
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {p.get('api_key', 'not-needed')}",
            "HTTP-Referer": "https://github.com",
            "X-Title": "SearchLabScouts"
        }
        try:
            req = urllib.request.Request(url, data=body, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=timeout) as r:
                parsed = json.loads(r.read().decode())
                content = parsed["choices"][0]["message"]["content"]
                return content, p["name"], p["model"]
        except Exception as e:
            errors.append(f"{p['name']}: {e}")
            continue
    raise RuntimeError("All vault providers failed -> " + " | ".join(errors))

if __name__ == "__main__":
    active = load_active_providers()
    print(f"Active vault providers ({len(active)}): " + ", ".join(f"{p['name']} [{p['model']}]" for p in active))
