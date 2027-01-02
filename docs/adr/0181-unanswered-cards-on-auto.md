# ADR 0181: On Auto, a card nobody answers becomes a no

- **Status:** Proposed (2027-01-01). Nothing is built and no release is named: the owner keeps Auto as it is, the threshold and policy text (C486) apart, until its whole design is settled. The owner answered this ADR's three questions the same day (below).
- **Backlog:** C485.
- **Would extend:** ADR 0109 (Auto), ADR 0107 (the approval model allows or leaves it to the user; that does not change).
- **Related:** ADR 0156 (what the approval model reads), ADR 0173 (schedules), ADR 0106 (chats that start sessions), ADR 0180 (any supported agent).
- **Not covered:** how the approval model decides. Its question, threshold and policy are discussed separately, and this design works with any of them.

## Context

Auto saves most cards while the user is there. Left alone overnight, a session stops at the first card and waits until morning. The owner's rule (2027-01-01): "A no goes after a timeout, with an explanation to try a different way."

What the code does today (Cerea `9e1d2cd6a`; Vibe 3.2.9; goose 1.63.0):

| | opencode | goose | Vibe |
|---|---|---|---|
| How long a card waits | No limit in galopin or Cerea; galopin's code records that opencode sets none | No limit found in the code read | Its own limit is off in the `ask` mode galopin gives it (300 s in its "smart approve" mode) |
| What the agent is told after a no | galopin's own text, as the tool's error | Fixed text: the user declined, do not call this tool again, and if there is no other way, explain and STOP | Fixed text: the user rejected the call, provide an alternative plan |
| Can we send our own explanation with the no | Yes | No: the protocol (ACP) has no field for it | No, same reason |
| A message sent while it works | Joins the running turn | Waits for the turn to end | Waits for the turn to end |
| A question to the user | No limit | 270 s, then the agent is told nobody answered | 270 s, same |

The table covers the agent's own tools. Two kinds of card differ:

- **galopin's own cards** (for example, to message or start a session). galopin holds these calls itself, so our explanation can go with the no on every agent. According to galopin's code, Vibe ends such a call after 300 s.
- **Requests to another computer.** Their approval expires after 6 hours.

These limits were read in the code, not measured with a card left open for 10 minutes. That is the first check of a build.

Vibe already has this feature for its own users: a no after 300 s, and after 3 unanswered prompts in a row it refuses at once until the user acts. Its text is close to ours.

galopin already turns a user's Deny into "continue without this action, or try another approach" (`internal/backend/refusal.go`). That path can carry the new no. Its words cannot: they say the user declined, and here nobody did.

## Proposal

### When a card becomes a no

1. **Only on Auto, and only cards the user would have to answer.** Time starts when the card is shown, after the approval model has passed it on. Plan, Ask and Allow do not change. If the user moves the session to Ask while the card waits, it waits for them.
2. **The first card waits 10 minutes.** If it goes unanswered and the user has done nothing in Cerea for those 10 minutes, they count as away, and cards in all their sessions wait 1 minute. Cards already older than that are refused then. A user who is active elsewhere in Cerea is not away: each card still waits its 10 minutes.
3. **The user is back when they do something in Cerea:** answer a card, send a message, or use the mouse, keyboard or touch screen in the web page or the app. An open page alone does not count, since a laptop may stay open all night. Cards then waiting get a full 10 minutes from that moment.
4. **While the computer is disconnected, nothing is refused.** On reconnection a card waits at least 1 more minute.

### Questions from the agent

4a. **On Auto, a question nobody answers follows the times of rules 2 to 4** (owner, 2027-01-01). The agent is told that nobody answered, to take the most cautious option, and to say at the end which one it took. On goose and Vibe a question still ends after at most 270 s, as today.
    Two details are proposed here, not decided by the owner: an unanswered question counts as a refusal in rule 8, or a session that only keeps asking would never stop; and the card stays, so a late answer goes to the agent as a message.

### What the agent is told

5. The text says that nobody answered in time, so the action did not run; that this is not the user's decision; to find a safer way or leave the step and do the rest; **not to reach the same result by another route**; and to list at the end what was left out.
6. **opencode** gets it with the no. **goose and Vibe** get their own fixed text, then ours as a message when the turn ends. This matters most for goose, which is told to stop: our message starts it again. One message covers all the refusals of a turn. It restarts a session at most 20 times without the user, whatever the count in rule 8, so that "one edit, one refusal" cannot go on all night.
7. That message is marked as Cerea's, never as the user's own words, so the approval model does not read it as a request.

Rule 5 is an instruction, not a barrier. A model can ignore it, and the second route is then judged by Auto like any other command.

