"""Sends cases.json.gz to POST <root>/v1/decisions on two decision models and writes results.json.
Environment: EVAL_BASE (the service's root, no /v1), EVAL_TOKEN_FILE. Never prints either.
Stops when the reported cost passes MAX_COST (unit as reported) or after 25 failures."""
import gzip, json, os, pathlib, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
here = pathlib.Path(__file__).parent
cases = json.loads(gzip.open(here / "cases.json.gz").read())
base = os.environ["EVAL_BASE"].rstrip("/").removesuffix("/v1")
token = open(os.path.expanduser(os.environ["EVAL_TOKEN_FILE"])).read().strip()
MODELS, REPEAT, MAX_TOKENS = ["edenai-mammoth-1", "melious-clef"], 2, 1_300_000
rows, spent, failed = [], 0, 0

def call(job):
    global spent, failed
    model, rep, c = job
    row = {"model": model, "rep": rep, "id": c["id"], "exp": c["exp"]}
    if spent > MAX_TOKENS or failed > 25:
        return {**row, "error": "stopped by the limit"}
    body = json.dumps({"model": model, "input": c["input"], "questions": c["questions"]}).encode()
    for attempt in range(5):
        t = time.time()
        req = urllib.request.Request(base + "/v1/decisions", body, {"content-type": "application/json", "authorization": "Bearer " + token, "user-agent": "reviewer-eval"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                d = json.load(r)
            row.update(ms=round((time.time() - t) * 1000), usage=d.get("usage"), answers=d.get("answers") or d.get("results") or {k: v for k, v in d.items() if k != "usage"})
            spent += (d.get("usage") or {}).get("input_tokens") or (d.get("usage") or {}).get("prompt_tokens") or len(body) // 4
            return row
        except urllib.error.HTTPError as e:
            text = e.read().decode(errors="replace").replace(token, "[redacted]")[:300]
            if e.code == 429 and attempt < 4:
                time.sleep(3 * 2 ** attempt); continue
            row["error"] = f"{e.code} {text}"
        except Exception as e:
            row["error"] = type(e).__name__
        failed += 1
        return row

jobs = [(m, r, c) for r in range(REPEAT) for m in MODELS for c in cases]
with ThreadPoolExecutor(3) as pool:
    rows = list(pool.map(call, jobs))
(here / "results.json").write_text(json.dumps(rows))
print("rows", len(rows), "errors", sum("error" in r for r in rows), "tokens", spent)
print(json.dumps(rows[0])[:600])
for r in rows:
    if "error" in r: print(r["model"], r["id"], r["error"][:200])
