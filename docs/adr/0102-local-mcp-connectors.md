# 0102 — Local MCP connectors through galopin

- Date: 2026-10-22
- Status: **Accepted** 2026-10-22 by the owner, with the changes in "Owner decisions" below. Wire contract: Cerea `agent/PROTOCOL.md` §10 and its fixtures.
- Amended: 2026-12-20, connectors-only computers pair at their first hello (see "Amendment" below; amends 0089 decision 4 for connectors-only computers).
- Amended: 2026-12-23, use for agents is separate from connectors on a paired computer (see the second amendment below).
- Amended: 2026-12-27, the Mac app and galopin in Terminal share one pairing (see the third amendment below).
- Related: 0090 (machine powers: files and terminals), 0097 (agent permission architecture: the machine ceiling), the machine protocol (`agent/PROTOCOL.md`). A step towards a desktop app; this one is headless.

## Context

The chat reaches MCP servers over HTTP. A server that has to run on the
person's own computer, such as a stdio server that reads local files or talks
to a local application, can only be used today by exposing it: wrapping it in
`mcp-proxy` or similar and publishing it over a VPN (NetBird) or a tunnel.
That opens a listening port, puts a second authentication layer in front of
it, and makes the server reachable by anything on that network.

galopin already solves the hard parts for coding agents. It dials **out** to
Cerea over an authenticated WebSocket, so nothing listens on the machine. The
machine is paired to one person with a human confirmation and is usable only
by its owner. Cerea reaches it through `MachineLink`, which fails fast when
the machine is offline. The owner asked for the same link to carry local MCP
servers to the chat.

## Decision

1. **Servers are configured on the machine, and only there** (owner,
   2026-10-22). galopin reads them from a file in its config directory, next
   to `policy.json`: name, command, arguments, environment, working
   directory. They are set with a `galopin connectors` command or by editing
   the file. Nothing in the protocol lets Cerea add, change or start a
   command: Cerea can use what the machine offers and nothing else. This is
   the same rule as the permission ceiling (0097), and it is what keeps the
   feature safe.

2. **MCP passes through the link unchanged.** Cerea opens a channel to one
   named server, and MCP JSON-RPC messages travel in both directions:
   - `mcp.list` → the machine's servers: name, description, state;
   - `mcp.open {server}` → `{channelId}`, which starts the server if needed;
   - `mcp.send {channelId, message}` carries a message from Cerea to the
     server;
   - an `mcp.message {channelId, message}` event carries the server's
     messages (responses, notifications, and server-to-client requests such
     as elicitation);
   - `mcp.close {channelId}`.

   galopin does not interpret tools. Tools, resources, prompts and whatever
   MCP adds later work with no protocol change. Messages are size-capped like
   other frames, and a binary result above the cap is refused, not truncated.

3. **On the Cerea side, a machine transport** implements the MCP SDK's
   `Transport` over these ops. It plugs into the existing client and client
   pool (`server/mcp/`), so a local server is an ordinary connector to the
   rest of the chat: per-chat toggles, tool approval cards, elicitation,
   delegated sub-agents and schedules.

4. **In the UI**, a machine's servers appear in the connector list as
   "<server> · on <machine>". Only the machine's owner sees them; they are
   listed per person, never deployment-wide. When the machine is offline,
   they show as unavailable and their tools are left out of the turn: a turn
   never fails or waits because a machine is away.

5. **Safety, because the chat is more exposed than the coding agent.** A
   chat reads web pages and documents that can carry prompt injection, and
   these tools run with the person's local privileges. So:
   - every local tool asks for approval by default, and "always allow" is
     per conversation, as for other connectors;
   - the machine keeps a per-server allow-list of tools (default: all tools
     the server lists, with an option to restrict). It is a ceiling Cerea
     cannot raise: galopin refuses a `tools/call` for a tool outside it,
     whatever Cerea sends;
   - galopin logs every call (server, tool, time, outcome; not the
     arguments) in its own log.

6. **Lifecycle.** galopin starts a server on first `mcp.open` and stops it
   after an idle period (default 10 minutes with no open channel). It
   supervises the process the way it supervises opencode (process group,
   parent-death signal). A crash closes the server's channels with an error,
   which the chat shows as the connector being unavailable, never a hung
   turn.

7. **A connectors-only mode is part of the first version.**
   `galopin run --backend none` runs no coding agent: it only serves the
   configured connectors. The machine announces an empty backend list, and
   the Agents panel shows it as "connectors only", with no sessions.
   This is the headless precursor of a desktop app: a small process left
   running on a laptop or home server to make local tools reachable from
   the chat.

8. **Capabilities.** A galopin that supports this announces
   `machine.capabilities.mcp` in `hello`. An older galopin does not, and
   Cerea shows no local connectors for it. The shared protocol fixtures
   (`agent/protocol-fixtures/`) gain the new ops and event.

## Owner decisions (2026-10-22)

- **Connectors-only mode** is the shape: such a machine **never appears in the Agents
  panel**. Its pairing is approved in a **Local connectors** tab of the workspace page.
- Its servers appear in the **MCP panel** as local connectors, with a green "on" when the
  machine is connected and the server is ready.
- **Full passthrough**: every MCP message in both directions, auth included. stdio secrets
  come from `env` on the machine; an http server's OAuth sign-in happens on the machine
  (`galopin connectors login`), since Cerea's server cannot reach the machine's localhost.
- The config is **JSON in the Claude format** (`mcpServers`), so an existing file can be
  copied.
