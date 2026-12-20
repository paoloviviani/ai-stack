# ADR 0157: an agent engine's own providers, kept by one flag, like opencode's

- Status: **accepted** (2026-12-20, the owner's decision). Built in Cerea PR [#738](https://github.com/paoloviviani/Cerea/pull/738), not released.
- Builds on ADR 0089 (only gateway models unless the machine allows free models) and ADR 0125 (gateway identity is one predicate). Engine manifests: backlog C314.

## Context

A user who already pays for a Mistral plan (Le Chat Pro or Team) and signs in to Mistral Vibe
with it wants the same plan to power Vibe sessions that Cerea drives on their paired computer.
galopin runs Vibe with a private home and a config whose only provider is galopin's proxy to the
gateway, so a user's own Vibe sign-in was never used.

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
4. **No spend outside the gateway without the flag.** Vibe's own web search tool calls Mistral with
   the user's key; galopin's config disables it unless the flag is on.

## Consequences

- Usage on these models is billed to the user's own Mistral account and is not seen by Pystino's
  accounting or quotas. Whether Mistral counts it against the plan's Vibe allowance or its API
  allowance was not verified with a real account.
- Mistral's terms allow personal use and forbid sharing the account or integrating the product into
  an offering for third parties without written consent; the docs and the dialog say so.
- The keyring keeps the key out of the environment, but any process the user runs can still ask an
  unlocked keyring for it; Bash stays "ask" by default.
- A sign-in made while `galopin run` is running needs a restart of `galopin run`: Vibe caches a
  missing key for the life of its process.

## Options considered

- **A Vibe-only flag and a `galopin vibe login` command** (built first, then replaced): a second way
  to do what opencode already does, rejected by the owner.
- **Passing the key through the environment or the user's `.env`**: rejected after review, because
  every command the agent runs would inherit it.
