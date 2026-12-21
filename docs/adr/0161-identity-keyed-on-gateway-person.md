# ADR 0161: Cerea keys per-user data on the gateway person id; a merge becomes an alias

- **Status:** Accepted (owner, 2026-12-20: "Very much yes, to all of them"). The owner also approved running the re-key migration "tonight".
- **Related:**
  - ADR 0093 ("the gateway user id is the person"; merges, §7; erasure, §9);
  - ADR 0082 (the satellite and generic presets);
  - ADR 0153 (leases);
  - backlog C343.
- **Source:** the [architecture review of 2026-12-20](../../reports/2026-12-20-architecture-tech-debt.md), section 6.
- **Verified against:** Cerea `origin/main` `cdaf65b` and Pystino `origin/main` `82e129a` on 2026-12-21.

## Context

**Two user masters.**
- **Pystino.** Pystino's `users` table (`apps/gateway/src/gateway/models.py`) has a UUID `id`, unique on `(issuer, subject)`. A merge deletes the source row and records `user_merges(source_user_id, target_user_id)`. `/v1/me` reports `merged_from` with chains resolved (`merges.py`).
- **Cerea.** Cerea's `users` collection has its own `ObjectId` `_id`, and `gatewayUserId` (the Pystino id) is a field on it, with a unique partial index (`src/lib/types/User.ts`, `database.ts`). Every per-user row references the Cerea `_id`. About 45 types in `src/lib/types` declare `userId` or `ownerId` as `ObjectId` or `User["_id"]`.
- **The cost of a merge.** When Pystino merges two people, Cerea has to move data:
  - `identity/userKeyedCollections.ts` (1,257 lines) lists about 60 collections and GridFS buckets, each with a merge rule and an erase rule;
  - `identity/mergeChatUsers.ts` runs the move, and `gatewaySession.ts` folds strays in the background;
  - `identity/erasure.ts` resolves "the person" to a set of Cerea ids before it can erase.

**Deployments without a gateway exist.** `isGatewayPreset()` (`identity/gatewayLogin.ts`) is true when `OPENAI_BASE_URL` is set and `USE_USER_TOKEN=true`. The kit's `generic` preset ("the chat only, against any OpenAI-compatible endpoint with one shared key", `kit/configure` `PRESETS`) has no gateway and so no person id. `satellite` does have one: the central Pystino's.

**Constraints of the migration runner** (`src/lib/migrations/migrations.ts`):
- **It starts without being awaited** at boot (`hooks/init.ts`), so the chat serves requests while a migration runs.
- **It skips any migration that already has a `migrationResults` row**, including `failure` and `ongoing`. A failed routine is therefore never retried by the runner as it stands.
- **Its `withTransaction` gives no atomicity.** The routines do not receive the session, and the kit's Mongo is a standalone server.
- **The lock** (`migrations/lock.ts`) is a semaphore row with a 3-minute TTL, refreshed every 10 s while the runner holds it.

**Machines mid-migration.** The machine hello (`code/machines.ts`) reads the `codeDevices` row by `(userId, machineId)`, which is unique. Its write is pinned to the status and mode it read. A write that finds the row changed starts over, up to `HELLO_WRITE_ATTEMPTS = 4` times, then closes the link with 1013 ("try again"), and galopin reconnects.

## Decision

1. **The person key.**
   - On gateway presets (`homelab`, `team`, `enterprise`, `satellite`), the person key of every per-user row is the Pystino user id, stored as a string.
   - On the `generic` preset there is no gateway, so the key is Cerea's own `users._id`, stored as its hex string. The value is kept, so a generic install's rows keep pointing at the same account; only the type changes. With one type everywhere, the query code has no branch per preset.
2. **A merge is an alias row, not a data move.**
   - Cerea keeps `personAliases {from, to, at}`, written from the gateway's `merged_from` when the session check already sees it (`gatewaySession.ts`).
   - Reads use the person's id set (the person id plus its aliases), resolved once per request.
   - Writes use the person id only.
   - Moving an alias's rows onto the person id is optional background compaction. It reuses the merge rules already in `userKeyedCollections.ts`, which therefore stays, as does the erasure registry.
