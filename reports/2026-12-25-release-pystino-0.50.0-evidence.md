# Release evidence: Pystino 0.50.0

- **Date:** 2026-12-25, written before the tag; the status was added afterwards.
- **Status:** released on 2026-12-26 from `00aa9df9`, the merge of [#153](https://github.com/paoloviviani/Pystino/pull/153). The owner's go: 2026-12-26, 08:13 UTC. `ci` and `docs` on that commit and the `images` and `stack` runs on the tag passed.
- **Tested commit:** `08c3fac1`, the last commit of #152; its merge, main `63b5f590`, has the same code. The model images were the ones built from main `1a813936` with the changed source of the redaction service put over them; packages and lock file are the same.
- **Paired with** Cerea 0.100.0 in its own deploy files. Cerea 0.101.0, released the same day, pins this release; see [its evidence](2026-12-25-release-cerea-0.101.0-evidence.md). #153 adds the version, the regenerated deploy files and the notes, and no other code.

## What is in it

| PR | Summary |
|---|---|
| #150, #152 | A second Italian VAT type, `IT_VAT_CODE_IN_CONTEXT`: 11 digits are hidden only near a word such as "P.IVA" or "VAT", in a column with one, or in a field name with one. `IT_VAT_CODE` stays Presidio's own detection. #150 had replaced it, #152 put it back and made the rule a type of its own (owner, 2026-12-25). The documentation now says how phone numbers are recognised and what that hides by chance. |
| #151 | The opencode setup script installs 2.6.0. |

## Verified

- **The live redaction check** (`scripts/test_redaction_live.py` in Pystino) through a gateway on built images: all checks passed with the pattern, spaCy and GLiNER images.
- **15 VAT cases through the gateway** (`scripts/release-tests/vat_cases.py`), reading what reached the model, with each of the three images and three policies:
  - only `IT_VAT_CODE_IN_CONTEXT`: numbers in a sentence, a table, a CSV column and a field name are hidden; file sizes, the one from the owner's report among them, are sent;
  - only `IT_VAT_CODE`: every valid number is hidden, sizes too, as in 0.49.0;
  - both: the same as `IT_VAT_CODE` alone.
- **`IT_VAT_CODE` equals its behaviour before #150:** 415 texts, no difference, in the pattern, spaCy and GLiNER set-ups (run in the review).
- **The new type is offered** in the service's `/healthz` and in the console's policy editor, in Chromium.
- **Phone numbers:** 3,000 random numbers per length, for all eight countries and for Italy alone; the figures are in the documentation.
- **Independent reviews** of #150 (two) and #152. All findings are fixed.

## Worth knowing

- **With spaCy, most phone numbers are not hidden at the default threshold** (score 0.4, threshold 0.5). This is older than this release and was written only in the service's README, in part wrongly. The documentation now says it, with what to set.
- `IT00743110157`, with no space, is found by neither VAT type. That is Presidio's pattern.

## Not verified

- The final code under Cerea: Cerea's tests ran with `399503ac`, which had the rule in place of `IT_VAT_CODE`.
- An older gateway with the new redaction service, and the reverse (read in the code, not run).
- The new type in a streamed answer.
- Images built in full from the release commit with the language models.

## Going back

Put the files of 0.49.0 back. No database step. A policy that uses `IT_VAT_CODE_IN_CONTEXT` would then not find these numbers: the older service does not know the type, and the gateway logs a warning, or refuses the request when a detector is switched off or a condition counts items (read in the code, not run). Switch such a policy to `IT_VAT_CODE` first.
