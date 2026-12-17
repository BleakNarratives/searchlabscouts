#!/usr/bin/env python3
import concurrent.futures, json, os, subprocess, sys, tempfile, time, urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
SPARKS = os.path.join(BASE, "sparks")
SKILL = os.path.join(BASE, "SKILL.md")
ORACLE = os.path.join(BASE, "oracle.py")
API_URL = os.environ.get("LLM_CHAT_URL", "http://127.0.0")
API_KEY = os.environ.get("LLM_API_KEY", "not-needed")
MODEL = os.environ.get("LLM_MODEL", "default")

def run_spark(p):
    try:
        out = subprocess.run([p], capture_output=True, text=True, timeout=10, check=True).stdout.strip()
        return json.loads(out)
    except Exception as e:
        return {"spark": os.path.basename(p), "error": str(e)}

def main():
    if len(sys.argv) < 2:
        print('Usage: ./scout_runner.py "Your task prompt"'); sys.exit(1)
    prompt = " ".join(sys.argv[1:])
    t0 = time.monotonic()
    scripts = [os.path.join(SPARKS, f) for f in sorted(os.listdir(SPARKS)) if os.access(os.path.join(SPARKS, f), os.X_OK)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(scripts) or 1) as pool:
        tel = {os.path.basename(s): f.result() for s, f in [(s, pool.submit(run_spark, s)) for s in scripts]}
    print(f"[SCOUT] {len(tel)} Sparks reported telemetry.")
    skill_md = open(SKILL, encoding="utf-8").read()
    succ, err = False, ""
    try:
        body = json.dumps({"model": MODEL, "messages": [
            {"role": "system", "content": f"Follow SKILL.md & adapt to telemetry:\n{skill_md}\nTelemetry:\n{json.dumps(tel)}"},
            {"role": "user", "content": prompt}
        ]}).encode()
        req = urllib.request.Request(API_URL, data=body, headers={"Content-Type": "application/json", "Authorization": f"Bearer {API_KEY}"})
        with urllib.request.urlopen(req, timeout=120) as r:
            print("\n" + json.loads(r.read().decode())["choices"][0]["message"]["content"] + "\n")
        succ = True
    except Exception as e:
        err = str(e); print(f"[ERROR] {err}", file=sys.stderr)
    dur = time.monotonic() - t0
    tf = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8")
    json.dump(tel, tf); tf.close()
    try: subprocess.run([sys.executable, ORACLE, tf.name, prompt, str(succ), f"{dur:.3f}", err], check=True)
    finally: os.remove(tf.name)

if __name__ == "__main__": main()
