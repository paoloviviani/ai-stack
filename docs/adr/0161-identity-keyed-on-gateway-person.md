# ADR 0161: Cerea keys per-user data on the gateway person id; a merge becomes an alias

- **Status:** Accepted (owner, 2026-12-20: "Very much yes, to all of them"). The owner also approved running the re-key migration "tonight".
  - **Re-key built and switched on, released in Cerea 0.95.0** (`personAliases`, Decision 2, is not built: a merge still moves rows): the engine in Cerea PR [#749](https://github.com/paoloviviani/Cerea/pull/749) (with [#755](https://github.com/paoloviviani/Cerea/pull/755), [#757](https://github.com/paoloviviani/Cerea/pull/757)), the owner-key retype in [#769](https://github.com/paoloviviani/Cerea/pull/769), [#770](https://github.com/paoloviviani/Cerea/pull/770), [#773](https://github.com/paoloviviani/Cerea/pull/773) and [#781](https://github.com/paoloviviani/Cerea/pull/781), the checks before the switch in [#785](https://github.com/paoloviviani/Cerea/pull/785), and the switch in [#786](https://github.com/paoloviviani/Cerea/pull/786), merged 2026-12-22 with the operator steps in [#787](https://github.com/paoloviviani/Cerea/pull/787). It rewrites a deployment's data at the first start of the release that carries it: stop the chat, back up, upgrade; going back means restoring the backup (Cerea `kit/README.md` and `docs/dev/person-key.md`).
  - **Tried:** on a copy of a real database (13 users, 534 owner fields, 0.94 s, nothing left over), on built images with the process killed halfway, and on MongoDB 4.4. Going back to 0.94.1 worked too. Not tried: several replicas, files in S3 (upgrade and going back), a kill during an account merge.
  - **Known limit:** a file version uploaded during the moments its account is being merged can be lost (backlog C366).
- **Related:**
  - ADR 0093 ("the gateway user id is the person", decision 4; merges, decision 6 and §7 of its design report; erasure, decision 8 and §9 of the design). This ADR amends its chat-side merge (design §7.2);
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

**Deployments without a gateway exist.** `isGatewayPreset()` (`identity/gatewayLogin.ts`) is true when `OPENAI_BASE_URL` is set and `USE_USER_TOKEN=true`. It is what the code already branches on for login. The kit's `generic` preset ("the chat only, against any OpenAI-compatible endpoint with one shared key", `kit/configure` `PRESETS`) has no gateway and so no person id. `satellite` does have one: the central Pystino's.

**Constraints of the migration runner** (`src/lib/migrations/migrations.ts`):
- **It starts without being awaited** at boot (`hooks/init.ts`), so the chat serves requests while a migration runs.
- **It skips any migration that already has a `migrationResults` row**, including `failure` and `ongoing`. A failed routine is therefore never retried by the runner as it stands.
- **Its `withTransaction` gives no atomicity.** The routines do not receive the session, and the kit's Mongo is a standalone server.
- **The lock** (`migrations/lock.ts`) is a semaphore row with a 3-minute TTL. The runner already refreshes it every 10 s while it holds it (`migrations.ts`, `refreshLock` on a `setInterval`), so a long migration does not lose the lock by running past the TTL.

**Unique indexes that include the owner field** (`database.ts`), for example:
- `{userId: 1}` unique on `connectorSwitches`, `agentReviewUserSettings`, `scheduleGrants`, and sparse on `settings`;
- `{connectorId, userId}` on `mcpTokens`; `{scope, userId, name}` on `skills`; `{userId, nameKey}` (partial) on `customModels`;
- `{userId, deviceId, sessionId}` on `agentSessionChats` and `codeSessionConnectors`, `{userId, deviceId, sessionId, turn, path}` on `codeReviewMarks`, `{conversationId, userId, url}` on `webFetchCache`, `{userId, machineId}` on `codeDevices`.

Because the chat serves while the migration runs, a write in that window that upserts under the new key does not match the old-key row, creates a second row, and the migration's rewrite of the old row then fails with E11000 (duplicate key).

**Background stray folding.** `gatewaySession.ts` (`foldMergedIdentities`) launches `mergeStrays` → `mergeChatUsers` off the request path when the gateway reports a newer `merged_at`. It moves rows between owner keys, so it would race the rewrite.

**Machines mid-migration.** The machine hello (`code/machines.ts`) reads the `codeDevices` row by `(userId, machineId)`, which is unique. Its write is pinned to the status and mode it read. A write that finds the row changed starts over, up to `HELLO_WRITE_ATTEMPTS = 4` times, then closes the link with 1013 ("try again"), and galopin reconnects.

## Decision

1. **The person key.** The choice is keyed on `isGatewayPreset()`, not on the kit's preset names, so a deployment outside the kit gets the same answer.
   - When `isGatewayPreset()` is true (in the kit: `homelab`, `team`, `enterprise`, `satellite`), the person key of every per-user row is the Pystino user id, stored as a string.
   - When it is false (in the kit: `generic`), there is no gateway, so the key is Cerea's own `users._id`, stored as its hex string. The value is kept, so such an install's rows keep pointing at the same account; only the type changes. With one type everywhere, the query code has no branch per preset.
   - **Switching an install between the two.**
     - *No gateway → gateway:* the users' keys are hex `_id` strings, and the gateway ids are not known until each person signs in through the gateway. The first boot with `isGatewayPreset()` true flags every user without a `gatewayUserId` as unmapped (Decision 4): their rows are re-keyed by the per-user routine at their first gateway login, and reads match their old key too until then.
     - *Gateway → no gateway:* the rows stay keyed on the Pystino id, which is still stored in `users.gatewayUserId`. The person key of an existing user stays that string; only new users get their hex `_id`. The resolver reads the key from the user record (`gatewayUserId` if set, else the hex `_id`), never from the current mode, so nothing is re-keyed and nothing is orphaned. Merges stop arriving, because there is no gateway to report them.
2. **A merge is an alias row, not a data move.**
   - Cerea keeps `personAliases {from, to, at}`, written from the gateway's `merged_from` when the session check already sees it (`gatewaySession.ts`).
   - Reads use the person's id set (the person id plus its aliases), resolved once per request.
   - Writes use the person id only.
   - Moving an alias's rows onto the person id is optional background compaction. It reuses the merge rules already in `userKeyedCollections.ts`, which therefore stays, as does the erasure registry.
3. **One migration re-keys every collection in `userKeyedCollections.ts`.**
   - **What it rewrites:** the owner field of every entry, including the retired collections and the entries keyed by `_id` (`scheduleCounts`: an upsert of the row under the new `_id`, then a delete of the old one, never insert-then-delete, so a row that a window-time write already created under the new key is merged into rather than duplicated).
   - **What it leaves alone:**
     - GridFS entries whose owner key is a device or conversation id (`code:<deviceId>:<sessionId>`, `tool:<id>`);
     - rows keyed by an anonymous `sessionId`.
   - **`codeDevices`:** only `userId` changes. Every other field is kept unchanged, including `status`, `pairedAt` and `pairedVia`.
   - **Collisions on a unique index are a merge, not an error.** For every collection whose unique index includes the owner field (listed in Context), the migration treats E11000 on a rewrite as "a row under the new key already exists" and applies that collection's existing merge rule from `userKeyedCollections.ts` to the pair, the old-key row playing the stray and the new-key row the target:
     - `reassign-unique-keep-target` (`connectorSwitches`, `mcpTokens`, `agentSessionChats`, `codeSessionConnectors`, `codeReviewMarks`, `codeDevices`) and `keep-target-delete-stray` (`settings`, `agentReviewUserSettings`): the new-key row is kept, the old-key row is deleted;
     - `delete-stray` (`scheduleGrants`): the old-key grant is dropped as the merge drops it;
     - `reassign-unique-rename` (`skills`, `customModels`): the old-key row is renamed until unique, then re-keyed, so no content is lost;
     - `scheduleCounts` (`no-op` in the registry, because the count is derived from `schedules`): both rows are dropped and the count is re-seeded from `schedules`, as the `schedules` merge rule already does.
     The rule kinds already exist and are tested by `mergeChatUsers`; the migration calls them per collision, not per user. A collection with a unique owner index and no collision rule fails the guard spec, as a missing merge rule does today.
4. **The migration's properties:**
   - **Forward only.** There is no `down`, and rollback means restoring the backup (Decision 6).
   - **Idempotent.** Each row update is conditional on the old key, so a row already rewritten is skipped.
   - **Resumable.** It keeps its own progress record (per collection, last `_id` done) and does not rely on a `migrationResults` row. The runner gets a `runEveryTime` entry that returns at once once the record says done. Alternatively the runner is changed to retry `failure`.
   - **Locked.** It runs under the migrations lock, which the runner already refreshes every 10 s (Context). Nothing new is needed for a run longer than the 3-minute TTL. The per-user routine (unmapped users, below) takes its own per-user lock instead.
   - **MongoDB 4.4 compatible:**
     - batched `updateMany` and `bulkWrite` on one collection at a time;
     - upsert then delete for `_id` keys;
     - no operators or commands newer than 4.4;
     - no transactions.
   - **Users the migration cannot map yet.** When `isGatewayPreset()` is true, a user with no `gatewayUserId` (no login since the gateway linked accounts) cannot be mapped. The migration flags them (`users.personKeyPending: true`) and counts them in its log. Their rows are re-keyed by the same routine, for that one user, at their next login, which clears the flag. Users with `mergedInto` set are already folded, and they are skipped.
5. **Behaviour while the migration runs.**
   - **Reads** use `$in` over both keys. Mongo matches an `ObjectId` and a string in one `$in`.
   - **Writes match either key and set the new key** (the old key is the `ObjectId` during the migration, and the hex string for a user flagged unmapped after a switch to the gateway). Every update and upsert of a per-user row filters on `{owner: {$in: [oldKey, newKey]}}` (plus the rest of its key) and `$set`s the owner field to the new key. A window-time write therefore re-keys the row it touches instead of creating a second one, and the migration's conditional rewrite then finds nothing to do for that row. Any E11000 that still happens (two writes racing) is handled as in Decision 3.
   - A hello never inserts a second `codeDevices` row while a row under either key exists for that machine.
   - **Background stray folding is paused.** While the migration's progress record says it is not done, `foldMergedIdentities` in `gatewaySession.ts` does not call `mergeStrays`; it leaves `lastMergeSyncAt` unstamped so the fold runs at the first session check after the migration finishes. Login-time merges are paused the same way. A merge reported in the window is therefore late, never lost.
   - A hello that races the rewrite of its row loses its pinned write and retries. After 4 attempts it closes with 1013, and galopin reconnects. The owner accepted this.
6. **Backup first.**
   - The upgrade note requires a Mongo backup before the version that carries the migration starts. That means `cerea-backup now` where the backup sidecar runs (`kit/tools/backup`), or `mongodump` otherwise.
   - **Nothing in the migration checks that a backup exists.** The sidecar is optional (`compose.override.example.yaml`), and no new setting is added to acknowledge one. The safeguards are the upgrade note and the release evidence report, which both require a backup; the live upgrade of the owner's deployment happens on the owner's go anyway.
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
2. Write the routine: dry-run counts, batched conditional rewrites, the E11000 collision rules per collection, and a progress record (the runner's existing 10 s lock refresh covers long runs). Add specs that kill it midway and resume, and specs that create a new-key row during the window for each collection with a unique owner index.
3. Change the hello lookup, the read paths and the write paths to the dual-key filter for the migration window, add the E11000 collision handling, and pause stray folding while the migration runs.
4. Write the upgrade note: backup first, the expected duration per million rows (to be measured), and rollback by restore.
5. Afterwards, turn `mergeChatUsers.ts` into alias writing plus optional compaction. The dual-key reads are removed only when the count of users with `personKeyPending` is zero (counted by a query, logged at boot and shown on the admin status). Until then, the old-key read path (the `ObjectId`, or the hex string after a switch to the gateway) stays, but only for users so flagged; everyone else reads the new key alone.
