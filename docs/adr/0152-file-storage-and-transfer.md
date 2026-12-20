# ADR 0152: One component to store and move files

- **Status:** Accepted in principle (owner, 2026-12-20: "Yes, component first", on building one file storage-and-transfer component before agent artifacts steps 2 and 3). The details below are proposed and are confirmed by the first user's PR.
- **Evidence:** the architecture tech-debt review of 2026-12-20, section 1 (`reports/2026-12-20-architecture-tech-debt.md` once filed; today in the project's shared files).
- **Related:**
  - ADR 0150, agent artifacts: its first user (the copy in Cerea, and edits written back);
  - the `BlobStore` seam (GridFS or S3-compatible), which it keeps;
  - the erasure registry and the identity merge rules (`userKeyedCollections`), which it joins.

## Context

Files cross between the browser, the chat server, the sandboxes, the desktop app and agent machines in about eight bespoke ways:
- upload chunks;
- `files.read`/`files.download`/`files.zip.read`;
- `browser.stage`;
- Playwright downloads;
- prompt attachments as data URLs;
- MCP embedded resources;
- the sandbox manager's file calls;
- galopin's direct calls to Pystino.

All of them except the terminal send base64 inside JSON, each with its own chunk size (1, 3, 8 or 16 MiB, or the whole file), its own integrity check (a revision, a sha256, or none) and its own limits.

On the server, a file has four version models:
- text artifacts derived from messages;
- `codeExecutionOutputs` rows grouped by chat and name;
- live document snapshots;
- hand-edit versions.

Nine separate sweepers collect the garbage.

Every new feature that moves a file adds one more of each. Agent artifacts steps 2 and 3 were about to add a ninth transfer path and a fifth version model.

## Decision

Build one component with three parts. It is not a sync engine: nothing in the product needs continuous two-way sync of a working tree. What is needed is "copy this revision here" and "write this version there, unless it changed".

1. **Content-addressed blobs.**
   - New blobs are keyed by the sha256 of their bytes on the existing `BlobStore`, so the same bytes are stored once.
   - Cerea computes the hash itself; a hash sent by a machine or a browser is checked, never trusted.
2. **One file registry.** One collection for the files the product keeps. Each entry records:
   - **owner**: the user;
   - **scope**: a conversation, a project, or an agent session (`deviceId` and `sessionId`);
   - **kind and provenance**: made by a run, uploaded, or copied from computer X at path P, with the revision read and the revision shown;
   - **versions**: a list of `{sha256, size, mime, author (assistant, agent, user), turn, at}`.

   The registry, not the blob store, holds the references. It is added to the erasure registry and the identity merge. Deleting an entry releases its blobs, and one mark-and-sweep over the registry collects orphans. The Artifacts tab reads it.
3. **One transfer primitive.**
   - **Tickets.** A ticket is short-lived, single-purpose and single-use. It is bound to the user, to the device where one is involved, to a direction, to a maximum size and, for a download, to a sha256. It is never logged.
   - **Endpoint.** Plain HTTPS on Cerea's own origin. Uploads are resumable with the tus protocol; downloads support `Range`.
   - **Libraries.** Standard ones, not ours: `@tus/server` on the server, and a tus client in galopin and in the browser. Each licence must be compatible with Apache-2.0 and is checked before the first PR.
   - **Two machine ops.** galopin already connects to Cerea's origin, so the machine link needs only:
     - `files.push {path, ticket}`: galopin reads the file under the files policy, confinement and deny list, uploads it, and answers `{sha256, size, revision}`;
     - `files.pull {ticket, path, ifRevision}`: galopin downloads, checks the sha256, and writes atomically only if the file is still at `ifRevision`. This needs the machine's `fileWrite` power and the deployment's `CODE_FILE_WRITE_ENABLED`.
   - Payloads under 256 KiB may still ride inline on the link.
   - Secret files (`.env` and the §9.4 credential patterns) are always refused by `files.push`, whatever the deny list says.

## Staging

Each step ships alone.

1. The ticket endpoint, the blobs, the registry for agent sessions, and the two machine ops. Agent artifacts (ADR 0150 steps 2 and 3) are the first user.
2. Browser staging and Playwright downloads move onto tickets, then prompt attachments and MCP resource blobs above the inline threshold.
3. The registry takes new chat files. `codeExecutionOutputs` is backfilled, and the per-store sweepers and Office preview owner lists are retired.
4. The sandbox manager and the desktop app use the same tickets.

## Consequences

- There is one place for caps, hashes, retention and erasure, and future features (Continue in /code, cloud environments, live view downloads) reuse it.
- Big files stop being base64 inside JSON frames on the machine link.
- The protocol is additive: two new ops behind a new machine capability. An older galopin keeps the old paths until step 2 retires them in a batched release.
- Risk: the migration of existing stores in step 3 is a data migration. It is done with a backfill and a dry run, and only after steps 1 and 2 have run live.
