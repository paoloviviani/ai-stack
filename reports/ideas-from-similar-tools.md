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
| Checking an unattended agent's work | Juggler 2, OpenChamber 2 |
| Waking an agent when something happens | Paseo 1, OpenChamber 3, gptme 2 |
| Agents directing other agents | Paseo 4, OpenChamber 4 and 5, Fluso 1 |
| Previewing a web app on a remote machine | Paseo 3, OpenChamber 6, gptme 3 |
| Context, usage and quotas | Juggler 3, Paseo 2, gptme 1, OpenChamber 8 |
| Issues and pull requests | OpenChamber 7 |
| Browser and desktop control | browse, DeskDive |
| Files, PDF and dictation | Unsloth, darkline, Hex |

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
| 1 | **Recall after compaction.** The model can fetch an old tool result that compaction removed. | `gptme/tools/recall.py` | After Cerea's compaction ([ADR 0171](../docs/adr/0171-automatic-compaction-of-long-chats.md)) the model no longer has the old messages. | None |
| 2 | **Wake on a condition**: until a command succeeds, when it ends, on its output, or on a timer. | `gptme/tools/watch.py` | Schedules check again on a timer. | None |
| 3 | **A running web app behind the server's sign-in**, in its own sandboxed origin. | `gptme/server/preview_proxy_api.py` | None. For C105 and C120. | Both rows wait |
| 4 | **A rail to jump around long chats.** | `webui/src/components/ConversationMinimap.tsx` | Built in Cerea 0.99.0 (C401). | Done |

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