3. **One migration re-keys every collection in `userKeyedCollections.ts`.**
   - **What it rewrites:** the owner field of every entry, including the retired collections and the entries keyed by `_id` (`scheduleCounts`, which are re-inserted, not updated).
   - **What it leaves alone:**
     - GridFS entries whose owner key is a device or conversation id (`code:<deviceId>:<sessionId>`, `tool:<id>`);
     - rows keyed by an anonymous `sessionId`.
   - **`codeDevices`:** only `userId` changes. Every other field is kept unchanged, including `status`, `pairedAt` and `pairedVia`.
4. **The migration's properties:**
   - **Forward only.** There is no `down`, and rollback means restoring the backup (Decision 6).
   - **Idempotent.** Each row update is conditional on the old key, so a row already rewritten is skipped.
   - **Resumable.** It keeps its own progress record (per collection, last `_id` done) and does not rely on a `migrationResults` row. The runner gets a `runEveryTime` entry that returns at once once the record says done. Alternatively the runner is changed to retry `failure`.
   - **Locked.** It runs under the migrations lock. The lock is refreshed throughout, because a large install can take longer than the 3-minute TTL.
   - **MongoDB 4.4 compatible:**
     - batched `updateMany` and `bulkWrite` on one collection at a time;
     - insert then delete for `_id` keys;
     - no operators or commands newer than 4.4;
     - no transactions.
   - **Users the migration cannot map yet.** On gateway presets, a user with no `gatewayUserId` (no login since the gateway linked accounts) cannot be mapped. Their rows are re-keyed by the same routine, for that one user, at their next login. Users with `mergedInto` set are already folded, and they are skipped.
5. **Behaviour while the migration runs.**
   - Reads use `$in` over both keys. Mongo matches an `ObjectId` and a string in one `$in`.
   - A hello never inserts a second `codeDevices` row while a row under either key exists for that machine.
   - A hello that races the rewrite of its row loses its pinned write and retries. After 4 attempts it closes with 1013, and galopin reconnects. The owner accepted this.
6. **Backup first.**
   - The upgrade note requires a Mongo backup before the version that carries the migration starts. That means `cerea-backup now` where the backup sidecar runs (`kit/tools/backup`), or `mongodump` otherwise.
   - The sidecar is optional (`compose.override.example.yaml`). How the migration itself can tell that a backup was taken is not settled.
   - Rollback means restoring that backup and the previous image.
7. **Order.** The migration ships after the machine pairing change now in flight (backlog C343). It does not ship together with another migration that touches the same collections.

## Alternatives considered

- **Keep merging by moving rows** (today). This works, but every new per-user collection has to remember a merge rule, and a merge stays a long data move.
- **Store the gateway id beside the Cerea id and translate at the edges.** This leaves two masters and the same merge problem.
- **Keep `ObjectId` on the generic preset.** That means two key types in every query helper. Rejected for one string type.
- **A lazy, per-user re-key at login only.** This avoids a long migration, but mixed keys would then last indefinitely. It is kept only for users who cannot be mapped yet (Decision 4).

## Consequences

- A Pystino merge costs one alias row in Cerea. Erasure resolves the person from the id set instead of searching `users`.
- **Risk is high.** The migration touches every per-user row. The type change reaches about 45 declarations and every query that builds `new ObjectId(userId)`. The specs for merge, erasure and the hello must stay green, and a dry-run count per collection (the existing `count` functions) is logged before writing.
- A satellite keys its rows on the central Pystino's id. A satellite moved to another centre would need a re-key, which is not designed here.
- Session cookies and `sessions.userId` are re-keyed too, so nobody is logged out. This is to be confirmed in the build against `sessions` handling.

## Steps

1. Change the types to a `PersonId` string. Add a resolver for the person id set, and `personAliases`.
2. Write the routine: dry-run counts, batched conditional rewrites, a progress record, and lock refresh. Add specs that kill it midway and resume.
3. Change the hello lookup and the read paths to the dual-key `$in` for the migration window.
4. Write the upgrade note: backup first, the expected duration per million rows (to be measured), and rollback by restore.
5. Afterwards, remove the dual-key reads and turn `mergeChatUsers.ts` into alias writing plus optional compaction.
