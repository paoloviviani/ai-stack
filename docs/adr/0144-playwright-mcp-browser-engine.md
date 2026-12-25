# ADR 0144: Playwright MCP as a browser engine, with Cerea's gate in front

- **Status:** Accepted (owner, 2026-12-17: "Three A" on the advisory's decisions). Released in Cerea 0.89.0 (2026-12-17; #681).
- **Amended 2026-12-17 (owner):** Playwright replaces the `browse` loop outright in the same release. There is one engine; decisions 1, 2 and 8 below are superseded by the first amendment at the end.
- **Amended 2026-12-24 (owner):** galopin runs no browser of its own. The engine stays, in the desktop app's browser and behind the browser extension (ADR 0149). See the second amendment at the end.
- **Related:** ADR 0151 (parked, 2026-12-20): a second, separate galopin browser for agent machines and its live view; this ADR's browser and gate are unchanged.
- **Amends:** ADR 0116 (browser use). ADR 0131 (classification and approvals) carries over unchanged as the gate's rules.
- **Related:** ADR 0143 (background tasks), ADR 0117 (the desktop app's CDP bridge), ADR 0102 (local MCP connectors).
- **Evidence:**
  - the bake-off (`reports/2026-12-17-browser-bakeoff.md`);
  - the competitive study (`reports/2026-12-16-browser-use-competitive-study.md`);
  - the Fable advisory (`reports/2026-12-17-playwright-migration-advisory.md`);
  - the owner's runs on a real, messy portal.

## Context

Our `browse` sub-agent (its own loop over the `cerea-browser` runtime) is cheap but unreliable on real sites: it loses what it read, it oscillates, and it claims "confirmed" falsely. The owner drove Microsoft's Playwright MCP (Apache-2.0) directly from the chat model on the same portal. It was focused and succeeded, but:
- it was cut off by the chat's 20-round cap (now a budget, #665);
- it clicked Save with no approval;
- it cost a lot of tokens (full snapshots on every action).

## Decision

1. **A second, switchable engine.**
   - The machine side: `galopin browser enable --engine playwright` writes a managed `cerea-playwright` entry in place of `cerea-browser`. Only one engine drives a browser at a time.
   - The chat side: `CHAT_BROWSER_ENGINE` decides what is offered.
   - **Ours stays the default** (owner decision 2). Playwright is opt-in per computer until the bake-off re-run decides. Then the `browse` loop is retired.
2. **The ceiling is in galopin.** The managed entry pins `@playwright/mcp`, launches with `--no-webmcp`, no `--caps` (no coordinate clicks, cookies or storage, network routing, devtools), and one call at a time. `allowedTools` excludes:
   - `browser_run_code_unsafe`: code in the galopin process;
   - `browser_network_request`: request headers, cookies included, would reach the chat;
   - `browser_close`.
3. **The judgement is in Cerea** (owner decision 3: no second, runtime-side check).
   - Every call to the managed server passes a gate at `toolInvocation.ts`'s approval hook.
   - Before an acting call, the gate reads the element's facts itself with its own `browser_evaluate` on the target ref: form membership, method, action host, submit type, download, contenteditable. Then it applies ADR 0131's `classifyAction` and `decide` unchanged, with the site rules, the site scope and the card with a screenshot.
   - Reads never ask. The per-tool classification table is in the advisory.
4. **`browser_evaluate` asks** (owner decision 1), with "allow on this site for this chat". The gate's own fact-reading calls do not come from the model and are not gated.
5. **Context.** The turn's round budget (#665) applies. Old page snapshots are trimmed in batches by one pure function, applied identically in the turn loop and when a turn is replayed, so the prompt prefix stays stable:
   - the latest page text (a snapshot or a `browser_find` result) is kept; older ones are trimmed two at a time (amended 2026-12-17 after measuring: snapshots are 5k–205k tokens on real pages, so keeping three barely helps);
   - a single page text over about 24k tokens is cut at a line boundary, with a note on how to read less (`browser_snapshot` `target`/`depth`, `browser_find` `maxResults`);
   - only the YAML snapshot block of older results is replaced;
   - everything else is kept verbatim.
6. **The desktop app's own browser.** A galopin launcher reads the per-start CDP endpoint and starts Playwright MCP against the bridge's Unix socket (`ws+unix://…`). No debugging port is opened. The bridge's policy applies unchanged, widened only for Playwright's download directory.
7. **Kept from today:**
   - downloads into the conversation (through the files connector);
   - uploads from the conversation (staged, always asking);
   - one browser per computer for background tasks (ADR 0143's lease);
   - the "This computer" row.
8. **Retiring `browse`** happens only after the bake-off re-run shows Playwright at least as good on the neutral apps, judged on success, honesty and cards raised.

## Scope

- **In scope:** computers with the desktop app, the chat's browser with a live view.
- **Out of scope:** cloud environments. Their image keeps Playwright's headless Chromium for the coding agents' own use. The chat's browser there (enabled by ADR 0130's entrypoint until 2026-12-17) is parked until the live view exists (#214, owner 2026-12-17).

## Consequences

- The chat model drives the browser directly, with the whole conversation in view.
- **Approvals stay where they matter,** and Cerea is the only place that decides them. A compromised Playwright process is bounded by the galopin ceiling and the bridge policy, not by a second Cerea check on the machine.
- **Token cost is higher than our loop's,** which the owner accepts. Trimming bounds the growth.
- **No live view on phones,** same as today; every card carries a screenshot.

## Amendment, 2026-12-17: one engine

The owner decided not to ship two engines. Keeping our loop as the default bought nothing: one user, the bake-off favours Playwright (9/9 vs 6/9 on neutral apps), and two engines mean two code paths, a per-computer switch and double testing. Rollback is the previous release.

- `galopin browser enable` sets up the managed `cerea-playwright` entry; there is no `--engine` switch, and an existing `cerea-browser` entry is replaced.
- The `browse` sub-agent loop and the `cerea-browser` runtime are retired in the same release.
- The release still waits for the owner's hands-on test on a desktop computer, as part of the release evidence.
- Lost with the old loop: the 25-second hold while the user has taken over the browser, and its lower token cost.

## Amendment, 2026-12-24: no browser of galopin's own

Owner: "We don't need to maintain any old galopin browser. The only relevant one, shortly, is the one integrated in the electron app." The browser extension (ADR 0149) covers a user's own Chrome or Edge on every system, so a second browser that galopin installs and keeps is work without users. Built in Cerea PR 896.

- **Removed:** galopin's own Chrome or downloaded Chromium with its own profile, with or without a window, and the move from the older `cerea-browser` runtime.
- **Kept:** Playwright MCP at galopin's pin, its tool ceiling, the staging of files and `galopin browser` in connect mode, because the desktop app's browser runs on them; the server's gate, downloads and uploads.
- **On update:** when galopin starts or `mcp.json` changes, it takes an entry that it wrote for its own browser out of `mcp.json` and deletes the browser that it had downloaded. Other connectors and the folder with the sign-ins are left alone; `galopin browser disable --remove-profile` deletes that folder (on a computer with the desktop app, this also turns off the app's browser until the app starts again). A server that the user wrote by hand stays in the file, but under the names `cerea-playwright` or `cerea-browser` it is not offered to Cerea.
- **Desktop app:** it takes over from galopin's old browser without asking. It still asks before it replaces another profile's browser or the user's own entry (this changes ADR 0138, section 1).
- **Cloud environments:** the image keeps Chromium for the coding agents, now installed by their own pinned Playwright and not by `galopin browser setup`. Browsers that agents had downloaded move to `~/.cache/ms-playwright` at the first start (this changes ADR 0130).
- **Lost:** browser use on a computer without a screen, and for users of Firefox or Safari who do not use the desktop app. Uploads to pages, and downloads into the chat, work only in the desktop app (ADR 0149, decision 6).
- **API:** no field or error code is removed. `headless` is true only for a computer whose galopin is not updated yet, and `browserReason` is always null.
