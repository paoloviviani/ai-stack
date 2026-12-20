# ADR 0149: Cerea's browser extension, a thin pipe to Playwright MCP

- **Status:** Accepted (owner, 2026-12-20: scope "B only"; "go ahead until the end with this, unless there is something critical that needs redesign"). Build in progress; a latency spike is done and a second spike chooses the relay (decision 3).
- **Owner's words (2026-12-20):** "a cheap way to bring browser use to windows … have people install the extension, having the extension trigger a log in to cerea via browser, and then having the browser appear as connector. Even better would be to have cerea visible as a browser sidebar … (or maybe use tab groups)". "I would tend to accept maintaining a Chrome extension, but only if the main machinery is inherited from playwright MCP." On control: "tab group, that must however be created automatically at the extension opening". "Store listing is not relevant now, a manually loaded extension will do."
- **Amends:** ADR 0144 (Playwright MCP as the browser engine): a second place where the engine's browser lives, and decision 2 (the ceiling lives in galopin) gains a server-side twin (decision 4 here). ADR 0116 option C (the user's real browser through an extension) is taken up in this form.
- **Related:** ADR 0131 (classification and approvals), ADR 0102 (local MCP connectors), ADR 0089 (the machine link), ADR 0096 (capabilities), ADR 0138 (desktop app pairing), ADR 0143 (background tasks and the one-browser lease).
- **Evidence:** spike 1, `extension/spike/` in Cerea (relay, MV3 extension, harness; report in the project's files).
- **Backlog:** C323. Replaces C121 (extension as an entry point) and C315 (Microsoft's Playwright MCP Bridge, dropped).

## Context

Browser use today needs galopin on the user's computer, and galopin has no Windows build. The chat's browser is the desktop app's own browser, not the user's everyday browser with their sign-ins.

| Option | What we maintain | Windows without galopin | Sign-in, side panel, tab group | Engine |
| --- | --- | --- | --- | --- |
| A. Microsoft's Playwright MCP Bridge through galopin | One galopin option | No | No | Playwright MCP |
| B. A thin Cerea extension, Playwright MCP on the Cerea server | A small extension and the server wiring | Yes | Yes | Playwright MCP |
| C. An extension that implements the browser tools itself | A second engine | Yes | Yes | Ours, again |

A needs a local process beside the browser, so it cannot reach Windows; on Mac and Linux galopin's browser already covers it, and B adds the everyday browser on every OS. C brings back a second engine, which ADR 0144's amendment removed. The owner chose B only.

Spike 1 (Playwright MCP 0.0.87, the version galopin pins) ran every tool tried through a relay and an MV3 extension using `chrome.debugger`: 225 timed calls, no failure, new tabs and pop-ups included. A page action waits on 12 to 19 dependent round trips over the link: at a 100 ms round trip a click takes about 2.4 s and a typing action 1.3 s (about 0.5 s of a click is Playwright's own settle wait). Downloads were not seen by Playwright through tab-level debugger targets.

## Decision

1. **The extension is a pipe with limits, not an engine.** It signs in, keeps one connection to Cerea, attaches Chrome's debugger to the tabs it may use, forwards debugger commands and events, and hosts the side panel. It decides no approval and runs no automation logic.
2. **Playwright MCP runs on the Cerea server**, the same pinned version galopin installs, baked into the image (never fetched at run time), one process per connected browser, started on first use and stopped after 10 idle minutes. One call at a time per browser, as in ADR 0144; ADR 0143's one-browser lease applies per connected browser.
3. **The relay is Playwright's own where it can be.** Playwright now ships the relay for its extension (extension protocol v3: the MCP process serves a relay endpoint and an extension connects to it). Preferred: the server runs `@playwright/mcp` in that mode unmodified, and Cerea only carries the relay's traffic over the link to our extension, which speaks the extension side of that protocol. Fallback, if spike 2 shows it cannot be reached without patching Playwright: the server runs Playwright MCP with `--cdp-endpoint` against a relay copied from playwright-core 1.63 (Apache-2.0, header and NOTICE kept), pinned and tested in CI against each Playwright bump. Spike 2 decides; this ADR records the outcome.
4. **A ceiling on the server, like galopin's.** The process runs Cerea-side code that no longer has galopin around it, so Cerea applies the same ceiling before the gate:
   - the tool list is filtered to ADR 0144's allowed tools (no `browser_run_code_unsafe`, `browser_network_request`, `browser_close`, nor any tool that names a file path on the server), in `tools/list` and `tools/call`, outside the gate;
   - the same launch flags as galopin (`--no-webmcp`, no `--caps`);
   - a child process with a stripped environment (no Cerea secrets), its own private output folder, a memory cap and a cap on processes per user.
5. **The gate's rules are unchanged; its wiring is adapted.** Every acting call passes Cerea's approval gate as in ADR 0144 (element facts, ADR 0131's `classifyAction` and `decide`, site rules, cards with a screenshot), with snapshot trimming and the turn budget. What changes: the transport (a server process instead of a machine's MCP channel) and the gate's key for the browser.
6. **Files: not in v1.** Uploads are refused with a clear message (Playwright would take paths on the server, and the browser's file field needs paths on the user's computer). Downloads land in the user's own Downloads folder, not in the conversation. Both can come later through the `downloads` extension API and a staged-file frame.
7. **Connection: the machine link, with an extension-shaped handshake.** The extension dials the machine link (`pystino-machine.v1`) as a new machine kind, `browser`:
   - A browser `WebSocket` cannot set request headers, so for this kind the token, machine id and name come in the first frame, before `hello`, with a short deadline; nothing else is accepted until they validate. The validation is the link's own (issuer, audience, client, expiry, user mapping), and renewal follows the link's rule (b), so an issuer that rotates access tokens works.
   - The `hello` carries `backends: []`, `machine.mode: "browser"` and its capabilities, no `policy`. Cerea's `MachineMode` gains `browser`: listed with the user's computers as a browser, never in the Agents panel; every op but the browser's is answered `unsupported`.
   - The debugger traffic has a frame type of its own, specified in the protocol document with fixtures. An extension newer than Cerea fails clearly ("update Cerea") rather than having frames dropped.
   - Keepalive: an application-level ping under 30 s, so the MV3 service worker stays awake while connected.
8. **Who can connect: the `local_connectors` capability** (ADR 0096), as for a connectors-only computer. No new setting. A user without it is refused at hello. A token of that client gives a `local_connectors` user no model access on the gateway (only `/v1/me`); a user who also holds `code_agents` has a token that could reach the models, kept in the extension's storage. Accepted.
9. **Sign-in: the identity provider's device flow on the existing enrollment client**, the one galopin uses, so a deployment registers no new client. The extension requires a provider with device authorization (one without it cannot pair a browser; galopin's loopback fallback is not available to an extension). The extension asks for runtime host permission for the Cerea and provider origins it was given.
10. **Confirm in a top-level Cerea tab.** The first pairing's Confirm ("Connect this browser") opens in a normal Cerea tab, never in the side panel, so the extension being approved cannot overlay it.
11. **Scope of control: the Cerea tab group, created by the extension.** When the extension opens (its panel or its toolbar button), it creates a "Cerea" tab group in that window if there is none. The extension attaches only to tabs in the group, checked live on every command. Tabs opened from a group tab join it (Chrome does this itself); the user drags a tab in to share it and out to take it back (detached at once). When Cerea is idle the extension detaches, so the browser's "being debugged" bar shows only while Cerea works; the tabs stay in the group. Closing the window ends the group; the next opening creates a new one.
12. **The extension's ceiling** limits a compromised server to the group:
    - commands for a tab outside the group, and attaching to one, are refused; child targets (frames, workers) only beneath an attached group tab;
    - an allowlist of debugger methods, the ones Playwright's pinned version sends; browser-wide, cookie-jar and storage methods (`Browser.*` but `getVersion`, `Storage.*`, `Network.getAllCookies` and the cookie setters, `DOMStorage.*`, `IndexedDB.*`) are refused;
    - no call lists the user's tabs.
    What it does not stop: inside the group, page scripts run with the user's sign-ins (Playwright needs `Runtime.evaluate`), and the server can open a site in a new group tab. Every acting call still passes the gate, and the bar shows while attached. CI runs the pinned Playwright MCP through the pipe and the ceiling, so a bump that needs a new method fails before a release.
13. **Side panel: Cerea's own web UI in a frame**, so there is no second chat UI. Cerea allows exactly the extension's IDs in `frame-ancestors` (the unpacked build has a fixed ID from its manifest key), never a `chrome-extension:` wildcard. If the panel cannot see Cerea's session (third-party cookies blocked), it offers to open Cerea in a tab in the group. The provider's sign-in never runs in the panel.
14. **Browsers:** Chrome and Edge (Chromium) on Windows, macOS and Linux. Not Firefox (no `chrome.debugger`), Safari or phones.
15. **Where it lives:** an `extension/` folder in the Cerea repository, Apache-2.0, versioned with Cerea's tags like `kit/`, loaded unpacked. Store listings are out of scope until the owner asks.

## Consequences

- Browser use reaches Windows, and every OS gets the user's own signed-in browser, with nothing to install but the extension.
- We maintain a small extension and the server wiring; the automation stays Playwright's.
- Every action crosses the network: 1.5 to 2.5 s per click at a 50 to 100 ms round trip, measured with a simulated link.
- The Cerea server runs one sandboxed Playwright MCP process per active browser.
- A managed browser with developer tools disabled by policy cannot run the extension (`chrome.debugger` is off); the `debugger` permission shows a strong warning at install.
- Windows is not tested (no Windows machine); the build bets on Chrome's portability. There are no Windows users today.
- The desktop app's browser and galopin's `browser enable` stay as they are.
