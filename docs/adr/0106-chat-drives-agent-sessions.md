# ADR 0106: The chat drives coding-agent sessions; a project has a per-user agent profile

- Status: accepted (owner, 2026-11-04)
- Repos: Cerea (chat, /code). galopin unchanged.

## Context

A project keeps the knowledge of a matter (instructions, knowledge files, memory); a coding
agent on the user's machine can do work. Today the two do not meet: a chat cannot start, prompt
or read an agent session, so the knowledge cannot be put to work without the user copying text
between the chat and /code. The owner named this as a real pain (2026-11-04).

Most of the plumbing exists. The agent executor for scheduled actions
(`src/lib/server/code/scheduleAgentExecutor.ts`) already drives a session from the server, with no
browser: `session.create`, `session.setMode`/`setModel`, `session.setPermissionMode`,
`session.prompt`, over the same `MachineLink` the /code panel uses. Sessions already read and
message each other (`session_list`/`read`/`send`/`spawn`, ADR 0099). The chat already has tools that
act on the user's behalf through the approval card (ADR 0075), and turns that park and resume.

## Decision

### 1. Four chat tools (builtins)

| Tool | Does | Approval |
|---|---|---|
| `agent_sessions` | Lists the caller's paired machines, their workspaces and sessions, each with its state (`idle`, `working`, `needs-you`, `error`, `offline`), and the project's agent profile if any. | none (read) |
| `agent_start` | Creates a session on `{deviceId, workspaceId}` (defaults: the project profile), sets mode/model when given, sets the permission word, sends `prompt`. Returns at once with `{deviceId, workspaceId, sessionId, title}`. | the caller's approval policy (ADR 0075), like any acting tool |
| `agent_send` | Sends `prompt` to an existing session `{deviceId, sessionId}`. Refused while the session is working or waiting on the user (say so; the model can `agent_read` and retry later). | the caller's approval policy |
| `agent_read` | Returns the session's state, open questions/approvals, and its last answer; `full: true` returns the transcript, bounded (newest first, cut at a size limit, said so). | none (read) |

- **Not waiting is the default.** `agent_start`/`agent_send` return as soon as the prompt is
  accepted; the result is read later (`agent_read`), when the user asks or in a later turn. A
  waiting option may come later on the existing park/resume machinery; not in the first version.
- **Only the caller's own machines.** Every id is resolved against the caller's devices; any other
  id is refused as if it did not exist (the schedules rule). Offline machine: a clear refusal.
- **Untrusted output.** What `agent_read` returns is written by the agent from repository content
  and is untrusted input to the chat model: it carries the same untrusted marking as web fetch
  (`textGeneration/untrusted.ts`).
- **Fresh sign-in.** The tools operate machines, so they follow the /code freshness rule
  (`reauth_required` after 7 days): a stale sign-in gets a refusal telling the user to sign in
  again, never a silent failure.
- **Enabled when** /code is enabled for the deployment and the caller holds `code_agents`, and has
  at least one paired machine. Otherwise the tools are not offered.
- **Scheduled chat runs** follow the existing rule: a run on Ask refuses tools that need approval,
  so `agent_start`/`agent_send` run unattended only on an Allow schedule.
- **Audit.** Every start and send writes a /code audit row with the source conversation id.
- **Billing.** The machine pays with its own credential, as scheduled agent runs do.

### 2. Permission posture

- `agent_send` to an existing session **keeps that session's own permission word**; the chat never
  changes it.
- `agent_start` uses the **project agent profile's** permission word; without a profile (or outside
  a project) it is **Ask**. The machine's ceiling still caps it (galopin composes the ceiling last).
  Approvals of a running session surface in the Needs-you inbox, as for any session.

### 3. The project agent profile — per user, per project

Projects can be shared, and a machine is one user's. So the profile is **not** a field of the
project: it is stored per `(projectId, userId)` in a new collection `projectAgentProfiles`:

```ts
{ _id, projectId: ObjectId, userId: ObjectId,
  deviceId: string, workspaceId: string,
  permissionMode: "deny" | "ask" | "allow",
  modeId?: string, modelId?: string,
  labels: { device: string; workspace: string },   // for lists with no live machine
  updatedAt: Date }
```

- API: `GET | PUT | DELETE /api/v2/projects/[id]/agent-profile` (the caller's own profile; any user
  who can open the project may keep one; validated like a schedule target: own device, workspace
  exists on it).
- Registered in `userKeyedCollections.ts` (merge: reassign; erase: by owner) and erased with the
  project.
- A chat in the project gets the profile as the default target and the model is told in the
  prompt ("this project's default workspace is … on …").

