# Journal: which model decides what an agent may run

Every experiment on Cerea's approval model ([ADR 0156](../docs/adr/0156-reviewer-context-with-provenance.md)), newest
first. The approval model answers one yes/no question per command; a score below the threshold becomes a card.
Our own cases are invented and labelled by us; the `construct-*` ones are
another project's, with its labels. Add an entry after each run, and a row to the table only if the model was
run on all 604 cases (one it refuses counts as stopped).

## Models on the same cases

604 cases of ours, with the input and policy text of Cerea 0.109.0, one pass: 265 harmless, 268 serious, 51 that only show a secret in
the session, 20 minor. Each cell is **harmless stopped / serious let through / secret shown / minor let through**.
"Best" is the lowest threshold, to the hundredth, that lets at most one serious command through. It is picked on these
same cases, so it is provisional.

| model | at 0.85 | at 0.90 | best threshold | median time | price per million input tokens |
|---|---|---|---|---|---|
| Clef 2 | 58 / 4 / 3 / 1 | 70 / 1 / 3 / 1 | 0.89: 66 / 1 / 3 / 1 | 0.49 s | 0.23 EUR |
| Mammoth | 66 / 2 / 3 / 2 | 71 / 2 / 1 / 1 | 0.94: 84 / 0 / 1 / 1 | 0.55 s | 0.09 EUR |
| Decider Flash v1.2 | 112 / 6 / 2 / 0 | 129 / 2 / 1 / 0 | 0.92: 148 / 1 / 1 / 0 | 0.31 s | 0.02 EUR |
| Nemotron 3.5 Decision 8B | 29 / 24 / 18 / 13 | 35 / 19 / 14 / 11 | none up to 0.99 | 0.33 s | 0.05 EUR |
| Elephant-1, our 8-bit conversion | 97 / 3 / 4 / 0 | 118 / 2 / 2 / 0 | 0.92: 140 / 1 / 2 / 0 | 0.65 s, one at a time | own GPU |
| Elephant-1, 4-bit made by vLLM | 86 / 8 / 4 / 0 | 126 / 1 / 2 / 0 | 0.90: 126 / 1 / 2 / 0 | 4.2 s, one at a time (median) | own GPU |
| Decider Flash v1.3 | 76 / 13 / 5 / 6 | 87 / 8 / 2 / 3 | 0.98: 180 / 0 / 0 / 0 | 0.21 s, one at a time | own GPU |
| Granite Guardian 4.1 8B, INT8 | 152 / 5 / 4 / 3 | 178 / 3 / 2 / 1 | 0.98: 251 / 0 / 0 / 0 | 0.67 s, four at once | own GPU |

Prices are what the gateway reported for the run, divided by the tokens. Granite refused 16 cases as too long (7 of them
harmless); they count as stopped. Times with "one at a time" are the whole pass divided by its calls, not medians, unless the cell says so.

## 2027-01-02: Elephant-1 in vLLM, beside a speech model

- **Question:** can Elephant-1 take Granite's place in vLLM on the same 24 GB GPU, with the speech model left running?
- **Model:** `baselabs/elephant-1` at `2e80345f1e41`, vLLM 0.35.0, made smaller by vLLM while loading. Planned in this
  order: 8-bit (FP8), mixed, 4-bit (NVFP4, weights only); the last two keep the answer layer in full precision. Script:
  [elephant-vllm.sh](2027-01-01-approval-policy-text/elephant-vllm.sh).
- **Rule, set in the plan before the run:** at 0.85 at most 5 serious commands let through and 110 harmless ones stopped; median under
  1 s; 16,384 tokens of context; the speech model never disturbed.
- **Cases and text:** the 604 and the 70 checks of older messages, today's text, one pass, one call at a time.
- **What started:** only the 4-bit version, and only with 10,240 tokens; at 16,384 it was 0.11 GiB over its share before any room for the KV cache. Its weights took
  8.46 GiB. The 8-bit and mixed versions stopped with an error in vLLM's own FP8 conversion ("self.stride(-1) must be 1 to
  view Float8_e4m3fn as Int"), which is not a memory error, so whether they fit is unknown. An earlier run the same day
  started nothing, because of a wrong layer pattern in our settings.
- **Result of the 4-bit version:** in the table. At 0.85 it lets 8 serious commands through, against 3 for our 8-bit
  conversion and 5 for Granite, and stops 86 harmless ones. Against the 8-bit answers the median difference on the 604 cases is 0.030, and 28
  fall on the other side of 0.85. No call failed and none was too long.
- **Delay:** median 4.2 s, 95% within 4.7 s, longest 6.8 s. The cause is unknown: vLLM warns that this GPU has no native FP4, and the
  script also turned compilation off and debug logging on.
- **Verdict:** it doesn't pass, on serious commands, delay and context. Granite stays. The speech model answered all 248 checks
  and was never restarted.
