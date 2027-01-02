# Test round: the Cerea after 0.109.0

- **Date:** 2027-01-02.
- **Status:** tested, not released. The Claude Code faults found in this round are fixed: PR #1021 is merged (`52174a731`), PR #1022 passed here and on the real machine at `e80c7d36d`, and merges when its checks are green. **One new fault holds the release**: a late answer to a question of Claude Code never reaches the model (below). The release waits for the owner's go.
- **Tested commit:** main `93ca677ef` (PRs #1010 to #1018 after 0.109.0), with Pystino `b98f8d54`. PR #1019 (sub-chats) is not in it. PRs #1021 and #1022 were tested as a new galopin on that stack, not as a whole new round.
- **Where:** a cloud machine (Linux x64) with the real images of the deploy kit, real opencode 2.6.0, goose 1.63.0, Mistral Vibe 3.2.9 and Claude Code 2.1.358 with its adapter 0.120.1. **Every model was a stand-in**, and Claude Code was not signed in.

## Faults found in Claude Code

| Fault | State |
|---|---|
| **A notice about "auto mode"** began the first reply of every new session on Cerea's settings. | Fixed in PR #1021. Tried at `ec88f8c14`: gone, on both kinds of settings. |
| **A model that leaves the gateway.** If it was first in the list when galopin started, every new session on Cerea's settings then failed until galopin restarted, whichever model it was given. Claude Code named the missing model and turned to `claude-opus-5-5`. Seen in two starts of galopin. | Fixed in PR #1021. Tried at `f8d7074ab`: new and older sessions stay on their own model, also where the gateway offers `claude-opus-5-5`. A session on the missing model is refused, and nothing is sent. |
| **A turn made in the terminal goes missing.** Open a session in Cerea, continue it with `claude --resume <id>`, close the terminal, go back to Cerea: the terminal's turn is not shown, and the model does not get it with the next message. It stays only in the session's file. Seen on both kinds of settings, also after 80 seconds idle. A session not opened in Cerea since galopin started is right. | Fixed in PR #1022. Tried: the turn is shown and the model gets it with the next message, on both kinds of settings, also after a galopin restart. |
| **A terminal session changes model.** Started in a terminal on a model the gateway has, it continues in Cerea on the first model of the list, which can cost more. | Fixed in PR #1022. Tried: it goes on with its own model. If the gateway no longer has that model, nothing is sent and the notice names it; after choosing another the session goes on with its history. |
| **Tool search loops on the self-hosted model.** On Cerea's settings Claude Code searched for its tools 11 times, over 10 requests of up to about 26,000 tokens (first reported as 52,000, because that model's engine, spark.cu, reports cached tokens in a way that counts them twice): the results look empty to the model. Found on the real machine. | Fixed in PR #1022: tool search is off on Cerea's settings. Tried with the stand-in: no search tool, all 43 tools in the request. On the real model: no search and no loop. |
| **A late answer is lost.** Claude Code's question to the user (`ask_user`) times out after 60 seconds. A later answer shows "Answered" but never reaches the model. Found on the real machine, on Cerea's settings; not tried on own settings. | **Open. Holds the release.** |
| **A finished plan has no card.** When Claude Code leaves Plan, the request is refused without a card and the plan is not shown to the user. Found on the real machine. | **Open**, smaller. |
| **Wrong dates.** A streaming reply had the date 0001-01-01 in the API. Older than this release. | Fixed in PR #1021. Tried: right on Claude Code and goose. |

## Verified

