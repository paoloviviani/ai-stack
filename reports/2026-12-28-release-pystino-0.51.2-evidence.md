# Release evidence: Pystino 0.51.2

- **Date:** 2026-12-28.
- **Status:** released 2026-12-28 on the owner's word ("release when ready", and that Cerea 0.104.0 wait for this change): tag `v0.51.2` on `35d32683`, the merge of [#167](https://github.com/paoloviviani/Pystino/pull/167) on top of main `e7310ee`. Not live: a live upgrade needs its own go.
- **Paired with:** Cerea 0.103.0 (the release commit names it); Cerea 0.104.0 pins this release.

## What is in it

| PR | Summary |
|---|---|
| [#166](https://github.com/paoloviviani/Pystino/pull/166), [#168](https://github.com/paoloviviani/Pystino/pull/168) | After an API key is created, the console (Overview, and the dialog of a new key) shows the base URL for OpenAI-compatible coding agents with a copy button, and how to set up Claude Code; the docs page on coding agents has the same. Console, docs and changelog only: no gateway code, setting or database step. |
| [#167](https://github.com/paoloviviani/Pystino/pull/167) | The release commit: version, deploy files regenerated from the Cerea 0.103.0 kit, the Cerea image pinned by digest, the changelog entry. |

## Verified

- **CI** green on the merge commit (`ci`, `docs`); on #167 `changes`, `check` and `gateway` passed (`console` was skipped there by its path filter: the console change was tested on #166/#168 and main).
- **`pystino release-pin --check`** passes; the two deploy tests (`test_deploy_release`, `test_deploy_pystino_only`) pass (16).
- **The tag's workflows:** `images` (dispatched by hand) and `stack` succeeded. `pystino-gateway:0.51.2` and `pystino-redaction:0.51.2-pattern` pull with no login.
- **The release text** is the v0.51.2 section of `CHANGELOG.md`.

## Not verified

- Any of the coding agents named on the page (Cline, Continue, Aider, Cursor, Claude Code) against a real gateway with the shown address. The page was read for the addresses and the environment variable names only.
- The console on a phone, and in Safari or Firefox.

## Risks

- Low: console and documentation only. Going back to 0.51.1 needs no database step.
