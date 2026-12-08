# ADR 0135: live documents and snapshots, turn-based editing with the assistant (amends ADR 0103)

- Status: **accepted** — one version per turn released in 0.78.0, turn-based editing released in 0.79.0 (2026-12-08); proposed 2026-12-07; **§2 replaced by turn-based editing** (owner, 2026-12-07 evening, see the
  last section). Owner direction of 2026-12-07: "for documents where we support user editing,
  versions should be really snapshots, while the document being actively worked on is still the same"; "in general
  keep at most one version per turn for the assistant"; co-editing means **the user and the assistant** in the same
  document, with the assistant's edits as tracked changes marked as its own.
- Amends: ADR 0103 §4 (Euro-Office as an editing engine) and the version rules of the document tools.
- Related: Cerea PR #505 (Euro-Office direct integration, one version per editing session), the October spike
  (`reports/2026-10-26-euro-office-spike.md`, live plugin channel), `reports/2026-12-07-euro-office-direct.md`,
  backlog C12, C261 (tracked changes from our engine), C266.

## Context

Today every write to a file makes a new version: each `doc_edit` call by the assistant, and (before #505) every
save of the user's editor. With a user editing in Euro-Office while the assistant works, this produces a stream of
versions, editor reloads on every assistant write, and "kept both" forks when both save. #505 reduced the user's
side to one version per editing session, but the assistant still writes whole new files, and the user's open editor
has to reload onto them. Real co-editing needs one document both sides change in place.

Euro-Office attributes a change to the session that made it. An assistant edit applied through a plugin inside the
user's editor is credited to the user. Euro-Office has no `createConnector` (checked in the October spike), so an
assistant with its own name needs its own editor session.

## Decision

### 1. One live document, versions are snapshots

- A file the user can edit has **one live document**: the working copy. While an editor session is open, the live
  document is that session; otherwise it is the stored working copy.
- **Versions are snapshots** of the live document, listed as the file's history. A snapshot is taken:
  - when the user asks for one ("Save a version", with an optional name);
  - when the last editor session closes with changes;
  - **once per assistant turn** that changed the document (§3);
  - before a restore. Restoring a snapshot makes the live document equal to it; nothing is deleted.
- Snapshots are immutable and are what share links, downloads of "a version" and the history pane show. The chat's
  file card points at the live document, with the history behind it.
- Force-saves (before the assistant reads, or periodic) update the working copy only; they never make a snapshot.

### 2. The assistant is a co-editor with its own identity

- When a document is open in an editor, the assistant's document tools act on the **live session**, not on the file:
  Cerea joins the same document key as a second participant named "Cerea assistant" (its own avatar/colour) and
  applies the edits there, so the user sees them appear and keeps typing.
- **Direct edits by default.** The assistant edits the document directly. Only when the user explicitly asks for
  suggestions/tracked changes does it make **tracked changes authored by "Cerea assistant"**, which the user accepts or
  rejects in the editor's Review mode (owner decision 2026-12-07).
- When no editor is open, the assistant edits the working copy with our own engine (ADR 0103 §5, precise edits),
  and C261 writes tracked changes with the same author name, so the result looks the same when the user opens it.
- The assistant reads the live document (force-save, or reading through its own session), so it always sees the
  user's latest text.

### 3. At most one version per assistant turn (all files, not only Office)

- Within one assistant turn, all writes by the assistant to the same file collapse into **one** version (the
  turn's snapshot): the first write of the turn creates it, later writes in the same turn update it. The turn's
  snapshot is finalised when the turn ends. This applies to every file and artifact the assistant writes, edited by
  users or not.
- For live documents, the turn's snapshot is taken when the turn ends, labelled with the assistant's change summary,
  so "undo what the assistant did in that turn" is "restore the snapshot before it".

## Consequences

- Fewer, meaningful versions; no editor reloads during co-editing; the assistant's work is reviewable as tracked
  changes under its own name; one rule for versions across artifacts.
- New moving part: a server-side editor participant (a headless browser session per open document the assistant
  edits, started on demand and stopped when idle). It costs memory and must be isolated and rate-limited. Its
  feasibility is the spike below.
- Storage: working copies (one per file) plus snapshots; force-saves stop creating versions.
- Version semantics change for existing files: old versions stay as snapshots; nothing is migrated destructively.

## Spike (before acceptance)

Prove the risky part with a throwaway Euro-Office server: a headless "Cerea assistant" participant joins a document
the user (a second browser) has open, applies edits through the Document Builder API (`callCommand`) **as tracked
changes credited to "Cerea assistant"** while the user types in the same paragraph; check attribution, conflicts,
latency, memory per participant, and that the session's save carries both. Also check whether a plugin in the
user's own editor can set the author of a tracked change (which would avoid the participant), and the minimal
Cerea wiring (the document tools routing to the live session, one snapshot per turn).

## Owner decisions (2026-12-07)

1. Assistant edits in an open document are **direct edits** unless the user explicitly asks for tracked changes; then
   the assistant uses tracked changes credited to "Cerea assistant".
2. **No periodic snapshots.** Snapshots are taken on events only (user request, last editor session closing with
   changes — which Euro-Office also reports when every participant has left or timed out —, once per assistant turn,
   before a restore). The working copy is kept by force-saves, so a long session that never closes loses no work; it
   only has no intermediate history points.
3. **At most one version per assistant turn applies to every file and artifact**, edited by users or not.

## Clarification (2026-12-07, Opus, within the owner's decisions)

The "once per assistant turn" event has two halves: just **before** the assistant's first write of a turn, if the
working copy holds user changes not yet in a snapshot, they are snapshotted ("Before the assistant's changes"); the
turn's own snapshot is taken when the turn ends. So undoing the assistant's turn is restoring the snapshot before it,
and the user's edits are never merged into the assistant's snapshot. Working copies live in their own collection
(`liveDocuments`), not as numbered versions; existing versions are the snapshots, nothing is migrated.

## Backend-agnostic tools (owner, 2026-12-07)

The model-facing document tools (`doc_outline`, `doc_read`, `doc_edit`, `doc_create`…) keep one schema whatever editor
is deployed. Live documents and snapshots are backend-neutral; editors plug in behind a small interface: Euro-Office
with the co-editor is a *live* backend (reads and edits go into the open session), a client-only browser editor (e.g.
eigenpal's free edition on small deployments) would be a *non-live* backend that only produces user saves into the
working copy and snapshots. With no editor configured, the tools behave exactly as before (the stored-file engine).


## Amendment: turn-based editing, no live co-editor (owner, 2026-12-07 evening)

Owner: "Drop the live edit, keep the turn based." The live co-editor was built as draft PRs (Cerea #516 participant
service, #520 live tools, part of #522) and works, but costs too much for what it adds: a 3.7 GB image and ~0.6 GB per
open document, a headless browser per session, a ~0.8 s keystroke drop in the user's editor on the assistant's first
change, an editor crash on the assistant's track-changes switch, and tracked live replacements that sometimes landed
twice (about 6 in 40 real runs, cause unknown). §2 is replaced by:

- **The user and the assistant take turns on a file.** When the assistant first reads or writes a file that is open in
  an editor during a turn, the editor saves the user's text into the working copy and switches to reading, with a short
  note that the assistant is working on the file. Locking from the first read (not only the write) keeps the assistant
  from editing stale text; a turn that does not touch the file locks nothing.
- The assistant edits the working copy with our own engine (ADR 0103 §5): direct edits by default, tracked changes
  credited to "Cerea assistant" only when the user asks (C261).
- **When the turn ends** (finished, failed or stopped) the lock is released and the editor reopens on the result.
  Versions follow §1 and §3 unchanged: "Before the assistant's changes" before the turn's first write, one snapshot per
  turn.
- The model-facing tools keep one schema; there is no live backend. Every editor (Euro-Office, a future client-only
  editor, none) uses the same path, so the lock is the only editor-specific part.
- Live co-editing is **parked for good for Euro-Office** (owner: "keep the code around in case it's needed, but I would
  park the feature for good, at least for euro office"). The branches (`feat/live-coeditor`, `feat/live-tools`,
  `feat/live-ux`, `spike/coeditor`) are kept; the PRs stay closed.
