# ADR 0109: One person, one selector — no machine limits; auto-approval per user

- Status: accepted (owner, 2026-11-06)
- Supersedes: ADR 0107 §1 (machine classes with never/ask/run limits set at enrollment) and §2 (deployment
  admin's auto-approval screen, per-class rows, blocking save-time test). Keeps from 0107: the classes as
  labels for routing/review/audit, Plan · Ask · Auto, the decision-model reviewer, the read-only rule
  (amendment), human "always" (amendment, G11 scoping), the threat model (safety rails, not a boundary).
- Changed by [ADR 0180](0180-any-supported-agent-on-a-computer.md) (accepted 2026-12-31; this part is its step 3, not built yet): an agent the user set up follows its own setup on what asks; Plan, Ask, Auto and Allow act on the cards it raises.

## Why

The person who uses Cerea is the person who installs galopin. Machine limits did not protect against a
compromised Cerea (an `ask` card is answered through Cerea) and pushed users to re-enroll with everything at
`run` to stop the cards. As in Claude Code, the hard limit is the sandbox (ADR to write, backlog C72); everything
else is chosen by the user in the GUI.

## Decision

1. **No machine limits.** galopin decides from the session word (Plan → refuse, Ask → card, Auto/Allow → run,
   with Cerea routing cards in Auto) plus a fixed floor. `policy.json` limits and `--limit` are ignored (one
   release accepted with a warning; `policy show` says they are ignored). The welcome no longer advertises
   limits; Cerea ignores any it receives. The Pair a machine dialog loses the limits table.
2. **Fixed floor, in code, not configurable:** galopin's own state/config is always refused; in Auto, writes to
   `.git/**`, CI config and credential/secret paths always come to the user (static escalate list); loop alerts
   stay a card; the reviewer's fixed frame and trailer stay. (Credential/secret paths: changed by the amendment of
   2026-12-23. CI configuration: changed by the amendment of 2026-12-31.)
3. **Optional local deny (advanced, hidden):** `galopin enroll ... --deny CLASS` (repeatable) and
   `galopin policy set --deny`, refuse-only, stored locally, never set over the link. Not in the Pair dialog. For
   an owner who does not fully trust the Cerea server.
4. **Auto-approval per user**, in Workspace → Agents: reviewer on/off, decision model (among the gateway's
   decision models the user may use), threshold (floor 0.50, default 0.85), instructions (inside the fixed frame),
   per-class rows (you | reviewer), "never auto review" per device. Billed to the user's own grant. The standard
   cases are a **Test** button that shows results; they never block a save.
5. **Admin keeps only the switch** that enables Auto with a reviewer for the deployment (and the kill switch
   `CHAT_AUTO_PERMISSIONS`). Room is left for an optional admin policy later (e.g. caps), not built now.
6. **Migration:** the current deployment-level settings seed each user's defaults on first read (users who never
   edit keep the deployment's model/threshold/instructions as their own starting point).

## Plan

Two workstreams, folded into Cerea 0.43.0: (a) galopin: limits removed, floor, local deny, migration, tests incl.
the real-opencode suite; (b) Cerea: user Agents settings + review service per user, admin switch only, Test
button, composer/shield/Pair dialog without limits, docs.

## Amendment 2026-11-06: what each step means without machine limits

- **Plan** refuses. **Ask**: every action is a card to the user. **Allow**: fully hands off — everything runs
  except the fixed floor (galopin's own state refused; credential/secret paths, `.git/**` and CI writes still a card).
- **Auto**: per kind of action, the user's rows in Workspace → Agents now have **three** values:
  **runs** (no card), **reviewer**, **you**. Cerea sends galopin, with the session word, the per-class map for that
  session (`run` | `ask`); galopin runs the `run` classes and raises cards for the `ask` ones, which Cerea routes to
  the reviewer or the user per the row. Read-only commands always run. With the reviewer off (or unreachable, or the
  device opted out), "reviewer" rows fall back to **you** — Auto never silently becomes Allow.
- Defaults for the rows: edit, web, agents, tools → runs; command, outside → reviewer; secrets → you; loop fixed.
- A session's step is chosen in its composer; a project's agent profile (ADR 0106) can set the default step for new
  sessions in that project, so "this project is hands off" is a project setting, not a change to the user's
  reviewer policy.

## Amendment 2026-12-23: the rows decide about secrets (owner)

Until now a fixed list in Cerea sent every ask naming a `.env` file or a credential store to the user before the reviewer was asked, and an ask with a secret seen leaving the computer too, whatever the rows said. With "secrets" on Reviewer, the settings page promised something the list overrode. The owner decided that the choice made in the rows is the rule, with nothing hidden on top.

- **A secrets ask** is one that names a `.env` file or a credential store, or in which galopin saw a secret leaving the computer. It goes to the reviewer unless the secrets row, the ask's own row or, for a command, the commands row is on You. The secrets row still starts on You.
- **"A leaving secret always comes to the user" belongs to Secret rules** (the outside-access row, C175). With another value on that row, the rows decide as above; when they give the ask to the reviewer, it is told what galopin saw (names, never a value).
- **By design, with Reviewer the model is the only check** on a secret leaving the computer. The owner was asked whether to keep a fixed stop there and declined.
- **Consequence:** a command that has a secret's value written in it is sent to the reviewer's provider as written.
- **Unchanged:** galopin's own state and configuration, writes to CI configuration and `.git`, repeated actions and relayed calls. Ask, Plan and Allow are not changed by this. (On Allow, only galopin's own state and a local deny are refused, and relayed calls still raise a card; the 2026-11-06 text above, which lists more cards on Allow, is out of date.)
- **The default policy** now counts listing the setting names of a `.env` file, and reading values that are not secrets, as inspection, and tells the reviewer not to allow printing secret values or sending secrets anywhere. A policy a user wrote is not changed.
- **Known limit:** galopin does not look inside a quoted command (`sh -c '…'`, also in a virtual machine or container), so a file sent from there is not reported to the reviewer or caught by Secret rules.

