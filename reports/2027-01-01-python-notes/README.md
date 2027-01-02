# Python runs that only print a note: one sentence, before and after

A model sometimes runs `print("next: ...")` between tool calls. One sentence in the description of
Cerea's `execute_code` tool says not to: "Never run code only to print a note or a plan: write it as
normal text." This compares the description without it and with it.

**Result (Mistral 5 Nano, 2027-01-02, 220 runs, 336 requests, none failed): no harm seen, and no benefit shown.**

| | before | after |
| --- | --- | --- |
| Notes cases: ran code only to print a note | 0/60 | 0/60 |
| Python cases: ran real Python | 50/50 | 50/50 |
| Turns with work left: stopped too early | 0/35 | 0/35 |

Nano never printed a note, even where the turn already held one, so there was nothing to reduce. The fault
was seen on DeepSeek, which was not tested. The answers are in `answers.jsonl` (`default` is the gateway's
name for Nano).

- `cases.mjs`: 22 invented cases. 12 stop a turn where the next step is to think, search or write (in 4 of
  them a note was already printed); 10 need Python.
- `prompt.json`: the system prompt and tools of an ordinary chat with the server sandbox and code mode,
  made from Cerea 6f530b4a668c plus the sentence. `run.mjs` takes the sentence out for the "before" arm.
- `run.mjs`: sends the cases and prints the tables. A run ends at the first run of real code, at an
  answer, or after 3 requests. It also counts turns that stop too early: in 7 cases a search or a run is
  clearly still to do, and a note written as text with no tool call would end the turn. Code from the model is parsed by `notes.py`, never run.

```bash
node run.mjs --base-url URL --model find:nano --token-file FILE --out answers.jsonl
node run.mjs --out answers.jsonl --summary
```

220 runs (22 cases, 2 arms, 5 times), 1 to 3 requests each. Start it again with the same `--out` to send only
what is missing.

Limits: one step of a turn, not whole turns; one model; the tools answer nothing useful in the few requests
after the start.
