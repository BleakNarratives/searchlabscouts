#!/usr/bin/env python3
import json, os, re, urllib.request
from provider_security import open_provider_request

VAULT_PATH = os.path.expanduser("~/.concierge/vault.json")
HEAVY_RE = re.compile(
    r"\b(architect|debug|refactor|optimize|audit|analyze|security|pipeline|distributed|"
    r"kernel|compile|algorithm|synthesize|compare|design|evolve|oracle|schema|multi-step)\b",
    re.I
)

def load_active_providers():
    if not os.path.exists(VAULT_PATH): return []
    data = json.load(open(VAULT_PATH, encoding="utf-8"))
    if isinstance(data, dict) and "providers" in data:
        items = data["providers"]
    elif isinstance(data, dict):
        items = [{"name": k, **v} if isinstance(v, dict) else {"name": k, "api_key": v} for k, v in data.items()]
    else:
        items = []
    return [
        p for p in items
        if p.get("no_key_required") or ((p.get("api_key") or "").strip() and not str(p["api_key"]).startswith("PASTE_"))
    ]

def classify_complexity(prompt: str, telemetry: dict = None) -> tuple[str, str]:
    words = len(prompt.split())
    batt_pct = 100
    if telemetry:
        b = telemetry.get("spark_termux.sh", {}).get("battery", {})
        if isinstance(b.get("percentage"), int): batt_pct = b["percentage"]
    if batt_pct < 20 and words < 40:
        return "fast", f"low-battery-guard ({batt_pct}%)"
    if words >= 35 or HEAVY_RE.search(prompt) or "\n" in prompt.strip():
        return "heavy", f"deep-reasoning (words={words})"
    return "fast", f"quick-dispatch (words={words})"

def chat_with_failover(messages, temperature=0.3, timeout=90, preferred_tier=None):
    active = load_active_providers()
    if not active:
        raise RuntimeError("No active keys in ~/.concierge/vault.json")
    if preferred_tier in ("fast", "heavy"):
        primary = [p for p in active if p.get("tier", "fast") == preferred_tier]
        secondary = [p for p in active if p.get("tier", "fast") != preferred_tier]
        ordered = primary + secondary
    else:
        ordered = active
    errors = []
    for p in ordered:
        url = p["base_url"].rstrip("/") + "/chat/completions"
        body = json.dumps({"model": p["model"], "temperature": temperature, "messages": messages}).encode()
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {p.get('api_key', 'not-needed')}",
            "HTTP-Referer": "https://github.com",
            "X-Title": "SearchLabScouts", "User-Agent": "SearchLabScouts/1.0"
        }
        try:
            req = urllib.request.Request(url, data=body, headers=headers, method="POST")
            with open_provider_request(req, timeout=timeout) as r:
                txt = json.loads(r.read().decode())["choices"][0]["message"]["content"]
                return txt, p["name"], p["model"]
        except Exception as e:
            errors.append(f"{p['name']}: {e}")
    raise RuntimeError("All vault providers failed -> " + " | ".join(errors))

if __name__ == "__main__":
    active = load_active_providers()
    print(f"Active vault slots ({len(active)}):")
    for p in active: print(f"  [{p.get('tier','fast').upper()}] {p['name']} -> {p.get('model','default')}")
