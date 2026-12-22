# ADR 0155: Typed configuration in Cerea, and one settings registry

- **Status:** Accepted (owner, 2026-12-20: "Very much yes, to all of them").
  - **Built:** step 1 (typed configuration) in Cerea PR [#744](https://github.com/paoloviviani/Cerea/pull/744) (merged 2026-12-21, released in Cerea 0.95.0); the settings registry is not started.
- **Related:**
  - ADR 0147 (administrator choices for the chat);
  - ADR 0093 (the environment is authoritative for the IdP);
  - ADR 0114 (privacy rules, console-decided);
  - ADR 0004 (the gateway runtime).
- **Source:** the [architecture review of 2026-12-20](../../reports/2026-12-20-architecture-tech-debt.md), section 7.
- **Scope:** a refactor. **No new setting and no changed default.**

## Context

**Cerea** reads about 184 environment keys through an untyped proxy (`src/lib/server/config.ts`: chat-ui's `ConfigManager` plus a Mongo overlay).
- There are about 82 hand-written boolean comparisons with two conventions, "on unless exactly `false`" and "on only if `true`", and the code says so where they differ (for example `schedules/limits.ts`: "the shape of `CODE_FILES_ENABLED`, not of `CODE_TERMINAL_ENABLED`").
- 22 admin settings areas (`routes/api/v2/admin/*`) each have their own collection and module (`knowledgeConfig`, `voiceConfig`, `imageConfig`, `chatToolAutoConfig`, `shareSettings`, `connectorModes`, and others).
- The rule "environment default, administrator override" is re-implemented per area (`artifactVersions/settings.ts` says "the same pattern as the sharing toggle").

**Pystino** does the environment half right (pydantic-settings in `config.py`). But four caches poll the database for console decisions on their own timers: `route_policy.py`, `redaction/resolver.py`, `privacy/state.py` and `oidc_policy.py`.

## Decision

**Cerea**
1. **One zod schema for the environment,** parsed and validated at boot (zod is already a dependency). A bad value fails at startup with the variable's name, not later in a request.
2. **One boolean parser.** Each variable **keeps its current default and meaning:** the variables that are "on unless exactly `false`" stay so, and the ones that are "on only if `true`" stay so. The schema records which convention each variable uses, and its documentation says so per variable. The parser unifies the code, not the behaviour.
3. **One settings registry** behind the admin pages: key, schema, environment default, scope (deployment, group or user), and audit. Each of the 22 areas becomes registry entries, ported one at a time with its stored data and its API unchanged.

**Pystino**
4. Keeps pydantic-settings for the environment.
5. Gets **one settings version** (a row bumped on every console write, or Postgres `LISTEN/NOTIFY`) that its four polling caches follow, instead of four independent timers. The choice between the two mechanisms is made in the change, with the first measured on a real database.

**Guard rails.** A test lists every environment variable with its default and boolean convention before the change, and must give the same list after it. Stored settings documents are read as they are today; a migration is needed only if a registry entry cannot read an old document, and is then its own reviewed change.

## Alternatives considered

- **A configuration library (envalid, convict, t3-env).** zod is already in the tree and the problem is the schema, not the loader.
- **Make all booleans "on unless false" (or the reverse).** Simpler, but it changes live behaviour for existing deployments. Not part of a refactor.
- **A single generic settings collection from the start.** Risky for stored data. The registry reads the existing collections first, and consolidation of storage, if wanted, is separate.
- **Leave Pystino's caches alone.** They work, but four timers mean four different staleness windows for one console change.

## Consequences

- A mistyped or missing variable is caught at boot. The about 184 keys become documented in one place.
- A new admin setting is one registry entry, with the environment default, override and audit rule given for free.
- Pystino's caches pick up a console change together, on one version check.
- Risk is low to medium. The danger is a silent change of a default, which the before-and-after variable list exists to catch.
