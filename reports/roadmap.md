# Roadmap

The owner's order of work for Cerea and Pystino. Last changed on 2 January 2027.

**The rule:** a new idea goes to [Later](#later) or to the [backlog](backlog.md), unless something here moves to make room for it. Bug fixes don't count.

Being listed here is not a go to build or to release. Each item's state and details are in its ADR and its backlog row.

## Now

- **Sub-chats.** Every sub-chat is a chat. Helpers and background tasks go last, after the owner's explicit yes. The groundwork is merged ([Cerea #1010](https://github.com/paoloviviani/Cerea/pull/1010)); the owner approved the pictures of the screens on 2 January, and the rest is being built.
  [ADR 0174](../docs/adr/0174-chats-hand-work-to-agents.md#sub-chats) · [C428](backlog.md#1-owner-decisions)

## Alongside

These don't hold up sub-chats.

- **Next small Cerea release.** All merged, not released:
  - Python: one line so that models don't run it only to print a note ([#1011](https://github.com/paoloviviani/Cerea/pull/1011)).
  - Files the assistant makes are kept 90 days by default instead of 30 ([#1012](https://github.com/paoloviviani/Cerea/pull/1012); background in [C489](backlog.md#2-cerea-chat)).
  - Refresh models, `galopin service restart`, and the fix for opencode turns that stayed hidden ([#1014](https://github.com/paoloviviani/Cerea/pull/1014)). Refresh models is merged in the Mac app too, for the version after 0.10.0 ([cerea-app #2](https://github.com/paoloviviani/cerea-app/pull/2)).
  - Schedules of coding agents can be on Allow, and a reused session gets its own step back ([#1016](https://github.com/paoloviviani/Cerea/pull/1016)). Left: the Mac app's part, and a try with a real coding agent.
  - Claude Code in galopin (below).

  [ADR 0180](../docs/adr/0180-any-supported-agent-on-a-computer.md), [ADR 0109](../docs/adr/0109-one-person-one-selector.md) · [C487, C488, C491](backlog.md#3-agents-galopin-and-desktop)
- **Pystino providers.** Provider files in YAML, Ollama Cloud as a built-in provider, and prices from public sources: merged, for the next Pystino release.
  [ADR 0182](../docs/adr/0182-describing-a-provider-with-a-file.md) · [P90, P91](backlog.md#4-pystino)
- **Claude Code as an agent in galopin.** Merged, and goes out with the next Cerea release ([Cerea #1015](https://github.com/paoloviviani/Cerea/pull/1015)). The Mac app's part is merged too, for the version after 0.10.0 ([cerea-app #2](https://github.com/paoloviviani/cerea-app/pull/2)). Left: a try with a signed-in Claude Code and a real gateway, also from the Mac app.
  [ADR 0180](../docs/adr/0180-any-supported-agent-on-a-computer.md) (step 4) · [C478](backlog.md#3-agents-galopin-and-desktop)

## Next

Reviewed together, and not approved for building yet.

- **The office and research overhaul.** One item, including chats tied to a folder, and Chat or Agent in the message box.
  [Overview](office-and-research-overhaul.md), [ADR 0177](../docs/adr/0177-chat-in-a-folder.md), [0178](../docs/adr/0178-long-work-in-one-reply.md), [0176](../docs/adr/0176-remote-jobs.md), [0179](../docs/adr/0179-experiments-in-a-project.md) · [C445 and the rows it names](backlog.md#1-owner-decisions)
- **Project artifacts.** Every chat in a project can read and continue what the user's other chats there made.
  [ADR 0183](../docs/adr/0183-project-artifacts-as-working-memory.md) · [C489](backlog.md#2-cerea-chat)

## To place

- **Approval model overhaul.** Not urgent. The owner weighs it against the overhaul above.
  [ADR 0109](../docs/adr/0109-one-person-one-selector.md), [ADR 0181](../docs/adr/0181-unanswered-cards-on-auto.md) · [C485, C486](backlog.md#3-agents-galopin-and-desktop)

## Later

- **Editable mail draft.** It could use the same machinery as native documents.
  [ADR 0183](../docs/adr/0183-project-artifacts-as-working-memory.md#could-use-the-same-machinery) · [C490](backlog.md#2-cerea-chat)
- **Cost reconciliation.** The owner wants one general approach for all providers; the ADR is an earlier proposal.
  [ADR 0140](../docs/adr/0140-provider-bill-reconciliation.md) · [C295](backlog.md#1-owner-decisions)
- **Global search panel.** In the left panel, under All chats: searches the text of all chats, in projects and outside them, and artifact titles. Only the search field on the All chats page would then go; the owner confirms it when this is built.
  No ADR yet · [C498](backlog.md#2-cerea-chat)

## Trail

One line for each change of order, newest first: what moved, and why. Shipped items get a line too.

- **2027-01-02:** Global search panel added at the end of Later, a new idea of the owner. Nothing moved for it.
- **2027-01-02:** Allow for schedules joined the next small Cerea release, because it is merged.
- **2027-01-02:** Allow for schedules joined Alongside, ahead of the approval model overhaul, because unattended runs get stuck without it. The owner agreed, if it proves small.
- **2027-01-02:** Claude Code in galopin joined the next Cerea release, because it is merged.
- **2027-01-02:** Mac app 0.10.0 released and off the list. The Python tool line joined the next small release, because it is merged.
- **2027-01-02:** Cerea 0.109.0 released, so sub-chats are now first. Chat files kept 90 days joined the next small release, on the owner's word.
- **2027-01-02:** First version of this page. Order set: release, sub-chats, then the overhaul. Project artifacts joined the overhaul, because each may change the other. The approval model overhaul lost its place right after the release, because it is not urgent.
