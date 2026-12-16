# ADR 0142: An OS sandbox for agent commands on users' computers

- **Status:** Proposed (2026-12-16). The owner asked for a decision stated plainly, even if it is "not in 1.0". The recommendation is below; the owner decides.
- **Completes:** ADR 0097, the three-layer plan of 2026-10-13. Layer 1 (containment) was left to the owner.
- **Related:**
  - ADR 0097 Decision 8: the ceiling's honesty clause, "bash can do anything";
  - ADR 0123 (Allow is Allow; the secret-egress card);
  - ADR 0115 and ADR 0130 (gVisor for server sandboxes and cloud environments);
  - Cerea issue #21 (galopin: OS-level sandbox for agent commands);
  - backlog C240 and C241 (cloud environments).

## Context

On a user's own computer, galopin starts the coding engines (opencode, goose, Mistral Vibe) as ordinary child processes of the user. Every command an engine runs has the user's full rights.

galopin's machine ceiling, Plan·Ask·Allow and the reviewer decide **whether** a request is answered. They cannot limit **what** a shell command does once it runs. ADR 0097 says so: `webfetch=deny` with `bash=allow` is not a real limit, because a command can fetch.

So today the honest statement for a laptop is: **in Allow, or after an approved command, an agent can read and send anything the user can.** That includes SSH keys, cloud credentials, browser profiles and other projects. The reviewer and the secret-egress card are a net, not a wall.

Cloud environments do not have this problem: they run in gVisor behind an egress allow-list (ADR 0130). That is why C240 and C241 are hardening items there, not a missing layer.

Other harnesses close this gap with the operating system's own sandbox:
- **Claude Code** (`@anthropic-ai/sandbox-runtime`, open source, beta) uses Seatbelt (`sandbox-exec` with generated profiles) on macOS and bubblewrap (plus an optional seccomp filter) on Linux. It confines file writes to allowed paths and sends network traffic through a proxy with an allow-list. Subprocesses inherit the limits.
- **Codex CLI** ships a similar sandbox: Seatbelt on macOS, Landlock and seccomp on Linux.
- On both, the sandbox can wrap the whole agent process, not just one tool.

## Options

- **A. Not in 1.0.**
  - Keep today's model, and state it plainly in the docs, the pairing screen and the "Add coding agents" card: agents on your computer run with your rights; for untrusted work, use a cloud environment.
  - No engineering cost. The gap stays.
- **B. Opt-in sandbox per computer in 1.0, Linux and macOS.**
  - galopin starts each engine inside an OS sandbox when the computer's owner turns it on (`galopin policy set sandbox on`, a local login as for the ceiling).
  - Writes are allowed only to the session's workspace roots, the engine's own state directories and a temp directory.
  - Reads are denied on a fixed secret list, shared with the files connector's deny list: `~/.ssh`, cloud credential directories, browser profiles, galopin's own credentials, keychains.
  - Network goes only through galopin's proxy, which applies the same allow-list idea as cloud environments.
  - On Windows the setting is refused with a clear message.
  - Cost: building and testing two sandboxes (Seatbelt profiles, bubblewrap invocation), proxy-aware engines, and a per-engine compatibility suite.
  - Reuse `@anthropic-ai/sandbox-runtime` if its licence and maturity fit (to verify), or write the two profiles ourselves.
- **C. B, on by default for Allow.** Not before B has run opt-in for a while.

## Recommendation

**B, opt-in, Linux and macOS, as a 1.0 item. Option A's plain statement ships now, whatever is decided.**

- **Why not A alone:** an agent in Allow on a personal laptop is the main risk this product has, and the precedents show it is solvable with the OS's own tools.
- **Why opt-in first:** engines differ in what they need (language servers, package managers, docker), and a sandbox that breaks a build trains users to turn it off. Opt-in lets us learn the allow-list per engine before considering C.
- **Unchanged:** the decision function, cards, reviewer and ceiling stay exactly as they are. The sandbox is a second, independent layer.

## Decision

Pending the owner: A, B or C.

## Consequences (if B)

- **ADR 0097 Decision 8** gains a sentence: with the sandbox on, `bash` is contained to the workspace and the network allow-list. Without it, the honesty clause stands.
- **A new compatibility suite per engine** runs under the sandbox (build, test, git, package install through the proxy).
- **Docs:** what the sandbox allows, how to add a path or host, and that Windows is not covered.