### When the job stops

8. **After 5 refusals in a row, the session stops** and the user is notified. Commands it runs in the background end too: the news of one ending would start the agent again.
9. **Refusals of cards that waited at the same time count as one.** Each later one adds one. So five sub-agents whose cards expire together count once, not five times.
10. **The count starts again after useful work:** a file edit that completed, or a command that ran and was not a plain read. Reads do not count, or an agent going round in circles would never stop. The count is for the whole session, sub-agents included, so one that makes progress keeps the job alive.

### The late yes

11. **The card stays**, marked "Not answered in time, so the agent went on without it". The same request refused twice is one card. It goes when the user closes it, or with the session.
12. **Allow** tells the agent it may do that step now if it is still needed. A session at work gets the message as in the table; one that ended or was stopped starts again. Several yeses close together go in one message.
13. **The yes is for that exact request, once.** Cerea keeps a fingerprint of the whole request (tool, command, folder, content of the edit). If the agent asks for the same thing it runs; anything else is judged as new. It holds for that session and its sub-agents, on that computer, and ends after 24 hours if unused. A request Cerea cannot read whole gets no late yes.
    The message to the agent is marked as Cerea's, as in rule 7, and the yes is not added to the approved commands the approval model reads: it must not widen to anything else.
14. **If it cannot apply, the card says so:** computer offline (the card stays), session deleted (the card goes), session moved to Plan (refused).
15. **Requests to another computer have no late yes.** Their approval is tied to the call that waited, which is gone. The agent has to ask again.

### Where it applies

16. **Sub-agents** follow the main session, as their permissions already do. The no goes to the sub-agent that asked.
17. **Schedules on Auto** follow the same rules. A run no longer waits for days, which today also makes the following runs skip. A schedule cannot be set to Allow
    today, and moves a session it reuses from Allow to Auto: backlog C491, separate from this ADR.
18. **A chat that started the session** is told how many steps were refused when the session ends.
19. **Chats themselves do not change.** Their scheduled runs already refuse what would need a card.
20. **Web and Mac app alike**, through `/api/v3`.
21. **No new setting.** The 10 minutes, 1 minute, 5 refusals and 24 hours are fixed.

## How it would be built

- **Cerea keeps the time**, not galopin: it knows when the card was shown and whether the user is there. Times, refused cards and late yeses are stored, so a restart does not lose them.
- **galopin** gains one kind of answer, "nobody answered", which can only refuse and uses the text above, also for its own cards. It also marks each completed command as a plain read or not, because Cerea never sees the ones that run without a card. A computer with an older galopin keeps waiting as today.
- **The late yes** is answered by Cerea as the user's own, as a click is, but without recording an approved command. The machine's fixed refusals still win.
- **The web page and the Mac app** report activity only while a card waits or the user counts as away, at most once a minute.
- **Agents the user set up themselves** (ADR 0180) may have their own limit, such as Vibe's 300 s. The shorter one wins.

## Risks

- **The result changes overnight.** The agent may pick a worse way around a refused step. The final list of what was left out is there to make that visible.
- **A late yes can be stale.** `bash deploy.sh` is the same request even if the agent has changed `deploy.sh` since. The card shows when it was asked and that work went on.
- **It does not reduce cards.** If the approval model refuses what the job depends on, the job ends early instead of waiting. How useful a night is still depends on the model.

## Alternatives considered

- **The user says they are away.** One more thing to remember, and a forgotten switch loses the night.
- **Refuse at once, with no card.** Attended sessions would lose the chance to answer.
- **Allow after the timeout.** Silence is not consent.
- **Turn on Vibe's own limit.** It covers one agent, does not know whether the user is in Cerea, and leaves no card for the morning.
- **Keep the time in galopin.** It does not know when the card was shown or whether the user is back.

## Decided by the owner (2027-01-01)

1. **A question from the agent times out too,** and the agent takes the most cautious option (rule 4a).
2. **After 5 refusals in a row the session stops** (rule 8). It does not refuse at once and go on, as Vibe does after 3. The price is that a long command still running in the background ends too.
3. **A late yes may restart a session that has ended** (rule 12).

These settle the design of this ADR only. They are not a go to build it.

## Checks before a release

- A card left open for more than 10 minutes on real opencode, goose and Vibe, then refused: the turn goes on.
- A real overnight-style job per agent with a step that is always refused: the rest is done and the step is listed as left out.
- The agent does not reach the refused result by another route, measured on a set of cases with a real model.
- Restart of Cerea, of galopin, and a dropped connection while a card waits.
- An unanswered question on each agent: it goes on with the cautious option and says so.
- A page left open and untouched does not count as the user being back.
