# ADR 0151: Live view on agent machines: see with the agent's eyes

- **Status:** Proposed (owner, 2026-12-20: scope agreed, "yes please" to this ADR; built after ADR 0150). The streaming choice is confirmed by measurement before the UI is final.
- **Amends:**
  - ADR 0116 §6 item 2 (live view and takeover): the chat's live view is dropped; the agent-machine live view (owner UX decision 2026-11-13, "like the agent terminal") is the scope;
  - ADR 0144: galopin's Playwright browser is shared with the coding agent on that machine.
- **Supersedes:** the transport of Cerea PR 214 (parked as C120), which is built on the retired `cerea-browser` runtime. Its client module, input mapping, pacing and session API are reused.
- **Related:** ADR 0150 (agent artifacts: static pages need no streamed browser).
- **Number note:** 0149 is reserved for the browser extension design.

## Context

The owner's goal (2026-12-20) is not to control the browser through the chat. It is to let users "see with the agent's eyes":
- a browser running on the agent's computer, which the user drives;
- the dev services that are reachable only from there (`localhost`, a private network);
- links the agent gives the user, opening directly in that browser.

Because the user is in charge, the stream must be smooth enough to browse with, not only to watch.

Today the coding agents and galopin do not share a browser. galopin's managed `cerea-playwright` entry (ADR 0144) is a connector for the chat. A coding agent uses its own browser, if it has one. A live view of galopin's browser would not show what the agent sees.

## Decision

1. **Scope: agent machines only.**
   - The chat's live view (approvals, challenges, takeover of a chat browse task) is not built.
   - Cloud browsing for the chat stays parked (ADR 0144, "Out of scope"), since the owner tied it to a live view.
2. **One browser per machine, shared.**
   - galopin runs one Chromium per machine with its persistent profile (ADR 0144's).
   - The live view attaches to it over CDP.
   - galopin gives the coding agent that same browser: Playwright MCP started with the browser's CDP endpoint, installed with galopin's agent tools (ADR 0108).
   - The user sees the agent's tabs, and the agent sees what the user did. ADR 0143's lease still serialises use.
3. **Who may open it.** The same policy as the agent terminal: the machine allows it, and the user owns the paired machine. Reaching the machine's local services is what the terminal can already do, so no new class of access is granted. The UI always names the computer and the site (ADR 0116's rule).
4. **Agent links.** A new agent tool, `open_in_browser {url, title?, note?}`, puts a card in the session. The card opens the URL in the machine's streamed browser, in a new tab. The tool is never a card-raising permission, like `show_user`, because it only offers a link.
5. **Streaming.**
   - **Default:** H.264 encoded inside Chrome with WebCodecs from a tab capture. It travels as binary frames on the existing machine link, then over a WebSocket to the viewer, and is decoded with WebCodecs onto a canvas. The target is 1 to 2 Mbit/s at 15 to 30 fps, and no new server component.
   - **Fallback:** CDP screencast (JPEG frames sent only on repaint, as in PR 214), where WebCodecs or a tab capture is not available.
   - **On a Linux server with no display:** a headed Chrome under Xvfb (galopin manages it).
   - **Input:** CDP `Input.dispatch*` and `Input.insertText`, as in PR 214.
   - **Measurement first:** before the UI is final, latency from input to frame and bandwidth are measured on a real machine through the deployed relay. WebRTC (with a TURN server in the kit) is considered only if the relay cannot meet a smooth-browsing bar.

## Delivery

1. Shared browser and CDP attach in galopin; the measurement harness.
2. Stream and input (H.264 and the fallback), and the viewer, reusing PR 214's client module.
3. `open_in_browser` and the session UI.

Each is reviewed by Opus before merge and verified on a real agent machine with a dev service.

## Consequences

- One browser per machine is shared by the user and the agent. A user's sign-in there is visible to the agent too, which is the point, and is the same trust as the terminal.
- No new deploy component unless the measurement asks for WebRTC.
- PR 214 is closed once step 2 lands. The parts kept are credited in the new PR.
