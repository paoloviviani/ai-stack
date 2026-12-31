# ADR 0180: Any supported coding agent on a paired computer, found by galopin

- **Status:** Accepted (owner, 2026-12-31). Nothing built yet.
- **Backlog:** C478 (this work), C314 (engine manifests). C476 and C477 are separate and not decided here.
- **Changes:** ADR 0158 (who may keep an agent's own providers), ADR 0109 (whose approval rules apply), ADR 0110 (a computer runs one engine), and the C314 decisions of 2026-12-18 (pinned binaries only; no engine without gateway wiring; no engine without an always-ask mode).
- **Based on:** Cerea `5a14ffb0d` read, not run; the current documentation of the agents; and `claude-agent-acp` 0.120.1 and `codex-acp` 2.18.0 started with a clean home and no account, up to an open session. No real turn was run on either.

## Context

A computer runs one engine, chosen when it is paired. Changing it means pairing again. Only opencode is the user's own install; goose and Vibe are copies that galopin pins, and a user's own copies are ignored. The owner's request: "I need galopin to see and talk to any agent in the list of supported ones on an enrolled machine", with engines discovered dynamically and sessions using "whatever model is configured in the engine".

The Pair dialog also asks too much. It offers thirteen options, several of which nobody has a reason to change.

## Decision

### Agents

1. **Four supported agents:** opencode, Claude Code, Mistral Vibe and goose. Each is tested before it is offered. Other agents are not offered. Codex was on the list and is left out for now, because nobody here can test it on a real ChatGPT plan (owner, 2026-12-31).
2. **galopin finds them.** It looks for the installed agents, and Cerea lists what was found. A computer can offer several. One is the default for chats and schedules; a chat, a profile or the user can name another.
3. **A new session starts on the model configured in the agent,** unless the user or a profile chooses another. A profile names an agent and a model.
4. **The user's own install is used and never updated by galopin.** A version newer than the tested one gives a warning. One too old to work is refused. galopin installs its own copy only when asked to at pairing. (Implementation choice, not the owner's words.)
5. **Claude Code is installed by the user,** not by the pairing command. Users sign in to it themselves; Cerea never offers a Claude sign-in.

### Models: "Force Pystino models"

6. **The administrator decides for the deployment** whether users may turn "Force Pystino models" off. The switch is off by default, and until it is on, agents use only Pystino's models. This includes the own providers that ADR 0158 allows today, which will need the switch from step 3.
7. **With Force off, usage may go to the user's own account.** Pystino then applies no quotas or privacy rules to it and does not count it. The owner accepts this, for personal and family use.

### Approvals

8. **Who set the agent up decides whose rules apply.**
   - **Set up by Cerea** (installed and configured at pairing): as today. galopin makes the agent ask, and Plan, Ask, Auto and Allow decide.
   - **The user's own setup:** that setup decides what raises a card. galopin does not make it stricter. It acts only on the cards raised, with the same Plan, Ask, Auto and Allow.
9. **Computers already paired count as set up by Cerea.** Most run the user's own opencode under galopin's stricter rules, so treating them as the user's own setup would loosen them without anyone choosing it.
10. **Plan is the exception.** galopin refuses only what is asked, so on an agent that asks little, Plan alone would not prevent changes. For a Plan session galopin puts the agent in its own read-only or asking mode. Where that cannot be guaranteed for an agent, Plan is not offered there. Each agent needs a test showing that a Plan session cannot edit a file or run a command that changes one.
11. **galopin's own tools always follow Plan, Ask, Auto and Allow:** connectors, starting and writing to sessions, schedules, other computers. galopin checks these itself, whatever the agent's setup.

### Pairing

12. **Fewer options.** The dialog becomes:

| Today | Becomes |
|---|---|
| Use a project's own opencode setup | Always on, no option |
| Install opencode, and the engine selector | "Install and configure": opencode, Mistral Vibe, goose, or nothing |
| Bill to my default group | "Bill to group", under Advanced: a selector with the default group chosen; hidden for a user with one group |
| Slash commands that run shell | Always on, no option |
| Terminals, and how many | Always on, at most 8, no option |
| No agent tools | Always on, no option |
| Background subagents | Always on, no option |
| Keep the agent's own providers | "Force Pystino models", on by default |
| Vibe's web search | Follows the session's web rule, no option |
| Drop the built-in secret list | Removed, see 14 |
| Workspace folders, Hide files | Unchanged |

13. **An upgrade turns nothing on that a user turned off.** Terminals, shell in slash commands, agent tools and background subagents stay off on a computer where they are off, until it is paired again. Pairing again turns them on and says so. The `enroll` flags that turned them off stop with an explanation instead of being ignored, because ignoring one would open what its author wanted closed. `galopin policy set` can still turn them off on the computer itself. A project's own setup is different: it loads after the upgrade, and the release notes must say so. The one exception is a computer that keeps opencode's own providers, where nothing limits which server a project's setup can name. There it loads only after pairing again.
14. **Nothing is hidden from the user, and secret files do not go to a model by themselves.** The built-in list no longer applies where the user looks: the file browser, the change review, copies the user makes between computers, and files an agent shows. It always applies, with no option, where a file's content would reach a model without the user choosing that file: shared folders read by chats, files included by a slash command, and files an agent sends to be read or transcribed. "Hide files" applies everywhere, as today.

### Order

Each step can be released alone, and covers the web and the Mac app:

1. the simpler pairing (12 to 14), with "Force Pystino models" working as the own-providers option does today;
2. several agents per computer, found by galopin: opencode, Vibe and goose, through Pystino; profiles with an agent, and easier to find;
3. the administrator's switch, and the user's own installs with their configured models (6 to 10);
4. Claude Code.

Docker computers and cloud environments keep opencode only for now.

## Consequences

- **Few cards on a user's own agent.** opencode without a configuration allows edits and commands; the Claude Code adapter started in an automatic mode. What the agent does not ask about never reaches Auto's rules, its reviewer, or the actions that always come to the user. The interface has to say this where the user chooses such an agent.
- **A project's own setup is code from the repository.** It can run plugins as the user. While models are forced to Pystino, galopin keeps the gateway's address pinned against it. With Force off, it can send prompts to another server. The owner accepts this, as when the agent is run there by hand.
- **Untested versions will be used,** so an agent's update can break sessions. The warning is the mitigation.
- **galopin is built around one engine.** Step 2 is the large one: `machine.back` is used in about 118 places, and several places in Cerea read only the first engine of a computer.
- **Users of their own providers lose them in step 3** until the administrator turns the switch on. Release notes must say so.

## What can be tested without the owner

opencode, goose and Vibe run against a mock model and through Pystino. The Claude Code adapter should allow the same, which is still to be shown with a real turn. The owner allows small tests of Claude Code on a Claude subscription. A Mistral plan and a Mac need the owner.

## Options not taken

- **Approval rules from Cerea on every agent** (our first recommendation). It would override a setup the user already made, and each agent would need its own way of being made to ask.
- **Codex now.** Its adapter starts without an account, so it could be added later, once someone can test it on a real plan.
- **Any command as an agent.** Nothing could be promised about approvals, models or resuming sessions.
- **Letting each user turn Force off without the administrator.** An organisation relies on Pystino for quotas and privacy rules.
- **Forcing computers with options turned off to pair again.** The owner allows it, but it would stop working computers for no gain.
