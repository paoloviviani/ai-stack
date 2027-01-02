# Real-machine checks for the next Pystino and Cerea

For a session on a machine that has a signed-in Claude Code and can reach a real
model. Everything else of this round ran in the cloud with stand-in models.

**Commits:** Pystino `b98f8d54`; Cerea `93ca677ef`. Part C step 1 should use the
later Cerea commit that removes the auto mode notice, once it is merged.

**Limits.** Short prompts only: about 6 turns on the real model, 3 on the Claude
plan. Use a scratch stack with fixed network ranges, never the live one. Use the
release test key; print no key. Change nothing in the user's own `~/.claude`, and
do not copy its sign-in. Do not run `galopin service install`, `restart` or
`uninstall`: the service has one name per user, so it would act on the user's own
galopin. Stop only what you started.

## A. Set up

1. Build both images from the commits, start a scratch stack with the deploy kit,
   add the real model, and let a test user use it.
2. Build galopin from the Cerea commit, outside `~/.local/bin`, which holds the
   user's own. Pair it as a second computer in a terminal: `galopin enroll` with
   `--creds <scratch>/credentials.json` and `--shim-port 41990`, then
   `galopin run` with the same `--creds` (its state goes beside that file). Give
   it its own workspace folder. `HOME` stays the user's, so that it finds the
   signed-in Claude Code. It may say that the port for `galopin launch` is taken.
3. Before anything else: `sha256sum ~/.claude/settings.json` and
   `ls ~/.claude/projects | wc -l`. Keep both.

## B. The real model through the new gateway

1. A chat that uses one tool (for example: "Use Python to add 17 and 25").
   Expect an answer, and the request with its tokens in Pystino's usage.
2. An opencode session on Ask: "Create hello.txt with the word hello". Expect one
   card, and the file after allowing it once.

## C. Claude Code on Cerea's settings, with the real model

1. New session, step Ask: "Create c1.txt with the word hello". Expect one card,
   then the file. The reply must not begin with a notice about auto mode (known
   fault of `93ca677ef`).
2. Same session: "Which file did you just create? One line."
3. Pystino's usage shows these requests on the real model. The Claude plan's own
   usage did not move (`/usage` in a terminal, before and after).
4. Step Plan: "Create c2.txt". Expect no file.

## D. Claude Code on the user's own settings, on the Claude plan

1. In the scratch stack turn on Administration > Agents > "Allow models outside
   Pystino", then set Claude Code to own settings on the test computer.
2. In the test workspace only, write `.claude/settings.json` with
   `{"permissions":{"defaultMode":"default"}}`, so that Claude Code asks.
3. New session: "Create d1.txt with the word hello". Expect a card, then the file,
   and no new request in Pystino.
4. In a terminal in the same folder: `claude --resume`. The session from step 3 is
   listed. Close it without sending a message.
5. Start a session in the terminal with one short prompt and close it. Cerea
   lists it, and opening it shows the prompt.

## E. Close

1. The checksum of `~/.claude/settings.json` is the one from A3, and the older
   sessions are all still in `~/.claude/projects`.
2. Remove the scratch stack, the test galopin and the test workspace.

Report each step as passed, failed (with the text seen) or not run.