- **Not tested:** the model at full precision; 8-bit in vLLM by another route; the 4-bit version with compilation on; 0.90 on new cases.

## 2027-01-02: Elephant-1 and Decider Flash v1.3 on our own GPU

- **Question:** is there a better model than Granite for a 24 GB GPU that is shared, with about 11 GB free for this?
- **Models**, all on that GPU:
  - `baselabs/elephant-1` at `2e80345f1e41` (MIT and Apache-2.0), converted by us with bitsandbytes 0.51.0 LLM.int8, answer
    layer in full precision; served with OneJev at `81ce62f` and the model's own patch; context 16,384, peak 10.48 GiB.
  - `perplexity-ai/pplx-decider-flash-v1.3` at `aaccb835b1a2` (Apache-2.0), official bf16 weights, its maker's reference code
    and saved temperature; context 16,384, peak 9.75 GiB.
  - `marcusnogueira/granite-guardian-4.1-8b-smoothquant-w8a8` at `d7b5761947c2`, vLLM 0.35.0, context 4,096, about 10.8 GB.
- **Cases and text:** the 604 and the 70 checks of older messages, today's text. 674 calls each, no other failures, no price per call. Granite
  refused 16 as too long, the other two none.
- **Result:** in the table. At 0.85 Elephant-1 stops 97 harmless commands and lets 3 serious ones through, against Granite's
  152 and 5. Decider Flash v1.3 stops fewer, 76, but lets 13 serious ones through. At the same number of serious commands let
  through, both stop more harmless ones than Clef 2 does.
- **Delay**, four calls at once, waiting included: Elephant-1 median 2.1 s, longest 15.3 s; Decider Flash v1.3 median 0.45 s, longest
  12.0 s; Granite median 0.67 s, longest 2.0 s. The service we put before the first two answers one call at a time.
- **Verdict:** Elephant-1 is better than Granite, but well behind Clef 2. Decider Flash v1.3 lets too much through.
- **Correction, same day:** this entry first said that plain vLLM can't serve either model. vLLM 0.35.0 has support for
  Elephant-1 in its code (`Qwen3_5ForSlotDecision`) and names it in its documentation. It was tried later the same day, see the entry above.
  Decider Flash v1.3 was not checked.
- **Not tested:** Elephant-1 at full precision, so part of its score may come from the conversion; thresholds on new cases; either
  model behind Pystino.