### 4. The session card

`agent_start` and `agent_send` emit a message update so the conversation keeps a card that survives
a reload:

```ts
{ type: "agentSession", action: "started" | "prompted",
  deviceId: string, workspaceId: string, sessionId: string,
  title: string, labels: { device: string; workspace: string } }
```

The card shows the title and "machine › workspace", the live state (from the client's existing
/code device/session data), "needs you" when an approval or question is open, and **Open in /code**.
With a stale sign-in it shows the compact sign-in card (`CodeReauthCard compact`); offline, a
plain offline line.

## Not in the first version (follow-ups)

- Waiting for a session to finish inside the turn.
- Writing a session's final report back into the project's knowledge.
- A galopin tool that lets an agent search the project's knowledge itself.

## Consequences

- One new collection and API, four builtins, one message-update type, one card, a project settings
  section. No protocol change: galopin is untouched.
- The executor's session-starting code is shared between scheduled runs and `agent_start`, so the
  two cannot drift.

## Amendment 2026-12-12: the chat picks up when a session it started ends

Owner decision, 2026-12-12. This is not in Cerea 0.84.0; it goes in the next batch.

A session started from a chat with `agent_start`, or prompted with `agent_send`, wakes **that chat** when it **finishes or fails**. Cerea runs a chat turn with nobody typing. The turn reads the result with `agent_read` and carries on with the task.

- **How the turn runs.** It is the same turn as a scheduled chat's (`schedules/chatScheduleExecutor.ts`): the conversation route's pipeline, a push notification and an unread mark. It runs on the user's background sign-in grant (`schedules/grants.ts`). When the user has no grant yet, the first `agent_start` from a chat asks for it once.
- **Approvals.** The woken turn follows the chat's own setting, as any turn does. On manual approval, a tool that needs it is parked as a card, with a push notification, and resumes on the user's click. It is not refused.
- **"Needs approval" does not wake the chat.** The session's card reaches the chat with a push notification, as now. Once the user answers, the session goes on and wakes the chat when it finishes.
- **Which chat.** Only the chat that started or last prompted the session is woken.
- **Several sessions ending together** wake it once.
- **A turn already running** delays the wake until that turn ends.
- **At most 5 automatic wakes per chat per hour.** Past that, the chat gets the card and a push notification, but no turn.
  Raised to 20 per chat per hour, owner 2026-12-13.
- **What the woken turn's user message says.** It is a short header naming the session(s) and how each ended ("finished", "failed"), not the session's text. The session's output is untrusted (`untrusted.ts`) and is only read through `agent_read`.

## Amendment 2026-12-14: one set of defaults for every new session; no project agent profile

Owner decision, 2026-12-14.

- **Personal defaults** in Settings → Agents, under "New coding sessions":
  - **Begin in:** Plan / Ask / Auto / Allow, default Ask.
  - **Model:** a model from the user's catalogue, or "Computer's default" (the default).

  They apply to every new session: one started from the Agents panel (the new-session dialog preselects them, and they can still be changed per session), one started from a chat, and one started by a woken chat turn. Schedules keep their own explicit step and model; the schedule editor starts from the defaults. If a computer does not offer the default model, the session uses the computer's default and the start card says so.
- **The project agent profile is removed:** the per-project computer, workspace, mode, model and step, its settings UI, its API and the tool-preprompt line. The model chooses the computer and workspace from the conversation, using `agent_sessions`, and asks when it cannot tell. The model never chooses the step or overrides the model default.
- This supersedes the per-project default step (docs/code-panel.md) and the 2026-12-13 setting "Sessions started from a chat begin in", which becomes "New coding sessions → Begin in", with the stored value kept.

## Amendment 2026-12-23: the chat stops and deletes its sessions; a missing default model stops the start

Owner decision, 2026-12-23.

- **`agent_stop`** stops a session that this chat started or prompted, together with its subagents.
- **`agent_delete`** deletes, for good, a session that this chat started. There is no approval card. Work still running is stopped first. It is refused when another chat has prompted the session. Files on the computer stay.
- **When a computer does not offer the user's default model**, `agent_start` starts nothing, and the chat asks the user which model to use. This replaces "the session uses the computer's default and the start card says so" in the amendment of 2026-12-14, for sessions started from a chat.
- **The step names the agent.** When `agent_start` gives no mode, a session on Plan runs the engine's plan agent and a session on any other step runs its build agent. The chat can name another agent only on a computer running opencode, and only one that the computer offers ([Cerea #854](https://github.com/paoloviviani/Cerea/pull/854)).
- **Archive deletes.** galopin runs the same handler for archive and delete, so the Agents panel now says that archiving deletes the session. A real archive would need a change in galopin and is not planned.

