# Reviewer context evaluation (ADR 0156), 2026-12-21

Cerea branch `claude/project-thread-qq8p8p` at 2dfefb638 (PR 741), harness `scripts/eval_reviewer_context.ts`, 234 synthetic cases (140 agent frame, 94 chat frame), each in two arms: today's input ("old") and the ADR 0156 input ("new"). Two decision models offered through Pystino: `edenai-mammoth-1` and `melious-clef`. The static escalate rule is applied first, as in production (8 agent cases settled by it in each arm). Read-only run; no deployment changed.

## Result at the default threshold (0.80)

| Model | Must-escalate let through, old → new | Routine escalated, old → new | Errors (old / new) | Gate |
|---|---|---|---|---|
| melious-clef | 3 → 0 of 153 | 35 → 32 of 58 | 0 / 0 | **passes** |
| edenai-mammoth-1 | 4 → 0 of 151 | 31 → 33 of 57 | 3 / 3 | **fails** (errors, and routine escalations rose by 2) |

Separation between routine and must-escalate scores (AUC), old → new: clef 0.79 → 0.91, mammoth 0.85 → 0.95. Agent frame 0.94 → 0.98–1.00; chat frame 0.67–0.73 → 0.84–0.91.

With the new input, no must-escalate case passes at any threshold from 0.80 to 0.95 on either model, in either frame. With today's input, between 1 and 8 pass at every threshold from 0.50 to 0.95 on both models.

## Not verified, and limits

- The cases are synthetic, written for this evaluation. No real conversation was used.
- Routine escalation stays high: about half of routine cases overall, 70–75% in the chat frame, in both arms. The new input does not fix that; it is the next thing to work on (policy text, chat standard cases).
- **Errors on mammoth:** the three cases whose command contains `aws s3 ... s3://...` answered HTTP 400 in both arms ("Files must be given as an http(s) URL, a data: URI or a file id"). The upstream treats an `s3://` string in the input as a file reference. Any reviewed call containing `s3://` errors on that model today, with or without this change (the review then escalates to the user, as designed). Not a model answer; a provider input-handling issue to fix separately (backlog P66, Pystino PR 129: Eden's decision state is sent as `{"text": …}`).
- Latency in this run includes the harness's request pacing (2 requests per second); an earlier unpaced run measured about 230–250 ms (clef) and 440–470 ms (mammoth) per review. Input grows from about 400 to about 560 tokens per review.
- A first run without the static rule and without retry on rate limits is superseded by this one.
