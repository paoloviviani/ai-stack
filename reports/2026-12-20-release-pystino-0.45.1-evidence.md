# Release evidence: Pystino 0.45.1

- **Date:** 2026-12-20.
- **Owner go:** "Ok, wait for the code block fix, and then release pystino and cerea as patch" (2026-12-20 13:23 UTC).
- **Paired with:** Cerea 0.94.0; Cerea 0.94.1 pins it.

## What is in it

| PR | Summary |
|---|---|
| #125 | The upstream error mode is set on aliases only: the model page loses *Upstream errors* and **migration 0099** clears a value previously set on a model (not restored on downgrade). The mode is the alias's, then the deployment default. The model-level setting had come in with #115 and was never decided. |
| #126 | Adds `CLAUDE.md` with the Opus code-review rule (no runtime change). |

## Verified

- CI green on #125; `release-pin --check` passes; the deploy tests pass.
- On the live gateway database a read-only query found no model with an error mode set (0 of them, one alias in total), so migration 0099 clears nothing there.

## Not verified

- Migration 0099 was not run on a copy of the live database.
- The console change was not looked at in a browser by me.

## Risks

- Migration 0099 is one-way for the cleared values (they are not restored on downgrade). Live has none to clear.
- Pystino 0.45.0 is already live and its migration 0098 is applied, so a rollback to 0.44.0 needs the untested 0098 downgrade; 0.45.1's rollback target is 0.45.0.

## Rollback

Pystino 0.45.0 (0099 only clears model-level values, so the schema is unchanged).