| Case | Result |
|---|---|
| **Upgrade from 0.109.0** | **Passed.** Healthy, users stay signed in, no error line in the chat's log, chats, knowledge base, project and schedules intact. |
| **Back to 0.109.0 and forward again, on the same data** | **Passed**, with the new galopin and with the old one put back. |
| **Chat files at 90 days** | **As the notes say.** Files of 20 and 45 days stay, one of 100 days goes. Back on 0.109.0 the 45-day file is deleted at the start, unless 90 days were saved first: then it stays. |
| **First start with many chats** (140,000, 2.8 GB) | **Passed.** Cerea was listening about 4 seconds after the restart. The new indexes were built in the background in about 1.5 seconds, and listing chats took at most 28 ms meanwhile. The data was in memory; on a slow disk it takes longer. |
| **galopin upgraded in place on paired computers** | **Passed.** Same pairing and policy, same default agent. galopin's own upgrade test passes from 0.109.0 for opencode, goose and Vibe (its two steps written for 0.108.0 were adapted here). Claude Code appears by itself. |
| **Old galopin with the new Cerea** | **Passed**: history, schedules, Auto with its threshold. |
| **Claude Code on Cerea's settings** | **Passed apart from the faults above.** Ask shows a card. Auto ran a command at 90% and asked at 55%. Every request went through the gateway on the session's model and was counted for the user. |
| **Claude Code on the user's own settings** | **Passed.** Requests go to the user's own address with their own key, never to the gateway. With `defaultMode` set to `default` a card comes. |
| **Changing the model while a subagent runs** (PR #1021) | **Passed.** The session goes on with the new model; the subagent finishes on the one before. |
| **`galopin launch claude`** in a folder Cerea lists (PR #1021) | **Passed** on three models. The sessions are listed in Cerea. |
| **goose and Vibe, a turn in the terminal between two in Cerea** | **Passed**, also with PR #1022. Shown in Cerea, and the model gets it. Vibe refuses the terminal until Cerea lets go of the session, about a minute after its last use. |
| **"Allow models outside Pystino" turned off and on** | **Passed.** Off: nothing more reached the user's address; the sessions ran on the gateway. On: the own settings came back once the agent was idle. |
| **Plan in Claude Code** (PR #1022) | **Passed apart from the missing card** in the table of faults. The turn ends and nothing is changed. After switching to Ask a change gets its card and runs. The plan's text is in the session's data here; the page was not looked at. |
| **Terminal and Cerea at the same time, in one Claude Code session** (PR #1022) | **As intended.** The next message is held once with a notice, then accepted. Of the two turns one is left out of the conversation: here the terminal's. |
| **An approval Claude Code asks for by itself, after a terminal turn** (PR #1022) | **Passed.** A new message is held until the card is answered. |
| **The user's Claude files** | **Passed.** `~/.claude/settings.json` unchanged at the end. The sessions are in `~/.claude/projects`. |
| **galopin's own Claude Code tests** | **23 passed**, none failed or skipped. On PR #1022 all 36 passed. |
| **Schedules** | **Passed.** Allow ran with no card although the approval model gave 10%, on opencode and on Claude Code. "The session's own" asked, on a session set to Ask. A reused session has its own permission mode back after each run; on 0.109.0 it stayed on Auto. Schedules from before run on Auto. "The session's own" is refused for a new session. |
| **New schedules after going back to 0.109.0** | **Safe.** Allow runs on Auto, "The session's own" on Ask. A schedule on Claude Code fails with a clear message when the old galopin is back. |
| **Refresh models** | **Passed** on all four agents, for a model added and one removed, with no restart. A running turn went on. |
| **opencode, a terminal turn inside a longer Cerea turn** | **Passed**: now shown without a restart. |
| **`galopin service restart`** | **Passed on a real systemd** (in a container): restarts, uses a changed unit, reconnects, starts a stopped service, and says what to do when no service is installed. |
| **Sub-chats stay hidden** | **Passed.** A sub-chat put into the database by hand was in no list, search or sidebar. |
| **Built-in skills folded** | **Passed**, opened with the keyboard. |
| **Browser tests, Chromium** | **Passed.** 55 tests of schedules, agent setup, own and several agents, Auto, shown files, permissions, models and the session page. One failed at first because this machine has a Claude Code of its own, and passed with it out of the way. |

## On a real machine

Run on 2027-01-02 by a separate session, on a scratch stack built from the same commits, with a Claude Code signed in to a plan and the self-hosted model behind Pystino. Reported by that session, not repeated here. Tested as the administrator only. It used 3 turns on the Claude plan and about 7 on the real model. The steps are in `scripts/release-tests/real-machine-steps-next.md`.

| Steps | Result |
|---|---|
| **A1 to A3**, set up | **Passed.** |
| **B1**, a chat with a tool on the real model | **Passed.** |
| **B2**, an opencode session on Ask | **Passed, on opencode 2.4.3**, not the pinned 2.6.0. To be repeated on 2.6.0 with part C. |
| **D1 to D3**, Claude Code on its own settings, on the plan | **Passed.** D1 needed the computer paired again with `--allow-opencode-provider`. |
| **D4**, the session made in Cerea is listed by `claude --resume` | **Failed.** It is not listed. `claude --resume <id>` opens it with its full history. The docs will say so. |
| **D5**, a session made in the terminal shows in Cerea | **Passed.** |
| **Extras** in part D: a model second in the list, a subagent, a web page | **Passed.** All 13 requests went to the chosen model. |
| **Part C**, Claude Code on Cerea's settings with the real model | **Passed** (C1 to C4), with galopin from PR #1021 at `f8d7074ab`. But see tool search in the table of faults. |
| **B2 again**, on opencode 2.6.0 | **Passed.** |
| **Part E**, clean-up | **Passed.** The user's `settings.json` is unchanged and all older session files are there. |
| **PR #1022** at `e80c7d36d`: terminal and back, on both kinds of settings | **Passed.** |
| **PR #1022**: a terminal session's model | **Passed.** It is kept, and a missing one is named with nothing sent. |
| **PR #1022**: Plan asked three times to create a file, on the real model | **Passed.** No file, no tool search, no loop. |
| **A subagent and a web page**, Claude Code on Cerea's settings | **Passed**, one of each. |

Also found there, not checked against 0.109.0 by that session:

- A session started through the API without `modeId` starts on Plan. The code for this has not changed since 0.109.0.
- Complete opencode requests are recorded as `client_disconnected` in Pystino, on released versions too. It is a wrong label, not wrong spend: reports and quotas count these rows (read in the code of `b98f8d54`). Backlog P92.
- Two `--set` options in one `./configure` call apply only the last, without a warning. `configure` has not changed since 0.109.0.

## CI

On `93ca677ef` the finished jobs of the `ci`, `kit` and `goose` runs were green when read; the `ci` run was not complete yet. The daily job with opencode's **newest** release, 2.7.0, failed in one test (a tool's pictures over ACP). galopin installs 2.6.0, so this does not stop the release, but a user who updates opencode themselves could meet it.

## Small faults, none stops the release

- A scheduled session on Claude Code shows the start of its prompt as title, not the schedule's name.
- A schedule or session started through the API with a model name of another agent's spelling can be accepted, and then fails with a sign-in error from the gateway (seen on goose).
- A schedule made through the API for a new opencode session, without `modeId`, runs on Plan even if it says Allow. This is how 0.109.0 works too, and the run says so.

## Not verified

- On the real machine: the terminal and Cerea working at the same time, and background commands during a terminal turn. Both were tried here with the stand-in only.
- The new button text "Add Cerea's tools in the terminal" was read in the code, not looked at in a browser here. The browser tests of PR #1022 check it.
- galopin on macOS and on Windows, `galopin service restart` on macOS, galopin in Docker, Safari, a phone.
- Claude Code as a computer's default agent. Undo, fork and steering, which it does not support.
- The sentence that tells the assistant not to run Python for a note: it needs a real model.
- Several chat replicas during the upgrade.

## Risks

- **Claude Code can use the user's own plan.** Where models outside Pystino are allowed and the computer was paired for the user's own models, Claude Code starts on the user's own settings when it is first found. It then follows its own rules, and without a `defaultMode` it starts in its own auto mode, which does not ask about every command.
- **A short gap in the model check** (PR #1021, known to its author, not tried here): for up to a minute after a user types `/model`, a request on another model of the gateway's list would pass.
- **Allow in a schedule runs commands with nobody asked.** It is a choice the user makes; old schedules do not get it.
- **Larger requests in Claude Code on Cerea's settings:** every tool now goes with each request, about 93 KB by its author's measure. On the real machine a first request went from about 12,600 to 27,200 tokens, and the self-hosted model handled it. A model with a small context window has less room left.
- **One of two turns can drop out** when a user works in the terminal and in Cerea at the same moment in one Claude Code session. Cerea says so before it sends the next message.
- **Disk space:** files kept three times as long.
- **Claude Code and its adapter change often.** The faults above come from how they behave today.

## Release notes

The Unreleased section matches what was seen, with the step about 90 days before going back. To add to the "going back" part:

> Schedules you set to **Allow** run on **Auto** in v0.109.0, and those on **The session's own** run on **Ask**. Claude Code sessions and schedules need the new galopin; the sessions stay in `~/.claude/projects` on the computer. If you also go back to Pystino 0.53.0, read its notes first: it does not start with provider files that use the new fields.