- Changed from the draft above: traffic uses a bidirectional `mcp` frame rather than an
  `mcp.send` op and an event, and a stdio process lives as long as its channel (one process
  per channel, at most 4 per server).

## Amendment (2026-12-20, owner): a connectors-only computer pairs at its first hello

Owner decision: "for agents the confirmation should stay, for connectors only no".

- A computer enrolled with `galopin enroll --connectors-only` arrives **paired** at its first
  connection, with no Approve in the Local connectors tab. This extends what the desktop app
  already did for its own computer (ADR 0138) to every connectors-only enrolment. A coding-agent
  computer still waits for the user's Confirm in the Agents panel (ADR 0089, decision 4).
- **The server holds such a computer to connectors.** The mode is the computer's own claim, so
  the Approve is replaced by limits Cerea enforces: a connectors computer is sent only MCP,
  browser-staging and upgrade operations; its calls back to Cerea for schedules, connectors and
  coordination are refused; it is never the target of an agent session, a workspace, a terminal,
  a schedule or a relayed request. A computer that later says it runs coding agents goes back to
  pending for a fresh Confirm. The status change is one conditional write, so two connections of
  one computer cannot combine into an agent computer that skipped its Confirm.
- **Nothing reaches the model without a user's act.** Cerea records how each computer was
  paired (at its first connection, by the desktop app, by an Approve, or as a cloud
  environment). The two local connectors that are otherwise on by default, shared folders and
  the browser, start **off** for a computer that paired itself at its first connection, until
  the user turns them on with the usual switch. The desktop app's own computer, which the app
  names from its signed-in window, keeps them on. Every other local tool still asks for approval
  per call (decision 5 above).
- No new setting. Computers that were waiting for an Approve are paired at their next
  connection, with shared folders and the browser off.
- Implemented in Cerea PR #740. Backlog C352.

## Amendment (2026-12-23, owner): use for agents is separate from connectors

A computer that ran coding agents could only be revoked as a whole, and only from the Agents
sidebar. The owner approved two separate actions:

- **Stop using for agents**, in the Agents sidebar: the computer becomes "Connectors only" and its
  connectors keep working. Its running sessions and terminals stop, and its schedules are switched
  off. Its sessions are not deleted.
- **Remove computer**, in the Agents sidebar and in Resources > Connectors: removes the computer
  from Cerea, for agents and connectors alike. A cloud environment is still deleted from the
  sidebar only.

How it holds:

- The choice is stored in Cerea and wins over the mode that galopin reports, so a reconnect does
  not bring the agents back.
- **Use for agents**, on the computer's card in Connectors, turns them on again. It needs no new
  Confirm (unless the computer has meanwhile connected as connectors-only itself), because the owner had confirmed that computer for agents and asks for it themselves. It
  needs the same recent sign-in as a Confirm. A computer that enrolled connectors-only cannot be
  switched on this way: it gains agents by enrolling again and is confirmed as before.
- While agents are off, Cerea stops agent work on every connection of the computer and once a
  minute after, not only once: a computer may be offline at the switch, and a session can start by
  itself later.
- Not offered where the user has no local connectors, since nothing would be left of the computer.
- Removing a computer also asks the identity provider to end its sign-in (RFC 7009). For a computer
  that is off or lost, the remove dialog says to end it there too. Cerea PR #842.
- No new setting. Implemented in Cerea PR #834 (remove from Connectors) and PR #836 (the two
  actions). Backlog C383.

## Amendment (2026-12-27, owner): the Mac app and galopin in Terminal share one pairing

The native Mac app keeps its own galopin pairing. `galopin enroll` in Terminal made a second one,
so one Mac was listed as two computers. The owner chose that they share the app's pairing.

- `galopin enroll`, on a Mac where galopin's own folder has no usable pairing, adds coding agents to
  the app's. The machine id stays, so Cerea sees the same computer gain agents and asks for a
  Confirm, as after any such change. Nothing about the Confirm is relaxed.
- That it is the same Mac is known from the files on it, in the same user's home. Cerea does not
  group computers by what they say of themselves: another paired computer could then pose as this one.
- Only the account the app is signed in with may do it, because the app's shared folders belong to
  that pairing. The identity provider is asked, or the token read where it does not say.
- The app runs galopin. `galopin run`, `serve` and `service install` leave that pairing to it,
  unless they are given its file with `--creds`.
- Where two entries exist already, the app is to offer to keep one. Not done yet (C433).
- No new setting. Implemented in Cerea PR #934. Backlog C433.

## Consequences

- No inbound port and no VPN is needed to use a local MCP server from the
  chat. The server is reachable only through its owner's paired machine.
- The protocol grows by five ops and one event. They are generic MCP
  plumbing rather than one op per tool, so it should not need to grow again
  for MCP itself.
- A local tool is only usable while the machine is online. A schedule that
  needs it fails its run with "machine offline", as agent schedules do.
- The chat model can now act on the person's computer. The defaults (ask
  every time, a machine-side allow-list, local logging) are deliberate, and
  loosening them is the person's choice per conversation, never the
  deployment's.

## Open questions for the proof of concept

- How the client pool keys a machine connector (person, machine, server),
  and when it closes idle channels on the Cerea side.
- Whether server-to-client requests other than elicitation (sampling, roots)
  are answered or refused in the first version. The likely answer is
  "refused".
- Whether stdio servers that need a TTY or a desktop session behave when
  galopin runs as a service.
