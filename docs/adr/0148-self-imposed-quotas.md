# ADR 0148: Self-imposed quotas for users and API keys

- **Status:** Accepted (owner, 2026-12-18), with the decisions below. Released in Pystino 0.43.0 (#106 backend, #110 console).
- **Owner's words (2026-12-18):** "user self-imposed quotas. same options as global ones, but applying only to the user, and also the possibility to impose per API key."
- **Related:** ADR 0009 (all matching rules must pass), ADR 0025 (calendar periods), ADR 0052 (quota notifications), ADR 0098 (per-member and per-user rules), ADR 0096 (capabilities), backlog L5 (console: one Quotas page, Pystino #108, released in 0.43.0).

## Context

A quota rule (`limit_rules`) has a scope: global, group, user or api_key. The engine already enforces user and api_key scopes, and the admin API can create them. Only an administrator can: `POST /api/admin/limits`. A user can read the rules that constrain them (`GET /api/me/limits`, which leaves out API-key rules) but cannot add one.

Users want to cap themselves: "at most EUR 5 a month on my own", "this CI key at most 200 requests an hour, and never the expensive model".

## Decision

1. **A self-imposed quota is an ordinary rule with a marker.** New column `limit_rules.self_imposed` (boolean, default false, migration 0096). It is part of the identity unique index, so a user may hold the same metric and window as an admin rule without a conflict. No new table and no new engine path: the engine counts and refuses exactly as for an admin rule.
2. **Same options as an admin rule:** metric (requests, tokens, cost, own-search requests), rolling window or calendar period, optional provider or model filter, name, active flag. The filter checks are the admin ones (shared code).
3. **Scope is fixed by the route, never by the body:** the caller (scope `user`, scope id the caller), or one API key the caller owns (scope `api_key`). Not group, not global, not per-member, not per-user, and never `overrides_each_user`.
4. **A self quota can only tighten.** Rules are additive and all matching rules must pass (ADR 0009), so adding one can never raise an admin ceiling; this is the engine's existing property and needs no extra check. A self quota above an admin ceiling is inert; the lower ceiling wins. Users cannot edit, deactivate or delete a rule that is not self-imposed, nor touch another user's rules or keys (404).
5. **API routes** (self-service, same dependency as the other `/me` routes): `POST /api/me/limits`, `PATCH /api/me/limits/{id}`, `DELETE /api/me/limits/{id}`. A key rule is the same `POST` with `api_key_id` in the body (an owned key, else 404). `GET /api/me/limits` returns self rules with `self_imposed: true`, and `GET /api/me/keys/{key_id}/limits` lists a key's rules. As on the admin route, window, filter and scope are not editable afterwards (they decide the counter): delete and recreate.
6. **Administrators see them and keep control.** The admin listing carries `self_imposed`; an admin may delete or deactivate one (a user who locked themselves out). The console marks them.
7. **No new setting.** Built-in bound: at most 20 self-imposed rules per user, so an account cannot fill the rules table. A constant, not a knob. The counter is seeded from the ledger like any rule.
8. **Cleanup.** `scope_id` is not a foreign key, so deleting an API key permanently, or erasing a user, deletes their self-imposed rules in the same transaction.
9. **Out of scope:** BYOK usage is in no quota, so a self rule never counts it (as for admin rules). Quota notifications (ADR 0052) work on any rule that constrains the caller and apply unchanged.
10. **Audit.** Self-service changes are not written to the admin audit log (it records administrators). The rule's `created_at` and `updated_at` are the trace.

## Console

Follows the rework of the quota screens (one Quotas page with tabs, L5). A user's Quotas view lists the ceilings that apply to them, marks their own, and offers add, edit limit, deactivate and delete on those; the API-key screen has a Limits action per key. Text says "users". A separate change from the backend, merged after the L5 rework lands.

## Consequences

- One migration, one column, no engine change.
- Users can limit themselves and their keys; they can never widen anything.
- Found while building it: a rule scoped to an API key was never enforced, because the request did not name its key to the quota engine. Fixed with this change, so an existing administrator rule on a key starts to apply.
- Users cannot switch a self-imposed rule off (only change the limit or delete it): a rule that is off is invisible in the list of rules that constrain them.
- Open: whether to warn a user when a self quota sits above an admin ceiling (inert). Not built.
