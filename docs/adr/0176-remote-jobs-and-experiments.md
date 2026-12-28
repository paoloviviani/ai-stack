# ADR 0176: Local folders, remote jobs and experiments in chats

- **Status:** Proposed, **to be reviewed** (2026-12-27, revised on 2026-12-27 and 2026-12-28 with the owner's remarks). A draft that records options. Nothing here is agreed or approved for building, and the owner wants time to think before choosing.
- **Backlog:** C445. Saving any type of file back into a shared folder is C449. The server-side way touches C148 (secret manager).
- **Builds on:**
  - ADR 0064: connector sign-ins, kept encrypted on the server;
  - ADR 0102: connectors on the user's own computer;
  - ADR 0106 and ADR 0143: a chat is woken when work it started ends;
  - ADR 0118 (parked): a workspace linked to a project;
  - ADR 0153: durable runners on the server.
- **Based on:** reading Cerea at `1a9e051`, [OpenResearch](https://github.com/alphaXiv/OpenResearch) at `c4803af`, and public documentation. **Nothing was run, and no cluster was contacted.**

## Words

Used strictly in this ADR. Those marked (new) do not exist in Cerea today.

| Word | Meaning |
|---|---|
| **Chat** | A conversation with the assistant. It lives on the server and belongs to one user. |
| **Project** | A group of chats that share instructions, notes, files and knowledge. It can be shared with other users. **It has no folder.** |
| **Computer** | A machine a user paired with Cerea through **galopin**, the program that runs there and connects out to Cerea. It belongs to one user. |
| **Workspace** | A folder on a computer. **It is not a project**, even when it holds a repository. |
| **Shared folder** | A folder on a computer that the user shares from the desktop app. The assistant can read it from any chat, and change it if the user allows that. |
| **Local folder** (new) | Either of the two above, when a chat works in it. |
| **Connector** | A service whose tools the assistant can use. A **local connector** runs on the user's computer. |
| **Coding session** | A coding agent working in a workspace. |
| **Cloud environment** | A container on the operator's server that appears as one more computer. |
| **Artifact** | Something the assistant made in a chat, such as a document or a page, kept with its versions. |
| **Skill** | Instructions the assistant loads when a request matches. |
| **Cluster** (new) | A remote system that runs jobs. It is not a computer in the sense above, and no galopin runs on it. |
| **Job** (new) | One piece of work submitted to a cluster, with the cluster's own id. |
| **Experiment** (new) | A question, the jobs run to answer it, and what was learned. It belongs to a project. |

## Context

- **A job outlives everything that starts it.** It can wait and run for days. Cerea can wake a chat when a background task or a coding session ends, but knows nothing of jobs. A coding session can leave `ssh … sbatch --wait` running, but then Cerea watches a local command and not the job: after 6 hours it no longer counts as work, a restart of the computer loses the wait, and a dropped connection can look like a failure.
- **Results get lost.** What was tried, with which settings, and what came out stays scattered over chats and terminals.
- **What the owner has said** (2026-12-27):
  - A general remote compute tool could be useful, with credentials entered in a clean screen and never shown to the model. **A server-side one, for ssh, Slurm and Kubernetes, should not be ruled out.** That is not a wish to keep credentials on the server for its own sake. Local ssh through galopin may be valid too.
  - **Cerea is a product and not an internal tool.** It supports Slurm over ssh, and nothing specific to one facility.
  - Experiment memory would be a skill and a tool, enabled in chosen projects.
  - A LaTeX document should be a real artifact, with code and preview, rendered by the LaTeX on the user's computer.

OpenResearch solves the first two on one user's laptop. It stores the job's id, asks Slurm for the state, and keeps experiments in a local database. It has neither several users nor chat projects, so its design does not carry over as it is.

## The central question: where work lives

Cerea has two homes for work. A **project** lives on the server, can be shared and holds knowledge. A **workspace** lives on one user's computer and holds files. A chat can start a coding session, but the session does not know the project. An experiment needs both: its question and its result belong with the project, its code often sits in a folder. A paper does too. The owner calls this the real difficulty, and notes that Claude's chat, Cowork and Code face it as well.

There are two questions in it, and they can be answered separately. A third, who acts in the folder, follows from the first.

### Where do the files of a chat live?

Today a chat can read the user's shared folders and active workspaces, all of them and from every chat, where the connector for files on that computer is on. It can start coding sessions in any workspace. No chat is tied to one folder.

| | **1. A selector: "Work in a local folder"** | **2. Transparent: the chat asks when it needs to** |
|---|---|---|
| **What the user does** | Chooses a computer and a folder when starting the chat. The chat stays there. | Nothing at first. When local work is needed, a question names the computer and the folder. |
| **What the user sees** | The folder, always, at the top of the chat. | An ordinary chat that gains a folder halfway. |
| **Computer off, or the chat opened on the web or a phone** | The computer can still be reached while it is on. When it is off, the chat says that there is no local access and names the tools that are missing. The rest goes on. | The same once a folder is in use. Before that, the question can only offer to wait or to go on without. |
| **For** | Clear and predictable. The model knows from the first message where it is. | Nothing to learn or to decide in advance. |
| **Against** | One more choice before the first message. A user who did not make it has to add the folder later. | It rests on the model asking at the right moment. One more question in the middle of the work. |

- **They can be combined:** the selector sets the folder, and a chat without one can offer to add it when the work calls for it. Both would end in the same state, a chat with one folder, so the first does not exclude the second.
- **Much of it exists:** shared folders, local connectors, and a coding agent's files shown as artifacts, with a copy kept for when the computer is off. New would be the tie between one chat and one folder, and telling the user in the chat what is missing.
- **It narrows, too.** A chat tied to a folder should work in that folder only, and not in the other shared folders or workspaces.

### Who acts in the folder: the chat, or a coding agent?

**The owner's view** (2026-12-28): a chat tied to a folder is mostly useful for knowledge and office work, on the plain desktop app, where no coding agent is installed. For that work the owner prefers giving the chat's model tools to act in the folder over shipping opencode with the app and delegating to it. opencode stays for code, where it is very good. Office work has to be supported too. This is a preference on a draft, not a go to build.

**Reasons for it** (proposed):

- Cerea's tools for creating and editing Word, Excel, PowerPoint and PDF files are in the chat. An opencode session can already get the text of such files from Cerea, but it works through a shell and text edits, and would have to call back to Cerea to change them.
- Delegating makes two contexts: the agent does not know what was said in the chat, and the user gets its summary.
- It would be one more engine to install and update on every computer.

**What exists** (read in the code of Cerea 0.103.0, not run): in shared folders the chat can already list, search and read files, and create, edit and move them where the user turned on **Allow changes**, without a coding agent. **The main gap:** it saves only text there, so an Office file edited in the chat has to be put back by hand. That is backlog C449, very high priority for the owner, and useful whatever is decided about the selector.

**Cautions** (proposed, not decided by the owner):

- **No general shell in the chat.** With one, the chat becomes a coding agent, with all its permission questions, for users less able to judge them. Instead: fixed actions, such as compiling a LaTeX document, and Python in Cerea's sandbox on copies of the files.
- **Mixing sources is the risk.** A chat that reads the folder and also the web or email can be tricked by a hidden instruction into sending a file out. Tying the chat to one folder limits the damage and does not remove it, so sending things out needs care, also on Allow.
- **The same selector could serve both,** with the coding agent offered when the folder holds a repository.

### Where do knowledge and results live?

| Option | What a user gets | What it costs |
|---|---|---|
| **A. The project is the home, and a workspace is linked to it** (the link of ADR 0118, parked) | Experiments are in the project, whoever started them, also from a coding session. | One more thing to understand: the link. Project content reaches a member's computer, and agents write to the project, which ADR 0118 excluded. |
| **B. Two homes, with a hand-over** (today) | Nothing new to learn. | Users carry results across themselves. |
| **C. The chat is the bridge** | A chat belongs to a project and can be tied to a folder. It connects the two, and so do the coding sessions it starts. No separate link. Each member of a shared project uses their own folder. | Sessions started without a chat stay outside. |

**Not decided.** A chat tied to a folder would make C possible. A and C can be combined, with A for the sessions started without a chat. Whichever is chosen, membership of the project is checked on every use.

**A job needs no folder at all.** Its script and small inputs can come from the chat, and run in a directory of their own on the cluster. So remote jobs do not have to wait for this choice.

### LaTeX follows from it

With a chat tied to a folder:

- a local LaTeX connector compiles in that folder, without a model, and the document is relayed into the chat as an artifact, with code and preview. Figures, bibliography and several files work, because they are simply in the folder;
- the last PDF is kept, as with files that coding agents show, so a chat opened with the computer off still shows it, with the time it was compiled. Cerea cannot know what changed since, and says that compiling is not available;
- compiling runs without shell escape and with restricted file access, or a document could run commands or copy a private file into the PDF.

A chat without a folder could still write a LaTeX file, without a preview. Whether single files deserve one is left until the choice above is made.

## Remote jobs (proposed)

### 1. Reaching a cluster: two ways, neither excluded

**Cerea supports Slurm over ssh.** Kubernetes could follow, through its own API. The tool and what the user sees are the same in both ways:

| | **Through the user's computer** | **From the server** |
|---|---|---|
| **How** | galopin runs the user's own `ssh`, with their own sign-in | A service of Cerea signs in with a credential the user entered |
| **Where the credential is** | On the computer, as today | On the server, encrypted |
| **Second factor or short-lived certificate** | The user signs in as usual, and it works for as long as that lasts | Not practical, except with a credential that lasts |
| **Computer off** | The job goes on, and the news comes later | Followed all the same |
| **Who can use it** | Users with a computer paired | Everybody |
| **If Cerea is broken into** | The computers connected at that time, within what each allows | Every stored credential, with computers on or off |

**The computer** needs one check: as a background service, galopin may not see the user's ssh agent.

**The server**, if it is built:

- **The credential** is entered in **Resources**, as for a connector. The assistant sees the cluster's name and never the credential. Cerea offers to make a new ssh key, whose public half the user registers. A user can enter an existing key instead. One line on the screen says that a private key kept on a server is a liability. It never takes a one-time code.
- **Storage:** one record for each user and cluster, encrypted as connector sign-ins are (AES-256-GCM), but with an encryption key of its own and not `CHAT_SECRET_KEY`. Never shared with a project and never sent back to the browser.
- **A separate service** opens the credentials and talks to the clusters. Sandboxes and cloud environments cannot reach it. How it checks by itself that the user really asked is open, and it decides how much the separation is worth.
- **The operator turns it on** and says which hosts it may reach. Off by default. A cluster's host key is confirmed when it is added, and if it changes, Cerea stops using it until the user confirms again.

**What hiding the credential does not do.** A job runs with everything the user's account can do on the cluster, and its output comes back to the model. Only the approval, where one is asked, and the account's own quota limit it.

**Other ways to run jobs** (the API of a facility, another scheduler, a cloud provider) are not part of Cerea. At most, Cerea offers a **plugin surface**: signing in, submitting, reading the state and the log, fetching a file, cancelling. Others write the plugin, and the operator installs it. It should be drawn from two working cases, so not before Slurm over ssh runs.

### 2. The tool

- **Five actions:** submit a job, list jobs, read a job's state and log, fetch a small result file, cancel a job. Fetching is limited to the job's own directory, without following links; any other path asks. **No open shell on the cluster** in the first version.
- **Submitting follows the chat's approval setting**, like any acting tool, with one exception: **a turn the chat starts by itself always asks before it submits**, also on Allow. Such a turn has just read a job's log, which may carry instructions planted by others. **Open:** the log stays in the conversation, so on Allow a later turn could still act on it without a card. Asking always, once a chat has read a job's output, would close that and add cards. The card shows the cluster, the resources, the time limit and the whole script. Reading does not ask. Cancelling asks, except for a job this chat submitted.
- **The job is followed without a model,** by galopin or by the server, depending on the way in. It asks the cluster at a modest pace, keeps the end of the log, and wakes the chat when the job ends, with the existing limit of 20 wake-ups an hour. Waking needs the user's background access; without it, the result waits in the chat.
- **When access runs out, the job is not marked as failed.** It shows "Needs sign-in" with the last known state. Cerea stops trying, so that the cluster does not lock the account, and says so once. After sign-in it asks Slurm's accounting what happened meanwhile.
- **Where it shows:** under **Background work** in the chat that started it.
- **Outside a project** the tool works the same, without experiments.

## Experiments (proposed)

They belong to the project.

- **A skill and a tool.** The skill says when to open an experiment and how to write a finding. The tool reads and writes the records. Both are offered only in projects where the project's owner turned **Experiments** on. Today skills are per user or for the whole deployment, so this switch would be new.
- **Records live in Cerea's database**, keyed by project, as project notes are. They are not notes: notes are short, and all of them are sent with every message up to 8,000 characters. Experiments are looked up when needed, and the model is told only that they exist and how many.
- **Facts are written by code, not by the model:** who, when, the cluster, the script, the resources, the job's id, times, state and exit code. Where a folder with a Git repository is involved, also the commit.
- **The model writes** the question and, when it is woken at the end, what was learned. The user can correct both. A failed attempt is kept, because it is worth as much.
- **Who can see what.** Proposed: every member sees the question, the outcome and the finding, **once the user who ran it shares them**. Until then the experiment is a draft only that user sees, because the model writes the finding from a private log. The script, the log and the result files stay with the user who ran the job, until they add them to **Project files**. This follows today's rule that a shared project shares its files and notes, not its chats.
- **What members write reaches other members' models.** Findings are marked as context and not as instructions, and keep their author.
- **Deleting** the project deletes its experiments. Jobs already running are not cancelled.

## Risks of the server-side way

Raised by the author of this draft and by an independent review with another model.

- **One break-in reaches many clusters.** An attacker who controls the credentials service, or the chat server if the service simply trusts it, can submit jobs as any user who stored a credential. Encryption protects a stolen backup, not a server under someone's control.
- **A lasting key works without the user,** so it can weaken a cluster's second factor, and some clusters may forbid it. That is for the user and the operator to judge.
- **It has to be audited.** Every use is recorded, and one click stops Cerea using a credential. That is only half of revoking: the key stays valid on the cluster until the user removes it there, and Cerea says so.

**In favour:** jobs are followed with every computer off, also from a phone, and by users who have no computer paired. That is the main weakness of the other way.

## Alternatives considered

- **Ruling out one of the two ways now.** Each covers what the other cannot, so both stay open.
- **Support for the APIs of particular facilities in Cerea.** Rejected by the owner: at most plugins, written by others.
- **An ssh key inside a cloud environment.** Rejected: ADR 0130 treats whatever such a container holds as held by an attacker.
- **A connector outside Cerea** (an MCP server for clusters). An operator can do this today without us, but it cannot wake the chat or record facts in a project.
- **A folder on the server for every project.** Set aside: a project is a chat concept and has no folder, and it would add a third place for files.
- **A record file in the workspace.** Rejected: a project has no folder, other members would not see it, and chats without a computer could not use it.

## Not in this ADR

Stopping jobs automatically on bad results, choosing the cheapest cluster, and any integration with Overleaf.

## Open, to think about

Nothing is waiting on these.

1. A chat tied to a folder: by a selector, by asking during the chat, or both?
2. The chat as the bridge between project and local folder (C), a link between project and workspace (A), or both?
3. Remote jobs: through the user's computer, from the server, or both, and which first?
4. Experiments: is a switch on the project right, and should members see each other's shared experiments?
