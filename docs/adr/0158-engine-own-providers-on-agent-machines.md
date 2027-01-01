# ADR 0158: An agent engine's own providers, kept by one flag, like opencode's

- **Status:** Accepted (owner, 2026-12-20: "Build the opt-in now"; "The opt in should work exactly how open code use free models/own provider works"). Built in Cerea PR [#738](https://github.com/paoloviviani/Cerea/pull/738) (merged 2026-12-21, released in Cerea 0.95.0).
- **Builds on:** ADR 0089 (only gateway models unless the machine allows free models) and ADR 0125 (gateway identity is one predicate). **Related:** backlog C314 (engine manifests).
- Changed by [ADR 0180](0180-any-supported-agent-on-a-computer.md) (accepted 2026-12-31): the option becomes "Force Pystino models" (merged after Cerea 0.108.0, not released yet), and the administrator decides whether own providers may be kept (step 3, not built yet).

## Context

A user who already pays for a Mistral plan (Le Chat Pro or Team) and signs in to Mistral Vibe
with it wants the same plan to power Vibe sessions that Cerea drives on their paired computer.
galopin runs Vibe with a private home and a config whose only provider is galopin's proxy to the
gateway, so a user's own Vibe sign-in was used for no model (only Vibe's own web search tool could reach it, see Decision 4).

opencode machines already have this: `--allow-opencode-provider` keeps opencode's built-in
providers next to the gateway's, the user signs in with opencode itself, and `--allow-free-models`
decides whether Cerea may offer and accept those non-gateway models. The owner asked that Vibe
work exactly the same way.

What Vibe 3.1.3 does (read from its source, 2026-12-20): "Sign in through Mistral AI Studio" mints a
workspace API key and stores it in the OS keyring (service `ai.mistral.vibe`), or, without a keyring,
in the Vibe home's `.env`. Vibe reads a key from the keyring on demand and does not export it to its
process environment; a key from the environment or `.env` is in the process environment, which
Vibe's shell tool passes on to every command it runs.

## Decision

1. **One flag, the same meaning on every engine that has built-in providers.**
   `--allow-opencode-provider` ("Keep the engine's own providers" in the pairing dialog, with
   Vibe-specific wording on a Vibe machine) keeps Vibe's built-in `mistral` provider and its
   default models in galopin's Vibe config. It is recorded as `allowEngineProviders` in
   `policy.json` for Vibe machines and, as for opencode, set from the flag on every enroll: a
   re-enroll without it turns it off.
