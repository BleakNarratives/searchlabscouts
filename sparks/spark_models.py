#!/usr/bin/env python3
import json, os, urllib.request
from datetime import datetime, timezone
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from provider_security import open_provider_request

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAULT = os.path.expanduser("~/.concierge/vault.json")
OUT_CACHE = os.path.join(BASE, "ledger", "discovered_models.json")

def get_providers():
    if not os.path.exists(VAULT): return []
    data = json.load(open(VAULT, encoding="utf-8"))
    items = data.get("providers", []) if isinstance(data, dict) else []
    return [
        p for p in items
        if p.get("no_key_required") or ((p.get("api_key") or "").strip() and not str(p["api_key"]).startswith("PASTE_"))
    ]

def probe_models(prov):
    url = prov["base_url"].rstrip("/") + "/models"
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {prov.get('api_key', 'not-needed')}",
        "User-Agent": "SearchLabScouts-ModelSpark/1.0"
    })
    with open_provider_request(req, timeout=8) as r:
        raw = json.loads(r.read().decode())
        ids = [m.get("id") for m in raw.get("data", []) if isinstance(m, dict) and m.get("id")]
        free_or_moe = [m for m in ids if any(k in m.lower() for k in (":free", "moe", "oss", "flash", "glm", "qwen", "llama"))]
        return {"total": len(ids), "notable": free_or_moe[:15], "all": ids}

catalog = {"updated_at": datetime.now(timezone.utc).isoformat(), "endpoints": {}}
summary = {}

for p in get_providers():
    name = p.get("name", "unknown")
    try:
        res = probe_models(p)
        catalog["endpoints"][name] = res
        summary[name] = {"total": res["total"], "notable_sample": res["notable"][:5]}
    except Exception as e:
        summary[name] = {"error": str(e)}

with open(OUT_CACHE, "w", encoding="utf-8") as f:
    json.dump(catalog, f, indent=2)

print(json.dumps({"spark": "spark_models_discovery", "timestamp": catalog["updated_at"], "endpoints": summary}))
