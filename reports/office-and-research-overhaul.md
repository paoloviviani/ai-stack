# The big office work and scientific research overhaul

- **Status:** a vision to review, first written on 2026-12-28. **Only step 1 of the order below is built** (saving any file back, with Undo); nothing else starts before the owner says so. The rest of the four ADRs under it is Proposed.
- **What this page is for:** the whole picture in one place: the goal, how the parts feel to a user, the order, and links. The details and the reasons are in the ADRs.
- **How to read it:** what the owner has said is listed under [What the owner has said](#what-the-owner-has-said). Everything else is a proposal.

## Goal

A user can do a whole piece of office or research work from one chat, on their own files, without carrying files or results around by hand.

Two examples that should work from start to end:

- **Office:** "Go through the 40 contracts in this folder, list the renewal dates in a spreadsheet, and correct the template." The chat reads all of them without stopping halfway. The spreadsheet and the corrected Word file are in the folder at the end, and the old template can be brought back.
- **Research:** "Run this simulation on the cluster with three step sizes, and put the result in the paper." The chat submits the jobs, comes back when they end, records what was tried and what was learned, changes the LaTeX source in the folder, and shows the new PDF.

Neither worked in Cerea 0.103.0, which this page starts from. An Office file changed in the chat had to be put back in the folder by hand (since built, see the order below). Still open: one long answer stops at fixed limits, nothing follows a job on a cluster, and nothing records an experiment.

## The parts

| Part | What the user gets | ADR | Backlog |
|---|---|---|---|
| **1. A chat in a folder** | The chat works in one folder on the user's computer, and saves any type of file there. LaTeX compiles there. | [0177](../docs/adr/0177-chat-in-a-folder.md) | [C449](backlog.md) (saving files), C445 (the rest) |
| **2. Long work in one reply** | One request can take many steps, and the answer does not stop halfway. | [0178](../docs/adr/0178-long-work-in-one-reply.md) | C446, C447, C448 |
| **3. Remote jobs** | The chat submits a Slurm job over ssh, and is woken when it ends. The chat also manages the user's servers on their own JupyterHub and runs code there. | [0176](../docs/adr/0176-remote-jobs.md) | C445, C450 (JupyterHub) |
| **4. Experiments in a project** | A project remembers what was tried, how, and what was learned. | [0179](../docs/adr/0179-experiments-in-a-project.md) | C445 |

**To be reviewed together with these, and to come in the same period if approved** (owner, 2027-01-01): [ADR 0183](../docs/adr/0183-project-artifacts-as-working-memory.md) (C489), a project's artifacts as its working memory. Every chat of a user in a project can open what that user's other chats there made. It affects parts 1 and 4, and its [table](../docs/adr/0183-project-artifacts-as-working-memory.md#how-it-affects-the-other-adrs) says how.

## The experience, across all parts

This is one way it could feel, to react to. The open choices are marked.

1. **Starting.** Near the message box there is a menu, **Work in a folder**, with the folders the user has shared from their computers. Choosing one ties the chat to it. A chat without a folder works as today. *Open: this menu, a question from the chat when it needs a folder, or both (ADR 0177).* The same place could offer the choice between a chat and a coding agent (owner's idea, 2027-01-01; [ADR 0177](../docs/adr/0177-chat-in-a-folder.md#chat-or-agent-in-the-message-box)).
2. **Always knowing where.** The folder and the computer stay visible at the top of the chat, with whether the computer can be reached. When it cannot, the chat says so and says what it cannot do. The rest goes on.
3. **Files.** The assistant opens files from the folder, and the user sees them beside the chat with the viewers and editors that Cerea already has. Changes are saved back to the folder. A replaced file can be brought back.
4. **Long requests.** The user sees the steps as today. When the context fills up, the chat summarizes its earlier steps and carries on, with one quiet line that says so.
5. **Things that take hours.** A job shows under **Background work** in the chat, beside sub-chats (today helpers) and coding sessions. When it ends, the chat wakes up and reports. No separate place to look at.
6. **What stays.** In a project where **Experiments** is on, the facts of each run are recorded without anybody writing them down. The user's next chat in the project can look them up, and so can other members once the user shares them.

**What keeps it one thing:**

- **The chat is the place.** No new mode for office work or for research, and no second app. The parts add abilities to the same chat.
- **Each part works alone.** A job needs no folder, a folder needs no project, and an experiment needs no folder.
- **One permission setting.** Ask and Allow mean the same for files, compiling and jobs. The exceptions are few and are named in the ADRs.
- **A user who does office work never meets the research parts.** Clusters appear only after one was added, and experiments only in projects where they are on.

### How the research ideas fit

The look at OpenResearch ([ideas from similar tools](ideas-from-similar-tools.md#openresearch)) gave ten ideas. This is where each one goes:

| Idea (its number there) | Here |
|---|---|
| Jobs that outlive the turn (1) | Part 3 |
| LaTeX papers (5) | Part 1, as the first fixed action in a folder. Without Overleaf. |
| Its memory of experiments (not in the numbered list) | Part 4 |
| Stop rules and a cheap watcher (2) | Later. It needs part 3 first. |
| Search of the scientific literature (4) | Not in a part. A long literature review needs part 2; a source of papers can come from a connector. |
| Figures checked by code (10) | Not in a part. Could be a small improvement to the `charts` skill at any time. |
| A fresh reviewer (3), a card for secrets (6), waiting for an allowance (7), changing engine (8), swarm (9) | Not part of this. They stay in the list of ideas. |

## Order (proposed)

1. **Save any type of file back into a shared folder** (C449, ADR 0177 step 1). Built on 2026-12-28 with Undo ([Cerea #946](https://github.com/paoloviviani/Cerea/pull/946), [Cerea #948](https://github.com/paoloviviani/Cerea/pull/948)), at the owner's go; the rest of this page still waits for one.
2. **Long work in one reply** (ADR 0178). It is independent of the folder, so it can go beside 1.
3. **The chat tied to a folder** (ADR 0177 step 2), then **compiling LaTeX** (step 3).
4. **Remote jobs** (ADR 0176), after secrets management (C148), which the owner wants first. The JupyterHub connector (C450) has no priority yet.
5. **Experiments** (ADR 0179). They can record work without a cluster, but are most useful after 4.

**Project artifacts** (ADR 0183) have no place in this order yet. That is open for the review.

Steps 1 to 3 are the office work, and they already carry the paper and the literature review. Steps 4 and 5 can follow without holding them up.

## What the owner has said

- **The scope and the title** of this page (2026-12-28): saving files back, the menu for a chat in a folder and its experience, how it plays with the OpenResearch ideas, and C446 to C448, as one large project.
- **One page for the vision, with separate ADRs** (2026-12-28).
- **Priorities** (2026-12-28): C449 very high; C446, C447 and C448 high. The limits are generous and do not depend on the kind of work.
- **Who acts in the folder** (2026-12-28): for knowledge and office work on the plain desktop app, the owner prefers giving the chat's model the tools over shipping opencode and delegating to it. opencode stays for code.
- **Clusters** (2026-12-27): Cerea is a product. It supports Slurm over ssh and nothing specific to one facility, at most with a plugin surface for others. A server-side way to reach clusters is not ruled out.
- **Secrets and shared projects** (2026-12-28): secrets management comes before remote jobs and the rest of the compute work. Settings of a place to run may be shared in a project; credentials are not, and each member brings their own.
- **JupyterHub** (2026-12-28): users reach their own servers on a hub, also where no MCP server is installed, and can start and stop them. It is one of the places to run in Experiments. Hosting a hub is out of scope.
- **Experiments** (2026-12-27): a skill and a tool, enabled in chosen projects.
- **Chat or Agent in the message box** (2027-01-01): part of this overhaul, like the chat tied to a folder, with the place where the agent runs below the message box.
- **Project artifacts** (2027-01-01): an artifact belongs to the user and lives in the project, and chats refer to it. To be reviewed together with this overhaul.
- **What comes first** (2027-01-01): Cerea 0.109.0, then sub-chats ([ADR 0174](../docs/adr/0174-chats-hand-work-to-agents.md#sub-chats)), then this overhaul and project artifacts.
- **A deep research mode** (2027-01-01): the owner doubts it. It would be another knob, chats already have to-dos and progress, and an assistant can do it when asked. Not planned, and not ruled out.
- **LaTeX** (2026-12-27): a real artifact with code and preview, rendered by the LaTeX on the user's computer. No Overleaf integration in Cerea.
- **A project is a chat concept and has no folder** (2026-12-27). Bringing chat and coding agents together is the real difficulty.

## Words

Used strictly on this page and in the four ADRs. Those marked (new) do not exist in Cerea today.

| Word | Meaning |
|---|---|
| **Chat** | A conversation with the assistant. It lives on the server and belongs to one user. |
| **Project** | A group of chats that share instructions, notes, files and knowledge. It can be shared with other users. **It has no folder.** |
| **Computer** | A machine a user paired with Cerea through **galopin**, the program that runs there and connects out to Cerea. It belongs to one user. |
| **Workspace** | A folder on a computer where coding agents work. **It is not a project**, even when it holds a repository. |
| **Shared folder** | A folder on a computer that the user shares from the desktop app. The assistant can read it from any chat, and change it if the user turned on **Allow changes**. |
| **The chat's folder** (new) | The one shared folder that a chat is tied to. Whether it can also be a workspace is open (ADR 0177). |
| **Connector** | A service whose tools the assistant can use. A **local connector** runs on the user's computer. |
| **Coding session** | A coding agent working in a workspace. |
| **Cloud environment** | A container on the operator's server that appears as one more computer. |
| **Artifact** | Something the assistant made in a chat, such as a document or a page, kept with its versions. |
| **Skill** | Instructions the assistant loads when a request matches. |
| **Cluster** (new) | A remote system that runs jobs. It is not a computer in the sense above, and no galopin runs on it. |
| **Job** (new) | One piece of work submitted to a cluster, with the cluster's own id. |
| **Place to run** (new) | Where code of an experiment runs: a cluster, a server on the user's JupyterHub, and possibly others. |
| **Experiment** (new) | A question, the runs made to answer it, and what was learned. It belongs to a project. |

## Not part of this

- Not proposed: a coding agent shipped with the desktop app for office work (the owner prefers tools in the chat), and a general shell in the chat (ADR 0177).
- Hosting a JupyterHub.
- An integration with Overleaf, or with the interfaces of particular computing facilities.
- Opening a chat's file in Word and saving it back to the chat. That is [ADR 0170](../docs/adr/0170-open-in-word.md) (C378), which stays separate. The two meet in one place: a file in the chat's folder is already on the computer, so Word can open it there directly.

**Still open, not excluded:**

- A link between a workspace and a project ([ADR 0118](../docs/adr/0118-project-context-for-agents.md), parked). It is question 1 of ADR 0179.

**Direction accepted (owner, 2026-12-28 and 2026-12-30), building approved on 2027-01-01, before this overhaul:** a chat can start other chats as sub-chats, one level deep, in place of helpers and background tasks. Users who want one main chat for a project work from one, and the others keep a flat list, so there is no entry point to choose. See [ADR 0174](../docs/adr/0174-chats-hand-work-to-agents.md#sub-chats).
