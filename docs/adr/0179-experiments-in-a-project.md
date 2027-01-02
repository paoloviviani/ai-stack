# ADR 0179: Experiments in a project

- **Status:** Proposed, **to be reviewed** (2026-12-28). A draft that records options. Nothing here is approved for building, and nothing starts before the owner says so.
- **Backlog:** C445.
- **Part of:** [The big office work and scientific research overhaul](../../reports/office-and-research-overhaul.md), which also defines the words used here.
- **Builds on:**
  - [ADR 0176](0176-remote-jobs.md) (proposed): remote jobs, the main source of runs to record;
  - [ADR 0177](0177-chat-in-a-folder.md) (proposed): a chat in a folder;
  - ADR 0118 (parked): a workspace linked to a project.
- **To review together:**
  - [ADR 0183](0183-project-artifacts-as-working-memory.md) (direction accepted 2027-01-01): a project's artifacts are its working memory. Notes on what was tried could be such a document, so question 5 below asks what still needs a record.
  - [ADR 0177](0177-chat-in-a-folder.md): the chat's folder can hold the code and the result files of an experiment.
  - [ADR 0174](0174-chats-hand-work-to-agents.md#sub-chats): a sub-chat may run part of an experiment. Proposed: what it records belongs to the same project and names the parent chat.
- **Based on:** reading Cerea at `1a9e051` and [OpenResearch](https://github.com/alphaXiv/OpenResearch) at `c4803af`. **Nothing was run.**
- **Taken from:** the first drafts of ADR 0176, which held this text until 2026-12-28.

## Context

- **Results get lost.** What was tried, with which settings, and what came out stays scattered over chats and terminals. The next chat starts from nothing, and a failed attempt is made again.
- **What the owner has said** (2026-12-27): the memory of experiments would be a skill and a tool, enabled in chosen projects. A project is a chat concept and has no folder.
- **OpenResearch** keeps experiments in a local database, for one user. It has neither several users nor chat projects, so its design does not carry over as it is.

## Where knowledge and results live

Cerea has two homes for work. A **project** lives on the server, can be shared and holds knowledge. A **workspace** or a shared folder lives on one user's computer and holds files. A chat can start a coding session, but the session does not know the project. An experiment needs both: its question and its result belong with the project, its code often sits in a folder. The owner calls bringing the two together the real difficulty.

| Option | What a user gets | What it costs |
|---|---|---|
| **A. The project is the home, and a workspace is linked to it** (the link of ADR 0118, parked) | Experiments are in the project, whoever started them, also from a coding session. | One more thing to understand: the link. Project content reaches a member's computer, and agents write to the project, which ADR 0118 excluded. |
| **B. Two homes, with a hand-over** (today) | Nothing new to learn. | Users carry results across themselves. |
| **C. The chat is the bridge** | A chat belongs to a project and can be tied to a folder. It connects the two, and so do the coding sessions it starts. No separate link. Each member of a shared project uses their own folder. | Sessions started without a chat stay outside. |

**Not decided.** A chat tied to a folder ([ADR 0177](0177-chat-in-a-folder.md)) would make C possible. A and C can be combined, with A for the sessions started without a chat. Whichever is chosen, membership of the project is checked on every use.

## Proposal

Experiments belong to the project.

- **A skill and a tool.** The skill says when to open an experiment and how to write a finding. The tool reads and writes the records. Both are offered only in projects where the project's owner turned **Experiments** on. Today skills are per user or for the whole deployment, so this switch would be new.
- **Records live in Cerea's database**, keyed by project, as project notes are. They are not notes: notes are short, and all of them are sent with every message up to 8,000 characters. Experiments are looked up when needed, and the model is told only that they exist and how many.
- **Facts are written by code, not by the model:** who, when, the cluster, the script, the resources, the job's id, times, state and exit code. Where a folder with a Git repository is involved, also the commit.
- **The model writes** the question and, when it is woken at the end, what was learned. The user can correct both. A failed attempt is kept, because it is worth as much.
- **Who can see what.** Proposed: every member sees the question, the outcome and the finding, **once the user who ran it shares them**. Until then the experiment is a draft only that user sees, because the model writes the finding from a private log. The script, the log and the result files stay with the user who ran the job, until they add them to **Project files**. This follows today's rule that a shared project shares its files and notes, not its chats.
- **What members write reaches other members' models.** Findings are marked as context and not as instructions, and keep their author.
- **Deleting** the project deletes its experiments. Jobs already running are not cancelled.

## Alternatives considered

- **Project notes.** They are short, and all of them go with every message. A list of runs would fill them.
- **A record file in the workspace.** Rejected: a project has no folder, other members would not see it, and chats without a computer could not use it.
- **On in every project.** Most projects have nothing to do with experiments, and the tool would be offered to the model for nothing.

## Open, to think about

Nothing is waiting on these.

1. The chat as the bridge between project and folder (C), a link between project and workspace (A), or both?
2. Is a switch on the project right?
3. Should members see each other's shared experiments?
4. Which runs count besides remote jobs: a Python run in the sandbox, a command in a coding session, code run in the user's own JupyterHub? The owner wants JupyterHub to be one of the places to run (2026-12-28; [ADR 0176, section 3](0176-remote-jobs.md#3-another-place-to-run-the-users-own-jupyterhub), C450).
5. With project artifacts (ADR 0183), could the finding be a document that the record points to, with only the facts written by code kept as records? It would need two things first: sharing an artifact with the project's members (ADR 0183, open question 7), and a rule that deleting a chat or a project does not remove a document that a record points to.
