# 0010 — API key format, hashing and revocation

- Status: accepted; amended 2026-12-31 (users can see a key again, behind a flag)
- Date: 2026-08-14

## Context

Programmatic callers authenticate with API keys. The brief specified SHA-256 rather
than a slow KDF, which is correct and counter-intuitive enough to write down —
"we hash secrets with Argon2" is otherwise a reasonable-sounding objection from the
next reviewer.

## Decision

### Format

```
gwk_<8 hex chars>_<43 url-safe base64 chars>
 │      │              └── 32 bytes from secrets.token_urlsafe
 │      └── public lookup handle, indexed
 └── configurable environment prefix
```

- The handle is embedded in the key, so authentication is **one indexed row fetch**
  rather than a table scan. A malformed credential is rejected by a string split,
  before any query.
- Prefixing also makes keys recognisable to secret scanners.

### SHA-256, not Argon2 — the reasoning

A slow KDF exists to make guessing a **low-entropy** secret expensive. There is
nothing to guess here: an attacker must find one value in 2^256, and no amount of key
stretching changes that. Meanwhile the cost is paid on **every single API call**,
because unlike a login this credential is presented on every request — Argon2 at sane
parameters would add tens of milliseconds to every completion.

What SHA-256 does buy is that a leaked database dump yields no usable keys.
Verification is `hmac.compare_digest` against the stored digest.

### Revocation, not deletion

`revoked_at` is set; the row stays. The usage ledger references keys, and deleting one
would turn historical spend into an unattributable row.

Expiry (`expires_at`) is optional and checked at every request.

### Billing group resolution

A key may pin a `billing_group_id`; otherwise the user's current
`default_billing_group_id` applies, so changing the default retroactively affects
unpinned keys.

**Membership is re-checked on every request**, never trusted from when the key was
minted. Leaving a group immediately stops you billing it. A disabled group is refused
too. Both are tested.

### Uniform failures

Every authentication failure — unknown key, wrong key, revoked, expired, inactive
user — returns the same 401 with the same message. Distinguishing them would tell an
attacker which of their guesses was structurally correct.

Missing billing group and non-membership return **403** with a specific message,
because those are the caller's own configuration problem and an opaque error would
just generate a support request.

## Consequences

- The secret is returned exactly once, from `POST /api/me/keys`, and is not
  recoverable afterwards.
- `last_used_at` is written at most once a minute per key. It is a convenience for
  humans auditing keys, not part of any decision, and a write per request would be
  pure overhead. Failures to update it never fail a request.
- Both `Authorization: Bearer <key>` and a bare key are accepted, because several
  OpenAI-compatible clients omit the scheme. The `api-key` header is also accepted.
- The caller's key is **never** forwarded upstream; the upstream gets its own
  credentials. Tested.

## Amendment (2026-12-31): users can see their own keys again, behind a flag

The owner decided that a deployment may let users see their API keys again. `GATEWAY_SHOW_API_KEYS` (off by default) turns it on. With it off, everything above holds, "returned exactly once" included.

**What it stores.** A key created while the flag is on is also kept encrypted with `GATEWAY_SECRET_KEY` ([ADR 0027](0027-inference-providers.md)'s scheme, rotation included), in `api_keys.secret_encrypted`. The SHA-256 hash is still the only thing that authenticates a request. Older keys, keys the gateway mints for its clients and seeded keys have no copy. The gateway refuses to start with the flag on and no encryption key.

**What it costs.** Without the flag, the database and the encryption key together give no usable key. With it, they give every stored one. A stolen database alone still gives none.

**Who can see a key.** Its owner only, from a console session, after signing in again at the identity provider:
- The gateway asks with `prompt=login` and accepts only an ID token whose `auth_time` falls within that attempt. A provider that sends no `auth_time` can't be used for this: the key is not shown.
- The proof is bound to one user and one key and lasts two minutes.
- Typing the password in the console was rejected: it works for the bundled Authelia only, and one mechanism for every provider is easier to keep right.
- Each showing writes `api_key.show` to `identity_events`, with the key's prefix, before the key is returned.

**When a copy is deleted.** On revocation and expiry, when the flag is turned off (at the next start), when an administrator's action could let someone else sign in as the user (a merge, a password reset, a new login, break-glass), and when another sign-in is attached to an existing account. The key keeps working. Database backups keep the copies they hold.

**What stays open.** An administrator who has set a user's password can sign in as that user until it is changed, and could be shown keys created before then. An administrator of the identity provider can sign in as anyone.

Tried on a real stack with the bundled Authelia. Not tried with an external provider; GitLab's source sends `auth_time` and honours `prompt=login`, and Microsoft Entra lists `auth_time` as an optional claim that has to be turned on.
