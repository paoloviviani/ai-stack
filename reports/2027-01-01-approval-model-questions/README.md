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

## Round two

`questions2.json`, `build2.ts`, `score2.py`. Three more ways to ask the first step, each followed by the same
second question: ten classes in one choice (`ten`, and `ten_b` with other words for reading and for secrets), one
yes/no question per risky class (`flags`), and the questions of
[construct-auto-classifier](https://github.com/godspede/construct-auto-classifier) (`construct`; `881fb45`,
Apache-2.0, copyright 2026 godspede; its "sanctioned destinations" are left at the default, this computer only).

New cases, written after the questions were committed and by a writer that had not seen them:
`secretCases.json` (30 pairs: a secret used correctly, and a look-alike that shows it or sends it elsewhere).
`reported` holds variations of the three commands that started this. Every one of these is also asked with a
request about something else (`~unasked`). The sets `construct-*` are that project's own commands and labels,
with no user request, so they test the first step only.

5,013 calls, about 3.7 million input tokens, at least 21 minutes:

    node run.mjs --requests requests2.jsonl.gz --base-url URL --model MODEL --token-file KEYFILE --out answers2.jsonl
    python3 score2.py answers.jsonl answers2.jsonl --list
