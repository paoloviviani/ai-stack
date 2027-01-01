# Ideas from similar tools

A page to look things up in, not a plan. It lists features of other tools that
could be useful in Cerea or Pystino, so that they are easy to find if the need
comes up. **Nothing here is decided or scheduled.** An idea that is wanted gets
its own backlog row first ([C439](backlog.md) is the row for this page).

How to read it:

- The tools were read (documentation, changelog and parts of the code), not run,
  unless a section says so. What a feature does is what its makers describe.
- "Today" compares with Cerea's `main` of 2026-12-27 (`c5dd752`) and Pystino's
  (`d4ca0874`). Check it again before using it.
- Paths are in the tool's own repository, at the commit named in its section
  where there is one. They were all still there on 2026-12-27.
- For AGPL code: take the idea only, never the code. Cerea and Pystino are
  Apache-2.0.

To add a tool: one section with its repository, licence, version and date read,
then one row per idea. If an idea already has a backlog row, link the row.

## Find by subject

| Subject | Where |
|---|---|
| Reviewing an agent's changes | Juggler 1, OpenChamber 1 |
| Checking an unattended agent's work | Juggler 2, OpenChamber 2, OpenResearch 2 and 3 |
| Waking an agent when something happens | Paseo 1, OpenChamber 3, gptme 2, OpenResearch 1 |
| Agents directing other agents | Paseo 4, OpenChamber 4 and 5, Fluso 1, OpenResearch 9 |
| Previewing a web app on a remote machine | Paseo 3, OpenChamber 6, gptme 3 |
| Context, usage and quotas | Juggler 3, Paseo 2, gptme 1, OpenChamber 8, OpenResearch 7 and 8 |
| Long jobs, clusters and Slurm | OpenResearch 1 and 2 |
| Papers, LaTeX and figures | OpenResearch 4, 5 and 10 |
| Giving an agent a secret | OpenResearch 6 |
| Notes, mail and research reports | Odysseus 1 to 4 |
| Choosing between a chat and an agent | Odysseus 6 |
| Issues and pull requests | OpenChamber 7 |
| Browser and desktop control | browse, DeskDive |
| Files, PDF and dictation | Unsloth, darkline, Hex, MacRemote 3 |
| Tools and connectors on the user's computer | MacRemote 1, 2, 4 and 5 |

## Juggler

