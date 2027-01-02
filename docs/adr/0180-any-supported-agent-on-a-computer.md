# ADR 0180: Any supported coding agent on a paired computer, found by galopin

- **Status:** Accepted (owner, 2026-12-31). Steps 1 to 3 are released in Cerea 0.109.0 (2027-01-01; PRs 999, 1000 and 1005); step 4 (Claude Code) is merged for the next release (2027-01-02, Cerea PR 1015, with corrections from the release test in PRs 1021 and 1022).
- **Backlog:** C478 (this work), C314 (engine manifests). C476 and C477 are separate and not decided here.
- **Changes:** ADR 0158 (who may keep an agent's own providers), ADR 0109 (whose approval rules apply), ADR 0110 (a computer runs one engine), ADR 0090 and ADR 0152 (where the built-in secret list applies, and terminals as a choice), and the C314 decisions of 2026-12-18 (pinned binaries only; no engine without gateway wiring; no engine without an always-ask mode).
- **Based on:** Cerea `5a14ffb0d` read, not run; the current documentation of the agents; and `claude-agent-acp` 0.120.1 and `codex-acp` 2.18.0 started with a clean home and no account, up to an open session. No real turn was run on either.

## Context

A computer runs one engine, chosen when it is paired. Changing it means pairing again. Only opencode is the user's own install; goose and Vibe are copies that galopin pins, and a user's own copies are ignored unless an environment variable names them. The owner's request: "I need galopin to see and talk to any agent in the list of supported ones on an enrolled machine", with engines discovered dynamically and sessions using "whatever model is configured in the engine".

The Pair dialog also asks too much. It offers fourteen options, several of which nobody has a reason to change.

## Decision

Points marked (ours) are implementation choices, not the owner's words.

### Agents

1. **Four supported agents:** opencode, Claude Code, Mistral Vibe and goose. Each is tested before it is offered. Other agents are not offered. Codex was on the list and is left out for now, because nobody here can test it on a real ChatGPT plan (owner, 2026-12-31).
2. **galopin finds them.** It looks for the installed agents, and Cerea lists what was found. A computer can offer several. One is the default for chats and schedules; a chat, a profile or the user can name another.
3. **A new session starts on the model configured in the agent,** unless the user or a profile chooses another. While models are forced to Pystino, that holds only if the configured model is one of Pystino's; otherwise the session starts on the computer's default Pystino model. A profile names an agent and a model.
   - The lists are read again without a restart (owner, 2027-01-01; C487, which names the exceptions): from "Refresh models" in an agent's menu, and when a session's model menu opens and the list is over a minute old. opencode watches its configuration; Vibe and goose read theirs when a model is set. On the user's own goose or Vibe setup only a session tells the models, so galopin opens one in each folder with a known list, reads it and deletes it, and only when the user asks. On the user's own opencode setup the gateway's address stays pinned over a project's configuration.
4. **The user's own install is used and never updated by galopin.** A version newer than the tested one gives a warning. One too old to work is refused. galopin installs its own copy only when asked to at pairing. (ours)
5. **Claude Code is installed by the user,** not by the pairing command. Users sign in to it themselves, with Claude Code itself. Cerea and galopin offer no Claude sign-in anywhere: no button, and no command run for the user. If Claude Code is not signed in, Cerea says so when a message is sent (owner, 2027-01-01).
    - **On Cerea's settings it runs on Pystino's models.** galopin sets that connection up, no Claude sign-in is needed, and such a session never falls back to a plan the user is signed in to.
    - **On the user's own setup it may use their Claude subscription,** once the administrator's switch (6) is on and the computer does not force Pystino models. The user is responsible for the terms of their plan. Anthropic's documentation does not allow products, including agents built on its Agent SDK, to offer its sign-in or plan limits without prior approval. Anthropic may disallow this use; we do not claim that it is allowed. If it is disallowed, it goes (owner, 2027-01-01).
    - **How it is driven.** Over ACP, through the adapter `claude-agent-acp`, which is built on Anthropic's Claude Agent SDK. The adapter starts the user's own Claude Code, not a copy. galopin installs the adapter, checked by hash and without the Claude Code that it can bring along, when it finds a Claude Code on the computer, and a Node of its own where the computer has none that is new enough (ours).

### Models: "Force Pystino models"

6. **The administrator decides for the deployment** whether users may turn "Force Pystino models" off. The switch is off by default, and until it is on, agents use only Pystino's models. This includes the own providers that ADR 0158 allows today, which will need the switch from step 3. Cerea enforces it by not offering or accepting other models, and tells galopin, which can only be made stricter over the link, never looser (ours). What happens to open sessions when the switch is turned off again is under "Settled for step 3".
7. **With Force off, usage may go to the user's own account.** Pystino then applies no quotas or privacy rules to it and does not count it. The owner accepts this, for personal and family use.

### Approvals

8. **Who set the agent up decides whose rules apply.**
   - **Set up by Cerea** (installed and configured at pairing): as today. galopin makes the agent ask, and Plan, Ask, Auto and Allow decide.
   - **The user's own setup:** that setup decides what raises a card. galopin does not make it stricter. It acts only on the cards raised, with the same Plan, Ask, Auto and Allow.
   Whatever the setup, some things stay (ours): the gateway pin while models are forced, options turned off on the computer, the user's local `--deny`, and the refusal of galopin's own files. The last two act on what the agent asks about, so an agent that does not ask can get past them. The pin does not depend on asking and has to be kept apart from the rules that make opencode ask, since one plugin does both today.
9. **This is recorded per agent, and nothing changes side by itself** (ours). On a computer paired before step 3, the engine it runs counts as set up by Cerea: most run the user's own opencode under galopin's stricter rules, and treating that as the user's own setup would loosen it without anyone choosing it. From step 3, galopin records a choice for each agent. An agent first found while models are not forced counts as the user's own; one that already ran under Cerea's settings stays there until the user changes it on the Computers page. While models are forced, every agent runs on Cerea's settings whatever the record says, because Cerea then has to configure it, and the record applies again when they are not. Moving an agent from one side to the other is an explicit choice that says what changes.
10. **Plan is the exception** (ours). galopin refuses only what is asked, so on an agent that asks little, Plan alone would not prevent changes. For a Plan session galopin puts the agent in its own read-only or asking mode. Where that cannot be guaranteed for an agent, Plan is not offered there. That is the case for goose 1.63.0 and Vibe 3.2.9 on the user's own setup: a command the user once allowed for good runs there without asking, in every mode. It is also the case for Claude Code on the user's own setup, whose hooks and rules can approve a call. A session, schedule or profile already set to Plan is then refused with an explanation, and never runs with more rights. Each agent needs a test showing that a Plan session cannot edit a file or run a command that changes one.
11. **In a session started from Cerea, galopin's own tools always follow Plan, Ask, Auto and Allow** (as today)**:** connectors, starting and writing to sessions, schedules, other computers. galopin checks these itself, whatever the agent's setup.

### The delegation skill and Cerea's tools

12. **Every session started from Cerea has galopin's tools, and the skill that explains them where the agent can take it,** unless agent tools are off on that computer. The skill explains how to brief and use another session. Today only opencode gets it. Agents Cerea sets up get it automatically. An agent on the user's own setup gets galopin's tools when Cerea starts the session, without a change to its files. It gets the skill too if it can take one for a single session; otherwise the tools' descriptions have to be enough.
    - **An agent started in a terminal is offered "Cerea's tools" instead** (owner, 2027-01-01; this replaces the button that offered the skill). A button on the Computers page adds galopin's MCP server to that agent's own settings. Details (ours): only after the user presses it, it can be removed there, an entry of the same name that is not ours is never overwritten, and the entry starts a galopin command and holds no secret.
    - In a terminal the tools are mainly the user's connectors. The agent's own rules decide about these calls: there is no card and no Auto there. Which Cerea connectors are offered follows the existing switch for apps on the user's computers. There is no delegation there (ours; the owner thought it possibly not needed), and no artifacts: `show_user` answers that it needs a session started in Cerea ("terminal is terminal").
    - Inside a session started from Cerea the installed server is left out. Otherwise the agent would see the tools twice, and a call through that server would not follow Plan, Ask, Auto and Allow. A test for each agent shows it.
    - Agents rarely open skills: 3 of 40 runs in the test of 2026-12-25. What an agent must know therefore stays in the tools' own descriptions. No agent's system prompt is changed.

### Pairing

13. **Fewer options.** The dialog becomes:

| Today | Becomes |
|---|---|
| Use a project's own opencode setup | Always on, no option (see 14) |
| Install opencode, and the engine selector | "Install and configure": opencode, Mistral Vibe, goose, or nothing |
| Bill to my default group | "Bill to group", under Advanced: a selector with the default group chosen; hidden for a user with one group |
| Slash commands that run shell | Always on, no option |
| Terminals, and how many | Always on, at most 8, no option |
| No agent tools | Agent tools always on, no option |
| Background subagents | Always on, no option |
| Keep the agent's own providers | "Force Pystino models", on by default |
| Vibe's web search | Off while models are forced, as today; otherwise follows the session's web rule, no option |
| Drop the built-in secret list | Removed, see 15 |
| Workspace folders, Hide files | Unchanged |

14. **An upgrade turns nothing on that a user turned off.** Terminals, shell in slash commands, agent tools, background subagents and Vibe's web search stay off where they are off, and a lower number of terminals stays, until the computer is paired again. Pairing again turns them on and says so. The `enroll` flags that turned them off stop with an explanation instead of being ignored (ours), because ignoring one would open what its author wanted closed. `galopin policy set` can still turn them off on the computer itself. A project's own setup is different: it loads after the upgrade, and the release notes must say so. The one exception is a computer that keeps opencode's own providers, where nothing limits which server a project's setup can name. There it loads only after pairing again (ours). For a Vibe that Cerea set up, a project gives its instructions files and not its `.vibe` folder, as today, because that folder can change what asks. A user's own Vibe loads it as Vibe does. For the same reason a project's hooks do not run in a Claude Code on Cerea's settings: one of them can approve a call before galopin has answered. On the user's own setup they run (ours). The rule covers Docker computers and cloud environments too.
15. **Nothing is hidden from the user, and secret files do not go to a model by themselves.** galopin has a list of private keys and credential files, and a second one with `.env` files.
    - Neither applies any more where the user looks: the file browser, the change review, copies the user makes between computers, and files an agent shows. This ends the rule of ADR 0152 that such files are never moved, for transfers the user starts.
    - Both always apply, with no option, to files included by a slash command and files an agent sends to be read or transcribed. Folders shared with chats keep the first list, as today.
    - If a file that an agent shows could also reach a model, or be copied to the server, without the user asking, secret files do not take that second path.
    - "Hide files" applies everywhere, as today. galopin's own sign-in files are never shown.

### Sessions

16. **Cerea lists every session of the folders added as workspaces,** also those started in a terminal (owner, 2027-01-01). There is no import. Each agent therefore uses the user's own session store, and a session started in Cerea also shows in the agent's own list. This replaces the separate stores galopin kept (Vibe's always, and those of agents that step 2 merely found); their sessions are carried over, and a store stays in use where that fails (ours).
    - opencode keeps the user's saved approvals in the same database. galopin never deletes them there. On Cerea's settings they do not apply; on the user's own setup they do.
17. **Recent sessions come first,** the rest behind "All sessions". Deleting or archiving one in Cerea deletes the agent's own session, and both dialogs say so.
18. **The same session open in two places** is handled for each agent by what was measured (below), not by one guess for all:

| Agent | What happens | What Cerea does |
|---|---|---|
| opencode | Nothing is lost, even with two turns at once | Asks only when the stored session shows a recent turn that galopin did not start |
| goose | Nothing is lost in turns; of two turns at once, one lost its answer | Asks when goose's own record changed in the last two minutes and not through Cerea. A longer silent turn goes unnoticed |
| Vibe | It locks a session to one process, also for reading | Says it is open in a terminal and has to be closed there. galopin closes a session soon after use, so that the terminal can open it, but not while a turn, a background command or a card is waiting |
| Claude Code (step 4) | Each side keeps its own history, and the other's turns are lost without a word | Reads Claude Code's own record of open sessions, asks, and says that turns can be lost. Also reads in the session's transcript who wrote each message: what a terminal added is read before the session is shown or prompted, and nothing is sent when that cannot be checked |

A session that changed outside Cerea is read again before it is shown or continued.

### Order

Steps 1 to 3 go out in one release (owner, 2027-01-01), which covers the web and the Mac app:

1. the simpler pairing (13 to 15), with "Force Pystino models" working as the own-providers option does today;
2. several agents per computer, found by galopin: opencode, Vibe and goose, through Pystino; profiles with an agent, and easier to find; the delegation skill (12);
3. the administrator's switch, the user's own installs with their configured models (6 to 10), Cerea's tools for agents started in a terminal (12), and the sessions of the workspaces (16 to 18);
4. Claude Code.

Docker computers and cloud environments keep opencode only for now.

Settled while building step 2 (ours):

- **Agents that galopin only finds run through Pystino under Cerea's rules until step 3,** with a session store of their own, apart from the user's own opencode or goose sessions, unless the computer was paired with that agent before. So point 9's "an agent found later counts as the user's own" starts with step 3.
- **A schedule or a profile keeps its agent** when the computer's default agent changes. Otherwise an old read-only schedule could start writing because of a change made elsewhere.
- **"Install and configure" gets an "Automatic" choice, which becomes the default:** it uses the agents already on the computer, and installs opencode only if there are none.
- **A listing of sessions says which agents are missing from it,** so that an agent that is still starting is not taken for one whose sessions are gone.

Settled for step 3 (ours):

- **The switch is a setting of the deployment** in the administrator's Agents section, off by default. When it is turned off again, a running turn on another model is stopped, new ones are refused, and agents on their own setup run on Cerea's settings while it is off.
- **A computer paired with models not forced keeps that choice,** and it takes effect only while the switch is on. Until then the Computers page says on that computer that its own models are held back, with a link for an administrator.

Settled while building step 4 (ours), for Claude Code on Cerea's settings:

- **What it is held to goes into each session's own settings,** which beat the user's and the project's files; plain environment variables do not. That covers the gateway's address and models, "ask" for every tool, no hooks, no sandbox that skips asking, and the names of a project's variables. Settings that an administrator of the computer manages for Claude Code still apply, and a project's variables are read when a session starts or is opened again, so one added meanwhile can take effect.
- **It has a configuration folder of galopin's own.** Only the sessions are shared with the user's `~/.claude`. Two things come along with them and are held: Claude Code's clean-up, which would delete the user's old sessions, and its memory, which would be sent to the gateway.
- **A project's MCP servers load with its setup.** They start with the session, without asking, and each use of their tools asks.
- **Plan also holds when the agent enters its plan mode by itself.** The user's step comes back when they approve leaving it; Auto comes back asking about everything until Cerea sends the current rules.
- **Everything a session does runs on the model chosen for it** (a subagent already at work when the model is changed can finish on the one before)**:** subagents take it over, and galopin's proxy puts it on Claude Code's own side calls (titles, summaries of fetched pages), which know only one model for the whole program. A project can name neither another model nor a fallback. The choice is kept over a restart of galopin. If the model is gone from the gateway, nothing is sent until the user chooses another.
- **A session from a terminal stays on the model it last ran on** until the user chooses one in Cerea. When the gateway lacks it, nothing is sent until they do.
- **No tool search.** Every tool is in each request. In the release test (2027-01-02) Nano repeated Claude Code's tool search, whose results it did not read. The cost is about 58 KB more in each request, roughly 15,000 tokens, which is a lot for a model with a small context window.
- **These guarantees rest on a program that galopin does not pin.** Tests against the real Claude Code run for the tested version and for the latest.

## Consequences

- **Few cards on a user's own agent.** opencode without a configuration allows edits and commands; the Claude Code adapter started in an automatic mode. What the agent does not ask about never reaches Auto's rules, its reviewer, or the actions that always come to the user. The interface has to say this where the user chooses such an agent.
- **A project's own setup is code from the repository.** It can run plugins as the user. While models are forced to Pystino, galopin keeps the gateway's address pinned against it. With Force off, it can send prompts to another server. The owner accepts this, as when the agent is run there by hand.
- **Untested versions will be used,** so an agent's update can break sessions. The warning is the mitigation.
- **galopin is built around one engine.** Step 2 is the large one: `machine.back` is used in about 118 places, and several places in Cerea read only the first engine of a computer.
- **Users of their own providers lose them in step 3** until the administrator turns the switch on. Release notes must say so.

## What can be tested without the owner

opencode, goose and Vibe run against a mock model and through Pystino. Claude Code 2.1.358 was run through the adapter and galopin with a mock model only, on Linux: not with a real gateway, a signed-in account, or macOS. The owner allows small tests of Claude Code on a Claude subscription. A Mistral plan and a Mac need the owner.

One session used from a terminal and through ACP at the same time was tested on 2027-01-01 with the real programs (opencode 2.6.0, goose 1.63.0, Vibe 3.2.9, Claude Code 2.1.358) and a stand-in model, without galopin. Each was tried first against a second ACP process or server, and then against the agent's own interactive program. Through galopin, with opencode, goose and Vibe, turns that follow each other were tested: a session begun in a terminal is listed, carried on in Cerea and then in the terminal again, and in one begun in Cerea every message appears once and in order. Of use at the same moment, only the warning (opencode, goose) and the lock (Vibe) were tested. Also tested with the real programs: a computer paired with galopin 0.108.0 and upgraded in place. Not tested: two turns at the same moment through galopin, macOS, a real gateway with a real model, and a prompt that waits in a queue while galopin restarts.

## Options not taken

- **Approval rules from Cerea on every agent** (our first recommendation). It would override a setup the user already made, and each agent would need its own way of being made to ask.
- **Codex now.** Its adapter starts without an account, so it could be added later, once someone can test it on a real plan.
- **Any command as an agent.** Nothing could be promised about approvals, models or resuming sessions.
- **Letting each user turn Force off without the administrator.** An organisation relies on Pystino for quotas and privacy rules.
- **The delegation skill dropped, with its rules moved into the tools' descriptions** (our proposal). The owner wants the skill on every agent (2026-12-31; narrowed on 2027-01-01, see 12).
- **An "Add agent" button on a paired computer.** The owner does not need it: users install agents themselves and galopin finds them.
- **Importing sessions one by one,** as Paseo does. The owner prefers that the sessions of a workspace are simply there.
- **One warning for every session changed in the last minutes** (our first proposal). The tests showed it would mostly warn for nothing, and would not be enough for Claude Code.
- **Forcing computers with options turned off to pair again.** The owner allows it, but it would stop working computers for no gain.
