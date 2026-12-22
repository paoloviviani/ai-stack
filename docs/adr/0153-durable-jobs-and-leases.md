# ADR 0153: Durable jobs and leases: one module per application

- **Status:** Accepted (owner, 2026-12-20: "Very much yes, to all of them").
  - **Built:** Cerea PR [#743](https://github.com/paoloviviani/Cerea/pull/743) and Pystino PR [#127](https://github.com/paoloviviani/Pystino/pull/127) (merged 2026-12-21, released in Cerea 0.95.0 and Pystino 0.46.0).
- **Related:**
  - ADR 0143 (background tasks);
  - ADR 0106 (chat wakes, wake-on-session-end);
  - ADR 0135 (live documents and snapshots);
  - ADR 0115 (sandboxes);
  - ADR 0004 (the gateway runtime) and ADR 0006 (Valkey for counters).
- **Source:** the [architecture review of 2026-12-20](../../reports/2026-12-20-architecture-tech-debt.md), section 2.

## Context

**Cerea has four durable runners,** each with its own claim, lease, heartbeat and recovery:
- background tasks: `src/lib/server/backgroundTasks/store.ts` (`heartbeatAt`);
- schedules: `schedules/scheduler.ts` (`leaseUntil`, `leaseOwner`);
- chat wakes: `code/chatWake.ts` (`leaseUntil` and `attempts`);
- parked calls: `generation/parkedSweeper.ts`.

It has **four more lease locks:** live documents (`documents/live/turnLock.ts`), artifact edits (`artifactEdits/lockTarget.ts`), browser leases (`browser/lease.ts`) and migrations (`src/lib/migrations/lock.ts`). About twenty `setInterval` loops also run in the process.

**Pystino has about twelve background services** written one by one: `fx.py`, `erasure.py`, `retention.py`, `provider_credit.py`, `failover_notice.py`, `quota/auto_reconcile.py`, `quota/notifications.py`, `directory/service.py`, `metrics.py` and four configuration pollers. It runs two workers by default (`apps/gateway/Dockerfile`), and the guard against double work differs per loop: a Valkey lock (directory sync), `FOR UPDATE SKIP LOCKED` (erasure), or nothing. A `loops.py` with the stop logic exists but is not the base of the others.

The same questions (who owns the work, what if the owner dies, how many retries, when is it dead, how does shutdown stop between passes) are answered four times in Cerea and about twelve times in Pystino, with different vocabulary and different bugs.

## Decision

**Cerea**
1. One internal **jobs module**: claim with a lease, heartbeat, attempts with backoff, a dead state, and stop between passes. Roughly 300 lines, in-house, over Mongo.
2. One **lease primitive** over Mongo (acquire, renew, release, expiry, owner id).
3. **Port one runner at a time,** with its existing specs green and unchanged in meaning: background tasks, schedules, chat wakes, parked calls. The four lease locks (live documents turn lock, artifact edit lock, browser lease, migrations lock) use the lease primitive.

**Pystino**
4. One **`PeriodicService` base** for the background loops, grown from the stop logic in `loops.py` (interval, jitter, stop between passes, error counting, metrics).
5. One **single-execution rule across workers:** a Postgres advisory lock taken by the base class. It replaces the per-loop guards, including the Valkey lock for directory sync, so Valkey is no longer needed for locking (it stays for counters, ADR 0006). Passes that only refresh a per-worker cache stay per worker. The failover notice also stays per worker for now: it drains a per-process tally, so a lock would drop the other workers' failures; sharing that tally is a separate change.

Semantics of each runner (parked approvals, resumable threads, erasure's row claiming) do not change. A loop that needs row-level claiming (`SKIP LOCKED`) keeps it inside its own work.

## Alternatives considered

- **Agenda or Pulse (Mongo job libraries).** Close to what Cerea needs, but the runners' semantics are specific (parked approvals, resumable threads, per-chat caps), so most of the code would be wrapped around the library anyway, and it adds a dependency whose maintenance we do not control.
- **pg-boss (Postgres).** Good library, but Cerea's state is in Mongo; it would put jobs in a different database from the records they act on.
- **DBOS Transact or another durable-execution engine.** Only makes sense if Cerea's state moves to Postgres.
- **Do nothing.** Each new background feature adds a fifth runner or a thirteenth loop.

Rejected now, not forever: **revisit if Cerea moves to Postgres,** when a standard library becomes the better answer.

## Consequences

- A fix to lease expiry or retry applies to every runner at once; a new background feature is configuration, not a new runner.
- Concurrency risk is real: each port is its own change, keeps the old specs green, and adds a test where two workers race.
- In Pystino, a worker that dies while holding an advisory lock releases it with its connection, so no lock expiry is needed there.
- Cerea's single-replica deployment is unchanged. The lease primitive does not make multiple replicas safe by itself: in-process maps (machine links, relay registry) are a separate question.
- The about twenty cache and cleanup `setInterval` loops in Cerea that need no durability are not moved to the jobs module; only loops that need an owner, a lease or a retry are.
- Effort about one to three weeks per application, risk medium.
