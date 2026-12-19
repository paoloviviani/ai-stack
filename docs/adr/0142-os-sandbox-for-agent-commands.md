# ADR 0142: An OS sandbox for agent commands on users' computers

- **Status:** Parked (owner 2026-12-16: not for discussion now). Written as a draft by mistake; kept for when the galopin sandbox comes up again. Nothing here is planned.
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

- **A. Not now.**
  - Keep today's model, and state it plainly in the docs, the pairing screen and the "Add coding agents" card: agents on your computer run with your rights; for untrusted work, use a cloud environment.
  - No engineering cost. The gap stays.
- **B. Opt-in sandbox per computer, Linux and macOS.**
  - galopin starts each engine inside an OS sandbox when the computer's owner turns it on (`galopin policy set sandbox on`, a local login as for the ceiling).
  - Writes are allowed only to the session's workspace roots, the engine's own state directories and a temp directory.
  - Reads are denied on a fixed secret list, shared with the files connector's deny list: `~/.ssh`, cloud credential directories, browser profiles, galopin's own credentials, keychains.
  - Network goes only through galopin's proxy, which applies the same allow-list idea as cloud environments.
  - On Windows the setting is refused with a clear message.
  - Cost: building and testing two sandboxes (Seatbelt profiles, bubblewrap invocation), proxy-aware engines, and a per-engine compatibility suite.
  - Reuse `@anthropic-ai/sandbox-runtime` if its licence and maturity fit (to verify), or write the two profiles ourselves.
- **C. B, on by default for Allow.** Not before B has run opt-in for a while.

## Recommendation

**B, opt-in, Linux and macOS. Option A's plain statement ships now, whatever is decided.**

- **Why not A alone:** an agent in Allow on a personal laptop is the main risk this product has, and the precedents show it is solvable with the OS's own tools.
- **Why opt-in first:** engines differ in what they need (language servers, package managers, docker), and a sandbox that breaks a build trains users to turn it off. Opt-in lets us learn the allow-list per engine before considering C.
- **Unchanged:** the decision function, cards, reviewer and ceiling stay exactly as they are. The sandbox is a second, independent layer.

## Decision

Pending the owner: A, B or C.

## Consequences (if B)

- **ADR 0097 Decision 8** gains a sentence: with the sandbox on, `bash` is contained to the workspace and the network allow-list. Without it, the honesty clause stands.
- **A new compatibility suite per engine** runs under the sandbox (build, test, git, package install through the proxy).
- **Docs:** what the sandbox allows, how to add a path or host, and that Windows is not covered.

## Assessment note, 2026-12-19: `@anthropic-ai/sandbox-runtime` (stays Parked)

Owner asked how the library could serve this sandbox, then parked it again (2026-12-19). Read from its code and docs only; nothing was run.

**Licence and maturity (the check this ADR left open).** Apache-2.0, which matches our licence rule. Version 0.0.84, labelled "Beta Research Preview", active at the time of reading. About 32k lines of TypeScript, Node 22.12 or later. macOS (Seatbelt) and Linux (bubblewrap plus a seccomp filter) are the main targets. Windows is alpha: it needs a one-time elevated install and a dedicated local account, and the README lists known bypasses, so Windows stays refused as in option B.

**What it covers.** Writes only to listed paths; reads allowed except a deny list; network deny-by-default through a filtering proxy (on Linux the sandbox has no network namespace access of its own and reaches the proxy over a bind-mounted socket; on macOS the profile allows one localhost port); Unix sockets and user namespaces blocked; optional TLS termination with per-request filtering, credential masking and violation reports. This matches option B's filesystem and network rules.

**Gaps and open questions for galopin.**
- The engines are pointed at galopin's loopback shim. On Linux that loopback is not the host's, so the shim must be allow-listed as an IP literal and reached through the proxy, or exposed on a Unix socket. An engine that ignores the proxy settings for localhost would break. Not tested.
- opencode is an HTTP server on loopback that galopin talks to, with the same Linux problem; goose and vibe are driven over stdio and are simpler.
- galopin is one Go binary and the library is Node: either require Node on every computer or package its single-file proxy build. A packaging decision.
- Not covered by any OS sandbox of this kind: what the user allows (workspace writes, allowed hosts), files written in the workspace that later run outside it (shell startup files, git hooks), tools that need user namespaces (Chromium, rootless podman), docker and language servers that need access outside the allow-list.

**Spike plan, if un-parked (about 2 to 3 days, estimate).** Wrap one stdio engine (goose) and opencode on Linux and macOS; check the gateway shim and model calls work; run build, test, git and a package install through the proxy. Pass or fail on two questions: does opencode work through the proxy under the Linux network namespace, and can the Node dependency be packaged acceptably.

**Effort (estimate, not measured).** Option B as written, with this library: about 3 to 4 weeks (opt-in policy, profiles and proxy plumbing, a compatibility suite per engine, docs). Writing our own Seatbelt and bubblewrap profiles would cost several times more.

**Recommendation if un-parked.** Build option B on this library rather than writing profiles ourselves; run the spike first. Status and Decision are unchanged: Parked, nothing planned.
