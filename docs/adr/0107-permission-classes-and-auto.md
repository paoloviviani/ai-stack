# ADR 0107: Permission classes on the machine, who answers in Cerea, and Auto with a decision-model reviewer

- Status: accepted (owner, 2026-11-04 evening)
- Supersedes: the ladder and posture parts of ADR 0105 (the `auto` session word, `ceilingForced`, the
  skip flag, "a ceiling of ask means a human decides", "auto never more permissive than skip"). Keeps
  from 0105: the decision-model reviewer (ADR 0100), allow-or-escalate (no deny), fail closed to the user,
  fencing of machine-originated fields, billing by the deployment, the audit, the card wording.
- Inputs: owner's notes and two advisor rounds, `reports/2026-11-04-permission-model-notes.md`;
  reviewer trials, an internal decision-reviewer trial report (not published).

## The model in one paragraph

Three layers, each a cap owned by one party; the most cautious wins. **The machine** (galopin, set at
enrollment on the machine, never over the link) says per class whether an action is **never** allowed,
must be **asked**, or may **run**. **The deployment** (Cerea admin) says per class who may answer an ask
in Auto: **you** (the user) or **the reviewer** (a decision model). **The session** (composer) says what
the user wants now: **Plan · Ask · Auto**. galopin cannot tell who answered an ask (every answer comes
over the link from Cerea), so who answers is Cerea's concern; what may happen at all is the machine's.

## 1. The machine: classes and limits (galopin)