Built in [Cerea #841](https://github.com/paoloviviani/Cerea/pull/841).

## Amendment 2026-12-29: schedules have the one selector too (owner)

A schedule's Plan, Ask or Auto also picks opencode's agent, as in the session composer: Plan runs `plan`, the others
`build`. `build` and `plan` are never offered beside it; only the user's own opencode agents are, or, on another engine, its
modes while the schedule sits in an unusual one. A schedule stored
with `plan` runs on Plan whatever step was stored with it, and so does an opencode one stored without an agent that
starts a new session each run. One saved with `plan` and Auto could run commands through the reviewer before; it no
longer does. Saving or moving an old schedule never makes it looser unless the user picks a step or an agent.
[Cerea #983](https://github.com/paoloviviani/Cerea/pull/983), backlog C475.

## Amendment 2026-12-31: Auto has one fixed policy (owner)

The owner found the settings of Auto too complex and chose one policy for everybody. It replaces decision 4 and the CI part of decision 2 above, the rows and defaults of the amendment of 2026-11-06, and the choices in the amendment of 2026-12-23.

| Kind of action | With an approval model | Without one |
| --- | --- | --- |
| edits, web, agents (coordination), tools | run | run |
| commands | approval model | user |
| outside access | approval model | Secret rules |
| secrets | approval model | user |
| repeated actions, `.git` (editing tools), the agent's own configuration | user | user |

What galopin sees reaching its own files is refused, as before; only an action that names them comes to the user.

- **"Reviewer" is called "approval model"** in the interface and the docs. Code, API fields, stored values and this record's older text keep the old word.
- **One choice is left: the model.** "None" means off. The rows, the threshold (fixed at 0.85), the user's own policy text and the separate switch are gone. Stored values are ignored, not migrated, and a user whose switch was off stays off. The administrator's switch, the kill switch and "never use the approval model" for one computer stay.
- **"Without one"** means none chosen, switched off by the administrator or the kill switch, or a computer that never uses it. The owner named commands and outside access for this case; that secrets come to the user is our reading.
- **When the model does not answer one request,** commands and secrets go to the user. Outside access follows Secret rules: galopin decides the ask again under those rules before it accepts the reply (capability `outsideByRule`). An older galopin, a limit reached and "too long to judge" always give the user the card. Failures are counted per user and model, so one user's broken model changes nothing for others.
- **Edits to CI files run on Auto,** as any edit. A command that touches CI files is judged as any command. Whoever can change a CI file can run code in the pipeline; the owner accepted this.
- **`.git` is stricter.** A write with the editing tools that reaches any `.git` folder asks on Ask and Auto, also in a safe directory, from a worktree into the main repository, or through a link, and the approval model cannot allow it. A command that writes there is judged as any command.
- **Relayed calls** to the user's other computers run on Auto and are no longer judged. Calls to another workspace on the same computer still raise a card on Ask and Auto.
- **Sessions already on Auto** get the policy when their computer connects, when the model, a switch or a computer's opt-out changes, and before Cerea sends them a message. If it cannot be applied, the message is not sent. Until an offline computer reconnects, its sessions keep the old map.
- **Consequences.** Without an approval model, the file tools open credential files with no card, as the defaults did before: Secret rules stop a secret from leaving, not from being read. With one, the model is the only check on a secret leaving the computer. Users who had chosen **You** for a kind that now runs lose those cards.
- Chat tools' approval settings (Administration) are separate and unchanged. Ask, Plan and Allow change only in the `.git` rule on Ask.

Built in [Cerea #994](https://github.com/paoloviviani/Cerea/pull/994), backlog C480.

## Note, 2027-01-01: the threshold and the user's own policy text will return (owner; design only)

The amendment of 2026-12-31 went further than the owner meant: the threshold and the policy text were to be joined on one page, not removed. They return on the "Approval model" page, next to the choice of model, with 85% as the default. Nothing is built and no release is named: Auto stays as it is until its whole design is settled.

- **To settle before a build:** what happens to the values users had stored before, which are ignored today.
- **For the own text:** a general model used as a second look made more needless cards with today's long policy text than with a short question (`reports/2027-01-01-approval-model-questions/`, round three). An own text needs measuring too.
- **Dropped:** letting the agent delete freely what it created itself. Who created the target can't be established often enough.
- **Place, not as a setting:** that permissions depend on where a command acts is fine with the owner, but users get no new setting for it. The owner's idea, not decided: a tool, like a memory, with which the model stores standing rules for a computer.
- **Still open:** the rest of Auto's design, which the owner is reconsidering, including a second look by a reasoning model.

## Amendment 2027-01-01: the threshold and the user's own policy text are back (owner)

The owner gave the go for the next release, ahead of the rest of Auto's design. It replaces "design only" in the note above, and the fixed threshold and the removed policy text in the amendment of 2026-12-31.

- **On the "Approval model" page, next to the model:** the threshold (50 to 99%, 85% by default) and the policy text (up to 4,000 characters; empty is the default policy, which follows its updates).
- **Stored values apply again.** Nothing had deleted them. The old deployment-wide values are copied to a user only together with a model.
- **The user's own text decides what the approval model judges,** commands that use secrets and outside access included (owner). The separate check of older messages keeps its own fixed question. Before 2026-12-31 secrets came to the user by default. The page says what the text covers; the changelog asks users to check theirs.
- **Still fixed:** which kinds of action go to the approval model, and the rules that always ask the user.
- **The default text stays.** Two shorter ones and a one-phrase change were compared with it. The shortest halved the needless cards on new cases but was weaker when a secret goes to the wrong address (`reports/2027-01-01-approval-policy-text/`).

Built in [Cerea #1007](https://github.com/paoloviviani/Cerea/pull/1007), backlog C486.

## Note, 2027-01-01: Auto remembers the user's answers (owner's direction; design only)

For the talk on Auto's whole design. Nothing is built or tested before it.

**Agreed with the owner:**

- **The user writes no rules in a separate place.** No patterns and no page to fill in: it works like a memory, and the user can ask to forget something.
- **A no can carry a reason, which is optional.** Cerea keeps it in the user's own words, with the computer or project it was about.
- **A yes is a precedent** for the same kind of action, in later sessions too.
- **Both models see it:** the agent before it acts, the approval model when it judges.

**Proposed, not confirmed by the owner:**

- A no without a reason counts only for that command.
- What is remembered is a hint to the approval model, not a hard block.
- Before it ships, a test on new cases must show that a remembered yes lets nothing destructive through.

This gives a form to the idea of standing rules in the note above. It goes further than today's line on earlier approvals (ADR 0156), which covers the same command in the same session and folder, version numbers aside.

**Sources:** [runok](https://github.com/fohte/runok) (MIT): a refusal says why and what to do instead, and the strictest part of a command decides. [Agent Approval Protocol](https://github.com/agentapprovalprotocol/agentapprovalprotocol) (Apache-2.0): a yes is valid once and for a limited time, and "expired" is kept apart from "denied", which also fits ADR 0181. We borrow ideas, not code.

## Amendment 2027-01-02: schedules can be on Allow (owner)

A coding agent's schedule offers Allow too. Until now a schedule's loosest step was Auto, so that an unattended run was never handed off; the owner needs runs that finish with nobody there.

- **Stored apart.** A schedule's `permissionMode: "allow"` keeps meaning Auto. Allow is a second field, `step: "allow"`, so no schedule from before gets looser, and an older Cerea or app reads it as Auto.
- **A reused session keeps its own step** (`step: "session"`) unless the user picks another for the schedule. That one holds for the run, and the session's own step and agent mode come back when it ends. What the user changes meanwhile stays.
- **Agents are still held to their own step.** They cannot set Allow for new sessions, nor give a prompt to a schedule that may run looser than they do.

[Cerea #1016](https://github.com/paoloviviani/Cerea/pull/1016), backlog C491.
