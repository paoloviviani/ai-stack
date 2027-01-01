# ADR 0152: One component to store and move files

- **Status:** Accepted in principle (owner, 2026-12-20: "Yes, component first", on building one file storage-and-transfer component before agent artifacts steps 2 and 3). The details below are proposed and are confirmed by the first user's PR.
  - **Built:** step 1 in Cerea PR [#748](https://github.com/paoloviviani/Cerea/pull/748) (merged 2026-12-21, released in Cerea 0.95.0).
- Changed by [ADR 0180](0180-any-supported-agent-on-a-computer.md) (accepted 2026-12-31; merged after Cerea 0.108.0, not released yet): the built-in secret list no longer hides files from the user, and still keeps them from reaching a model by themselves.
- **Evidence:** the architecture tech-debt review of 2026-12-20, section 1 (filed separately in `reports/`).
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
   - New blobs are named by owner and sha256 (`<owner>-<sha256>`, the naming the seam already uses) on the existing `BlobStore`, so the same bytes of one user are stored once. Deduplication is per owner, never across users: erasure then deletes a user's blobs directly, and no user can learn whether another holds a file.
   - The seam keys blobs by `ObjectId` today and keeps sha256 only as metadata. Step 1 adds a unique index on bucket, owner and sha256, and handles two uploads of the same bytes racing (the second finds the first).
   - Cerea computes the hash itself while it streams; a hash sent by a machine or a browser is checked, never trusted.
2. **One file registry.** One collection for the files the product keeps. Each entry records:
   - **owner**: the user;
   - **scope**: a conversation, a project, or an agent session (`deviceId` and `sessionId`);
   - **kind and provenance**: made by a run, uploaded, or copied from computer X at path P, with the revision read and the revision shown;
   - **versions**: a list of `{sha256, size, mime, author (assistant, agent, user), turn, at}`.

   The registry, not the blob store, holds the references. It is added to the erasure registry and the identity merge (`userKeyedCollections`, ahead of any blob cleanup; on a merge, entries that collide on owner and sha256 are folded into one). Deleting an entry releases its blobs, and one mark-and-sweep over the registry collects orphans. The Artifacts tab reads it.
3. **One transfer primitive.**
   - **Tickets.** A ticket is short-lived, single-purpose and single-use. It is bound to the user, to the device where one is involved, to a direction, to a maximum size and, for a download, to a sha256. It is never logged.
   - **Endpoint.** Plain HTTPS on Cerea's own origin, which galopin already knows from enrolment. The ticket travels in a header, never in the URL, so proxies do not log it. Uploads are resumable with the tus protocol; downloads support `Range`.
   - **Staging.** A resumable upload needs a store that every replica can reach before the blob is complete: S3 multipart where the deployment uses S3, otherwise a staging collection in the database, copied into `BlobStore` when the upload completes. A sweeper removes staged uploads whose ticket has expired.
   - **Libraries.** Standard ones where they fit: `@tus/server` on the server and `tus-js-client` in the browser. Go tus clients are thin, so galopin may carry a small client of its own against the tus specification; that choice, and each licence's compatibility with Apache-2.0 and maintenance state, are settled before the first PR.
   - **Two machine ops.** galopin already connects to Cerea's origin, so the machine link needs only:
     - `files.push {path, ticket}`: galopin reads the file under the files policy, confinement and deny list, uploads it, and answers `{sha256, size, revision}`;
     - `files.pull {ticket, path, ifRevision}`: galopin downloads, checks the sha256, and writes only if the file is still at `ifRevision`, else answers `conflict` with `details.revision`. This needs the machine's `fileWrite` power and the deployment's `CODE_FILE_WRITE_ENABLED`. Its cap is the ticket's maximum size, at most 50 MiB: deliberately above `files.write`'s 1 MiB, which stays for small inline edits. Its confinement is `files.write`'s, word for word: inside the workspace root (`os.Root`); `.git`, deny-listed and secret paths are `forbidden`; a symlink is never written through; the folder must exist; a temporary file then a rename, keeping the mode; one audit line per write.
   - Payloads under 256 KiB may still ride inline on the link.
   - Secret files (galopin's fixed list, `protected.SecretFile`: `.env`, `.env.*` except example, sample and template files, `.envrc`, and the built-in §9.4 credential patterns) are always refused by `files.push` and never written by `files.pull`, whatever the deny list says.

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