[juggler-ai/juggler](https://github.com/juggler-ai/juggler): a desktop, browser
and phone app for coding agents, for one user. Read 2026-12-27 at `52552ee`
(0.9.0 and unreleased changes). Core **AGPL-3.0**; `web/extensions` and
`web/sdk` Apache-2.0.

| # | Idea | Where | Today | Decision |
|---|---|---|---|---|
| 1 | **Several comments on a diff, sent together.** Comments on lines wait above the message box, with file and line, and go with the next message. | `web/js/components/composer-notes.js` and `diff-viewer.js` beside it (AGPL) | **Ask about this** in Cerea quotes the selected lines into the message box. | Look-up only |
| 2 | **"Second look".** Before an unattended run or a sub-agent that may have changed something finishes, it checks again the choices it had to guess at. One more model call; off by default. | `web/extensions/juggler-core/hooks/second-look-hook.js` (Apache-2.0) | Nothing automatic. **Second opinion** has another agent check a session's work on request. | Look-up only |
| 3 | **What fills the context.** The token meter shows how much goes to connectors, tools, instructions and the provider. | Changelog 0.8.6; code not read | Cerea's meter shows input, output, cache and the last compaction. | None |

Its Git client is much richer than Cerea's; not proposed.

## Paseo

[getpaseo/paseo](https://github.com/getpaseo/paseo): coding agents on your own
machines, from desktop and phone. Read 2026-12-27 at `ddb014d` (0.22.4).
Apache-2.0, except third-party parts. An earlier, wider study is the
[Paseo parity plan](2026-09-23-paseo-parity-plan.md) (0.8.0).

| # | Idea | Where | Today | Decision |
|---|---|---|---|---|
| 1 | **Watch a pull request.** The agent wakes on new checks, reviews and comments. | Changelog 0.17.1 and 0.22.0; code not read | A Cerea schedule can check again on a timer only. | Look-up only |
| 2 | **Quota forecast.** Warns when the current pace will use up a quota before it resets. | Changelog 0.17.1; code not read | Pystino has quotas, but no forecast was found in its quota pages or in Cerea's texts. | Look-up only |
| 3 | **A remote machine's `localhost` in the app's browser**, through a tunnel. | `packages/desktop/src/features/browser-proxy` (0.18.0) | None. An example for C105 and C120 ([backlog](backlog.md)). | Both rows wait |
| 4 | **Agents that steer and report to each other**: a sub-agent's result comes back to the agent that started it; profiles say when to use each agent. | `public-docs/orchestration.md` | Compare with [ADR 0174](../docs/adr/0174-chats-hand-work-to-agents.md) (C428). | Open in the ADR |

Already covered: hiding message text in notifications (0.22.4). Cerea's push
notifications never contain message text, commands or prompts.

## OpenChamber

[openchamber/openchamber](https://github.com/openchamber/openchamber): an
interface for opencode on desktop, web, phone and VS Code. Read 2026-12-27 at
`39b3bfa` (2.12.1): documentation, changelog, and the modules' own notes rather
than all their code. **MIT.** Pages named below are in
`packages/docs/content/docs/`, modules in `packages/web/server/lib/`. Earlier looks: its file viewer and terminal in the
[code files and terminal plan](2026-09-24-code-files-and-terminal-plan.md), its
browser in [ADR 0116](../docs/adr/0116-browser-use.md).

| # | Idea | Where | Today | Decision |
|---|---|---|---|---|
| 1 | **Changes Walkthrough.** A model groups a diff into steps, orders them so that each builds on the last, and explains each one. It gives no verdict, and says so when the diff is too big for the model. | `walkthrough.mdx`, `walkthrough/` (1.18.0) | None; Cerea shows the diff file by file. | None |
| 2 | **Session goals.** After each turn a small model checks the work against the goal, and the session continues until it is done, blocked or out of budget. One notification at the end. A scheduled task can run as a goal. | `session-goals.mdx`, `session-goal/` (1.16.0) | No automatic check against a goal. **Second opinion** works on request, and a scheduled run can plan another check. | None |
| 3 | **Waiting without polling.** The agent subscribes to a pull request, ends its turn, and is woken when there is something to act on. | `pr-watch/`, `extension-waits/` | As Paseo 1. This is the version with readable, reusable code. | None |
| 4 | **Leads.** One session directs a team: it hands out tasks, checks the results, and shows who works on what and what needs the user. | `leads.mdx`, `session-lead/` (2.8.0, 2.10.2) | Compare with ADR 0174 (C428). | None |
| 5 | **Multi-run and Fusion.** The same prompt goes to several models, each in its own worktree if wanted; Fusion combines the best parts. | `multi-run.mdx`, `packages/ui/src/lib/multirun` | Cerea's **Committee** asks two or three agents the same question, on different models if wanted. It does not run the same coding task in separate worktrees or combine the best parts (C219, best of N). | See C219 |
| 6 | **Preview and point.** Finds dev servers that are running and opens them beside the chat, remote ones too. The user marks an element or draws on the page, and the agent gets the note and a screenshot. | `preview.mdx`, `desktop-browser.mdx`, `dev-servers/`, `dev-tunnel/` | None. For C105 and C120. | Both rows wait |
| 7 | **Start from an issue or a pull request** on GitHub, GitLab, Gitea, Forgejo or Gerrit, and send failed checks or review comments to the agent. | `github.mdx`, `issues-and-prs.mdx` | None found. | None |
| 8 | **Auto model.** Each prompt is sorted (trivial, research, implement, hard) and goes to the model chosen for that kind. | `auto-model-routing.mdx`, `routing/` | Pystino has routing and decision models; compare with those first. | None |
| 9 | **Move a session to another machine**, with its uncommitted changes. | `move-session-to-machine.mdx` | **Fork from here** starts a new session on another computer with the chat attached, without the uncommitted changes. | None |
| 10 | **Agent pages.** The agent asks a question on a small page, and can send it to a colleague by link and PIN; the answer comes back into the session. | `agent-pages.mdx`, `share-pages/` | Cerea asks the user in the chat; nobody else can answer. | None |

## gptme

[gptme/gptme](https://github.com/gptme/gptme): a terminal agent with a web
interface. Read 2026-12-24 at `487db9d` (after 0.39.0). MIT.

| # | Idea | Where | Today | Decision |
|---|---|---|---|---|
| 1 | **Recall after compaction.** The model can fetch an old tool result that compaction removed. | `gptme/tools/recall.py` | After Cerea's compaction ([ADR 0171](../docs/adr/0171-automatic-compaction-of-long-chats.md)) the model no longer has the old messages. | Part of C448 in the [backlog](backlog.md) |
| 2 | **Wake on a condition**: until a command succeeds, when it ends, on its output, or on a timer. | `gptme/tools/watch.py` | Schedules check again on a timer. | None |
| 3 | **A running web app behind the server's sign-in**, in its own sandboxed origin. | `gptme/server/preview_proxy_api.py` | None. For C105 and C120. | Both rows wait |
| 4 | **A rail to jump around long chats.** | `webui/src/components/ConversationMinimap.tsx` | Built in Cerea 0.99.0 (C401). | Done |

## OpenResearch

[alphaXiv/OpenResearch](https://github.com/alphaXiv/OpenResearch): a desktop
app, web page and command line (`orx`) in which coding agents run experiments
on a laptop, a cluster or rented GPUs, for one user. Read 2026-12-27 at
`c4803af` (0.3.0): its instructions to agents, documentation, and parts of the
code; nothing was run. **MIT.** Cerea compared at `7d33e34`. Skills named below
are in `shipped-prompts/skills/`.

| # | Idea | Where | Today | Decision |
|---|---|---|---|---|
| 1 | **Jobs that outlive the turn.** The agent submits a job (this machine, SSH, Slurm, Kubernetes and others) and ends its turn. The server watches the job with no model, keeps its log, and wakes the agent when it ends. On this machine, SSH and Slurm, a job can also send a message while it runs, by adding a line to a file (at most one every 10 minutes). A lost connection is never reported as a stopped job. | `crates/orx-host`, `crates/runs/src/notify.rs`, `crates/compute/src/jobs/slurm.rs`, `orx-compute` | An opencode command left in the background wakes its session when it ends; after 6 hours Cerea no longer counts it as work. goose and Vibe report none. Nothing follows a Slurm job: a schedule has to check again on a timer. | None |
| 2 | **Stop rules and a cheap watcher.** Rules checked with no model stop a job, or ask: a value that is not a number, no progress, cost over a limit, worse than the parent experiment's run at the same step. Beside them, a small model reads a digest of at most 16 KB when something changes, or every 30 minutes. It can raise a flag that wakes the agent, and cannot stop anything. | `crates/runs/src/rules.rs`, `crates/runs/src/watch/digest.rs`, `orx-experiment-runs` | None. Needs 1 first. | None |
| 3 | **A fresh reviewer before the next step.** While an agent works alone towards a goal, each finished turn asks for a new reviewer. It gets the goal in the user's own words and the evidence, and is not told the agent's conclusions. The agent then goes on, or stops and says why. | `crates/chats/src/research.rs`, `orx-experiment-runs/references/review.md` | **Second opinion** works on request; its brief is written by the agent being checked. Close to OpenChamber 2 and Juggler 2. | None |
| 4 | **Search of the scientific literature**: alphaXiv, OpenAlex, bioRxiv and PubMed, with a limited number of rounds, duplicates removed, and rules for citing (read a paper before relying on it, cite the page, quote only what was read). | `orx-lit-review`, `crates/account/src/papers.rs` | Web search and page reading, and a mark on links the chat never saw. No scientific source. alphaXiv has its own [connector](https://www.alphaxiv.org/docs/mcp), whose published sign-in details fit what Cerea supports; not tried. | None |
| 5 | **LaTeX papers.** The PDF is built beside the source at each save. Overleaf is kept in step through its Git access; a file changed on both sides is put to the user. | `crates/projects/src/paper/overleaf.rs`, `latex.rs`, `orx-paper` | None: Cerea's documents export to Word and PDF, with LaTeX only for formulas. | None |
| 6 | **A card that asks for a secret.** The agent names the variables it needs and why. The user types the values on a card; they go to the agent's shell, and the model is told that they were saved, not the values marked secret. | `crates/chats/src/env_request.rs`, `ui/src/components/EnvRequestCard.tsx` | No such card was found. The user sets the variable on the computer, or types it into the chat. | None |
| 7 | **Wait for the allowance to come back.** When a subscription's limit is reached, messages wait and go on by themselves at the reset. | `crates/chats/src/usage_hold.rs` | Cerea says that the quota is used up; no waiting was found. | None |
| 8 | **Change engine in the middle of a chat.** The new engine gets the user's own messages first, within a size limit, and references to read the rest. | `crates/chats/src/handoff.rs`, `switch.rs` | **Fork from here** starts a new session with the chat attached. | None |
| 9 | **Swarm.** Many agents on one goal, with a shared board, a director, reviews between models, and limits on time and cost. | `crates/chats/src/swarm.rs`, `orx-swarm`, `orx-swarm-director` | Compare with ADR 0174 (C428). Costly, and made for experiments with one number to improve. | None |
| 10 | **Figures checked by code** before they are handed over: overlapping or cut text, text too small, missing axis labels, fonts. | `orx-figures/assets/orx_figstyle.py` | Cerea's `charts` skill asks the model to inspect the figure; no script does it. | None |

Not to copy: live Overleaf sync, which speaks Overleaf's internal protocol with
the user's session cookie, taken from the browser on a Mac
(`crates/projects/src/paper/live.rs`, `browser_cookies.rs`); and the `orx-feedback`
skill, with which the agent sends reports to the makers without asking first (it
can be turned off).

## MacRemote

[viticci/MacRemote](https://github.com/viticci/MacRemote): a native Mac app that
offers a Mac's command-line tools, MCP servers, skills and files to ChatGPT,
Claude and other apps, as one MCP server. Read 2026-12-29 at `e93df18` (1.8):
its documentation and parts of the code; nothing was run. **MIT.** Cerea
compared at `0807fd58` (0.105.0), the native Mac app at `4ec962f`.

| # | Idea | Where | Today | Decision |
|---|---|---|---|---|
| 1 | **A command as a tool, with no MCP server to write.** The user names one program, its exact arguments and typed inputs (`pandoc {file} -o {output}`), and the assistant gets a tool that runs only that. No shell, so no pipes or wildcards; a time limit; everything it started is stopped with it. | `Models/ToolDefinition.swift`, `Services/ToolArgumentResolver.swift`, `Services/ProcessRunner.swift` | A chat reaches a program on the user's computer only through an MCP server listed in `mcp.json`. [ADR 0177](../docs/adr/0177-chat-in-a-folder.md) (C445) proposes fixed actions written by us, LaTeX first; commands that the user defines would go further. | None |
| 2 | **Bring in the MCP servers other apps already have.** It reads the settings of Claude Desktop and its extensions, Claude Code, Codex, Cursor, VS Code, Zed, opencode and others, lists what it finds, and starts nothing until the user imports it. Keys written in plain text in a header are refused. | `Services/MCPConfigLocator.swift`, `Services/LocalMCPScanner.swift`, `Services/ClaudeExtension.swift` | The user writes `mcp.json` by hand, or points galopin at one file in Claude's format (`--mcp-config`). | None |
| 3 | **A saved file keeps its Finder tags, comments, access rules and creation date.** | `Services/NativeToolExecutor.swift` | When a chat replaces a file in a shared folder (C449), galopin keeps its permissions only. | None |
| 4 | **Long calls go on in the background** through MCP's Tasks extension: after 20 seconds the caller gets a handle and collects the result later. | `Services/ToolCallTasks.swift` | Cerea has no support for Tasks. A connector call ends after 2 minutes without a sign of progress (`MCP_TOOL_TIMEOUT_MS`). For C445. | None |
| 5 | **Skills that come from an MCP server**, read with its tools. Each one is off until the user shares it. | `Services/MCPUpstreamSkills.swift`, `Services/SkillCatalog.swift` | Cerea takes skills from its own list only. | None |

To remember for the native Mac app: MacRemote froze at full CPU when several
switches changed at once while Screen Sharing, a dictation app or an agent was
reading the screen (its issue 14, fixed in 1.3.1). Its fix changes each switch
just after the window is drawn (`Views/DesignSystem/DeferredSwitch.swift`). The
native app uses the same system switches; no such freeze has been reported there.

Usable today without building anything, but not tried: the same author's
[RemCTL](https://github.com/viticci/remctl) (Apple Reminders, MIT) has its own MCP
server, `remctl mcp`, so it should work as a local connector.

Not proposed: its public links, sign-in for other apps, approvals and result
cards. Cerea connects outwards from the computer, and has its own.

## Fluso

[fluso.ai](https://fluso.ai), hosted, by Prem AI; closed source.
[Documentation](https://docs.fluso.ai/llms-full.txt) read 2026-12-26.

| # | Idea | Today | Decision |
|---|---|---|---|
| 1 | **One main conversation per agent**, with side sessions whose results return to it on their own. | Compare with [ADR 0174](../docs/adr/0174-chats-hand-work-to-agents.md) (C428). | Open in the ADR |
| 2 | **An inbox** of approvals, failures and results of routines; approvals can be answered there or in the conversation. | Cerea's **Needs you** list gathers approvals and questions from all agent sessions, answerable there. It does not list failures or results of schedules. | None |
| 3 | **Allow, Read only or Deny per app**, enforced outside the model. | A connector is on or off in Cerea, and the chat's permission level decides when it asks. No read-only setting per connector was found in its connector page. | None |

## Tools by Anomaly

By the makers of opencode. Read 2026-12-21; the versions read were not noted.

| Tool | Idea | Today | Decision |
|---|---|---|---|
| [browse](https://github.com/anomalyco/browse) (MIT) | The user shows a flow and it is recorded for reuse; a card hands the browser back for a sign-in; the user lends one tab. | Cerea keeps its own extension ([ADR 0149](../docs/adr/0149-cerea-browser-extension.md)), which asks before actions with real effects; browse has no approval per action. Recording is C217. | None |
| [darkline](https://github.com/anomalyco/darkline) (MIT or Apache-2.0) | Compare and redact PDFs, export to Markdown. | Cerea's PDF notes and forms use pdf.js ([ADR 0168](../docs/adr/0168-pdf-notes-and-forms.md)). darkline's MCP server has 55 tools, too many to offer to a model as they are. | None |
| [Hex](https://github.com/anomalyco/hex) (MIT) | Dictate into any app with a shortcut, with a local model. | Cerea dictates in its own message box. Hex's meeting transcripts could matter for C84. | None |

[OpenAuth](https://github.com/anomalyco/openauth) was read too and offers nothing Cerea or Pystino needs.

## Unsloth desktop

[unslothai/unsloth](https://github.com/unslothai/unsloth), folder `studio/`.
Read 2026-12-22 at `990156d`. **AGPL-3.0**: ideas only.

| Idea | Where | Today | Decision |
|---|---|---|---|
| **Open with**: opens a copy of a file from its browser panel in another app, such as Word. | `studio/src-tauri/src/browser_open_with.rs` | [ADR 0170](../docs/adr/0170-open-in-word.md), proposed (C378). | Open in the ADR |
| **Linked folders** as knowledge, scanned again every 30 seconds. | `studio/backend/core/rag/folder_sync.py` | Cerea reads folders shared from the desktop app, and adds their files to a knowledge base on request, not on its own. | None |

## DeskDive

[lymvista/DeskDive](https://github.com/lymvista/DeskDive): desktop control as a
connector. Read 2026-12-22 (0.4.2). MIT or Apache-2.0.

| Idea | Today | Decision |
|---|---|---|
| Touching the mouse or keyboard pauses the agent at once; pressing Escape twice stops it; only a physical click on the computer can approve. | None: Cerea has no desktop control. | Parked (C372) |

## Odysseus

[odysseus-dev/odysseus](https://github.com/odysseus-dev/odysseus): a
self-hosted personal workspace with chat, notes, mail, calendar and a browser,
for trusted users on a private network. Shell, files and MCP tools are for
administrators only. Code and specifications read 2027-01-01 at `482e0a5`, not
run. **AGPL-3.0**.

| # | Idea | Where | Today | Decision |
|---|---|---|---|---|
| 1 | **Shared notes with checklists.** Only users can share a note, earlier versions are kept (up to 50), and an agent started from a note can change that note only. | `specs/calendar-tasks-notes.md` | Project notes of up to 2,000 characters, meant for the model. No to-dos. | C489: a project's artifacts as its working memory, [ADR 0183](../docs/adr/0183-project-artifacts-as-working-memory.md) (direction and ownership accepted, not approved for building) |
| 2 | **Deep research as a run of its own**, with progress, a time limit, a saved report and a chat that continues from it. | `specs/research.md`, `src/deep_research.py` | A chat searches, reads and keeps a to-do list, and can hand a question to a research helper where the operator turned it on. | Not planned: the owner doubts it (2027-01-01), since it would be another knob |
| 3 | **A mail draft to edit before sending.** | `specs/email-contacts.md` | The approval card shows the tool and its arguments. | C490 |
| 4 | **A morning brief.** | `src/builtin_actions.py` | None ready-made. | No feature (owner 2027-01-01): a skill and a schedule could do it |
| 5 | **Approvals that tighten** when private data and outside text meet in a run. | `src/tool_capabilities.py` | None in the chat. | No (owner 2027-01-01) |
| 6 | **Chat or Agent in the message box.** | `static/app.js`, `routes/chat_routes.py` | New chat and New session are separate. | In the overhaul, [ADR 0177](../docs/adr/0177-chat-in-a-folder.md#chat-or-agent-in-the-message-box) |
| 7 | **A browser shown live** as JPEG pictures, at most 15 a second. | `src/live_browser.py` | None. It is the planned fallback in [ADR 0151](../docs/adr/0151-live-view-on-agent-machines.md) (C120, parked). | The row waits |

## Tools with their own backlog row or report

These are described where they are linked, not repeated here. The rows are in
the [backlog](backlog.md).

| Tool | Subject | Where |
|---|---|---|
| Coder Xum (AGPL) | Worktree per run, best of N, runtimes per host | C219 |
| oh-my-pi, Microsoft FreeHand | Other coding engines | C254; C253 ([dropped](backlog-archive-2026-12-27.md) 2026-12-27) |
| SurfSense | Notebook-style sources, one-click outputs, file library | C260; C262 and C263 ([dropped](backlog-archive-2026-12-27.md) 2026-12-27) |
| Safari's MCP server, WebMCP, Stagehand | Browser use | C395, C167, C307 |
| unkernel | Linux in the browser | C161 ([dropped](backlog-archive-2026-12-27.md) 2026-12-27) |
| Open Design | Design work | C17 |
| Docxodus, Casual Office, OpenDocument.core | Office editors | C359, C360, C363, C266 |
| goose, opencode | Session sharing | [report](2026-11-06-session-sharing-goose-opencode.md) |
| agentgateway | A2A and MCP gateway | [report](2026-11-11-agentgateway-a2a-mcp-comparison.md) |
| Memory systems | Memory for chats | [report](2026-11-14-memory-state-of-the-art.md) |
| Open WebUI, LibreChat, LiteLLM and others | Market survey | [report](2026-12-18-open-source-ai-stack-survey.md) |
