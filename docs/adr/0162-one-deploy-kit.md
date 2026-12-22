# ADR 0162: One deploy kit; Pystino's `deploy/` is generated from Cerea's `kit/`

- **Status:** Accepted (owner, 2026-12-20: "Very much yes, to all of them"). Asked about one kit with Pystino's deployment generated from it, the owner answered: "Acceptable". On 2026-12-21 the owner added that users must still be able to run Pystino from its own repository alone, and chose to commit the generated files there; only maintainers and CI fetch the kit.
  - **Built:** the generator, released in Cerea 0.95.0, in Cerea [#753](https://github.com/paoloviviani/Cerea/pull/753) and [#768](https://github.com/paoloviviani/Cerea/pull/768). Pystino's switch ([#130](https://github.com/paoloviviani/Pystino/pull/130)) merged on 2026-12-22, generated at the kit tag v0.95.0, and is released in Pystino 0.46.1, generated again at v0.95.1. Tried: a real upgrade from Pystino 0.46.0 with an old `.env`, from a clone of the Pystino repository alone, kept the data and the sign-in. Not tried: the `redaction` profile and the `acme` and `upstream` TLS modes with real containers, and a database with real usage in it. As built, CI takes the kit at the tag stamped in `deploy/compose.yaml`, not at `CEREA_VERSION` (Decision 5).
- **Related:**
  - ADR 0087 (two repositories) and ADR 0091 (the deployment repository and `./configure`);
  - ADR 0082 (the satellite and generic presets);
  - ADR 0160 (Valkey in every preset);
  - backlog C348.
- **Source:** the [architecture review of 2026-12-20](../../reports/2026-12-20-architecture-tech-debt.md), section 10.
- **Verified against:** Cerea `origin/main` `cdaf65b` and Pystino `origin/main` `82e129a` on 2026-12-21.

## Context

Two deployments are kept by hand:

| Piece | Pystino `deploy/` | Cerea `kit/` |
|---|---|---|
| Compose | `compose.yaml`, 422 lines; project `pystino`; gateway services always on, profiles `authelia` and `redaction` | `compose.yaml`, 1,258 lines; project `cerea`; the gateway services are in the `gateway` profile |
| Caddy | `caddy/Caddyfile` (59 lines) and `modes/gateway.caddy` (6) | `caddy/Caddyfile` (144), `modes/gateway.caddy` (36), `modes/chat.caddy`, `share/*.caddy` |
| Authelia | `authelia/configuration.yml`, 137 lines | `authelia/configuration.yml`, 230 lines |
| Pin tool | `pin.py`, 95 lines: "Same algorithm as the Cerea deploy kit's `kit/tools/pin`" | `tools/pin`, 153 lines |
| Environment | `.env.example` (325 lines), filled in by hand; no `./configure` by design (`docs/deployment.md`) | `.env.example` (830 lines) and `./configure` (5,094 lines) |
| Versions | `release.env`: `PYSTINO_VERSION`, `CEREA_VERSION` and the upstream images, pinned by digest | pinned in `compose.yaml`; "the kit's version is Cerea's" (`kit/README.md`) |

**How the two have drifted:**
- **Authelia.** Ignoring comments, the kit's Authelia file adds:
  - asset path and theme;
  - token-endpoint rate limits;
  - SMTP and password reset;
  - explicit TOTP and WebAuthn off;
  - a `chat_background` lifespan;
  - the `cerea` OIDC client.
- **Environment variables.** Eight variables in Pystino's `.env.example` are missing from the kit's: `ACCESS_BYOK`, `ACCESS_BYOK_PRIVATE_NETWORKS`, `ACCESS_CONSOLE`, `ACCESS_LOCAL_CONNECTORS`, and four `GATEWAY_REDACTION__`/`GATEWAY_TRANSCRIPTION__` settings.
- **Mongo image.** `release.env` pins `MONGO_IMAGE=mongo:4.4@…` for the Cerea kit, while the kit's own default is `mongo:8.0.38`.

**No preset runs the gateway without the chat.** The kit's presets (`kit/configure`, `PRESETS`) are `homelab`, `team`, `enterprise`, `satellite` and `generic`. Every preset with the gateway also runs the chat.

**CI on each side:**
- Pystino's `ci.yml` resolves `deploy/compose.yaml` for every profile, adapts the Caddyfile and runs `pin.py --check`.
- `stack.yml` reads `CEREA_VERSION` from `release.env`.
- Cerea's `kit.yml` runs the kit tests and `tools/pin --check`, and resolves compose for every profile.

## Decision

1. **`kit/` in Cerea is the only hand-written deployment.**
   - Pystino's `deploy/` stays at its path, so existing installs and documentation links keep working.
   - Its deployment files are generated, and each one carries a header that names the Cerea kit tag it came from and says "do not edit": `compose.yaml`, `.env.example`, the `caddy/` and `authelia/` trees, and the pin tool.
   - **Hand-kept files stay in `deploy/`,** are not generated and carry no such header:
     - `release.env` (the compatibility manifest; its upstream-image lines are written by the generator, Decision 4);
     - `ci/e2e_login.py` (Pystino's CI login check);
     - `dev/smoke.yml`;
     - `providers.d/` and `proxy.d/` (operator drop-in directories, with their READMEs);
     - `.gitignore`.
     The generator never writes or deletes them, and the CI check of Decision 5 compares only the generated files.
2. **The generator lives in the kit** (`kit/tools/gen-pystino-deploy`; Python, standard library only, like `./configure`). It writes a gateway-only deployment:
   - **Compose:** the kit's services that have no profile (`postgres`, `bootstrap`, `proxy`) plus those of the `gateway`, `authelia` and `redaction` profiles (`valkey`, `migrate`, `gateway`; `authelia`; `redaction`, and `extractor`, which `redaction` needs). The gateway services become always on, as in Pystino's today. Chat, Mongo and every chat add-on are dropped.
   - **Project name:** `pystino` is kept, so the existing volumes (`pystino_postgres-data`, `pystino_valkey-data`, …) are found.
   - **Caddy:** the kit's Caddyfile in `PROXY_DEFAULT=gateway` mode, without the chat and share imports.
   - **Authelia:** the kit's file, with the `cerea` client and the chat-only lifespan rendered out.
   - **`.env.example`:** generated from the kit's, keeping only the variables the generated services read, still documented for filling in by hand. There is no `./configure` on the Pystino side.
   - **`pin.py`:** replaced by the kit's `tools/pin`, run over the generated tree. The labels differ today: `pystino.config-rev` in Pystino, `cerea.config-rev` in the kit. The generator writes one label name, so a one-time recreation of the proxy and Authelia containers on upgrade is expected.
3. **The kit gains the variables Pystino has and it lacks** (the eight above) before the first generation, so nothing a Pystino-only operator sets is silently dropped.
4. **Versioning.**
   - **The kit tag governs** every service definition, Caddy and Authelia file and upstream image.
   - **Upstream image pins: the kit wins, and `release.env` records it.** The generator writes the upstream image pins of the services it emits (`POSTGRES_IMAGE`, `VALKEY_IMAGE`, and the others it reads from the kit at that tag) into `release.env`, replacing those lines. Nobody edits them by hand on the Pystino side; Pystino's `ci.yml` fails if they differ from what the generator writes.
   - **Pystino's version is an input.** Pystino's release sets `PYSTINO_VERSION` in `release.env` and runs the generator against the Cerea tag named by `CEREA_VERSION`. Pystino can therefore release a new gateway without waiting for a Cerea release. Its deployment files change only when it moves to a newer kit tag.
   - **One manifest.** `release.env` stays the single compatibility manifest (ADR 0087): `PYSTINO_VERSION` and `CEREA_VERSION` set by the release, the upstream pins written by the generator. Its `MONGO_IMAGE` line (read by the Cerea kit, not by the gateway-only output) is reconciled with the kit's default when this lands, and from then on is written by the generator too.
5. **CI checks that the generated output is current.**
   - **Pystino:** `ci.yml` fetches the kit at `CEREA_VERSION`, regenerates `deploy/` into a temporary directory, and fails on any difference. The existing compose and Caddy checks stay.
   - **Cerea:** `kit.yml` runs the generator and resolves the output for every remaining profile, so a kit change that breaks the gateway-only output fails in Cerea first.
6. **Existing Pystino-only installs.**
   - They keep their `.env` and volumes. Upgrading is still `git pull` plus `docker compose up -d`.
   - The release that first ships generated files lists every change an operator sees. Known ones: the Authelia additions above, and any variable renamed or defaulted differently. Release notes are written from a diff of the old and new `docker compose config` output with the operator's own `.env`.
   - A rename of a variable that an install may set gets a fallback for one release, in the way the kit already handles old `.env` files.

## Alternatives considered

- **A Pystino-only preset in the kit, and delete `deploy/`.** This was considered. It breaks every existing Pystino-only install path and the "nothing to read but a compose file" promise in Pystino's `docs/deployment.md`. Generating keeps both.
- **Keep two kits and test their equivalence.** This keeps the drift, and only reports it later.
- **Generate the kit from Pystino's `deploy/`.** No: the kit is the larger superset and is where `./configure`, the presets and most tests live.
- **Compose `include:` or `extends:` across repositories.** This needs both trees at deploy time, and a Pystino-only operator would have to check out Cerea.

## Consequences

- One place to change a service, a Caddy route or the Authelia file. The two pin tools become one.
- A Pystino-only change to its deployment (a new gateway setting) now lands in Cerea's kit first. That is the cost of a single source.
- Pystino's CI depends on fetching a Cerea tag, a network fetch that has to be cached or retried.
- Pystino-only installs pick up the kit's Authelia rate limits and SMTP template. They are compatible with an `.env` that has no SMTP settings (the template switches on `X_PYSTINO_SMTP_HOST`), but this is to be checked by bringing up an existing `.env`.
- Valkey stays in the gateway-only output, as today. ADR 0160 only adds it to the chat presets.

## Steps

1. Add the eight variables to the kit and reconcile `MONGO_IMAGE` in `release.env`.
2. Write the generator and its tests in `kit/tests`, including a golden test of the gateway-only compose against today's `deploy/compose.yaml`, with service-by-service differences reviewed.
3. Add the Cerea CI job (generate and resolve), then tag a kit release.
4. In Pystino: replace the generated files of `deploy/` with the generator's output (the hand-kept files of Decision 1 stay), let the generator write the upstream pins in `release.env`, remove `pin.py`, and add the "generated output is current" CI step. Bring up the stack with an old `.env` in `stack.yml`.
5. Update Pystino's `docs/deployment.md` and the kit README.
