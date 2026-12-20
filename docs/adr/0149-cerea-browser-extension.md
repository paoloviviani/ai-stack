# ADR 0149: Cerea's browser extension, a thin relay to Playwright MCP

- **Status:** Proposed. Scope accepted by the owner on 2026-12-20 ("I would go with B only"); built after a latency spike (below).
- **Owner's words (2026-12-20):** "a cheap way to bring browser use to windows … have people install the extension, having the extension trigger a log in to cerea via browser, and then having the browser appear as connector. Even better would be to have cerea visible as a browser sidebar … (or maybe use tab groups)". And: "I would tend to accept maintaining a Chrome extension, but only if the main machinery is inherited from playwright MCP."
- **Amends:** ADR 0144 (Playwright MCP as the browser engine): adds a second place where the engine's browser can live. ADR 0116 option C (the user's real browser through an extension) is taken up in this form.
- **Related:** ADR 0131 (classification and approvals), ADR 0102 (local MCP connectors), ADR 0089 (the machine link), ADR 0138 (desktop app pairing).
- **Backlog:** replaces C121 (extension as an entry point) and C315 (Microsoft's Playwright MCP Bridge extension).

## Context

Browser use today needs galopin on the user's computer, and galopin has no Windows build. The chat's browser is the desktop app's own browser, not the user's everyday browser with their sign-ins.

Three ways to use the user's own Chromium browser were compared:

| Option | What we maintain | Windows without galopin | Sign-in, side panel, tab group | Engine |
| --- | --- | --- | --- | --- |
| A. Microsoft's Playwright MCP Bridge through galopin | One galopin option | No | No | Playwright MCP |
| B. A thin Cerea extension, Playwright MCP on the Cerea server | A small extension and a CDP relay | Yes | Yes | Playwright MCP |
| C. An extension that implements the browser tools itself | A second engine | Yes | Yes | Ours, again |

A needs a local process beside the browser, so it cannot reach Windows, and on Mac and Linux B covers what it adds (the everyday browser with its sign-ins). C brings back a second engine, which ADR 0144's amendment removed. The owner chose B only.

## Decision

1. **The extension is a pipe with limits, not an engine.** It signs in, keeps one connection to Cerea, attaches Chrome's debugger to the tabs it may use, forwards debugger commands and events, and hosts the side panel. It decides no approval and runs no automation logic.
2. **Playwright MCP runs on the Cerea server**, the same pinned version galopin installs, one process per connected browser, started on first use and stopped after 10 idle minutes. It connects to a relay inside Cerea that presents a browser debugging endpoint and forwards each command over the link to the extension. The relay is adapted from Playwright MCP's own extension relay (Apache-2.0).
3. **The gate is unchanged.** Every call passes Cerea's approval gate exactly as in ADR 0144 (element facts, ADR 0131's `classifyAction` and `decide`, site rules, cards with a screenshot), together with snapshot trimming, the turn budget, downloads into the conversation and staged uploads.
4. **Connection: the existing machine link.** The extension dials the machine link (`pystino-machine.v1`) as a new machine kind, `browser`, which offers only the browser. Pairing, the owner's Confirm, revocation, token renewal and revalidation are the link's own. Debugger traffic travels in a new frame type, specified in the protocol document with fixtures, like every other frame.
5. **Sign-in: the identity provider's device flow on the existing enrollment client**, the one galopin uses, so a deployment registers no new client. The extension opens the provider's page in a tab; then Cerea, in the side panel, asks the user to Confirm "Connect this browser", the same fresh approval a new computer gets.
6. **Scope of control: the Cerea tab group.** The extension makes a "Cerea" tab group in the window where its panel is open and attaches only to tabs in it. Tabs Cerea opens join the group; the user drags a tab in to share it and out to take it back.
7. **The extension's ceiling,** which holds even against a compromised server:
   - commands for a tab outside the group are refused;
   - a fixed list of debugger methods is allowed; methods that read cookies or storage or act on the whole browser are refused;
   - it detaches when Cerea is idle, so the browser's "being debugged" bar shows only while Cerea works.
   CI runs the pinned Playwright MCP through the relay and the ceiling, so a Playwright bump that needs a new method fails before a release.
8. **Side panel: Cerea's own web UI in a frame**, so there is no second chat UI. Cerea allows the extension's origin in `frame-ancestors`. If the panel cannot see Cerea's session (third-party cookies blocked), it offers to open Cerea in a tab in the group. The provider's sign-in never runs in the panel.
9. **Browsers:** Chrome and Edge (Chromium) on Windows, macOS and Linux. Not Firefox (no `chrome.debugger`), Safari or phones.
10. **Where it lives:** an `extension/` folder in the Cerea repository, Apache-2.0, versioned with Cerea's tags like `kit/`. The link protocol is versioned so an older extension keeps working with a newer Cerea.

## Spike before the build

A relay and a bare extension, loaded unpacked, run the owner's portal scenario. It measures the time per action with the debugger traffic crossing the network, and checks new tabs and pop-ups through the relay. The numbers go to the owner before the build continues.

## Open

- Who owns the Chrome Web Store and Edge Add-ons publisher accounts. Until decided, the extension is loaded unpacked for testing. Publishing needs the owner's go.
- A Windows machine with Chrome for the release evidence; without one, the Windows run is reported as not run.

## Consequences

- Browser use reaches Windows, and every OS gets the user's own signed-in browser, with nothing to install but the extension.
- We maintain an extension of about 1,000 to 1,500 lines and a relay, plus store listings and their reviews; no browser automation logic.
- Every browser action crosses the network as several debugger round trips: slower than a local socket (measured by the spike).
- The Cerea server runs one Playwright MCP process per active browser.
- The desktop app's browser and galopin's `browser enable` stay as they are.