2. **Still free models.** These models are not gateway models (ADR 0125: their provider is not
   galopin's proxy), so galopin and Cerea offer and accept them only with `--allow-free-models`.
   The two flags stay independent, as for opencode.
3. **Credentials come only from the OS keyring.** The user signs in with Vibe itself
   (`vibe --setup`). galopin keeps stripping `MISTRAL_*` from Vibe's environment and never reads or
   passes on a key from a `.env` file, so the key is never in the environment of the commands the
   agent runs. A computer with no OS keyring cannot use this.
4. **No spend outside the gateway unless both flags are on.** Vibe's own `web_search` tool calls
   Mistral with whatever key Vibe finds in the keyring. galopin's config disables it unless the flag
   and `--allow-free-models` are both on. This applies to every Vibe machine, including those
   without the flag: before, a key in the keyring was enough to turn it on.

## Amendment (owner, 2026-12-27; Cerea PR [#930](https://github.com/paoloviviani/Cerea/pull/930), released in Cerea 0.102.0)

This replaces Decisions 2 and 4.

- **The flag is enough by itself**, on Vibe and on opencode: with `--allow-opencode-provider`, Cerea
  offers and accepts the engine's own models. The owner: allowing own providers is already an
  informed choice, so a second option adds nothing. `allowEngineProviders` is now recorded for
  opencode too; for a computer paired earlier it is read from the opencode config galopin wrote.
- **Vibe's web search is on with own providers**, for any model, once the user is signed in to
  Mistral. Each search follows Cerea's "Fetch or search the web" rule, and Plan refuses it. A new
  flag, `--no-vibe-search` (`noVibeSearch` in `policy.json`, a checkbox in the pairing dialog),
  turns it off. Without own providers the search stays off.
- "Allow free models" is removed (owner, 2026-12-27), in Cerea PR [#936](https://github.com/paoloviviani/Cerea/pull/936), released in Cerea 0.102.0. On
  its own it only offered opencode's hosted free models. Old enroll commands that name
  `--allow-free-models` still work, without effect. A computer paired with it keeps those models
  until it is paired again.
- Vibe's models on the user's account are labelled as such, and have their own names when the
  gateway has a model with the same one.

**Amendment of 2026-12-28** (owner; Cerea PR [#951](https://github.com/paoloviviani/Cerea/pull/951), for the release after 0.104.0): `galopin launch vibe` follows the same choice.
On a computer paired with Vibe that keeps its own providers, the terminal offers the same Mistral
models and web search, with the key from the keyring only. The choice belongs to the paired engine: own
providers kept on an opencode computer do not reach `launch vibe`, nor the other way round.

**Amendment of 2026-12-28, second** (owner: "I need to use my plan on chat test, full stop"; Cerea PR
[#959](https://github.com/paoloviviani/Cerea/pull/959), for the release after 0.104.0). This replaces Decision 3 and "keyring only" above for
Linux computers with no usable keyring.

- **A Linux computer with no usable system keyring keeps the sign-in in files**, `~/.vibe/oidc_tokens.json`
  for an account and `~/.vibe/.env` for an API key, mode 600: where the user's own Vibe keeps it there.
  Agent sessions, `galopin launch vibe` and the user's Vibe share it, across restarts.
- **Accepted risk:** commands the agent runs are the user's own processes and can read those files. In
  agent sessions the file tools cannot, and a command that names `~/.vibe` asks on Ask and Auto. In
  `galopin launch vibe` those protections do not apply, only Vibe's own prompts do. In both, galopin
  never puts the sign-in in the environment of the commands.
- **Computers with a keyring stay on it.** A locked keyring that holds a sign-in is not answered with a
  second one in a file.
- **The own models and Vibe's search are offered only with a sign-in.** galopin looks for its existence
  without reading a keyring secret, and otherwise says why they are missing and how to sign in.
  On Linux only a Secret Service keyring can be checked: with another kind, the own models are not offered.

**Amendment of 2026-12-29** (owner: "the static list is a pain"; own models and their discovery
belong to Vibe on par with opencode; Cerea PR [#966](https://github.com/paoloviviani/Cerea/pull/966), for the release after 0.105.0).

- **The Mistral models are the ones Mistral lists for the account's plan**, not four fixed ones. galopin
  asks with Vibe's own code, at start, every 30 minutes and on `galopin models refresh`. When the list
  cannot be read the last one is used; the former four are only the fallback when there is none.
  Vibe's own catalog stays off in galopin's config: it would list a model under the gateway's id
  without saying who is billed.
- **The other providers of the user's own Vibe config** (`~/.vibe/config.toml`) are kept too, each
  model as `provider/alias`. galopin's config holds a command that prints the provider's key, from
  `~/.vibe/.env` or the keyring, not the key. So "never reads a key from a `.env` file" in Decision 3
  no longer holds for these providers; that the key is not in the environment of commands does.
  Changes to the built-in `mistral` provider are not taken over.
- **The gateway's model keeps a shared id**, its settings and its bill; the user's becomes `own-account-<id>`.

## Consequences

- Usage on these models is billed to the user's own Mistral account and is not seen by Pystino's
  accounting or quotas. Whether Mistral counts it against the plan's Vibe allowance or its API
  allowance was not verified with a real account.
- Mistral's terms allow personal use and forbid sharing the account or integrating the product into
  an offering for third parties without written consent; the docs and the dialog say so.
- The keyring keeps the key out of the environment, but any process the user runs can still ask an
  unlocked keyring for it; Bash stays "ask" by default.
- A sign-in, sign-out or key rotation made while `galopin run` is running needs a restart of
  `galopin run`: Vibe caches the key, or its absence, for the life of its process.

## Options considered

- **A Vibe-only flag and a `galopin vibe login` command** (built first, then replaced): a second way
  to do what opencode already does, rejected by the owner.
- **Passing the key through the environment or the user's `.env`**: rejected after review, because
  every command the agent runs would inherit it.
