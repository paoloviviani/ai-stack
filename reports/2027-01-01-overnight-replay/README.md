# Replay of real commands against the approval rules (2027-01-01)

Question: of the commands a coding agent really ran for a project, how many would have stopped an unattended night,
and how many of those deserved it? Measurement only; nothing here is a decision or part of a product.

`replay.mjs` runs on the machine that holds Claude Code's session logs. It reads them, takes out secrets
(`clean.mjs`), asks Cerea's own rules (`classify.wasm`, built from `classify.go.txt` against Cerea `544be1584`),
Granite Guardian with Cerea's own text (`frame.mjs`, bundled from `frame.ts.txt`) and a self-hosted reasoning model
(`questions.json`), and writes counts to `summary.md`. Real commands never leave that machine: they go to the one
gateway given, for the two models given, and stay in a folder only their owner can read.

- **Secrets:** a command with any sign of a literal secret is left out whole and counted; so is a paragraph of a
  message that names a credential. Tool output is not used. Known limit: a password that is an ordinary word with
  nothing around it that says so isn't recognised.
- **What a destructive command acted on** (`made.mjs`): "made by the same session" only with proof, that is a command
  that fails when the thing exists already. Everything else is earlier, before or unknown.
- **Limits:** one check per command, one answer per question, a reasoning model's reading instead of a checked truth,
  no view of how the agent would have gone on after a refusal, and Granite is not the model used in practice.

`classify.wasm` (6.7 MB) isn't in the repository. Build it in Cerea's `agent/` with the file as `_replay/main.go`:
`GOOS=wasip1 GOARCH=wasm go build -ldflags="-s -w" -o classify.wasm ./_replay`.

It was run once, on 2027-01-01, before these were caught: a weak literal password piped into a sign-in command,
glued to curl's `-u`, or named in the plural. Its counts come from real work, so they aren't published here.