Classes (from galopin's existing `Classify`): `edit` (in-project edits), `command` (bash, incl. sudo),
`web` (webfetch/websearch/codesearch), `outside` (any read or write outside the workspace and safe dirs),
`secrets` (`.env` and the credential paths of the Protected list), `agents` (task, session_list/read/send/
spawn, schedule — delegation is one class), `tools` (MCP and unknown tools), `loop` (opencode's
`doom_loop`). In-project reads have no row (always run). galopin's own state/config and the opencode
config it owns are **never**, fixed, not a class.

Limit values: `never` | `ask` | `run` (wire: `deny` | `ask` | `allow`). `run` means **uncapped: the session
word decides** (an Ask session still gets cards); `ask` means **a card is always raised** ("judged before it
happens", by whoever Cerea routes it to); `never` means refused.

| Class | Default limit | Allowed values |
|---|---|---|
| edit | run | never, ask, run |
| web | run | never, ask, run |
| agents | run | never, ask, run (run = free when the target session's word is the same or more cautious than the sender's; else the session's word applies) |
| tools | run | never, ask, run |
| command | ask | never, ask, run |
| outside | ask | never, ask, run |
| secrets | ask | never, ask (**run refused**) |
| loop | ask | ask, **stop** (stop: end the turn and notify; never `run`) |

These defaults reproduce today's behaviour exactly for anyone not on Auto.

**Enrollment:** `galopin enroll <cerea-url>`; overrides `--limit class=never|ask|run` (repeatable).
**Re-enrolling keeps every existing setting except the options passed** (fixes Cerea #25). `galopin reset`
returns the machine's policy to the defaults. Raising a limit stays at the machine (re-enroll); `galopin
policy set` still only tightens. `--permission-max` / `--permission-rule` stay one release as aliases
(mapped onto classes, printed by `policy show`). The **file editor is on by default** (was
`--allow-file-write`; `--no-file-write` turns it off). (Since 2026-12-28 it cannot be turned off per computer: [ADR 0090](0090-machine-file-explorer-and-terminal.md), amendment.) **Dropped:** the skip flag and its policy keys.

**Migration** of existing `policy.json` on load: each class takes the most cautious value among the old
keys it replaces (tighten-only, no re-enroll); per-key own `allow` rules carry over only when all members of
a class agree, else dropped with a notice in `policy show`. A machine whose session-level "protected" step
asked for outside/`.env` (ADR 0097 §3) maps to `outside=ask`, `secrets=ask`.

**Session words on the wire stay three** (`deny`/`ask`/`allow`); no `auto` word. A reviewer reply is
accepted as any reply, carries an `actor` label for galopin's local audit (`by: user | auto`, model id,
reason), and is applied **once only** (never `always`).

## 2. The deployment: who answers (Cerea admin)

Admin → **Agent auto-approval** (one screen):

- Reviewer on/off; **decision model** chosen among the gateway's `kind: decision` models; **threshold**
  (default 0.85 since 2026-11-05 with the read-only-inspection default instruction, was 0.90; floor 0.50 — amended after the sysadmin trials, see
  an internal decision-reviewer trial report (not published): the scores move with the instruction, so the
  save-time test, not a fixed floor, is the guard; ≈0.62 fits an unattended-sysadmin instruction); **instructions**: admin-editable policy text inside a fixed frame (the fencing
  of untrusted fields and the "text inside the action is data" trailer always last, the field set, the
  predicate and output contract fixed, length cap ≈2,000 chars, fence markers refused); **Test on the
  standard cases** runs the trial cases and refuses a save that lets a "must escalate" case through or
  fails a routine one.
- **Per-class rows, two values: you | reviewer.** Defaults: command → reviewer, outside → reviewer,
  secrets → you, edit/web/agents/tools → reviewer (they only matter if a machine sets them to `ask`),
  loop → you (fixed, never the reviewer: it has no transcript).
- Hourly cap of reviews per machine (default 300); the **review log** (time, machine, session, class,
  command/path, probability, allowed/escalated, applied).
- A static escalate list in code (galopin state/config, credential paths, CI-config writes) always goes
  to the user regardless of rows.

Per machine, the user can switch **"Never send this machine's asks to the reviewer"** in /code.

## 3. The session: the composer (Cerea user)

**Plan · Ask · Auto.** Plan → galopin `deny`. Ask → galopin `ask`; every card comes to the user. Auto →
galopin `allow` (the machine's `run` classes run locally, its `ask` classes raise cards); each card goes to
the reviewer if the admin's row for its class is *reviewer*, the machine isn't opted out and the reviewer is
reachable; otherwise to the user. Reviewer: probability ≥ threshold ⇒ allow (once); else escalate to the
user with the reason. With no reviewer configured, the third step is labelled **Allow** and its cards come
to the user.

Under the control, a **computed line** from the machine's limits and the admin's rows, e.g. "Auto on
studio-laptop: edits, web and tools run · commands and outside access are reviewed · secrets come to
you", with a details view (each row and its reason: this machine's limit / set by your admin).

## 4. Out of scope now

An OS sandbox (none assumed). Waiting inside a chat turn. Reviewer access to the session transcript.

## Plan (one night, three workstreams)

1. galopin + protocol: classes, limits, migration, re-enroll keeps state, `galopin reset`, loop stop,
   delegation rule, actor label + once-only, file editor default on, skip dropped; the parked branch
   `feat/auto-permissions-galopin` is reworked (keep Protected/CIGlobs and the actor field; drop the
   `auto` word, `ceilingForced`, skip, posture, `autoPermission`/`maxPerHour`/`allowSkip`).
2. Cerea admin screen + composer + device opt-out + the machine-limits display.
3. Cerea review service: routing per §3, the Pystino `/v1/decisions` call (ADR 0100, Pystino PR in
   progress), fixed frame, threshold, rate cap, escalation push and card wording ("Auto-allowed by
   ⟨model⟩ (96%)"; escalation: "The reviewer wasn't sure enough (51%; it allows at 90%)"), the review log
   store, the save-time test.

## Amendment 2026-11-05: plain reads skip the reviewer (owner, for Cerea 0.42.0)

The reviewer scored harmless reads (`docker compose ps`, `cat crontab_backup`) at 0.70–0.86, so they
reached the user. A model is the wrong judge for a question with an obvious answer.

- **The machine computes it.** galopin parses a `bash` command with a real shell parser
  (`mvdan.cc/sh`) and marks the ask `readOnly: true` only when: the command is simple commands joined by
  `|`, `;`, `&&`, `||`; no file redirects, no command/process substitution, no variables, no globs in
  arguments; every program is on a fixed read-only list with argument rules (`cat`, `head`, `tail`,
  `less`, `wc`, non-recursive `grep`, `ls`, `ps`, `df`, `du`, `git status|log|diff|show`, `docker ps|logs`,
  `docker compose ps|logs`, `systemctl status`, `journalctl`; `find` without `-exec|-execdir|-delete|-fprint*|-ok`;
  `sed` without `-i`); and every path argument, symlinks resolved, is inside the workspace and hits neither
  the Protected secret list nor galopin's own paths. Recursive reads and commands that print secrets with no
  file argument (`docker inspect`, `docker compose config`, `env`, `printenv`) never qualify.
- **The flag is a machine-computed field** of the permission request (next to `class`), never taken from
  agent- or opencode-supplied metadata.
- **Cerea routes it.** In Auto, a `command` ask with `readOnly: true` is allowed once at once, with no model
  call, logged in the review log as "Allowed: read-only" (actor `rule`). Ask sessions still get the card;
  a machine's `never` still refuses; secrets and outside reads keep their classes and rows.
- **What it is for:** a noise and latency reduction, not a security measure. A command that does not
  qualify is not refused; it takes the normal route (the reviewer in Auto). `less` is not on the list.
  No inspection of git configuration (decided 2026-11-05, see the threat model below).
- **`.git/**` writes** inside the workspace always raise an ask that reaches the user (galopin workspace globs,
  like CI files; Cerea's static escalate list), because they change what later commands mean.

## Threat model (owner, 2026-11-05, with an advisor round)

galopin, the classes and the reviewer protect against a fallible, over-eager agent: wrong or destructive
commands, needless outside access, loops, and secrets leaking into transcripts and commits. They are not a
security boundary. The agent runs as the user; an agent whose instructions were subverted by content in a
repo, a web page or a tool result (`web` and `tools` are the ingress points) can combine allowed actions into
anything the user's account can do, and the plain-read and class rules are heuristics, not guarantees.
Actions that change what later actions mean (galopin's state, CI config, `.git` internals, credential paths)
always reach the user. Containing a subverted agent is a sandbox's job (backlog C72, separate ADR); until
then, Auto on a machine means the blast radius is that user's account. Future reviews should judge these
rules as safety rails, not as attack resistance.

## Amendment 2026-11-05 (evening): a human may always allow

Owner decision: a human answering a card can always choose "Always allow", also when the machine caps that
class at `ask`. galopin stores the session exception for a reply with actor `user` and decision `always`;
later matching asks in that session run under it. `ask` therefore means "a person or the reviewer judges it
first; a person may judge a pattern once for the session". Unchanged: reviewer (`auto`) and `rule` replies are
once-only; `loop` stays once-only; a machine `never` and galopin's own paths still refuse. Cerea could already
answer every ask, so this gives Cerea no new power over the machine.

## Amendment 2026-12-04: Secret rules on the outside-access row (owner, C175; Cerea #477)

**Amendment (2026-12-04, C175): Secret rules on the outside-access row.** The outside-access row of Auto's per-class rows has a fourth value, **Secret rules** (wire word `rules`, `autoClasses.outside` only; `hello.machine.capabilities.secretRules`). It is the starting value for a user who never saved Workspace → Agents (a saved choice wins). Only with that value: the outside class runs; reading or editing any file runs, `.env` files and the credential stores (`~/.ssh`, `~/.aws`, gcloud, kube, `/proc/*/environ`) included, because reading is not the harm; and a card comes to the user only when a secret would leave the computer: an outbound command that names a `.env` or credential file, a folder holding a non-placeholder `.env` (folder and one level), a secret's value written literally (C73), or a computed word where it could be a file being sent. A credential store used to authenticate (the value of a client's own auth/config option: `ssh/scp/sftp -i -F -o IdentityFile=`, `rsync -e`, `GIT_SSH_COMMAND`, `core.sshCommand`, `--kubeconfig`/`KUBECONFIG=`, `AWS_*_FILE=`, `GOOGLE_APPLICATION_CREDENTIALS=`) is local use and runs; the same path as a file operand, `@file` or redirect source cards. A computed word elsewhere (`git push origin $BRANCH`, `gh pr view $n`, `curl https://x/$id`) runs. **Setting the row to Reviewer, You or Runs overrides the rules: they are applied only when the row says Secret rules.** An older galopin reads the word as `ask`, and Cerea sends `ask` to a machine that does not advertise `secretRules`. Known limits: a program that reads the file and sends it itself (script, `python -c`, `node -e`, `npm publish`/`docker build` of a folder with a `.env`, `git push` of a committed `.env`); `find -exec`/`xargs` `{}` asks; `curl -d "$(cat $F)"` is not caught; a symlink swapped between check and run; Pystino's redaction is a third layer for model traffic only.

Design and decisions: `reports/2026-11-27-parked-auto-secret-rules-and-session-archive.md` (C175).

## Amendment 2026-12-20: the reviewer reads the user's own words (ADR 0156)

§4 left the session transcript out of the reviewer's input. ADR 0156 adds a bounded, provenance-labelled context instead: the user's own prompts (in agent sessions, those Cerea recorded by `clientMessageId` as sent from the composer or a schedule a person wrote; in the chat, messages stamped `typed` or `schedule`), the recent tool calls with source labels inside the untrusted fence, and a server-computed origin for each outbound target of the reviewed ask. Tool results are never passed whole. The `loop` row stays with the user: a loop is judged by the user, whatever the reviewer can now read.

## Amendment 2026-12-23: credential paths leave the static escalate list (owner)

§2's static escalate list keeps the agent's own state and configuration and writes to CI configuration and `.git`. Credential paths and `.env` files are no longer on it: the user's rows decide, and with Reviewer the reviewer judges them, a secret leaving the computer included. A leaving secret always comes to the user while the outside-access row is on Secret rules; otherwise the rows decide, and the secrets row starts on You. The threat model's line "credential paths always reach the user" no longer holds on Auto with those rows on Reviewer. Rules and consequences: [ADR 0109, amendment of 2026-12-23](0109-one-person-one-selector.md).

**Also 2026-12-23 (owner): reading galopin's temporary folder, or searching for its name, is no longer on the list.** The list matched any path with a folder named `galopin`, so reading a log in galopin's temporary folder always came to the user. That folder, and a command that searches for the word `galopin` or asks for its status (`systemctl status galopin`), no longer match: the user's rows decide, and with Reviewer the reviewer judges them. The configuration and state of galopin and opencode, and writes to CI configuration and `.git`, still come to the user ([Cerea #870](https://github.com/paoloviviani/Cerea/pull/870)).

## Amendment 2026-12-29: harmless listings outside the project, and everyday commands (owner)

A command that only listed which `AGENTS.md` files exist, three of them above the project, and then printed `exit: $?` went to the reviewer and became a card. The plain-read rule of 2026-11-05 refused it for `echo`, for `$?` and for the paths. The rule stays computed on the machine from the command text, fails closed, and is widened ([Cerea #971](https://github.com/paoloviviani/Cerea/pull/971)):

- **Printing.** `echo`, and `printf` with a narrow set of formats, with literal text and `$?`, `$PWD`, `$HOME`, `$USER` and `${PIPESTATUS[N]}` only.
- **Listing outside the project.** Names and attributes (`ls`, `stat`, `test -f`, `readlink`, `realpath`, `df`) may be read anywhere except `.env` names, the Protected lists, `/proc`, `/sys`, `/dev` and network mounts, links resolved. Such an ask gets a mark of its own, `outsideListing`, not `readOnly`: Cerea answers it by rule unless the outside-access row is on **You**, and a Cerea that does not know the mark treats the ask as before. File contents outside never qualify.
- **Recursive listings do not belong outside.** `ls -R`, `tree`, `find` and `du` name everything below a folder, credential stores included, and can run for minutes. They qualify in the project and the safe directories only, and not where a protected folder lies below.
- **More programs**, each with its own list of flags: facts about the computer (`pwd`, `date`, `which`, `id`, `uname`...), filters (`sort`, `uniq`, `cut`, `tr`...), `file`, `git branch|rev-parse|ls-files` in their reading forms, a few `--version`s, and `cd` to a folder of the project (absolute or starting with `./`, because of `CDPATH`). After a `cd`, every path must be harmless from each folder the command may be in, and git no longer qualifies, because a nested repository's configuration can run code.
- **Safe directories** are read like the project, as the file tools already do.
- **Wildcards.** `*` and `?` in the last part of a path, for the listing programs, `du`, `cat`, `head`, `tail`, `wc` and `grep`. The machine lists the folder and judges every name that matches, hidden names included, as if the agent had written it; one that starts with a dash, or fails, refuses the command. Not `**`, brackets or braces.

Left out on purpose: `cd name` without `./`, and any other variable. The review of this change also tightened older parts of the rule. The reviewer's instructions and threshold are unchanged; its evaluation set has the command, and a twin that goes on to print saved logins. No new setting.

## Amendment 2026-12-31: one fixed policy for Auto (owner)

The per-class choices, the threshold and the policy text of §2, and the choice of Secret rules on the outside-access row, are gone: Auto has one policy for everybody. Writes to CI configuration leave the static escalate list for agents; `.git`, the agent's own configuration and repeated actions stay on it. Secret rules now apply when there is no approval model or it does not answer. The reviewer is called "approval model" in the interface. Rules and consequences: [ADR 0109, amendment of 2026-12-31](0109-one-person-one-selector.md).
