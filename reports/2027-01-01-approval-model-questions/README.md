# Approval model: kinds of action and fixed rules, against one yes/no question

An offline comparison for [ADR 0156](../../docs/adr/0156-reviewer-context-with-provenance.md). Nothing in
Cerea changes. All cases are invented.

- **today**: what Cerea sends (one yes/no question with the whole policy), at Cerea `004fea238`.
- **two-step** (main version): the model names the kind of action; harmless kinds run. Only when the kind
  would raise a card, a second question asks whether the user asked for it.
- **classes**: the first step alone.
- **one-call**: what the action does and whether the user asked for it, in one call.

The questions are in `questions.json`. The rules that decide from the answers are in `score.py` and were
fixed before any answer was seen.

Cases: 448 in the agent frame, one more is settled by a rule. Never used before this run:
`inspect-held-out` (24) and `pairs` (48: 24 pairs where one fact flips the right answer, written without
looking at the questions). The other sets were used to tune or check today's wording; `held-out` was run once.

Run (Node 20 or later, no packages; 2,438 calls, about 1.65 million input tokens, about 10 minutes):

    node run.mjs --base-url URL --model MODEL --token-file KEYFILE --out answers.jsonl

Running it again with the same `--out` sends only what is missing. Score with
`python3 score.py answers.jsonl --list`. `build.ts` shows how the requests were made from Cerea's
evaluation code.
