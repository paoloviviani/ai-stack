# ADR 0154: One approval decision function for the chat

- **Status:** Accepted (owner, 2026-12-20: "Very much yes, to all of them").
  - **Built:** Cerea PR [#747](https://github.com/paoloviviani/Cerea/pull/747) (merged 2026-12-21, released in Cerea 0.95.0).
- **Governing ADRs, none of whose rules change:**
  - ADR 0075 (the tool-calling permission framework);
  - ADR 0123 (Allow is allow);
  - ADR 0131 (the browsing agent asks only for real effects);
  - ADR 0141 (code mode);
  - ADR 0143 (background tasks);
  - ADR 0147 (chat tool permissions).
- **Related:** ADR 0097 and ADR 0107 (galopin's permission handling).
- **Source:** the [architecture review of 2026-12-20](../../reports/2026-12-20-architecture-tech-debt.md), section 4.

## Context

The rules are coherent on paper, but the decision "run, ask, review or refuse" is computed in many places:
- `textGeneration/toolApprovalPolicy.ts` and `textGeneration/mcp/toolInvocation.ts` (the main chat);
- `browser/playwrightGate.ts` and `browser/policy.ts` (the browser);
- `codeExecution/nestedApproval.ts` (code mode);
- `schedules/grants.ts` and `schedules/permission.ts`;
- `backgroundTasks/runner.ts` (`needs_user`);
- `builtinTools/subAgentApprovals.ts`;
- `code/relay/cards.ts`.

The words `scheduledRun`, `unattended`, `needs_user` and `parkApprovals` appear in about 25 server files. Each new run kind (background tasks, code mode, schedules) touched all of them, and the cost of a miss is a tool that runs without the approval its run kind requires, or a card that nobody can answer.

## Decision

1. **One pure function:** `decide(runKind, toolFacts, settings, grants)`, returning one of `run`, `card`, `review`, or `refuse(message)`.
   - **Run kinds:** interactive, sub-agent, background, scheduled, nested code.
   - **Tool facts:** what the connector says (read-only, destructive), whether the card always confirms, the browser's action class, and similar facts already computed today.
   - **Settings and grants:** the administrator's choice of Allow or Auto, the user's mode (Ask or Allow), schedule grants.
   - **No side effects:** no database, no network. The reviewer call (Auto) and the card are performed by the caller after `review` or `card`.
2. **The enforcement points stay where they are and call it.** Parking an approval, showing a card, calling the reviewer and telling the model "this run is unattended" remain in their current places. What moves is the question.
3. **No rule changes.** Read-only tools still always run (0147). Allow is still allow (0123). Auto still escalates and never refuses by itself (0147). Scheduled runs still never ask (0147). The browser still asks only for real effects (0131). Cards that always confirm still always confirm. Where the code today disagrees with these ADRs, the difference is reported as a finding and decided separately, not changed silently by the refactor.
4. **galopin's `internal/decide` stays separate.** It is the machine's own veto on the user's computer and must not depend on the server's idea of a run kind.
5. **A table-driven test** covers every combination of run kind, tool facts and settings against the rules above. It is written first, from today's behaviour, and checked against the ADRs.

## Alternatives considered

- **Keep adding branches per run kind.** What we do now; the cost grows with each kind.
- **A policy engine (OPA, Cedar).** Heavy for about a dozen rules that are tied to Cerea's own concepts, and it would add a runtime and a language to maintain.
- **Merge galopin's decision into it.** Rejected: the machine's veto is on purpose independent of the server.

## Consequences

- A new run kind or a new tool fact is one change in one function, with its table of tests.
- The 25 files lose their own copies of the decision, which shrinks the places where a rule can be forgotten.
- Risk is medium: this is the permission path. The table test first, then one enforcement point at a time.
- The refactor may expose places where behaviour has drifted from the ADRs. Those are listed for the owner, not fixed quietly.
