# ADR 0176: Remote jobs and experiments in a chat project

- **Status:** Proposed, **to be reviewed** (2026-12-27). A draft to discuss. Nothing here is agreed or approved for building, except the direction of point 1, which is the owner's.
- **Backlog:** C445. Point 1 touches C148 (secret manager).
- **Builds on:**
  - ADR 0064: connector sign-ins, kept encrypted on the server;
  - ADR 0106 and ADR 0143: a chat is woken when work it started ends;
  - ADR 0118 (parked): a workspace linked to a project;
  - ADR 0153: durable runners on the server.
- **Based on:** reading Cerea at `1a9e051`, [OpenResearch](https://github.com/alphaXiv/OpenResearch) at `c4803af`, and the public documentation of the sites named below. **Nothing was run, and no cluster was contacted.**

## Words

Used strictly in this ADR. The first eight exist in Cerea today.

| Word | Meaning |
|---|---|
| **Chat** | A conversation with the assistant. It lives on the server and belongs to one user. |
| **Project** | A group of chats that share instructions, notes, files and knowledge. It can be shared with other users. **It has no folder.** |
| **Computer** | A machine a user paired with Cerea through galopin. It belongs to one user. |
| **Workspace** | A folder on a computer. **It is not a project**, even when it holds a repository. |
| **Coding session** | A coding agent working in a workspace. |
| **Cloud environment** | A container on the operator's server that appears as one more computer. |
| **Artifact** | Something the assistant made in a chat, such as a document or a page, kept with its versions. |
| **Skill** | Instructions the assistant loads when a request matches. |
| **Cluster** (new) | A remote system that runs jobs: Slurm at first, Kubernetes later. It is not a computer in the sense above, and no galopin runs on it. |
| **Job** (new) | One piece of work submitted to a cluster, with the cluster's own id. |
| **Experiment** (new) | A question, the jobs run to answer it, and what was learned. It belongs to a project. |

## Context

- **A job outlives everything that starts it.** It can wait and run for days. Cerea can wake a chat when a background task or a coding session ends, but knows nothing of jobs. A coding session can leave `ssh … sbatch --wait` running, but then Cerea watches a local command and not the job: after 6 hours it no longer counts as work, a restart of the computer loses the wait, and a dropped connection can look like a failure.
- **Results get lost.** What was tried, with which settings, and what came out stays scattered over chats and terminals.
- **The owner's direction** (2026-12-27): a general remote compute tool, with credentials entered in a clean screen, **kept on the server**, used for the user and never shown to the model. Local ssh through galopin may be valid beside it. Experiment memory would be a skill and a tool, enabled in chosen projects.

OpenResearch solves both on one user's laptop. It stores the job's id, asks Slurm for the state, and keeps experiments in a local database. It has neither several users nor chat projects, so its design does not carry over as it is.

## The central question: where work lives

Cerea has two homes for work. A **project** lives on the server, can be shared and holds knowledge. A **workspace** lives on one user's computer and holds files. A chat can start a coding session, but the session does not know the project. An experiment needs both: its question and its result belong with the project, its code often sits in a workspace. The owner calls this the real difficulty, and notes that Claude's chat, Cowork and Code face it too.

| Option | What a user gets | What it costs |
|---|---|---|
| **A. The project is the home, and a workspace can be linked to it** (the link of ADR 0118) | Jobs and experiments are in the project, whoever started them. A coding session in a linked workspace can read and add to them. Users without a computer lose nothing. | One more thing to understand: the link. A workspace without one stays outside. Project content reaches a member's computer, and agents write to the project. |
| **B. Two homes, with a hand-over** (today) | Nothing new to learn. | Users carry results across themselves. Experiments split in two. |
| **C. Every coding session belongs to a chat** | One list, one home. | Sessions started on the computer, or without any chat, no longer fit. |
| **D. Every project gets a folder on the server** | Chat and agents work on the same files. | A file system to store, share and synchronise. Code still lives in Git and on computers, so it adds a third home. |

**Proposed: A.** It is the smallest step that gives an experiment one home, and it does not prevent D later. It would reopen the link of ADR 0118, which the owner parked, and go one step further: there, agents could only read from the project, and here they also add experiments. Membership is checked on every use, as in ADR 0118. It is not the project agent profile he removed on 2026-12-14 (ADR 0106): it chooses no computer, model or permission.

Jobs do not have to wait for this. **A job started from a chat needs no workspace:** the script and small inputs come from the chat, and run in a directory of their own on the cluster.

## Decision (proposed)

### 1. Credentials stay on the server

A user adds a cluster in **Resources**, as with a connector, and signs in there. The assistant sees the cluster's name and never the credential.

**How Cerea signs in depends on the site**, in this order of preference:

| Way | Where it fits | Unattended |
|---|---|---|
| **The site's own job API**, with a token | Sites running [FirecREST](https://eth-cscs.github.io/firecrest-v2/setup/arch/auth): [CSCS](https://docs.cscs.ch/services/firecrest), and [LUMI and Roihu](https://docs.csc.fi/supercomputing/firecrest/connecting/) | CSCS: yes, with an application's key and secret. Roihu: with a robot account, which belongs to a CSC project and not to a user, so it does not fit "one record for each user" as it is. LUMI: 24 hours, with a personal token |
| **A certificate for a key Cerea made** | Sites with short-lived ssh certificates, such as [CINECA](https://docs.hpc.cineca.it/general/access.html) (12 hours, after a browser sign-in with a second factor) | Until the certificate ends |
| **A key Cerea made**, whose public half the user registers | Sites that accept plain ssh keys and allow this use | Yes |
| **A Kubernetes token** limited to one namespace | Later | As long as the token lasts |

- **For ssh, Cerea makes the key itself**, one for each user and cluster. **It never takes a user's existing private key, password or one-time code.** Sites forbid sharing a private key: LUMI says it should be stored ["only on your local computer"](https://docs.lumi-supercomputer.eu/firststeps/SSH-keys). CSC says the same of access tokens, and means personal ones for personal use. **Whether a site accepts a key or a token held by a server is a question for that site**, before anything else.
- **For a certificate,** the user signs in on their own machine and has Cerea's public key signed (`step ssh certificate --sign`, [documented](https://smallstep.com/docs/step-cli/reference/ssh/certificate/)), then gives Cerea the certificate, which is useless without the key. **Not tried:** CINECA documents only certificates for new keys, so it may refuse to sign this one, and doing this every 12 hours is a chore.
- **Storage:** one record for each user and cluster, encrypted as connector sign-ins are (AES-256-GCM), but **with a key of its own** and not `CHAT_SECRET_KEY`. Never shared with a project, never sent back to the browser, deleted with the account.
- **Use:** a **separate service** opens the credentials and talks to the clusters. The chat server asks it for a job on behalf of a user. How the service checks by itself that the user really asked is **open**, and it decides how much the separation is worth. The sandboxes and the cloud environments cannot reach it.
- **The operator turns it on** and lists the clusters that may be reached, with their host keys. Off by default. Users cannot add an arbitrary host.

**What this does not protect.** The model never sees the credential, but a job runs with everything the user's account can do on the cluster, and its output comes back to the model. Hiding the key does not limit the job. Only the approval, where one is asked, and the account's own quota do.

### 2. The tool

- **Five actions:** submit a job, list jobs, read a job's state and log, fetch a small result file, cancel a job. **No open shell on the cluster** in the first version.
- **Submitting follows the chat's approval setting**, like any acting tool, with one exception: **a turn the chat starts by itself always asks before it submits**, also on Allow. Such a turn has just read a job's log, which may carry instructions planted by others. The card shows the cluster, the resources, the time limit and the whole script. Reading does not ask. Cancelling asks, except for a job this chat submitted.
- **The server follows the job without a model.** It asks the cluster at a modest pace, keeps the end of the log, and wakes the chat when the job ends, with the existing limit of 20 wake-ups an hour. Waking needs the user's background access; without it, the result waits in the chat.
- **When access runs out, the job is not marked as failed.** It shows "Needs sign-in" with the last known state. Cerea stops trying, so that the site does not lock the account, and says so once. After sign-in it asks Slurm's accounting what happened meanwhile.
- **Where it shows:** under **Background work** in the chat that started it.
- **Outside a project** the tool works the same, without experiments.

### 3. Local ssh through galopin, beside it

The same tool, with another way to the cluster: a paired computer runs the user's own `ssh`, with their own sign-in. It is for sites where a server cannot or may not sign in. No credential is stored on the server. Its limit is that jobs are followed only while that computer is on. Open point: as a background service, galopin may not see the user's ssh agent.

### 4. Experiments belong to the project

- **A skill and a tool.** The skill says when to open an experiment and how to write a finding. The tool reads and writes the records. Both are offered only in projects where the **owner of the project** turned **Experiments** on. Today skills are per user or for the whole deployment, so this switch is new (**Owner**).
- **Records live in Cerea's database**, keyed by project, as project notes are. They are not notes: notes are short, and all of them are sent with every message up to 8,000 characters. Experiments are looked up when needed, and the model is told only that they exist and how many.
- **Facts are written by code, not by the model:** who, when, the cluster, the script, the resources, the job's id, times, state and exit code. A coding session in a linked workspace adds the Git commit.
- **The model writes** the question and, when it is woken at the end, what was learned. The user can correct both. A failed attempt is kept, because it is worth as much.
- **Who can see what (Owner).** Proposed: every member sees the question, the outcome and the finding, **once the user who ran it shares them**. Until then the experiment is a draft only that user sees, because the model writes the finding from a private log. The script, the log and the result files stay with the user who ran the job, until they add them to **Project files**. This follows today's rule that a shared project shares its files and notes, not its chats.
- **What members write reaches other members' models.** Findings are marked as context and not as instructions, and keep their author.
- **Deleting** the project deletes its experiments. Jobs already running are not cancelled.

## Risks of keeping credentials on the server

The owner prefers this direction. These objections were raised against it, by the author of this draft and by an independent review with another model, and they stand whatever is chosen.

- **One break-in reaches every user's clusters.** An attacker who controls the credentials service, or the chat server if the service simply trusts it, can submit jobs as any user with a valid sign-in, at sites shared with other institutions. Encryption protects a stolen backup, not a server under someone's control. Short-lived credentials, a separate service and a list of clusters reduce the damage. They do not remove it.
- **It can weaken a site's second factor.** A lasting key or an application's secret works without the user. Sites may forbid it, so the operator has to ask before listing a cluster.
- **Cerea becomes something to audit.** Every use must be recorded, and one click must stop Cerea using a credential. That is only half of revoking: the key or the application stays valid at the site until the user removes it there, and Cerea has to say so, also when an account is deleted.
- **Maintenance.** Each site signs in its own way.

**In favour:** jobs are followed with every computer off, also from a phone and by users who have no computer paired. The strongest objection to the local way was exactly that it cannot do this.

## Alternatives considered

- **Local ssh only.** Safest, and the first proposal of this discussion. Kept as the second way (point 3), not as the only one.
- **An ssh key inside a cloud environment.** Rejected: ADR 0130 treats whatever such a container holds as held by an attacker.
- **A connector outside Cerea** (an MCP server for clusters). An operator can do this today without us, but it cannot wake the chat or record facts in a project.
- **A record file in the workspace.** Rejected: a project has no folder, other members would not see it, and chats without a computer could not use it.

## Not in this ADR

LaTeX documents rendered on the user's computer, stopping jobs automatically on bad results, and choosing the cheapest cluster.

## Questions for the owner

1. **Is option A right:** the project is the home, and a workspace can be linked to it?
2. **Should the other members of a shared project see each other's experiments,** once shared and without the scripts and logs, as proposed? And is the **Experiments** switch on a project acceptable as a new setting?
3. **Which site comes first?** One with a job API makes point 1 much simpler than one with 12-hour certificates.

## Order of work, if approved

1. Ask the first site what it allows, and try its sign-in by hand.
2. The credentials service and one way to sign in, with submit, follow and wake, in a chat.
3. Experiments in projects.
4. Local ssh through galopin, with the same tool.
5. The link between a workspace and a project, so that coding sessions take part.
