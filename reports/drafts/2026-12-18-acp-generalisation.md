# ACP generalisation: a generic ACP agent engine for galopin

Date: 2026-12-18. Status: survey and proposal, nothing built. Paths are under `Cerea/agent/` unless noted.

Sources checked: galopin code (file:line below), ADRs 0097, 0109, 0110, 0142, and the public ACP site
(https://agentclientprotocol.com/updates, /overview/agents, /protocol/initialization, /protocol/session-modes),
the registry repo (https://github.com/agentclientprotocol/registry, FORMAT.md, AUTHENTICATION.md) and Zed's docs
(https://zed.dev/docs/ai/external-agents). The spec pages were read through a summarising fetch tool, so exact
wording and the "is it breaking" questions need a check against the full announcements before anyone builds on them.

## 1. Inventory: what each engine does beyond the generic backend

### The generic backend (`internal/backend/acp`)

- Hand-written JSON-RPC over stdio (`conn.go:19-245`); no ACP SDK. `go.mod` has only the MCP go-sdk, used for
  galopin's own MCP server, not for ACP. `protocolVersion: 1` is hard-coded (`acp.go:450`).
- Client capabilities sent: `fs.readTextFile=false`, `fs.writeTextFile=false`, `terminal=false` (`acp.go:451-454`).
  Any agent-to-client request other than `session/request_permission` gets "method not found" (`events.go:50-56`,
  `conn.go:240-245`). So no client terminals, no client fs, no elicitation, no auth handling: there is no
  `authenticate` call anywhere in the package (grep), and `authMethods` is never read.
- Agent capabilities read (`acp.go:138-166`): loadSession, prompt image/audio/embedded, session list/delete/fork/
  close/resume, mcp http.
- Modes and models: `session/set_config_option` when the agent offers the option, else the legacy `session/set_mode`
  and `session/set_model` (`ops.go:491-560`).
- Session open: `session/load` when history is wanted and `loadSession` is advertised, else `session/resume`
  (`ops.go:702-760`). Replay is rebuilt into galopin's own transcript and paged by galopin (`history.go:14-23`).
- Images in prompts only if `promptCapabilities.image` (`mapping.go:172-191`); images in tool results are kept in
  memory only (`tool_images.go`, `acp.go:173-175`).
- MCP passthrough: one HTTP MCP server named `galopin` per session, with a minted bearer token, offered only when
  the agent advertises `mcpCapabilities.http` or the engine sets `MCPHTTP` (`tools.go:44-81`). It carries galopin's
  coordination tools, `ask_user`, schedule and show-user tools (`acp.go:282-284`). The user's own connectors are not
  passed through as MCP servers by the backend.
- Permissions: `session/request_permission` is answered by galopin's one decision function (`permissions.go:1-10`).
  The ACP tool `kind` is only a hint; the key follows what the call carries (`permissions.go:66-97`,
  `AskKey` at 45-63: read, grep, edit, bash, webfetch, todowrite, else `acp_<kind>`). Selector state (Plan, Ask,
  Allow, Auto per ADR 0109) is galopin's, in memory, per session; a galopin restart puts every session on Ask.
  Honest limit, stated in the file: an agent that auto-approves a tool never asks, so the ceiling never sees it.
- Mode guard: `HiddenModes` and `ForceMode` (`modeguard.go`, `acp.go:59-66`) hide ask-skipping agent modes and
  re-set the safe one on new, load, after set_mode and before a prompt; an allow is refused while the session sits
  in a hidden mode (`modeguard.go:59-77`).
- Also generic: queue of prompts sent mid-turn, galopin-side diffs by snapshot (`diffs.go`, ADR 0108), usage from
  `usage_update`, slash commands from `available_commands_update`, restart supervision with backoff
  (`acp.go:126-132, 313-`), process-group kill on stop.
- The experimental `--backend acp --acp-command "..."` path (`run.go:552-566`) builds this backend with only
  Command, Tools and Protect. It sets no Env (the agent inherits the user's whole environment and its own provider
  keys), no gateway wiring, no hidden modes. It is a developer escape hatch, not a product path.

### goose (`goose_engine.go`, ADR 0110)

- Command: the pinned binary galopin installs beside itself, `goose acp`; a PATH goose is never used; override only
  via `GALOPIN_GOOSE_BIN`, logged as a warning (`goose_engine.go:312-343, 373-381`).
- Config: its own `GOOSE_PATH_ROOT` under galopin's state dir (`goose_engine.go:3-11, 55-58`):
  `config/config.yaml` (provider, model, `GOOSE_MODE: approve`, keyring and telemetry off; `:179-188`) and
  `config/custom_providers/galopin.json` (`:84-135`).
- Gateway wiring: goose's declarative OpenAI-compatible custom provider whose `base_url` is galopin's loopback proxy,
  token as an `Authorization: Bearer` header, `requires_auth=false`, and `session_id_header_override: x-session-id`
  so the proxy can tag cost per session (`:104-135`). Models come from the gateway catalogue (chat models only,
  `:66-82`). Inherited provider credentials and all `GOOSE_*` variables are stripped (`:277-310`).
- Modes: `approve` is the one allowed mode; `auto` and `smart_approve` hidden, `ForceMode=approve` (`:42-49, 405-406`).
- Session store: symlinked to the user's own goose sessions, shared with goose Desktop and editor extensions
  (`:249-275`, owner amendment in ADR 0110); `_meta.client = "galopin"` on session/new and load (`:398`).
- Backend flags: `Usage: true` (goose sends no usage over ACP; galopin reads it from its proxy, `run.go:337-339`,
  `goose_usage.go`), `CompactCommand: "/compact"`, `ModelProvider` reads the provider file (`:164-177`).
- Auth: none for goose itself (the header carries the token).
- Extras: `galopin goose setup` writes a provider into the user's own goose config (`goose_setup_cmd.go`).

### Mistral Vibe (`vibe_engine.go`)

- Command: `python -m vibe.acp.entrypoint` from a hash-locked venv galopin installs (`:457-473`); override
  `GALOPIN_VIBE_BIN`.
- Config: `VIBE_HOME=<state>/vibe/config.toml` written by galopin (`:195-233`): one `[[providers]]` with
  `api_base = http://<proxy>/v1`, `api_style=openai`, token in `extra_headers`; `allowed_models` limited to the
  gateway's models so Vibe's default Mistral models cannot go around the gateway (`:210-212`); context floor 13334
  (`:60-61, 101-104`).
- Permission floor written into the TOML (`:151-193`): every bash and read_file call asks, empty allowlist,
  `outside_workdir="ask"`, `enable_auto_approve=false`, telemetry, update checks, connectors, model catalogue off;
  galopin's own `ask_user` MCP tool is `always`.
- Modes: `ask` forced; `accept-edits`, `auto-approve`, `smart-approve` hidden (`:42-49, 519`).
- Trust: `trusted_folders.toml` reset to empty before each run, so a repository's `.vibe/` is never loaded (`:266-271, 508`).
- Instructions: no ACP field for them, so galopin writes the workspace's AGENTS.md into `$VIBE_HOME/AGENTS.md` just
  before each session open and removes it after (`vibe_instructions.go:1-15`, `BeforeSession`/`AfterSession`,
  `:538-539`), and hides `/reload` (`:542`).
- Backend flags that rely on Vibe-private extensions: `Efforts` via a "thinking" config option with galopin's own
  per-model effort record (`:73-85, 253-262, 523-525`), `MCPHTTP: true` because Vibe accepts HTTP MCP without
  advertising it (`:526-528`), `Rewind` (`_rewind/*`), `Fork` (`session/fork` with message_id), `Subagents`
  (`_meta.effect_kind` "subagent") (`:529-531`).
- Env: strips `VIBE_*` and other providers' keys, sets `NO_PROXY` for loopback (`:409-446`).
- Images: model `supports_images` from catalogue modalities (`:105-111, 228-230`).
- Auth: none (token in config header).

### opencode (HTTP backend, `internal/backend/opencode`; also reachable through the generic ACP backend)

- Not an ACP engine in production: galopin supervises `opencode serve` over HTTP and writes `opencode.json` beside the
  credentials at enroll (`enroll.go:691-699`, `run.go:75`), with a permission floor injected through
  `OPENCODE_CONFIG_CONTENT` (`internal/backend/opencode/floor.go:4, 112, 280`), a provider allowlist, and policy
  gating of project config (`enroll.go:1273-1275`).
- Its permissions use the same decision function, but the Plan/Ask/Allow selector is built into the engine's rules
  rather than a mode guard. `opencode acp` is only a test surface (`acp.go:12-18`, live-verified shapes, odd
  `configOptions` form).

### Claude Code and the rest

- No ACP adapter exists in galopin for Claude Code. The only support is `galopin launch claude`, an interactive
  terminal wrapper that points the user's own `claude` at the proxy with `ANTHROPIC_BASE_URL`,
  `ANTHROPIC_AUTH_TOKEN`, model aliases and strips other providers' keys (`launch_tools.go:414-470`); it is not
  supervised by Cerea (no Plan/Ask/Auto). Names such as `claude-code-acp`, Gemini CLI and Pi appear only in
  comments (`acp.go:4-6`, `internal/backend/doc.go:20-21`). Note the registry's current names are
  `claude-agent-acp`, `codex-acp`, `pi-acp` (see section 2).

### The shape of per-engine code

Each engine file does the same five things: (1) pin and locate a binary, (2) write a private config home with the
provider pointing at the proxy, (3) strip inherited credentials, (4) name the safe mode and the hidden modes,
(5) pass a handful of Config flags for agent-specific extensions. Items 1 and 2 are the only truly bespoke code;
3 to 5 are data.

## 2. The standard today (December 2026)

Version: galopin speaks protocol version 1 with a hand-rolled client and no SDK (`acp.go:450`). The spec says the
version is one integer bumped only on breaking changes, and negotiation is client-proposes, agent-answers
(https://agentclientprotocol.com/protocol/initialization). The changelog (https://agentclientprotocol.com/updates)
shows v2 moving to Draft on 2026-07-20 and Preview on 2026-11-20 (background work, subagents in the baseline,
replay and retry rules). v1 still works; most additions are opt-in through client capabilities.

What changed that matters to galopin:

| Topic | Today | galopin now |
|---|---|---|
| session/load | still `loadSession` capability, replays history | used (`ops.go:744-753`) |
| session/resume | stabilised 2026-04-22, no replay | used as fallback |
| Config options | stabilised 2026-02-04; model category 2026-06; boolean options 2026-07; speed category 2026-11; `session/options` (preview a session's config before creating it, pass choices at setup) 2026-12-15 | uses `set_config_option` when offered; no boolean or speed; no `session/options` |
| Modes | the mode methods "will be removed in a future version" in favour of config options (https://agentclientprotocol.com/protocol/session-modes) | still the legacy path plus config option; the mode guard relies on `session/set_mode` (`modeguard.go:47`) and will need the config-option form |
| MCP servers in session/new | http and sse (sse deprecated); stdio always | http only, one server |
| Terminals | client capability `terminal` runs shell on the client | refused (`acp.go:453`) |
| Auth | `authMethods` in initialize; types `agent` (default, agent runs OAuth), `terminal` (client opens a TUI, stable 2026-08-20), env-var auth in the spec; `logout` (2026-05-21); authentication status (2026-12-07) | not implemented; token goes in agent config |
| Registry | released 2026-03-09, CDN `registry.json`, distributions `npx`, `uvx`, `binary` (per platform, sha256) | none |
| Slash commands | `available_commands_update` | used |
| Plans | plan operations stabilised 2026-11-20: multiple plans, checklist or Markdown, removal by id; client opt-in via `plan` capability | tasks only if the agent sends plain plan updates (ADR 0110 §5) |
| Permission kinds | `allow_once`, `allow_always`, `reject_once` shown in the spec examples (the page did not list `reject_always`) | decision function maps by tool kind; the answer options should be checked per agent |
| New client capabilities | `elicitation` (form, url), `session.notices`, `session.compaction`, `subagents`, `session.configOptions.boolean` | none sent |

Registry (https://github.com/agentclientprotocol/registry): manifest fields `id, name, version (X.Y.Z), description,
repository, authors, license, license_url, icon, distribution`. Distribution is `binary` (per platform: archive,
cmd, optional sha256, args, env), `npx` (package, args) or `uvx` (package, args). Index:
`https://cdn.agentclientprotocol.com/registry/v1/latest/registry.json`, updated hourly from npm, PyPI and GitHub
releases. Only agents that return valid `authMethods` and support `agent` or `terminal` auth are listed. The registry
does not yet support env-var auth. Licence of the registry: Apache-2.0; each agent has its own.

Agents list (https://agentclientprotocol.com/overview/agents): about 75, mostly a direct command (`gemini --acp`,
`opencode acp`, `kimi acp`, `copilot --acp --stdio`, `vibe-acp`, `junie --acp true`, `kiro-cli acp`, `qoder --acp`,
`auggie --acp`, `openhands acp`, `hermes acp`), some through an adapter (`claude-agent-acp`, `codex-acp`, `pi-acp`),
some setup-guide only (Goose, Cline, Qwen Code, Factory Droid).

Zed prior art (https://zed.dev/docs/ai/external-agents): `agent_servers.<name>` with `type: "custom"`, `command`,
`args`, `env`; registry install is the primary path; extension-provided agents are deprecated. The agent owns its
auth, keys, subscription and model selection, and Zed only shows the model, mode and thinking controls the agent
offers. Zed does not route the agent through its own provider, with one exception (it passes a Google key to Gemini CLI
as `GEMINI_API_KEY`). That is the key difference from galopin: galopin must route every model call through the gateway.

## 3. Generalisation: a "generic ACP agent" engine

### Can it work with no per-engine Go code?

Mostly yes for the protocol half; the gateway half is per agent. The protocol half (initialize, sessions, prompt,
permissions, modes, config options, MCP, replay) is already generic. What cannot be generic is how an agent is told
"your only model provider is this URL with this token". ACP has no standard field for that. Each agent invents its
own: a goose provider JSON, a Vibe TOML, Claude's `ANTHROPIC_BASE_URL`, Codex's config, Gemini's env. So per-agent
data is needed, but it can be declarative.

### Proposed design: an engine manifest

One YAML or JSON file per engine, embedded in the binary for pinned engines and loadable for user-supplied ones.
Illustrative fields (names are placeholders, not decided):

- Identity: `id`, display name, upstream version pin.
- Install: how to obtain the executable. Options mirroring the registry's `distribution`: `binary` (url, sha256 per
  platform), `npx`/`uvx` (package, exact version), or "user supplied path". Pinned and hash-checked like goose and
  Vibe today.
- Launch: `command`, `args`, working-directory rule.
- Environment: strip list (prefixes of other providers' credentials; the engine-specific ones are the goose and Vibe
  lists today), plus set list with placeholders `{proxy_url}`, `{proxy_token}`, `{home}`, `{default_model}`.
- Gateway wiring, one of a small closed set of "strategies" rather than free scripting:
  1. `env`: the agent reads base URL and key from environment variables (Claude Agent adapter, Gemini CLI, many
     OpenAI-style CLIs). Covers the `launch claude` recipe (`launch_tools.go:433-455`).
  2. `config-file`: a template rendered into a private home (goose YAML plus JSON, Vibe TOML), with the model list
     injected. Templates are data; only the renderers (YAML, JSON, TOML) are code, and they already exist.
  3. `none-possible`: the agent cannot be redirected; the engine is refused for gateway billing.
- Model provider test (replaces `gooseModelProvider` / `vibeModelProvider`): which models count as gateway models.
  For `env` and `config-file` strategies this can be derived: every model galopin wrote is a gateway model, any other
  is refused by the free-model gate (`policy.IsGatewayModel`, `policy.go:426`).
- Permission mapping: `safe_mode` (the ForceMode), `hidden_modes`, optionally `ask_everything_flags` (goose
  `GOOSE_MODE`, Vibe floor TOML lines). If an agent has no mode that always asks, galopin has nothing to guarantee
  Plan or Ask and the engine should be marked "advisory" (see risks).
- Capabilities that the agent does not advertise: `mcp_http`, `compact_command`, `effort_option`, `rewind`, `fork`,
  `subagents` (the Vibe flags today, `vibe_engine.go:526-531`). These could also be probed, but Vibe shows that
  agents under-advertise.
- Instructions delivery: none, or "file in home" (Vibe's AGENTS.md trick).

Discovery sources, in this order:

1. Built-in pinned manifests (goose, Vibe today; possibly Claude Agent adapter and Gemini CLI if their wiring is
   verified). These get CI, like `goose.yml` and `vibe.yml`.
2. The ACP registry as a catalogue: galopin could list registry entries and pre-fill command and install, then show
   "no gateway wiring known" for any entry without a manifest. Because the registry lists only agents with agent or
   terminal login, many registry agents want their own subscription and would bypass the gateway; they should not be
   usable without a gateway strategy.
3. A user-given command (the Zed `agent_servers` pattern): `command`, `args`, `env` in a local file on the machine.
   This is today's `--acp-command`, made persistent, but without gateway wiring it is the least safe option.

What stays per agent even then: the gateway strategy and its template (needs someone to read the agent's docs and test
it against a fake model, like `internal/mockllm` does), the safe-mode name, and a CI suite. The manifest reduces each
new engine from a Go file (goose is 413 lines, Vibe 558) to a data file plus a test run, except for agents needing
private extensions (Vibe's rewind and instructions), which stay code.

Protocol work that would make the generic backend better regardless: handle `authMethods` (at least detect
"needs login" and show it instead of hanging), read config options for modes so hidden-mode filtering does not depend
on the deprecated mode methods, `session/options`, boolean and speed config options, plan operations, notices.
Optional, larger: advertise the `elicitation` capability and map it to galopin's `ask_user` card, and `terminal`
only if the sandbox work exists (see risks).

### Decisions the owner must take (no new settings proposed)

1. Scope: is the goal "any ACP agent through the gateway, on machines the user enrolled", or only "a short curated
   list we test"? The first needs the manifest and the registry link; the second needs only more Go files or manifests.
2. Is a user-supplied command allowed at all, and if so is it a local-only choice on the machine (as the ceiling is,
   ADR 0109 §3) and never settable from Cerea?
3. Does an engine without a gateway strategy get refused, or allowed with a visible "not routed through the gateway"
   label? (Policy today: the free-model gate refuses non-gateway models, `vibe_engine.go:534-537`; and ADR "launch is
   convenience" lets users bypass the gateway on their own terminals.)
4. Which agents beyond goose and Vibe, if any, are wanted first. The registry names `claude-agent-acp`, `codex-acp`,
   `gemini --acp`; each has its own auth and wiring to verify.
5. Pinning: whether registry `npx`/`uvx` installs (version-pinned, hash not guaranteed) meet the standard galopin
   applies to goose and Vibe (hash-locked), or only `binary` with sha256 and a locked uv requirements file do.
6. Whether engines with no "always ask" mode may be offered, with Plan and Ask labelled as best effort.

## 4. Risks

- Arbitrary commands run as the user. Every engine is an ordinary child process with the user's rights
  (ADR 0142: "agents ... run with your rights"; its OS sandbox is parked by the owner on 2026-12-16, and C240 was
  killed, so no partial sandbox may be added here). A user-given command makes this worse in kind: galopin would be
  a launcher for whatever the machine's owner types, and, if Cerea can set it, for whatever an attacker with Cerea
  access can set. Rule to keep: the command must be set locally on the machine, never over the Cerea link; the
  manifest list shown by Cerea may only name built-in or registry ids the machine already allows.
- The machine ceiling and Plan/Ask/Allow work only for asks the agent raises (`permissions.go:1-10`). An agent with
  an auto-approve mode, or one that never asks (or that runs commands in its own process before asking), is outside
  the ceiling. The mode guard fixes this for agents with a named safe mode; for an unknown agent galopin cannot know
  which modes skip asks. A manifest must say, and an unknown agent should default to "advisory only" in the UI,
  consistent with the honesty clause of ADR 0097.
- Client capabilities we do not advertise keep the surface small: no `fs` and no `terminal` (`acp.go:451-454`)
  means the agent uses its own file and shell tools, which galopin sees only as asks. If a future version advertises
  `terminal`, the commands would be galopin-run and galopin-visible, which is a safety gain, but it is a design
  change that overlaps with the parked sandbox.
- Gateway-only rule. Pystino must be the only model path, with the user's token. Risks: (a) an agent with its own
  default provider (Vibe's Mistral models, goose's providers, Claude's subscription login) goes direct; the engine
  files avoid this with `allowed_models`, a single provider, and stripped environment variables. A generic engine
  needs the same by construction: strip list default-on, and a startup self-check that the agent's reported models
  all belong to the written list. (b) Registry agents authenticate with their own subscriptions by definition, so
  `authMethods` login would create a direct path unless refused. (c) Telemetry and update traffic of the agent itself
  (Vibe's floor turns these off, `vibe_engine.go:171-173`) cannot be assumed off for an unknown agent. (d) Network
  is not enforced; without a sandbox or egress rule the agent's own tools can call any host, so "gateway-only" is a
  statement about model calls and configuration, not a guarantee.
- Secret handling: the proxy token sits in a file in galopin's private home (0600) or in the agent environment.
  Environment is inherited by every command the agent runs (the Vibe comment at `vibe_engine.go:195-198` chooses
  the config file for this reason). The manifest should prefer `config-file` over `env` when the agent supports both.
- Supply chain: `npx` and `uvx` run code fetched at launch; the registry updates versions hourly. Pin and hash as for
  goose and Vibe, or accept the risk explicitly.
- Project config: some agents load a repository's own config (Vibe `.vibe/`, `AGENTS.md`, MCP servers), which
  can loosen the floor. goose and Vibe have per-engine fixes (`vibe_engine.go:266-271`). A generic engine cannot
  know these; hence the "known good" curated list versus "experimental" split.
- Maintenance: ACP v2 is in Preview; mode methods are scheduled for removal. The generic backend and the mode guard
  should move to config options first, with CI against the pinned agents, before widening the set.

## Summary

galopin's generic ACP backend already carries the protocol, permission and replay logic. Per-engine code is mostly
data: where to find the binary, a private config home with the provider pointed at the proxy, the strip list, the safe
and hidden modes, and a few capability flags. A declarative manifest could replace most of `goose_engine.go` and
`vibe_engine.go` and make a new engine a data file plus a CI run, with the ACP registry as a catalogue and Zed's
`agent_servers` as the shape of a user-given command. The hard parts are not protocol: they are the gateway-only
rule (no standard way to redirect an agent's models), agents whose permission modes cannot be forced, and running
arbitrary commands with the user's rights while the OS sandbox stays parked.
