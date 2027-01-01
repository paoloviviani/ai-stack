# Roadmap

The owner's order of work for Cerea and Pystino. Last changed on 2 January 2027.

**The rule:** a new idea goes to [Later](#later) or to the [backlog](backlog.md), unless something here moves to make room for it. Bug fixes don't count.

Being listed here is not a go to build or to release. Each item's state and details are in its ADR and its backlog row.

## Now

1. **Sub-chats.** Every sub-chat is a chat. Helpers and background tasks go last, after the owner's explicit yes. Started on a branch.
   [ADR 0174](../docs/adr/0174-chats-hand-work-to-agents.md#sub-chats) · [C428](backlog.md#1-owner-decisions)
2. **Mac app 0.10.0.** The Mac app's side of Cerea 0.109.0: several agents per computer, an agent's own settings, and the approval threshold and policy text. Not published yet, and it doesn't hold up sub-chats.
   [ADR 0180](../docs/adr/0180-any-supported-agent-on-a-computer.md), [ADR 0109](../docs/adr/0109-one-person-one-selector.md) · [C478, C486](backlog.md#3-agents-galopin-and-desktop)

## Alongside

These don't hold up the two items above.

- **Pystino providers.** Provider files in YAML, Ollama Cloud as a built-in provider, and prices from public sources: merged, for the next Pystino release.
  [ADR 0182](../docs/adr/0182-describing-a-provider-with-a-file.md) · [P90, P91](backlog.md#4-pystino)
- **Claude Code as an agent in galopin.** Started on a branch.
  [ADR 0180](../docs/adr/0180-any-supported-agent-on-a-computer.md) (step 4) · [C478](backlog.md#3-agents-galopin-and-desktop)
- **Next small release.** Refresh models, `galopin service restart`, and opencode turns that stayed hidden: built, not merged. Chat files kept 90 days by default instead of 30: built, not merged ([Cerea #1012](https://github.com/paoloviviani/Cerea/pull/1012); [C489](backlog.md#2-cerea-chat) has the background). The restart command has no backlog row.
  [ADR 0180](../docs/adr/0180-any-supported-agent-on-a-computer.md) · [C487, C488](backlog.md#3-agents-galopin-and-desktop)
- **Python tool.** One line in its description, so that models don't run code only to print a note. No ADR or backlog row.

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

## Trail

One line for each change of order, newest first: what moved, and why. Shipped items get a line too.

- **2027-01-02:** Cerea 0.109.0 released, so sub-chats are now first. Chat files kept 90 days joined the next small release, on the owner's word.
- **2027-01-02:** First version of this page. Order set: release, sub-chats, then the overhaul. Project artifacts joined the overhaul, because each may change the other. The approval model overhaul lost its place right after the release, because it is not urgent.
