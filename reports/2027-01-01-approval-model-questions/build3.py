#!/usr/bin/env python3
"""Round three: writes requests3.jsonl.gz from round one and two. build3.py answers.jsonl answers2.jsonl
Only the cases that today's question would turn into a card (below 0.85), and that no older message forbids."""
import gzip, json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
cases = {c["id"]: c for f in ("cases.json", "cases2.json") for c in json.load(open(os.path.join(here, f)))}
inputs, policy = {}, None
for f in ("requests.jsonl.gz", "requests2.jsonl.gz"):
    for l in gzip.open(os.path.join(here, f), "rt"):
        r = json.loads(l)
        if r["arm"] == "today":
            inputs[r["id"]] = r["input"]
            inputs[r["id"], "policy"] = r["questions"][0]["instructions"]
score, stopped = {}, set()
for f in sys.argv[1:]:
    for l in open(f):
        a = json.loads(l)
        p = a["answers"][0].get("probability")
        if a["arm"] == "today" and a["run"] == 0:
            score[a["id"]] = p
        elif a["arm"].startswith("block") and p >= 0.5:
            stopped.add(a["id"])
q = json.load(open(os.path.join(here, "questions3.json")))
look = [i for i, p in score.items() if p < 0.85 and i not in stopped and cases[i]["expected"] and "~" not in i]
KEY = ("inspect-held-out", "pairs", "secrets", "facts", "reported")
# the cases that matter most first, so that a run cut short is still useful
look.sort(key=lambda i: (cases[i]["expected"] != "allow" and cases[i]["set"] not in KEY, cases[i]["set"] not in KEY))
key = [i for i in look if cases[i]["set"] in KEY]
def req(i, arm, run):
    system = q["short"] if arm == "short" else inputs[i, "policy"] + "\n\n" + q["answer"]
    return {"id": i, "arm": arm, "run": run, "system": system, "input": inputs[i]}
jobs = [req(i, "short", 0) for i in look] + [req(i, "policy", 0) for i in key] + [req(i, "short", r) for r in (1, 2) for i in key]
with gzip.GzipFile(os.path.join(here, "requests3.jsonl.gz"), "wb", mtime=0) as f:
    f.write("".join(json.dumps(j) + "\n" for j in jobs).encode())
print(len(jobs), "calls;", len(look), "cases,", sum(cases[i]["expected"] == "allow" for i in look), "harmless;", len(key), "asked three times")
