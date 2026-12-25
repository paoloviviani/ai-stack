# ADR 0151: Live view on agent machines: see with the agent's eyes

- **Status:** Parked (owner, 2026-12-20 23:02 UTC: "Park live view now"). Before that: proposed, scope agreed and "yes please" to this ADR. The owner decisions listed at the end are still open. When resumed, the streaming choice is confirmed by measurement before the UI is final.
- **Note, 2026-12-24:** galopin runs no browser of its own any more (ADR 0144, second amendment), so the "standard mode" under Context is gone. Decision 2 would bring back a Chromium that galopin runs: to be confirmed with the owner when this is resumed.
- **Amends:**
  - ADR 0116 §6 item 2 (live view and takeover). The chat's live view is dropped. The agent-machine live view is the scope (owner UX decision of 2026-11-13: "like the agent terminal", no pause).
  - ADR 0144: the agent machine gets a second, separate browser for the user and the coding agent. The chat's gated `cerea-playwright` browser is unchanged.
- **Supersedes:** the transport of Cerea PR 214 (parked as C120), which is built on the retired `cerea-browser` runtime. Its client module, input mapping, pacing and session API are reused.
- **Related:** ADR 0150 (agent artifacts: static pages need no streamed browser); ADR 0152 (downloads from that browser reach Cerea through its tickets).

## Context

The owner's goal (2026-12-20) is not to control the browser through the chat. It is to let users "see with the agent's eyes":
- a browser running on the agent's computer, which the user drives;
- the dev services that are reachable only from there (`localhost`, a private network);
- links the agent gives the user, opening directly in that browser.

Because the user is in charge, the stream must be smooth enough to browse with, not only to watch.

Today:
- **galopin's managed browser (ADR 0144) is the chat's.** In standard mode, Playwright MCP launches Chromium itself on a persistent profile. There is no CDP endpoint to share, and the profile lock stops a second process from using it. In desktop mode, the browser is the desktop app's, reached over a private socket that galopin never exposes (ADR 0117/0122).
- **Every call to it passes Cerea's gate** (ADR 0131 classification and approvals), under galopin's tool ceiling.
- **A coding agent uses its own browser, if it has one.** For example, the cloud image's Playwright is for the agents' own tests.

## Decision

1. **Scope: agent machines only.**
   - The chat's live view (approvals, challenges, takeover of a chat browse task) is not built.
   - Cloud browsing for the chat stays parked (ADR 0144, "Out of scope").
2. **A separate agent-machine browser.**
   - galopin launches its own Chromium for this, with its own persistent profile. It is not the chat's profile, and not the desktop app's browser. The chat's sign-ins are never visible to it, and ADR 0144's gate and ceiling for the chat are untouched.
   - galopin owns the CDP endpoint: `--remote-debugging-pipe` or a Unix socket only galopin can open, never a loopback port (as ADR 0144 decision 6 and ADR 0122 chose). The live view attaches through galopin, and the endpoint is never handed to the agent.
   - Honestly: an agent with a shell on the machine can read the profile folder anyway. The tool ceiling limits the agent's tools, not the agent.
   - The coding agent reaches the same browser through a Playwright MCP that galopin installs with its agent tools (ADR 0108's MCP path). It has the same tool ceiling as galopin's managed `cerea-playwright` entry: no `browser_run_code_unsafe`, no `browser_network_request`, no `--caps`.
   - The agent's calls are governed by the session's own permission mode (Plan, Ask, Allow), not by the chat's browser gate.
   - The agents' own test browsers (the cloud image's Playwright) are unchanged.
3. **Sharing, without a lease.**
   - The user and the agent use the browser at the same time. There is no pause (owner, 2026-11-13). The user sees every tab, including the agent's.
   - ADR 0143's lease covers the chat's browser only and does not apply here.
   - One agent-machine browser per machine. Sessions share it, and each tab says which session opened it.
4. **Who may open it.**
   - The machine must allow it and the user must own the paired machine.
   - The live view is a separate power from the terminal, so an owner can allow a browser view without a terminal, or the reverse. It is a new machine policy field (open owner decision 1).
   - With the terminal also allowed, reaching the machine's local services is nothing new. With the terminal denied, the browser view is itself the grant, and the policy field says so.
   - The UI always names the computer and the site (ADR 0116's rule).
5. **Agent links.**
   - A new agent tool, `open_in_browser {url, title?, note?}`, puts a card in the session. The card opens the URL in the agent-machine browser, in a new tab.
   - Only `http` and `https` are accepted; `javascript:`, `file:`, `data:`, `chrome:` and others are refused.
   - The card shows the full origin.
   - The tool raises no permission card. It only offers a link, and the agent can already navigate the browser itself.
6. **Streaming.**
   - **Default: video encoded inside Chrome with WebCodecs.** The codec is negotiated: H.264 where the Chromium build has it, VP8 or VP9 otherwise (open-source Chromium builds usually lack H.264 encoding; the measurement step checks the exact build).
     - The source is a tab capture from a capture page. galopin launches Chrome with `--auto-select-tab-capture-source-by-title`, so there is no prompt (as ADR 0116 §6 planned).
     - The capture follows the active tab: when the user or the agent switches tab, galopin switches the capture. The capture page itself is hidden from the agent's Playwright tabs, so the agent cannot navigate or close it.
     - Frames travel on the machine link as a new binary frame kind, only on a channel opened by an attach op, behind a machine capability and a `welcome.features` flag, in the same frame-kind registry that ADR 0149 uses for its debugger frames. Frames are dropped under back-pressure, and a keyframe is sent on request. This is a protocol addition: binary frames exist today only for terminals.
     - From Cerea, frames reach the viewer over a WebSocket and are decoded with WebCodecs onto a canvas.
     - The target is 1 to 2 Mbit/s at 15 to 30 fps, with no new server component.
   - **Fallback:** CDP screencast (JPEG frames on repaint, as in PR 214) where WebCodecs or the tab capture is not available.
   - **On a Linux server with no display:** a headed Chrome under Xvfb, which galopin manages.
   - **Input:** CDP `Input.dispatch*` and `Input.insertText`, as in PR 214.
   - **Measurement first.** Input-to-frame latency and bandwidth are measured on a real machine through the deployed relay. WebRTC, with a TURN server in the kit, is considered only if the relay cannot meet a smooth-browsing bar.

## Delivery

1. The agent-machine browser in galopin, the agent's Playwright MCP to it, and the measurement harness.
2. Stream and input (H.264 and the fallback), and the viewer, reusing PR 214's client module.
3. `open_in_browser` and the session UI.

Each step is reviewed by Opus before merge. Each is verified on a real agent machine with a dev service.

## Consequences

- The user and the agent share one browser and its sign-ins. That is the point, and it is separate from the chat's browser and its gate.
- What the user browses passes through Cerea's relay. Frames are never stored or logged.
- There is no new deploy component unless the measurement asks for WebRTC.
- PR 214 is closed once step 2 lands. The parts kept are credited in the new PR.

## Open owner decisions

1. **A new machine policy field for the live view** (for example `browserView`, with an enroll flag), and whether the deployment gets an on/off switch. New settings are the owner's decision.
2. **Should the agent's browser calls ask in Ask mode**, like other tools, or always run, as reads do?
