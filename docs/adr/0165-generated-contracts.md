# ADR 0165: Contracts from schemas: the code panel API and the machine protocol

- **Status:** Accepted (owner, 2026-12-20: "Very much yes, to all of them"); Decision 4 confirmed by the owner on 2026-12-21 ("Both recommended"): Go is checked against the schema, not generated. Built (Cerea [#763](https://github.com/paoloviviani/Cerea/pull/763), [#764](https://github.com/paoloviviani/Cerea/pull/764), merged 2026-12-21, released in Cerea 0.95.0).
- **Related:**
  - ADR 0155 (typed configuration: zod at the boundary, the same tool);
  - ADR 0157 (one SSE writer: the code panel's stream endpoints are not part of this ADR);
  - ADR 0152 (file transfer: adds two machine ops, which follow the rule below);
  - Pystino's console, which already generates its client types from OpenAPI (openapi-typescript).
- **Source:** the [architecture review of 2026-12-20](../../reports/2026-12-20-architecture-tech-debt.md), section 8; backlog C345.
- **Scope:** no wire change. URLs, methods, bodies, the superjson response format, status codes and error messages stay as they are.

## Context

Read on Cerea `main` (`cdaf65baf`, 2026-12-21).

**The code panel API** is one catch-all route, `src/routes/api/v2/code/[...path]/+server.ts` (2,411 lines).
- A table `RULES` of 56 `{method, pattern}` entries (regular expressions over `v1/workspaces/...`, `v1/agents/...`, `v1/terminals/...`, `v1/providers/...`, `v1/profiles`, `v1/permissions/pending`) admits a path. Three exported handlers (`GET`, `POST`, `DELETE`) then branch on the path again.
- Request bodies are checked with zod in places (27 `z.object` in the file), not everywhere.
- Responses are superjson (`superjsonResponse`), so Dates arrive as Dates.

**Its client** is `src/lib/codeApi.ts` (1,590 lines, 81 `fetch(` calls), written by hand. It imports result types from `machineProtocol.ts`, so a change of shape on one side compiles until the browser meets it.

**The machine protocol** is written twice.
- TypeScript: `src/lib/types/machineProtocol.ts` (1,674 lines) mixes 84 hand-written `interface`/`type` declarations with zod schemas (about 150 `z.` uses: `resFrameSchema`, `noticeFrameSchema`, `mcpFrameSchema` and others). There are no transforms, refinements or lazy schemas in it.
- Go: structs spread over `agent/dispatch.go` (52 struct types), `agent/internal/backend/types.go`, `agent/internal/link/link.go` and others, many with methods.
- Prose: `agent/PROTOCOL.md` (716 lines), the spec of record.
- **The fixtures** (`agent/protocol-fixtures/`, about 290 files) already keep the two in step: Cerea's `machineProtocol.fixtures.spec.ts` parses every machine-to-Cerea frame with the zod schemas and checks completeness against `OP_NAMES` and the other lists; galopin's `protocol_fixtures_test.go` decodes every fixture into the real Go structs with `DisallowUnknownFields`, re-marshals and compares, and enumerates the code. The fixtures are written by hand, never generated.

What the fixtures cannot see: a field added to a TypeScript interface and to a Go struct but never put in a fixture, or a shape described only in an interface that no zod schema checks at runtime.

## Decision

### Code panel API

1. **Ordinary SvelteKit routes,** one file per resource, replacing the catch-all and its regex table. The paths stay exactly as they are (`/api/v2/code/v1/workspaces/[id]/files/content` and so on), including the provider routes that take everything up to the last segment (a rest parameter). The machine-forwarding helpers that the handlers share move to `src/lib/server/code/panel/`.
2. **One contract module, `src/lib/codeContract.ts`,** client-safe, with one entry per endpoint: method, path builder, zod schema of the path parameters, the query and the body, and a zod schema of the response. Each route parses its input with the entry's schemas through one small wrapper (`codeRoute(entry, handler)`) that also writes the superjson response and keeps today's error messages.
3. **`codeApi.ts` is derived from the contract:** one typed `call(entry, input)` helper does the fetch and the superjson decode; the 81 calls become calls to it, with types from `z.infer`. Response schemas are checked in tests and in development builds, not on every production response.

### Machine protocol

4. **zod is the source of the shapes; Go is checked against it, not generated (recommended).**
   - Every frame, op request and result and event in `machineProtocol.ts` gets a zod schema; the hand-written interfaces become `z.infer` of them.
   - A script emits JSON Schema (draft 2020-12) from those schemas with zod's own `z.toJSONSchema` into `agent/protocol-schema/`, committed. CI regenerates and fails on a difference. zod is already a dependency (4.6.7, licence MIT, read from its `package.json` on 2026-12-21).
   - galopin gains one conformance test with `github.com/google/jsonschema-go` v0.4.2 (licence MIT, read from the module's `LICENSE` on 2026-12-21; already in `agent/go.sum` as a dependency of the MCP Go SDK, so it becomes a direct test dependency, not a new one). The test:
     - validates every fixture's `frame` against the schema for its `_meta` op and direction;
     - infers a schema from each registered Go struct (`jsonschema.For`) and compares the property names and the required set with the emitted schema, so a field on one side only fails the build.
   - The Go structs stay hand-written, with their methods, in their packages.
   - **Why not generate the Go structs** (the review's suggestion and the wording of C345): the protocol is full of discriminated unions and nullish fields, which JSON-Schema-to-Go generators turn into `interface{}` or pointer-everything types, so a generated set would sit beside today's structs with adapters between them. The fixtures already round-trip the real structs; the property check closes the remaining gap with no second type set. **Revisit** if the property check proves noisy or misses a class of drift: then generate leaf payload types only, with a maintained generator (for example `github.com/omissis/go-jsonschema`; its licence and maintenance are to be checked at source before adoption, not verified here).
5. **PROTOCOL.md keeps the semantics** (what an op does, ordering, limits, errors) and points to `agent/protocol-schema/` for shapes. Fixtures stay hand-written, and the rule in `agent/protocol-fixtures/README.md` stays: a protocol change updates the fixtures in the same commit. It also updates the zod schema, and the generated schema with it.

## Steps

1. Split the catch-all into ordinary routes, one resource at a time, with the existing route specs (`src/routes/api/v2/code/__tests__/`) green and unchanged. The `_RULES` export, which two of those specs read (`permission-rules.spec.ts`, `stale-guard.spec.ts`), is replaced by the list of route files when the last route moves.
2. The contract module and `codeRoute`; then `codeApi.ts` moves onto `call(entry, input)`.
3. zod schemas for every protocol shape that has only an interface today; the interfaces become `z.infer`.
4. The JSON Schema emitter, the committed schema and the CI check.
5. galopin's conformance test.

## Alternatives considered

- **tRPC, ts-rest or oRPC for the code panel.** Each would change URLs or the body format that the shipped web client uses; the problem is a missing schema, not a missing framework.
- **OpenAPI for the code panel,** as Pystino does. The code panel is TypeScript on both ends; zod shared by both is shorter than a document between them.
- **Generate the Go structs from JSON Schema** (quicktype, go-jsonschema). See Decision 4; kept as the fallback.
- **Make Go the source** (infer from structs, generate zod). The zod schemas already validate incoming frames at runtime in Cerea, which Go-inferred schemas would have to reproduce.
- **Leave it.** The fixtures catch most drift, but the 2,400-line route and the hand-written client stay the most frequent place for a shape mismatch.

## Consequences

- The code panel gets one file per resource and a typed client; a path or body change fails type checking on both sides.
- Every machine protocol shape has one schema; drift between TypeScript and Go fails a test even when no fixture covers the field.
- Effort M, risk low: no wire change, and each step keeps the existing specs.
- **Owner decision (2026-12-21, "Both recommended"):** Go is checked against the schema, not generated, which departs from C345's wording.
