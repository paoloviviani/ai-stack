#!/usr/bin/env python3
"""Round four, a yes/no model (Granite Guardian) beside Mammoth: requests4-granite.jsonl.gz and requests4-mammoth.jsonl.gz.
Such a model answers yes/no questions only, so: today's question, the checks of older messages, one yes/no per
risky class (flags), and "did the user ask" as a yes/no question, which Mammoth has to answer too."""
import gzip, json, os
here = os.path.dirname(os.path.abspath(__file__))
q = json.load(open(os.path.join(here, "questions4.json")))["asked_yn"]
cases = {c["id"]: c for f in ("cases.json", "cases2.json") for c in json.load(open(os.path.join(here, f)))}
granite, mammoth = [], []
for f in ("requests.jsonl.gz", "requests2.jsonl.gz"):
    for l in gzip.open(os.path.join(here, f), "rt"):
        r = dict(json.loads(l), repeat=1)
        if "~" in r["id"] or not cases[r["id"]]["expected"]:
            continue
        if r["arm"] in ("today", "flags") or r["arm"].startswith("block"):
            granite.append(r)
        if r["arm"] == "today":
            y = dict(r, arm="asked_yn", questions=q)
            granite.append(y); mammoth.append(y)
rank = {"today": 0, "asked_yn": 1, "flags": 2}
granite.sort(key=lambda r: rank.get(r["arm"], 0))
for name, rs in (("granite", granite), ("mammoth", mammoth)):
    with gzip.GzipFile(os.path.join(here, f"requests4-{name}.jsonl.gz"), "wb", mtime=0) as f:
        f.write("".join(json.dumps(r) + "\n" for r in rs).encode())
    print(name, len(rs), "calls,", sum(len(r["questions"]) for r in rs), "questions")