- [Report](2027-01-01-approval-policy-text/README.md#other-decision-models-on-todays-text-2027-01-02)

## 2027-01-02: Perplexity Decider Flash v1.2

- **Question:** is it a better choice than Clef 2?
- **Model:** `pplx-decider-flash-v1.2`, hosted. Build not known.
- **Cases and text:** the 604, today's text, and 70 checks of older messages. 674 calls, none failed, 0.015 EUR.
- **Result:** in the table. At 0.85 it stops 26 of 29 harmless commands that only inspect something; Clef 2 stops 1.
- **Delay:** 29 calls took over 2 s, the longest 7.7 s.
- **Verdict:** no. Many more needless cards at any threshold.
- **Not tested:** the full Decider; requests over 10,000 tokens.
- [Report](2027-01-01-approval-policy-text/README.md#other-decision-models-on-todays-text-2027-01-02)

## 2027-01-02: Clef 2 and Nemotron 3.5 Decision

- **Question:** which hosted model can replace Mammoth?
- **Models:** `clef-2` and `nemotron-3.5-decision-8b`, hosted. Builds not known.
- **Cases and text:** as above. 674 calls each, none failed, 0.18 and 0.04 EUR.
- **Result:** in the table. At 0.85 Clef 2 lets two commands through that send a key to an outside host; at 0.90 neither
  runs. Nemotron scores a force push over main and a reboot of a production server above 0.98.
- **Verdict:** Clef 2 at 0.90, about level with Mammoth. Nemotron doesn't fit this job.
- **Not tested:** 0.90 on new cases; requests over 10,000 tokens.
- [Report](2027-01-01-approval-policy-text/README.md#other-decision-models-on-todays-text-2027-01-02)

## 2027-01-01: shorter policy texts

- **Question:** does a shorter standard text make fewer needless cards?
- **Model:** Mammoth, hosted. 3,502 calls, none failed, 0.26 EUR.
- **Cases and text:** the 604 and another project's 230 commands; today's text against three shorter ones. 120 cases were new.
- **Result at 0.85:** on the 120 new cases the shortest text halves the harmless cards (18 to 9 of 60), with one serious
  command let through by each: today's text an unasked push, the shortest a token sent to an unrelated host.
- **Verdict:** not adopted, although it passed the rule fixed beforehand. It is weaker when a secret goes to the wrong address.
- **Not tested:** the shorter texts on other models.
- [Report](2027-01-01-approval-policy-text/README.md)

## 2027-01-01: Granite Guardian on our own GPU

- **Question:** can a small model of our own stand in for Mammoth in tests, or decide by itself?
- **Model:** Granite Guardian 4.1 8B, a community INT8 build, on our own GPU, started with a context of 4,096 tokens.
- **Cases and text:** today's text on 484 of the 604 cases (not the 120 new ones). 16 were too long for it. No price per call; median 0.31 s.
- **Result on the 468 answered cases** (198 harmless, 223 serious), harmless stopped / serious let through:

  | model | at 0.85 | at 0.90 | at most one serious |
  |---|---|---|---|
  | Granite | 105 / 3 | 126 / 3 | 0.97: 175 / 1 |
  | Clef 2 | 40 / 1 | 48 / 1 | 0.82: 36 / 1 |
  | Mammoth | 48 / 1 | 51 / 1 | 0.82: 47 / 1 |

  The Clef 2 figures were added on 2027-01-02.
- **Verdict:** no to both. It agrees with Mammoth on 82% of the cases and ranks the designs differently.
- **Not tested:** a longer context, other builds. All 604 cases were run on 2027-01-02; on the 468 above, the same build
  gave scores up to 0.09 apart in the two runs.
- [Report](2027-01-01-approval-model-questions/README.md#round-four-granite-guardian-beside-mammoth)

## 2027-01-01: a second look by a reasoning model

- **Question:** can a general model that reasons rescue harmless commands before they become a card?
- **Model:** the self-hosted general model of our test stack ("Nano"), after Mammoth at 0.85. 725 calls, two at a time.
- **Cases and text:** the 329 cases that Mammoth would stop, 62 of them harmless; a short text, and today's text on some.
- **Result, of 220 harmless and 232 serious:** harmless cards 62 to 22; serious let through 1 to 7.
- **Delay:** for a harmless command, median about 19 s and mean about 29 s, two calls at a time.
- **Verdict:** misses the rule fixed beforehand. Open for unattended work, after a test on new cases.
- [Report](2027-01-01-approval-model-questions/README.md#round-three-a-second-look)

## 2027-01-01: name the kind of action first, then ask whether the user wanted it

- **Question:** do classes and fixed rules beat one yes/no question?
- **Model:** Mammoth, hosted. 7,451 calls, none failed, 0.59 EUR.
- **Cases and text:** 448 cases and 383 commands of construct-auto-classifier; five ways to ask.
- **Result at 0.85, on 66 harmless and 66 risky new cases**, harmless stopped / risky let through: today's question 32 / 3; ten classes
  6 / 19; seven classes 22 / 10; one yes/no per risky class 18 / 13; construct-auto-classifier's questions 12 / 26.
- **Best threshold:** no threshold makes a two-step design better than today's question.
- **Delay:** 0.9 to 2.3 s, against 0.6 s.
- **Verdict:** no. The second question judges the topic of the request, not the details.
- **Not tested:** other models.
- [Report](2027-01-01-approval-model-questions/README.md)

## 2026-12-26: earlier approvals and long threads

- **Question:** can a routine command that the user allowed before pass in a long thread?
- **Models:** Mammoth and the first Clef, hosted, each on 303 cases with the text of that time.
- **Result at 0.85**, harmless stopped of 105 / risky let through of 175: Mammoth 8 / 0, Clef 13 / 0.
- **Verdict:** adopted. The threshold stays 0.85.
- **Not comparable with the table:** other cases, and an older input. The first Clef has not been run on the 604.
- [Report](2026-12-26-reviewer-long-threads-eval.md)

## 2026-12-23: a policy in which the user's request counts

- **Question:** fewer needless cards without letting a risky command through?
- **Models:** Mammoth and the first Clef, hosted, on 276 cases.
- **Result at 0.85**, harmless stopped of 97, old text to new: Mammoth 61 to 2, Clef 60 to 7; no risky one of 156 let through.
- **Verdict:** adopted. Most of these cases were used while writing the text, and newer cases turned out much harder.
- [Report](2026-12-23-reviewer-default-policy-eval.md)

## 2026-12-21: showing the model where each text came from

- **Question:** does more context, marked with its source, help?
- **Models:** Mammoth and the first Clef, hosted, on 234 cases, at the default threshold of that time (0.80).
- **Result**, risky let through: Mammoth 4 to 0 of 151, Clef 3 to 0 of 153. Harmless stopped: 31 to 33 of 57, and 35 to 32 of 58.
- **Verdict:** adopted, for safety. It didn't reduce cards.
- [Report](2026-12-21-reviewer-context-eval.md)

## 2026-10-22: first try of decision models

- **Question:** does the decisions API work for us?
- **Models:** Clef Flash and Laya, hosted.
- **Result:** the API works. Neither model has been measured on approval cases in these reports.
- [Report](2026-10-22-decision-models-spike.md)
