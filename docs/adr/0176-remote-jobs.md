# ADR 0176: Remote jobs from a chat

- **Status:** Proposed, **to be reviewed** (2026-12-27, revised on 2026-12-27 and 2026-12-28 with the owner's remarks). A draft that records options. Nothing here is agreed or approved for building, and the owner wants time to think before choosing.
- **Split on 2026-12-28:** this ADR also held local folders and LaTeX, now [ADR 0177](0177-chat-in-a-folder.md), and experiments, now [ADR 0179](0179-experiments-in-a-project.md).
- **Backlog:** C445; the JupyterHub connector (section 3) is C450. The server-side way touches C148 (secret manager).
- **Part of:** [The big office work and scientific research overhaul](../../reports/office-and-research-overhaul.md), which also defines the words used here.
- **Builds on:**
  - ADR 0064: connector sign-ins, kept encrypted on the server;
  - ADR 0102: connectors on the user's own computer;
  - ADR 0106 and ADR 0143: a chat is woken when work it started ends;
  - ADR 0153: durable runners on the server.
- **Based on:** reading Cerea at `1a9e051`, [OpenResearch](https://github.com/alphaXiv/OpenResearch) at `c4803af`, and public documentation. **Nothing was run, and no cluster was contacted.** The sources for section 3 are named there.

## Context

- **A job outlives everything that starts it.** It can wait and run for days. Cerea can wake a chat when a background task or a coding session ends, but knows nothing of jobs. A coding session can leave `ssh … sbatch --wait` running, but then Cerea watches a local command and not the job: after 6 hours it no longer counts as work, a restart of the computer loses the wait, and a dropped connection can look like a failure.
- **What the owner has said** (2026-12-27):
  - A general remote compute tool could be useful, with credentials entered in a clean screen and never shown to the model. **A server-side one, for ssh, Slurm and Kubernetes, should not be ruled out.** That is not a wish to keep credentials on the server for its own sake. Local ssh through galopin may be valid too.
  - **Cerea is a product and not an internal tool.** It supports Slurm over ssh, and nothing specific to one facility.
- **What the owner has said since** (2026-12-28):
  - Local ssh and ssh from the server are different tools for different needs and constraints.
  - In a shared project, the settings of a place to run may be shared. Credentials never are: each member brings their own.
  - Secrets management (C148) comes before building any of this.
  - Users should reach their own JupyterHub (section 3).

OpenResearch solves this on one user's laptop. It stores the job's id and asks Slurm for the state. It does not have several users, so its design does not carry over as it is.

Everything below is proposed, apart from what the owner has said.

## 1. Reaching a cluster: two ways, neither excluded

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

## 2. The tool

- **Five actions:** submit a job, list jobs, read a job's state and log, fetch a small result file, cancel a job. Fetching is limited to the job's own directory, without following links; any other path asks. **No open shell on the cluster** in the first version.
- **Submitting follows the chat's approval setting**, like any acting tool, with one exception: **a turn the chat starts by itself always asks before it submits**, also on Allow. Such a turn has just read a job's log, which may carry instructions planted by others. **Open:** the log stays in the conversation, so on Allow a later turn could still act on it without a card. Asking always, once a chat has read a job's output, would close that and add cards. The card shows the cluster, the resources, the time limit and the whole script. Reading does not ask. Cancelling asks, except for a job this chat submitted.
- **The job is followed without a model,** by galopin or by the server, depending on the way in. It asks the cluster at a modest pace, keeps the end of the log, and wakes the chat when the job ends, with the existing limit of 20 wake-ups an hour. Waking needs the user's background access; without it, the result waits in the chat.
- **When access runs out, the job is not marked as failed.** It shows "Needs sign-in" with the last known state. Cerea stops trying, so that the cluster does not lock the account, and says so once. After sign-in it asks Slurm's accounting what happened meanwhile.
- **Where it shows:** under **Background work** in the chat that started it.
- **Outside a project** the tool works the same. In a project with experiments turned on, the facts of the job are also recorded there ([ADR 0179](0179-experiments-in-a-project.md)).
- **A job needs no folder.** Its script and small inputs can come from the chat, and run in a directory of their own on the cluster. So remote jobs do not have to wait for [ADR 0177](0177-chat-in-a-folder.md).

## 3. Another place to run: the user's own JupyterHub

**What the owner wants** (2026-12-28): Cerea users reach their own servers on a JupyterHub, also where the hub has no MCP server installed, through one hosted with Cerea. They can manage those servers (start and stop them), and not only run code inside one. It is one of the places to run in Experiments ([ADR 0179](0179-experiments-in-a-project.md)). **Hosting a hub is out of scope.** This is on the plan and the backlog (C450), without a priority or a go to build.

**What exists** (code read on 2026-12-28, nothing run). No ready-made project was found that does all of it:

| Project | What fits | What does not |
|---|---|---|
| [datalayer/jupyter-mcp-server](https://github.com/datalayer/jupyter-mcp-server) (BSD-3-Clause, `cf7ecf1`) | Runs code from outside the hub, in a user's running server. | Does not start or stop servers. Its notebook tools need an extra package in the user's server. The address and the notebook state are shared by the whole process, so its documentation asks for one process per user. |
| [maniaclab/af-jupyterhub-mcp](https://github.com/maniaclab/af-jupyterhub-mcp) (Apache-2.0, `a94a5d4`) | Creates, lists, stops and deletes a user's named servers through the hub's own API, with the user's token on each call. | Its notebook tools need jupyter-mcp-server inside the user's image. Its images, sites and resource options are made for one facility. |

**Proposed, not decided by the owner:** one small MCP server of our own, hosted with Cerea as an optional service. It takes the second project's design for managing servers and signing in, and the first one's way of running code from outside. It keeps nothing between users: each call carries the user's own token, and the model never sees it.

**To settle in the design:**

- **Sign-in:** a token the user creates on the hub and pastes, or OAuth, which needs the hub's administrator to register Cerea.
- **The address:** who sets it, the operator or the user, and which addresses are refused when a user can choose. Otherwise it could be used to reach the operator's internal network.
- **Which servers:** a user's default server, named servers (which a hub may not offer), or both.
- **Start options** (image, memory, GPU) differ on every hub. Begin with the hub's defaults.
- **Lost output:** when the connection drops, what the code printed can be lost. Long runs have to write to files.
- **Approvals:** proposed as in section 2: starting a server, stopping it and running code follow the chat's setting, and reading does not ask. Deleting a server always asks.
- **Following a long run:** a connector cannot wake the chat or record an experiment by itself. Whether Cerea follows such a run as it follows a job is open.

## Risks of the server-side way

Raised by the author of this draft and by an independent review with another model.

- **One break-in reaches many clusters.** An attacker who controls the credentials service, or the chat server if the service simply trusts it, can submit jobs as any user who stored a credential. Encryption protects a stolen backup, not a server under someone's control.
- **A lasting key works without the user,** so it can weaken a cluster's second factor, and some clusters may forbid it. That is for the user and the operator to judge.
- **It has to be audited.** Every use is recorded, and one click stops Cerea using a credential. That is only half of revoking: the key stays valid on the cluster until the user removes it there, and Cerea says so.

**In favour:** jobs are followed with every computer off, also from a phone, and by users who have no computer paired. That is the main weakness of the other way.

## Alternatives considered

- **Ruling out one of the two ways.** Each covers what the other cannot.
- **Support for the APIs of particular facilities in Cerea.** Rejected by the owner: at most plugins, written by others.
- **An ssh key inside a cloud environment.** Rejected: ADR 0130 treats whatever such a container holds as held by an attacker.
- **A connector outside Cerea** (an MCP server for clusters). An operator can do this today without us, but it cannot wake the chat or record facts in a project's experiments. The JupyterHub connector of section 3 has the same limit, which is why that point is open there.

## Not in this ADR

Stopping jobs automatically on bad results, and choosing the cheapest cluster.

## Open, to think about

Nothing is waiting on these.

1. Through the user's computer or from the server: which first? The owner sees them as two tools for different needs.
2. Once a chat has read a job's output: ask before every submission, or only in turns the chat starts by itself?
3. For the server: how does the separate service check by itself that the user really asked?
4. JupyterHub: the points listed at the end of section 3.
