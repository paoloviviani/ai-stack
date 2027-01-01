#!/usr/bin/env python3
"""Round two: ten classes, as one choice and as one yes/no question per risky class.
Reads the inputs of round one's `classes` requests. Writes requests2.jsonl.gz."""
import gzip, json, os
here = os.path.dirname(os.path.abspath(__file__))
q = json.load(open(os.path.join(here, "questions2.json")))
out, calls, size = [], 0, 0
for line in gzip.open(os.path.join(here, "requests.jsonl.gz"), "rt"):
    r = json.loads(line)
    if r["arm"] != "classes":
        continue
    for arm in ("ten", "flags"):
        out.append(json.dumps({**r, "arm": arm, "questions": q[arm]}, ensure_ascii=False))
        calls += r["repeat"]
        size += r["repeat"] * (len(r["input"]) + len(json.dumps(q[arm])))
with gzip.GzipFile(os.path.join(here, "requests2.jsonl.gz"), "wb", mtime=0) as f:
    f.write(("\n".join(out) + "\n").encode())
print(calls, "calls, about", size // 4, "input tokens")
