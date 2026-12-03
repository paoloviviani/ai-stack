# Backlog

**State on 2026-12-03: Cerea 0.70.1 released and live (upgraded 2026-12-03 14:17 UTC, no chat restart needed) (v0.69.0 tagged, never published), Pystino 0.34.1.** Cleaned and aligned with GitHub issues on 2026-11-19: every row checked against `origin/main`, release tags, PR and issue states. Closed rows and their PR or version are in `backlog-archive-2026-11-19.md`; older detail is in `backlog-archive-2026-11-06.md` and `backlog-notes-2026-11-06.md`. IDs are stable. Update this file, don't keep lists in chat. Rows marked "(verify)" were not conclusively checked.

Prefixes: P = Pystino, C = Cerea (including the galopin agent under `agent/`), G = galopin. Every open issue in both repos has a row below.

## 0. Current priorities

| ID | Item | Status | Next step |
|---|---|---|---|
| C209 [#448](https://github.com/paoloviviani/Cerea/issues/448) | Cloud environments on a separate host, decoupled from the code-execution sandbox: one manager component (ADR 0115 holds), per-class enable switches; the two classes in one instance (chat host or remote) or split across hosts; chat setting `CLOUD_ENVIRONMENTS=off\|local\|remote` + manager URL/token, independent of SANDBOX; standalone host kit; configure/--check; docs; draft ADR on deployment topology amending 0115 and 0130 | Done: shipped in v0.69.2 (2026-12-02); ADR 0134 moved to ai-stack; issue #448 closed | — |
| C210 | A new cloud environment's status flickers starting → stopped (idle) → ready once right after create (seen in every #447 e2e run; pre-existing) | Done: shipped in v0.70.1 (2026-12-03) | — |
| C211 | Browser use, Improve365 (owner 2026-12-02, desktop 0.69.1): copying the task description October→November copied only part of the text, then looped ~40 steps on Control+a/c/v (Ctrl is not copy on macOS; CDP keys may not run clipboard commands), paste asked for approval, no loop guard | Done: shipped in v0.70.0 (2026-12-03) | — |
| C212 | GitLab IdP: `galopin enroll` on a machine with a browser fails (redirect URI): auto picks the loopback flow on an ephemeral port, which a GitLab app cannot register. Fix: configure writes OIDC_MACHINE_FLOW=device for GitLab, --check warns; galopin auto prefers device for GitLab | Done: shipped in v0.70.0 (2026-12-03) | — |
| C213 | `./configure --sandbox-host` (and `kit/sandbox/configure`): configure the standalone sandbox host (token minted and printed once with the chat-host command, runsc check, exec/cloud switches, bind, egress lists, --check); plain ./configure with only kit/sandbox/.env hints at it (owner 2026-12-02) | Done: shipped in v0.70.0 (2026-12-03) | — |
| C214 | Flaky e2e `tests/skeleton-loading.spec.ts:486` ("knowledge detail: a fast response never shows a skeleton"): failed on #451 (ci 46900768009, shard 4/4), PR does not touch it | Done: shipped in v0.70.0 (2026-12-03) | — |
| C215 | Browser review follow-ups, small (Fable review 2026-12-02): `query` says when it cut a value (2,000-char cap vs `extract` whole); a code cap on `browse` relaunches per turn; move `playwright-core` off the `1.66.0-alpha-2026-11-09` pin to a release; retire paths ADR 0124 made unreachable; document a recommended browsing model | Done: shipped in v0.70.1 (2026-12-03) | — |
| C216 | Browser use: "Allow again in this task" on approval cards + prune Cancel/Apply/Accept/Share/Reply/Post from the always-ask words unless they submit a form (amends ADR 0131) | Proposal (Fable review item 3) | Owner decision |
| C217 | Browser use: record a successful task and offer "run it again" (replay with the same classification and approvals); agent scratchpad first | Idea (Fable review item 5) | Owner decision |
| C218 | Browser eval harness as a local, on-demand tool (fixtures + runner, no hints in goals, counts cards and false claims); never in CI (owner 2026-12-02) | Harness exists in /var/tmp/copyfield-eval, not in the repo | Decide whether to commit it under a dev-only path |
| C219 | Ideas from Coder Xum (2026-12-03, AGPL: ideas only, no code): git worktree per workspace/run (overlaps C150 and the scheduled-run worktree idea in MAINTAINING §7); best-of-N (same prompt in N isolated workspaces, compare); a per-host runtime matrix (local/SSH/cloud × none/worktree/container) | Idea | Owner decision |
| C220 | /code IDE-lite (Track 1, owner go 2026-12-03), part 1: workspace **search** (quick open by name, search in files: `files.find`/`files.grep`, PROTOCOL §9, `fileSearch` capability) and **live refresh** (`files.watch`, tree and open files follow the agent; "changed on disk" prompt over unsaved edits; `fileWatch` capability). Optional and advertised; old galopins get "update galopin". Draft ADR extending ADR 0090 for all of Track 1 | PR [#463](https://github.com/paoloviviani/Cerea/pull/463) green (desktop macOS arm64 awaiting a runner): find/grep via git ls-files or a gitignore-aware walk, deny/symlink/binary/size rules, os.Root; leased fsnotify watches (60 s TTL, debounced, no ticker); SSE files-events; quick open + search sheet; changed-on-disk prompt; draft ADR 0135; screenshots shown to owner | Review, screenshots 1440/390 |
| C221 | /code IDE-lite part 2: **review the agent's changes** per turn — changed files and hunks, keep/revert per file or hunk (revert through `files.write` with the base revision), "ask about this" on a selection sends path + lines to the chat composer. Starts from `AgentDiff.svelte`. Phone-friendly | PR [#464](https://github.com/paoloviviani/Cerea/pull/464): git tree snapshots per turn (private index), new optional op session.changes (capability sessionChanges); keep/revert per file and hunk via files.read+files.write with revision; ask-about-this; ci full + kit/vibe/goose/opencode green, desktop macos x64 never got a runner; screenshots shown to owner | Review, screenshots 1440/390 |
| C222 | /code IDE-lite part 3 (owner 2026-12-03: stay on CodeMirror 6, no Monaco — Monaco is desktop-only and heavy): `@codemirror/search` (find/replace, go-to-line), tabs with unsaved markers, `@codemirror/merge` side-by-side diff (also in the review pane on wide screens), editing comfort (multiple cursors, bracket matching, auto-close, indent guides, folding), `@codemirror/autocomplete` (words/snippets); plus a small git panel (status, diff, stage, commit, branch). Language servers through galopin = separate later item | Worker started on feat/code-editor-git (stacked on #463) | — |
| C223 | Track 2 design (owner likes it, not scheduled): **bring your own editor through ACP** (Agent Client Protocol). galopin exposes its sessions over ACP on the machine, so Zed, JetBrains, Neovim (and VS Code through an ACP extension, to verify) attach to the SAME session with the same approvals, and the user follows it from Cerea on the phone. opencode already speaks ACP; spike first: how opencode's ACP and galopin's session/approval model fit (who answers permission asks when both an editor and Cerea are attached; ADR 0097/0107), local-only socket and auth, galopin `acp` subcommand. Replaces the bespoke VS Code extension idea C86. New ADR when scheduled | Design filed | Owner schedules |
| C224 | Track 2, small: **"Open in editor" links** in the /code file tree: `vscode://file/<path>:<line>` (also `cursor://`, `zed://` where they exist) for a machine that is this computer; Remote-SSH / tunnel link for a remote machine (host from the pairing record; never guess credentials). A user setting picks the editor | Design filed | Owner schedules |
| C225 | Live stack: local speech to text (owner go 2026-12-03): `whisper` service in the live `compose.override.yaml` (speaches 0.9.0-rc.3-cpu, MIT; Systran/faster-whisper-small int8; 2 CPUs / 3 GB, CPU threads 2; internal network only, no key). Measured ~0.83× real time warm (8 s clip in 6.7 s); Italian/English synthetic clips transcribed with one word/name wrong | Deployed; owner adds provider (http://whisper:8000/v1) + transcription model + price in the Pystino console | If long recordings matter: more cores or the A30 with a larger model |
| C226 | `kit/sandbox/configure --help` printed the whole deployment parser (~60 options: origin, IdP, SMTP, presets…) on a sandbox host (owner 2026-12-03). Fix: host mode gets its own short parser and help; deployment-only options in host mode are an error; the main help points to kit/sandbox/configure | PR [#465](https://github.com/paoloviviani/Cerea/pull/465) green (kit): own host parser and help; deployment options error by name; --set/--unset were silently ignored in host mode and now error | Next batch (with Track 1) |
| C227 | /code: language servers on the machine through galopin, shown in CodeMirror (go-to-definition, hover, diagnostics for any language) — the path to a VS Code feel without Monaco | Idea (owner: later) | Owner decision |
| P36 | Circuit breaker for routed aliases: skip a target known to be down (per provider+model, cooldown, half-open), state in console and /metrics. Correction 2026-12-01: multi-target aliases, first_available/weighted/cheapest rules, sticky sessions and failover (MAX_ATTEMPTS 3) ALREADY exist (routing.py, serve_with_failover); only the breaker is missing | Parked by the owner 2026-12-01 ("hold it for now"); design sketched in chat (3 states, Valkey-shared, open targets moved last, never overrides privacy/access/quotas) | — |
| P31 | Classifier provider allowlist: classifiers may use only models of providers an admin ticks (empty by default), replacing PR #61's "Allow remote classifiers" switch; fail closed for a stored classifier on a provider no longer allowed | Parked on owner go; Pystino PR [#61](https://github.com/paoloviviani/Pystino/pull/61) open | Rework #61 when the owner says go |
| C99 | Privacy-withheld files follow-ups: (a) vision-refused images withheld and (c) owner one-time download shipped in v0.60.0 (#304). Left: (b) no backfill for files stored before #193 | Backlog | Decide whether (b) is worth a migration |
| C149 [#457](https://github.com/paoloviviani/Cerea/issues/457) | Standing engine pin bumps. On main: opencode 2.4.1, goose 1.57.0. Ready (pass their suites): opencode 2.4.3 [#426](https://github.com/paoloviviani/Cerea/issues/426), goose 1.61.1 [#383](https://github.com/paoloviviani/Cerea/issues/383); #288 and #322 closed as superseded 2026-12-01 | opencode 2.4.4 shipped in v0.70.1 (#457 closed). Pystino still names 2.4.3 (client_scripts/opencode-install.sh, docs/coding-agents.md) | Fix with the next Pystino release |
| C148 | Secret manager plus credential injection at egress (write-only per-workspace/user secrets; the cloud-workspace egress proxy injects the real credential). Report `2026-11-18-mistral-secrets-knowledge.md` | Deferred to the owner; not started | Owner decision |
| C166 | Flaky e2e `tests/chat-code-run-pause.spec.ts:16` ("a run paused in the background past the original deadline resumes…", expect toBeGreaterThan) failed once in #364 CI, passed on re-run (2026-11-25) | Done: shipped in v0.70.1 (2026-12-03) | — |
| C201 [#391](https://github.com/paoloviviani/Cerea/issues/391) | Steering messages sent while a turn runs not shown until the turn ends | Done: shipped in v0.69.1 (2026-12-01; v0.69.0 tagged, never published); live updated | — |
| C202 [#281](https://github.com/paoloviviani/Cerea/issues/281) | Relayed coordination across a user's computers | Shipped in v0.61.0 (C152, ADR 0121); the issue is still open | Owner: close the issue? |
| C203 | Agents clean up the sessions they spawned: `session_cleanup` (stop + delete, own spawn tree, no card; ADR 0129 draft). Remote children are listed, not deleted (a relayed delete would need its own card) | Done: shipped in v0.69.1 (2026-12-01; v0.69.0 tagged, never published); live updated | — |
| C42 [#44](https://github.com/paoloviviani/Cerea/issues/44) | MCP Apps: interactive ui:// tool UIs | Shipped in v0.66.0 (#367, #368), full screen v0.67.0; issue still open with `parked`; docs/dev/adr-mcp-apps.md still says proposed | Close #44, owner moves the ADR |
| C204 | Browser use failed where Claude's browser succeeded (Improve365 timesheet copy, 2026-12-01): 4/8 runs "interrupted before a result was recorded" with no reason (Cerea's placeholder for a cut tool call), href-less <a> links not seen as links, no factual step trace for the chat model, long textarea reads burning the budget, slow SPA saves | Done: shipped in v0.69.1 (2026-12-01; v0.69.0 tagged, never published); live updated | — |
| C205 | Desktop panel: drop the `Electron/x` token from the panel UA (owner 2026-12-01), "Clear data for this site" (cookies incl. parent domain, storage, cache; user-only), sign-in hint now also says "accept the site's cookies" | Done: shipped in v0.69.1 (2026-12-01; v0.69.0 tagged, never published); live updated | — |
| C206 | Flaky e2e `tests/code-machine-parity.spec.ts:137` (CI on #441): the test machine's opencode exited 1 on every restart, so no coding agent. Likely cause (real product bug): galopin reused one picked port for every opencode restart; if it was taken, opencode could never start. Not observed directly (stderr discarded). Likely the same family as C66/C78 | Done: shipped in v0.69.1 (2026-12-01; v0.69.0 tagged, never published); live updated | — |
| C207 | Lost "Allow once" click (found as flaky e2e mcp-apps.spec.ts:556): when a turn parks on a tool approval, ChatMessage switched layout and remounted the card; a click straddling the remount fired nothing. Product bug, any approval card | Done: shipped in v0.69.1 (2026-12-01; v0.69.0 tagged, never published); live updated | — |
| C208 | `textGeneration/index.spec.ts`: one test saw `collections` undefined in a combined local vitest run (DB readiness, like C197); passes alone | Done: shipped in v0.70.1 (2026-12-03) | — |
| C194 | "The daemon lists no models." under load: galopin trusted opencode 2.4.1's pre-config catalogue (parity spec :114 flake) | Done in v0.68.0 (released 2026-12-01) | opencode without a config file keeps the 2 s rule |
| C196 | Desktop smoke first sign-in title race | Done in v0.68.0 | — |
| C197 | `src/lib/server/hooks/loginWall.spec.ts` race: destructured the live `collections` binding before `ready` (TypeError, 3 of 8 local runs) | Fixed on release/0.68.0 (88aa5b13); fix not shown to fail without itself | Watch |
| C198 | Desktop header keeps "Browser working…" with its dot while the user has taken over (the panel's status bar is right) | Done: shipped in v0.70.1 (2026-12-03) | — |
| C199 | Panel downloads and uploads were capped at ~2.7 MB (a file travelled base64 inside the tool result, twice) | Done: shipped in v0.70.0 (2026-12-03) | — |
| C200 | Chat boots before the sandbox manager answers (seen on the 0.68.0 live upgrade, 2026-12-01): the first probe fails, so the first execute_code after a restart may run in the browser until the 30 s cache refreshes | Done: shipped in v0.70.1 (2026-12-03) | — |
| C195 | macOS smoke idle CPU: hidden 1.54% > 1% once on #416 (run 46498856267, 2026-11-30); all three windows and bare Electron elevated in that job | Closed: runner noise. 3 counted diagnostic runs on e26b55db (46516222521, 46516263317, 46521254599) passed, hidden 0.23/0.42/0.09%, no crash | If it recurs: several 10 s windows, fail only when consistently over 1% (owner 2026-11-30) |
| C170 | Flaky e2e `tests/code-machine-parity.spec.ts:929` ("opencode's own question tool becomes the SAME card as chat's ask_user_question"): 180 s click timeout, failed once each on #369 and #371 on 2026-11-26 (unrelated diffs), passed on re-run. Test-only flake, fix at the cause after the release | Done: shipped in v0.70.1 (2026-12-03) | — |
| C171 | Flaky e2e `tests/mcp-apps.spec.ts:380` ("the app view shows with its run folded into a summary, and folding never reloads it"): the app iframe never appeared within 45 s; failed once on #378 (2026-11-26, branch does not touch MCP Apps), passed on re-run | Done (v0.67.8, #409: the second approval click raced the closing card) | Fix at the cause after the v0.67.0 release |
| C172 | Desktop window browser follow-ups from the #378 delta review (all Low): write `cdp-endpoint-window` into the window browser's private dir instead of galopin's; the keep-alive refreshes only the caller's own lease; limit the window secret to `/cdp` | Backlog | Small PR after v0.67.0 |
| C173 | Flaky client test `McpAppFrame.svelte.test.ts` ("expected 1 to be less than 0", a timing assertion): failed once on #388 CI (2026-11-27, PR did not touch it), passed on re-run | Done: fixed at the cause in v0.68.0 (#420/#421) | — |
| C174 | galopin: stop sending "X is waiting for approval" notices to the parent session (the card reaches the owner anyway; the parent reads the child with session_read). Owner go 2026-11-27 | Done: shipped in v0.70.1 (2026-12-03) | — |
| C175 | Auto redesign: the **outside access** row of Workspace → Agents → "On Auto, per kind of action" gets a fourth option, **Secret rules** (alternative to Reviewer): reading is free; a card only when a secret would leave the computer. Full design, open points and code pointers: `reports/2026-11-27-parked-auto-secret-rules-and-session-archive.md`. Local branch `wip/env-blind-narrowing` holds the computed-word narrowing | **Parked** (owner 2026-11-27: no tokens now) | Owner answers the 3 open points, then build |
| C176 | galopin agent tool `session_archive {target}`: an orchestrator archives the sessions it spawned (own delegates and task subagents only; Allow runs, Ask card, Plan refuses; busy sessions refused; audit row). Note: `session.archive` and `session.delete` both delete today (dispatch.go → DeleteSession). Design and tests: `reports/2026-11-27-parked-auto-secret-rules-and-session-archive.md` | **Parked** (owner 2026-11-27) | Owner decides archive vs delete, then build |
| C177 | Desktop: a slim custom title bar on macOS (`titleBarStyle: hiddenInset`): the server name, the profile switcher and the tabs sit beside the traffic lights, and the browser panel's toolbar (including the new Home button) moves next to them. Windows and Linux keep the OS title bar. Full frameless on all OSes was considered and not chosen (close/minimise/maximise, drag, resize edges) | Done (v0.67.5, #403) | After v0.67.2 |
| C178 | Desktop nav-guard follow-ups from the #395 review (all Low, pre-existing): a window-open to the server's own origin is loaded in the Cerea view instead of opening outside (navGuard.ts:87 early-return precedes the window-open check), and that path never clears a live IdP excursion (main.ts setWindowOpenHandler doesn't call apply). Neither escalates: no third origin becomes reachable | Agreed | Small PR after v0.67.2. Also document that a user-chosen server is fully trusted: the app reaches its own origin and the IdP its enroll.json declares (docs/dev/desktop-app.md) |
| C179 | Desktop nav-guard tests: pin at the chain level that a stale chain whose from is the IdP cannot hop to the IdP after the excursion expires, and that hops within a live excursion don't extend it (both are only pinned at the guard level today, navGuard.test.ts) | Agreed | Same PR as C178 |
| C180 | Browse: a runtime `approval_required` with no grant (an element the runtime classifies commit and the loop classified safe) now hard-stops the task; it used to surface as one failed step the model could recover from. Consider mapping it to a fresh ask (fail-closed today, from the #396 review) | Proposal | Owner to weigh recovery vs strictness |
| C181 | Desktop smoke covers what Macs hit: a data path with a space, a Cerea under `/chat` added by its bare site (bridge exposed under /chat, not outside it), the real renderer sandbox (CI requires it). Fails with the users' error on the v0.67.2 bridge code. AGENTS.md "Debugging a failure only a user can see" added. Still not covered: a real macOS app run, a real IdP | Done (v0.67.4, #402) | — |
| C182 | Desktop sign-in through an upstream provider (GitLab → Microsoft): bounded multi-hop in the nav guard (3 origins beyond the server's IdP, redirects only, 10-min clock, main frame only, `[sign-in]` log lines). Known bound: an open redirect on a provider can show up to 3 sites of its choosing in the window during a sign-in (no bridge, no permissions) | Done (v0.67.4, #401) | Owner to confirm on the GitLab profile |
| C183 | Flaky e2e: `code-machine-parity.spec.ts:668` (retry: rolling back to a prompt drops the turn after it) failed once on #402's full run (`toHaveCount`), passed on the rerun; the PR touched no server code | Done: fixed at the cause in v0.68.0 (#420/#421) | — |
| C184 | Desktop: "Back to chat" from the Pystino console (it opens in the main view; #397's Home was in the panel), macOS header as title bar (C177), tab close ×, window-close "Object has been destroyed" crash (not reproduced on Linux; guards follow the macOS trace) | Done (v0.67.5, #403) | Owner to check on the Mac |
| C185 | Image ships the Mistral Vibe lock and GALOPIN_VERSION (the Dockerfile's galopin stage had drifted from build-dist.sh: `--engine vibe` 404'd on every Docker deployment); spec pins the two together | Done (v0.67.5) | — |
| C186 | The model knows the page open in the desktop app's panel (title + address without query/fragment, token-like path segments redacted, only while the panel is open: owner's choice); the browse task starts in that tab | Done (v0.67.6, #404) | — |
| C187 | Desktop: a stopped browse task frees the browser at once (the app's 30 s taskActive gate) | Done (v0.67.6, via #404) | — |
| C188 | Browsing: autocomplete fields typed with key events and chosen from their list, date pickers confirmed, every fill re-read and reported (committed/changed/dropped, passwords never echoed), focus check before typing | Done (v0.67.8, #408) | — |
| C189 | Desktop on macOS: closing the window leaves the app running; Dock reopens; bridge starts once | Done (v0.67.8, #407) | Owner to check on the Mac |
| C190 | Agents: ACP engine ids with @ and / (Mistral Vibe `acp:@mistralai/mistral-vibe`) reach the models/modes routes, exact match against the device's backends; the composer shows why a model list failed | Done only in v0.67.12 (ADR 0125). v0.67.8 fixed just the route; v0.67.10 the caps fallback; v0.67.11/12 the provider identity. Claimed done 3 times before it was | — |
| C191 | Session create (`v1/agents`) forwards any `provider` string to the machine: check it against the device's registered backends like the models/modes routes | Done (v0.67.12, ADR 0125: one drive gate, the machine offer decides bare ids, also on session create) | Small |
| C192 | Flaky Go test `TestEnsureProxyStartsAndStopsThenReuses` (agent/launch_cmd_test.go:190): picked a port another process held on the CI runner ("port 33329 is in use"); passed on the same commit in the full run. Fix at the cause: let the OS pick (listen on :0) or retry on EADDRINUSE in the test | Done: fixed at the cause in v0.68.0 (#420/#421) | — |
| C193 | Desktop app is the only desktop runtime: tray/menu-bar icon on every platform (Linux only with a StatusNotifier host; otherwise close quits), close never quits with a tray, no background galopin service (one-time Remove/Keep dialog), start at login into the icon at pairing, other-galopin warning with a checked "Stop it", Cerea connector app retired (one-time removal dialog on Macs) | Done (v0.67.9, #413) | Owner to check on the Mac |
| C150 [#270](https://github.com/paoloviviani/Cerea/issues/270) | Clone a Git repository when creating a new workspace | Open, no code on main | Schedule |

## 1. Owner decisions and ideas

| ID | Item | Status |
|---|---|---|
| C116 [#278](https://github.com/paoloviviani/Cerea/issues/278) | Cloud environments: hosted galopin (opencode + headless Chromium) in gVisor containers started by the sandbox manager (ADR 0115 class P). Owner 2026-12-01: build on our sandbox model (replaces "OpenShell evaluation first"); a "Create cloud environment" option beside Pair when available | Done: shipped in v0.69.1 (2026-12-01; v0.69.0 tagged, never published); live updated | — |
| P36 | Vision chat model as an OCR reader on `/v1/ocr`: admin marks an image-capable chat model usable for OCR; the extractor draws page images, the gateway transcribes each page with a fixed prompt (temperature 0) into `pages[]`; text-layer pages and Office files stay on markitdown (recommended) or every page goes to the model; per-model page concurrency so chat keeps the GPU; token billing; privacy rules treat it as a reader. Drawbacks: invented or "corrected" text, slower than RapidOCR, output-token limits per page. About 2–3 days | Parked by owner 2026-11-22; open questions: go, and scanned-only vs all pages |
| C160 | App links in replies (e.g. Joplin): a deployment setting `CHAT_LINK_SCHEMES=joplin,obsidian,zotero` lets those schemes render as links (v0.62.1 renders unknown schemes as plain text). For Joplin the in-app link is `joplin://x-callback-url/openNote?id=<note id>` (desktop app; mobile support uncertain). The owner's connector (github.com/Alexander-Zhukov/joplin-server-mcp, MIT) returns ids and markdown bodies but no URLs: either a fork/upstream PR adding the deep link per note, or a connector instruction telling the model the link shape. That connector also disables TLS verification (`verify=False`) and rewrites internal note links to `(resource:<id>)` unless `raw=True` | Parked by owner 2026-11-22 |
| C161 | Evaluate unkernel (github.com/pithings/unkernel) as a browser-side "full Linux" code runner next to Pyodide: Linux 7.x compiled to wasm with an arm64 user-mode emulator, unmodified Alpine/Debian binaries (Python, Node, apk), runs on the user's device; about 10 MB download to a shell on a phone (per its docs), prompt in ~0.3 s, CPU-heavy work well behind native. Cautions: young (one main author, Nov 2026), no security claims or seccomp, JSPI browsers only (Chrome/Edge 137+, Firefox 153+, Safari 27+; Pyodide stays as fallback), networking via a Wisp proxy we would host (egress under privacy rules), kernel GPL-2.0 (ship as a separate module with source; SDK MIT). Spike: run the `scripts/pyodide_*_check` document checks under it, compare speed, size, breakage | Parked by owner 2026-11-22 |
| C162 | Visibility plan: README + demo merged (#353), topics done, awesome-mcp-clients PR #433 open, social preview upload by the owner; **late January 2027**: Reddit posts and awesome-selfhosted (owner, from 2027-02-02). Details and drafts: `reports/2026-11-24-visibility.md` | In progress |
| C163 | Pairing without the Confirm step when the sign-in happens in a browser on the computer itself (local redirect proves presence); keep Confirm only for the link-and-code sign-in from another device (device-code phishing). Amends ADR 0089. About half a day | Parked by owner 2026-11-24 |
| C167 | WebMCP: the W3C proposal (github.com/webmachinelearning/webmcp; `navigator.modelContext.registerTool`) lets websites expose tools to browser agents. Uses: (1) browser use calls a site's registered tools instead of clicking (fewer steps/tokens, commits still get approval cards); (2) Cerea registers its own tools so a browser's built-in assistant can drive it. webmcp.dev is a non-compliant early prototype, not the standard. Check browser support/adoption before building | Parked by owner 2026-11-25 |
| C151 [#290](https://github.com/paoloviviani/Cerea/issues/290) | WYSIWYG slides editor: fork Small Reveal into the slides artifact | Open, owner's decision |
| C80 | Per-workspace switch for a project's own opencode setup / AGENTS.md (today an enroll flag) | Owner decision |
| C79 | Session sharing: `galopin attach`, goose shared history (report `2026-11-06-session-sharing-goose-opencode.md`) | Owner thinking |
| C83 | Workflows: multi-step recipes with typed outputs, approval gates, shared definitions | Discussed; first process and run-as open |
| C84 | Meeting notes: import/record, transcript, template summary, actions via connectors | Discussed; online vs in-person open |
| C85 | Memory as a knowledge graph, per user/project | Proposed |
| C86 | Superseded by C223 (ACP covers several editors with one integration) | Idea |
| C113 | Done: the desktop app shipped (repository since v0.66.0, preview builds attached to every release since v0.67.0; ADR 0117, 0122, 0124) | — |
| C121 | Browser extension as an entry point for chat-only users (ADR 0116 option C) | Idea, not decided |
| C105 | /code dev-server previews through galopin, owner-only | Design after browser use ships |
| C106 | web_fetch site allow/deny lists | Owner request 2026-11-12, not to be implemented yet |
| C127 | Project context for coding agents (ADR 0118) | Parked, kept warm |
| C123 | Conversation-scoped memory (PR [#236](https://github.com/paoloviviani/Cerea/pull/236)) | Closed by owner 2026-11-24; branch `feat/scoped-memory` kept |
| C117 | Server sandboxes: PyPI installs in `execute_code` (wheels only, minimal egress proxy) | On hold by owner |
| C133 | galopin: opt-in opencode Code Mode | Held by owner; blocked on opencode (no `execute` ask) |
| C1 [#9](https://github.com/paoloviviani/Cerea/issues/9), C13 [#10](https://github.com/paoloviviani/Cerea/issues/10) | Kit: Dex in front of Authelia / Dex alone with break-glass | Parked (single-IdP decision; blocked on Pystino groups-from-claim) |
| C41 [#40](https://github.com/paoloviviani/Cerea/issues/40), C59, C63 | Skills-first before connector tools, chat/code bridge, M365/Google connector reference | Parked |

## 2. Pystino

| ID | Title | Status | Next step |
|---|---|---|---|
| P37 | A Pystino provider type: serve a model from Pystino through Pystino (a gateway upstream of the gateway), instead of only OpenAI-compatible and Anthropic protocol types. Owner 2026-11-27 | Proposal | Owner to confirm the shape (chained gateways, cost/billing, privacy rules on both hops) |
| P2 [#3](https://github.com/paoloviviani/Pystino/issues/3) | Decision models as a routing selection (only the metered kind shipped) | Open | Build on P1 or park |
| P3 [#4](https://github.com/paoloviviani/Pystino/issues/4) | vLLM semantic-router spike | Open, no code | Long-term |
| P8 [#8](https://github.com/paoloviviani/Pystino/issues/8) | Multi-tenancy (notes `2026-10-17-multi-tenancy-notes.md`) | Idea, no code | Owner to schedule |
| P13 [#14](https://github.com/paoloviviani/Pystino/issues/14) | Console language picker | No second console language yet | After the first translation |
| P30 [#60](https://github.com/paoloviviani/Pystino/issues/60) | Live checks fail on a fresh stack (redaction, providers, reporting scripts); partly repaired by #54 and #59 (verify) | Open | Re-run on main, fix or close |
| C19 [Pystino #20](https://github.com/paoloviviani/Pystino/issues/20) | Users API returns chat capability flags when chat is off | Parked | |
| C22 [Pystino #21](https://github.com/paoloviviani/Pystino/issues/21) | Split `routers/admin.py` | Parked | |
| G16 [Pystino #19](https://github.com/paoloviviani/Pystino/issues/19) | Spurious ERROR on standalone Pystino (machine-client poll) | Parked | |

## 3. Cerea chat

| ID | Title | Status | Next step |
|---|---|---|---|
| C36 [#41](https://github.com/paoloviviani/Cerea/issues/41) | Composer draft edge cases | Partly done (#227); open: saved-then-502 duplicate | Needs a reconciliation design |
| C39 [#43](https://github.com/paoloviviani/Cerea/issues/43) | Pill leftovers | Partly done (#227); open: long-label ellipsis on PILL, 390 px / 130% font test | Small |
| C50 | mrl-truncate wording ("cut to fit", source cite) | Still unchanged | Batch with the next knowledge change |
| C61 [#56](https://github.com/paoloviviani/Cerea/issues/56) | Assistant creates and fills knowledge bases (`kb_create` absent) | Open | Owner to schedule |
| C75 [#115](https://github.com/paoloviviani/Cerea/issues/115) | Provenance note on repeated text | Open, "later" | |
| C96 [#190](https://github.com/paoloviviani/Cerea/issues/190) | Admin Knowledge screen does not poll after the async reindex (specs fixed in #229) | Issue #190 closed; polling gap still open | Server needs a pending count |
| C126 | Project knowledge passages ride the system prompt and break prompt caching | Open (verify after v0.57.0) | Move to the uncached tail |
| C140 | History budget should count several mid-size turns that together pass the window | Open (verify after v0.57.0) | Check, then close or build |
| C81 | ADR 0108 follow-ups: pi connector extension; per-turn cost after reload (`x-pystino-turn` not on main); real-opencode e2e for `connector_*`; connector picker at session creation | Open | Schedule |
| C30 | Office docs step 4 (`doc_convert`; step 5 depends on C12) | Not built | Decide if still wanted |
| C40 [#39](https://github.com/paoloviviani/Cerea/issues/39) | PDF forms step 3 (`look_doc` shipped) | Shipped (fill_form v0.32.2, place_text v0.32.4, scanned forms v0.33.0); issue #39 to close | — |
| C12 [#18](https://github.com/paoloviviani/Cerea/issues/18) | Euro-Office backend | Long-term | |
| C17 [#28](https://github.com/paoloviviani/Cerea/issues/28) | Open Design / CoDesign integration | Investigated 2026-10-22, parked by the owner (docs first, then a native design skill) | Owner: keep #28 or close as investigated |
| C71 [#50](https://github.com/paoloviviani/Cerea/issues/50) | OpenTelemetry tracing across Cerea, Pystino and galopin | Agreed by owner 2026-11-21 (after the Pystino /metrics endpoint P34) | Design, then build |
| C46 | OSM maps skill caveat | Optional | |

## 4. Agents and galopin

| ID | Title | Status | Next step |
|---|---|---|---|
| G19 | Mistral Vibe parity with opencode (owner go 2026-11-24; cheapest agent per task in the Artificial Analysis chart). Phase 1 (in progress, branch `feat/vibe-parity`): ACP investigation, AGENTS.md, compact, thinking effort, ask-the-user tool → question cards, queued mid-turn messages. Phase 2: per-session cost, workspace snapshots + file revert (all engines), subagent cards from delegation calls. Not closable without Vibe/ACP: conversation rewind, true mid-turn steering | Done: Vibe phases 1 and 2 released (see kit/CHANGELOG: Vibe models offered, `galopin launch vibe`) | — |
| G18 | `galopin launch <tool>`: today only `launch opencode` exists; goose, Mistral Vibe and Claude Code shipped in Cerea v0.64.0 (#350, live 2026-11-23; per-launch proxy secret, whoami check, key-header stripping); Codex, pi, trust list (also answers C80) still open | Partly built | Codex/pi when wanted |
| C82 | ADR 0109 follow-ups: re-send Auto map to machines offline at save; optional admin caps | Open (verify) | |
| C128 | galopin upgrade follow-ups (#238 re-review): pid re-scan, `/proc` scan with a space, saved `upgrade-*` cleanup, XDG vars, `was-running` marker | Low | Backlog |
| C130 | opencode 2 follow-ups (#239 re-review): project-config + provider pair via re-enroll; `checkFloor` only at start; npm integrity for the CLI | Open | |
| C119 | Sandbox follow-ups (#231): warm pool, staging document-tool files, usage into quotas, shared lease map, rich outputs, start-up ordering | Backlog | |
| C120 | Browser use phase 2a: live view and takeover (PR [#214](https://github.com/paoloviviani/Cerea/pull/214), conflicting with main since ~11-24) | On hold by owner; proposal 2026-11-24 awaiting decision: live thumbnail in the browse card (streams only while visible) → full viewer with Take control/Hand back at any time; "Open here" on verification/sign-in cards and push (the core: solve it from a phone); "Open browser" → open on the computer or here (sign in to sites remotely); page snapshot on commit approval cards; video (2b) deferred. ~3–4 days incl. rebase | Owner decision |
| G3 [#21](https://github.com/paoloviviani/Cerea/issues/21) | OS-level sandbox for agent commands | Not built; hosted sandboxes are C116. Reference 2026-12-03: Coder Xum (AGPL, ideas only) sandboxes local agent commands on macOS with Seatbelt (sandbox-exec): writes to workspace/temp/tool caches, credential files hidden, network allow-list of registries by default, per-call "run outside once" approval never remembered, honest known-limits list (xum.cdr.dev/config/agent-sandbox.md) | Merge into C116 |
| G12 [#24](https://github.com/paoloviviani/Cerea/issues/24) | Machines show offline after a server restart | Not investigated | Low |
| G14 | `TMPDIR` inside the galopin tree | Still the case | Low |

## 5. Deploy and kit

| ID | Title | Status | Next step |
|---|---|---|---|
| C23 [#35](https://github.com/paoloviviani/Cerea/issues/35) | Shrink the chat image (Pyodide package allowlist, runtime-only node_modules) | Not done | Needs the owner's package list |
| C1, C13 | Dex identity modes for the kit | Parked (section 1) | |

## 6. Flakes and tests

| ID | Title | Status | Next step |
|---|---|---|---|
| C93 [#189](https://github.com/paoloviviani/Cerea/issues/189) | Standing reliability issue: flakes and e2e build OOM (heap raised to 6 GB; route.fulfill fixed) | Standing | Keep open as the tracker |
| C125 | `sandbox/exec-image` test_execd timeout test: IndexError on empty daemon output | Open flake (recurred 2026-11-17 in release CI) | Fix the wait-for-daemon-ready in the test |
| C147 | `code-machine-parity.spec.ts` subagent approvals (child.txt): test race (asserted the file once right after "Child done."); 6/20 fail under load before, 20/20 after polling | Done: shipped in v0.69.1 (2026-12-01; v0.69.0 tagged, never published); live updated | — |
| C112 | `code-machine-terminal.spec.ts:241` workspace "repo" not visible | Not reproduced in 3 runs | Keep artifacts if it recurs |
| C114 | `chat-agent-sessions` "Allow once" card flake (the `chat-slides:100` half was fixed with C143 in v0.60.3) | Not reproduced | Keep artifacts if it recurs |
| C115 | `chat-turn-info.spec.ts:54` grey dot panel not found | Seen once (verify) | Reproduce ≤3 times |
| C66 | `code-machine-parity` timeouts (also C78: a second test machine's opencode exits 1). The retry/reload case was a real galopin resync bug, fixed in v0.60.3/v0.60.4 (#317, #320) | Watch | Capture opencode stderr if it recurs |
| C129 | Client tests leak the viewport (`SettingsShell`, `AgentHeaderRow`, `InstructionsSection`); `PairDeviceDialog` fails locally when the vitest UI writes localStorage | Open | Restore in `afterAll` or shared setup |
| C37 [#42](https://github.com/paoloviviani/Cerea/issues/42), C43, C45 / C57 | CodeNavTree, ChatInput cascade submenu, ToolUpdate thumbnail flakes | No recurrence seen | Fix at the cause if they recur |
| C32 [#32](https://github.com/paoloviviani/Cerea/issues/32) | Client harness noise (`wrapDynamicImport`) | Parked | |
| C25 | Audit of sliding-panel and leaky tests | Fold into per-flake fixes | |
| C56 | Pin `listKnowledgeFiles` URLs: the fifth case in `attachmentMountBase.svelte.spec.ts` | Not verified | Check, add the case |
| C68 | V8 start-up crash in CI | Mitigated (retry on exit 133) | Watch |
| C69 | `chat-artifact-table.spec.ts:26` partial artifact on CSV download | Cause unknown (verify) | Wait for another run |
| C19 [#36](https://github.com/paoloviviani/Cerea/issues/36) | Test coverage: WebKit and real phones | Parked | |
| C22 [#34](https://github.com/paoloviviani/Cerea/issues/34) | Split the largest modules (forwarder, `AgentView.svelte`, `dispatch.go`) | Parked | |

## 7. Dropped

| ID | Item | Reason |
|---|---|---|
| Pystino as the model provider for Hermes Agent / OpenClaw (docs + compatibility check) | Declined by owner 2026-11-21 | Not pursued |
| C26 | Move-to-project on the open chat page | Dropped 2026-10-25 |
| C74 | Workspace config that runs code on open | Owner, 2026-11-06 |
| P19 | Redaction allow-list combine | The first policy's list is the design (ADR 0038) |
| P21 | Volume check | Not verifiable from git |
| C34 | Reused login code gives 500 | Owner plan 2026-11-09 |
| P6 | Refuse Anthropic server tools on `/v1/messages` | Rejected |
| G5 | Billing group per session | Rejected |
| G9 | Report to opencode upstream | Rejected |
| G10 | Free-model sessions | Not a leak |
| C6, C14 | MongoDB EOL plan; DocumentDB/FerretDB | Rejected or merged into C5 |
| P1 follow-ups, C71/C72 and C51 duplicate rows | Old "Design" and "Owner decisions" tables | Duplicates of rows above |

## 8. Done since 2026-11-06

**2026-11-21 (evening):** C156 client-proposed message ids (#338, v0.61.2; also fixes reply panels closing by themselves and the C115 turn-info flake); send-after-turn 500 fixed (#335, v0.61.1).

**2026-11-25:** merged, release held by owner: `doc_extract` (C164, #364: OCR a fetched/received file on demand, cached, page budget, privacy refusal withholds the file); landing page redesign in the app style (#366, Hugging Face named only in NOTICE); docs themes for Cerea and Pystino (#365, Pystino #77). MCP Apps in progress (C165).

**2026-11-24 (night):** Cerea v0.65.0 released and live: Mistral Vibe parity phases 1–2 (G19, #356 #357), connectors in `galopin launch` + `galopin setup` as launch-by-default + run mode (G20, #361), phone terminal long-press (C158, #362). Live update briefly bound the side ports (~1 min outage, fixed).

**2026-11-23/24:** Cerea v0.64.0 (galopin launch goose/vibe/claude, #350) and v0.64.1 (opencode 2.4.1, #354) released and live; README first screen + demo PR #353 awaiting owner review.

**2026-11-22 (late):** Cerea v0.62.1 released and on the live stack: new-chat composer back at the bottom, phone logo fix (#344), links that point nowhere render as plain text (#346). C156 test flake found (test-only: settle() returned before the turn's final save), fix in #348. C159 Upgrade button (#345, galopin changed) released in Cerea v0.63.0 and on the live stack (2026-11-23 00:30 UTC); computers need one manual galopin update to start reporting the capability.

**2026-11-22:** P35 quotas per provider or model (Pystino #74, with a MissingGreenlet fix for routed aliases #76) and P34 `/metrics` (#75) merged; the Cerea kit refuses `/metrics` at the proxy (#342). Released in Pystino 0.34.0 (live checks green) and Cerea v0.62.0 (pins Pystino 0.34.0, ships C157); live stack still down for the weekend. C157 terminal Select text / Copy moved out of the output: bottom bar on desktop, keys panel on a phone (#341, on main, ships in the next release); Cerea v0.61.2 released.

**2026-11-21:** C152 relayed coordination across a user's computers (ADR 0121, Cerea #331, ships in v0.61.0); C155 parallel tool-call join (#323, v0.60.5); P32/P33 (Pystino #73, 0.33.6); audio Opus/M4A (#324/#325); placeholders second pass (#327); mobile terminal copy (#330).

**v0.60.1 to v0.60.4 (2026-11-19/20):** connector file references made unambiguous with sent-file notes (#308); phone composer keeps the box on screen with many attachments (#310); vision: EXIF-upright photos, 2048 px images, `view_image` tool, request-wide image budget (#311); skeleton placeholders and all-at-once loading (#312); message image thumbnails with group reveal (#316); galopin resync no longer drops a running turn's text, per-part merge, browser text correction, tombstones, serialized resyncs (#317, #320); flakes fixed at the cause: C143 slides fullscreen (#314), parity retry-reload (#314/#317), C124 transcript paging (#317), galopin link harness and permission-floor test (#315, with `checkFloor` hardening), knowledge retry spec (#318). C153: test renamed, no recurrence found; closed.

**v0.60.0 / Pystino 0.33.5 (2026-11-19):** C73 secret-value guard (#303), C99 (a)+(c) withheld-file follow-ups (#304), C139 large attachments + 32 MiB reader (#302, Pystino #72), failed-turn re-attach loop and orphan reaper (#301), connector `$file` references + truncation message + sliced read-back (#305), composer model pill without effort (#306). C154 shipped in v0.59.1 (#299).

About 70 rows plus the releases v0.55.0 to v0.59.0 are listed with their PR or version in `backlog-archive-2026-11-19.md`. Highlights: share links (v0.55.0), prune artifact versions C122 (v0.56.0), artifact-aware history (v0.57.0), Italian, Mistral Vibe, failed-turn fix and any text file (v0.58.0), UI polish step 2 (v0.59.0), self-hosted servers C141 (Pystino 0.33.4, v0.54.1), large content C138, sandboxes C72/C118.