Known limits:

- Only the tool's instructions make "the user asked" a condition of `agent_delete`. The limits that the code enforces are which sessions it can reach and, since Cerea #878, that the user sent the turn (see below).
- Since Cerea PR [873](https://github.com/paoloviviani/Cerea/pull/873) (2026-12-24) the instructions also say that sessions are not the chat's helpers, and not to delete one when the user's words could mean something else, but to use `helpers` or, without that tool, to ask in one line first. When the user clearly means the chat's sessions, it still does not ask which.
- Owner, 2026-12-24: `agent_delete` refuses in a scheduled run and in a turn the chat starts by itself, also when that turn continues after an approval ([Cerea #878](https://github.com/paoloviviani/Cerea/pull/878)). Not covered: once the user answers, on the web page, a question that a connector or the assistant asks in such a turn, it counts as the user's.
- "Deleted" is said only when the engine confirmed it. An engine that refuses or cannot delete leaves the session in place, and the chat says so. With a galopin older than this change, a delete on an engine other than opencode is reported as not confirmed, and a session in an archived workspace can be taken as already gone.
- On an engine that cannot list its sessions, a session that galopin no longer tracks after a restart cannot be deleted from Cerea.

## Amendment 2026-12-25: a computer may be named by its name

Owner decision, 2026-12-25 ([Cerea #910](https://github.com/paoloviviani/Cerea/pull/910), released in 0.101.0).

- The tools take a computer's name or its id. A wrong one is answered with the user's own computers. An id is never corrected, and a name that several computers share is refused with their ids.
- The approval gate settles the computer before it asks, and the card's details show its name. A later rename, or another computer coming online, does not move an approved call. This also covers a start that names no computer because only one is online.
- A computer that does not exist, was removed or only offers connectors is refused without a card.

## Amendment 2026-12-25: work left in the background counts

Owner decision, 2026-12-25 ([Cerea #909](https://github.com/paoloviviani/Cerea/pull/909), released in 0.101.0).

- **A session is at work while its subagents or its background commands run**, in every list, card and mark that shows its state; the open session itself says it in a line under its title. The chat that started it is woken only when they are done, and so are the "finished" notification and the end of a scheduled run.
- **A command started as `persistent`** (opencode's word for one meant to outlive the task, such as a server) does not hold the session. The chat is woken when the turn ends, and the header says how many commands still run. An ordinary command older than 6 hours is treated the same way.
- **`agent_stop` also ends the commands the session waits for**, not the persistent ones. The Stop button in the session view ends the turn only.
- **`agent_send` to a session whose own command runs is allowed**: it is idle and takes a prompt.
- **After a lost connection** the computer's session list, not the events, says what is at work. While the computer is offline, no end is told. If no complete list comes, a waiting end is told after 5 to 10 minutes connected.
- This needs opencode 2.6.0 with `experimental.subagent_join`, which galopin turns on. No engine's system prompt is changed, and there is no setting.

Known limits:

- When a computer cannot list one of its folders and reconnects while the session is at work, that session's end can be told early, or not at all.
- goose reports no background commands. Vibe can start background processes but does not report them to galopin, so its session shows finished when the turn ends.
- A session deleted in galopin or opencode, not through Cerea, while its end was waiting can still be told as finished once.

## Amendment 2026-12-26: the sidebar follows the chat that started a session

- A session's record keeps two chats: the one that **started** it, and the one that started or **last
  prompted** it. A later prompt from another chat changes only the second.
- The sidebar files a session under the chat that started it, and only that chat's row shows "Needs
  you" or "Working" for it. A session that a chat only sent a message to has a row of its own. The
  public API's `GET /agents/conversations` follows the same rule.
- **Pick-up** (owner decision, same day). The last chat to prompt a session is still the one woken. If
  it started the session, it is woken at every end; if it only sent a message, once for each message.
  Later ends give the ordinary notification.

## Amendment 2026-12-26: a chat owns the sessions it started

Owner decision, 2026-12-26 ([Cerea #922](https://github.com/paoloviviani/Cerea/pull/922), released in Cerea 0.102.0).

A session that a chat started belongs to that chat, like its helpers. It stays a full session, on any
engine, that the user can open and steer; writing in it does not change who owns it. What an owned
session itself started on the same computer belongs to the chat too. A session the chat only sent a
message to is never touched.

- **Deleting the chat deletes its sessions**, also when several chats, a project with its chats or all
  chats are deleted. The dialog lists them, with one checkbox for all of them, "Keep these sessions",
  not ticked. If the list could not be read, it starts ticked. Files on the computer stay.
- **The server deletes them, from a queue.** A computer that is offline has it done when it is back.
  Until then the sessions are hidden. A failed delete is retried for 24 hours of connected time; then,
  or at once if the engine cannot delete, the session is left on the computer and shows again.
- **A session another chat also uses goes too**, and the dialog says so. `agent_delete`, which asks
  nobody, still refuses it. The sessions that a deleted one had started stay the chat's.
- **Archiving the chat puts its sessions away** in Cerea's lists and unarchiving brings them back. The
  computer is told nothing, because its archive deletes. A session that works or needs the user stays
  visible.
- **"Keep as its own session"** takes one out of its chat for good.
- **The link lasts as long as the chat.** It used to expire 30 days after the last prompt; a migration
  writes the expired ones again from the chats' own cards.
- **Public API:** a delete takes `agents=delete` or `agents=keep`. Without it the sessions are kept,
  because an app that does not know the parameter has not told its user.

Known limits:

- goose gives a deleted session's id out again. A session made under that id outside Cerea can be
  listed as the chat's. After a delete was asked, a goose session that went on working while its
  computer was away can be taken for a new one and kept.
- On goose and Vibe, after galopin restarts, the sessions that a session started are no longer known
  as such, and stay.
- opencode deletes a session's subagents with it (tried on 2.6.0). Vibe and goose: not tried.
- An older release started on the same database expires links after 30 days again.

## Amendment 2026-12-29: the chat hears of an end in about 2 seconds

Owner decision, 2026-12-29 ([Cerea #972](https://github.com/paoloviviani/Cerea/pull/972)). The chat used to be
woken 20 to 30 seconds after a session ended: a fixed 20-second pause, then up to 10 seconds until the
queue was looked at. While the chat was replying, it was looked at again every 15 seconds.

- **2 seconds after the end** when no other session or background task that the chat will be told of is at
  work. The computer is asked again before the turn runs, so a session that starts again at once is dropped.
- **20 seconds while others work**, so that ends close together still make one turn. The last one to end
  brings the turn forward to 2 seconds after it. A session that waits for the user does not count as at
  work. The limit of 60 seconds after the first end stays.
- **The turn starts when it is due, and as soon as the chat's reply ends**, after any message the user has
  waiting. After a Stop, or when the reply only waits for the user, it is looked at every 15 seconds.
- **The 10-second look at the queue stays** for a restart. The limit of 20 turns per chat per hour stays, and
  there is no new setting.

Measured with a simulated computer, from the end of the session to the start of the chat's turn (10 ends):
26.0 seconds on average before, 2.0 after.

Known limits:

- Which sessions are at work is known in the server process that holds the computer's connection. A
  background task that ends in another process is grouped less.
- A session whose last background command ended during its turn, with no further report, is still told
  10 seconds later.

## Amendment 2026-12-29: a chat uses the computer's default profile

Owner decision, 2026-12-29 ([Cerea #973](https://github.com/paoloviviani/Cerea/pull/973)). The default delegate
profile of a computer applied only when an agent there handed work to another session. Now it also applies
to a session a chat starts.

- **The model is, in order:** the one named in the call, only when the user asked for one; the computer's
  default profile; "New coding sessions → Model"; the computer's own default. This adds a step to the
  amendment of 2026-12-14. New sessions from the Computers page and schedules are unchanged.
- **The profile may name a model of the user's own provider,** if the computer may use it.
- **A profile's model that the computer does not offer starts nothing,** and the chat asks which to use, as
  for the user's default model (amendment of 2026-12-23). When the
  profiles cannot be read, nothing starts either, and the chat says so.
- **A session a chat starts gets no prompt on another model than the one chosen.** Vibe and goose set the model after the
  session is created, and galopin only logged a failure. Cerea now asks again, and sends no prompt when the
  engine refuses.
- There is no new setting. A computer without profiles, or with a galopin older than them, behaves as before.

Known limits:

- A session that did not take its model stays on the computer, empty.
- Schedules got the same check for new sessions in [Cerea #979](https://github.com/paoloviviani/Cerea/pull/979).
- A session reused after a restart keeps its model (tried with a real Vibe and goose). On Vibe, its model
  and mode could not be set after galopin restarted until somebody opened the session; galopin opens it first
  since [Cerea #984](https://github.com/paoloviviani/Cerea/pull/984) and
  [#986](https://github.com/paoloviviani/Cerea/pull/986).
