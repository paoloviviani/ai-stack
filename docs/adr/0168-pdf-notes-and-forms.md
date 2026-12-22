# ADR 0168: PDF viewing, notes and forms in Cerea

- **Status:** Accepted (owner, 2026-12-22: "very very good. go full steam with that", on the proposal of a viewer first, then notes and form filling saved as versions). Step 1 is merged (Cerea PR 777, 2026-12-22). Step 2 is built (Cerea PR 783) and merges after the release being prepared on that date.
- **Backlog:** C361.
- **Keeps:**
  - ADR 0135: versions are snapshots, a save never overwrites, a user's save never joins an assistant turn;
  - ADR 0136: the Office preview, which shows Word, Excel and PowerPoint files as PDFs in the same pane;
  - the existing `fill_form` and `place_text` operations, which stay the assistant's way to write into a PDF.

## Context

Cerea drew a PDF as pictures: up to 60 pages, with no text to select, no search, no links and no zoom. A user who wanted to mark a passage or fill in a form had to download the file, use another program and upload it again. The assistant then had a second file, not a new version of the first, and could not read notes in it.

pdf.js, which Cerea already ships (6.3.289, Apache-2.0), includes a complete viewer and editors for highlights, text, drawings, images, signatures and comments. It can also fill in forms and write the result into the file.

## Decision

### Step 1: the viewer

- Use pdf.js's own viewer components rather than extend our page drawing: selectable text, search, zoom, contents, links, pages drawn as they are reached.
- A PDF is untrusted input. Scripts in it never run, XFA stays off, and nothing in it can start a request: icon names, embedded media and attachments from the file are cut off from the network. Links open only after the existing confirmation, and only http(s) and mailto.
- Everything pdf.js loads comes from Cerea's own origin.

### Step 2: notes and forms

1. **Tools:** highlight, text on the page, drawing, image, comment, and a pictured signature (drawn, typed or from an image). Form fields can be filled in on the page.
2. **Where:** in the user's own chat, on the newest version of a PDF of the conversation, whether the user attached it or the assistant made it. Everything else opens read-only: older versions, shared links, Office previews, files an agent showed, project and knowledge documents.
3. **Saving is explicit.** A Save button writes a new version of the file. Closing with unsaved changes asks first. There is no autosave: a version for every stroke would bury the ones that matter.
4. **The browser makes the bytes, the server stores them.** pdf.js appends the changes to the file. The server checks the owner, the conversation, the size, that the bytes are a PDF, and that the version it was based on exists and may be edited. It then stores them with the function every other version uses. The PDF check runs in a separate process with its own memory and time limits, because a file of a few kilobytes can expand to gigabytes.
5. **A newer version made meanwhile** (the assistant wrote one while the user was marking) is handled as for Office files: the user's save is kept as the newest version, says which version it started from, and the other version stays in the list.
6. **Digitally signed PDFs open read-only**, because an edit can invalidate the signature. **Encrypted PDFs** also open read-only in this step: the document tools cannot read them, so the assistant could not follow the edits. The server refuses both, not only the page.
7. **The assistant reads the notes.** `doc_outline` on a PDF lists them: page, kind, the note's text, and the words under a highlight. The assistant is told that the user edited the file until it has read the edited version. When no tool of the turn can read a PDF, it is told once.
8. **A signature is not remembered.** It lives in the page until the file is saved. Cerea keeps no signature library.
9. **No new setting.**

## Not included

- Changing or deleting text that is already in the PDF.
- Redaction. A black box drawn on top leaves the text underneath, so no tool is offered that looks like redaction.
- Reordering, deleting or merging pages by hand. The assistant can already do it.
- Digital (certificate) signatures.

## Alternatives

- **darkline** (Apache-2.0) edits existing text too, but its browser editor is a separate app of about 12 MB with no way found for a host page to open or save files in it. It would mean maintaining a modified copy.
- **Writing the notes on the server** from a list of positions: a second implementation of what pdf.js already does, with a second set of bugs in how it looks.

## Consequences

- pdf.js upgrades now touch behaviour, not only drawing. The traps are listed in Cerea's `docs/dev/pdf-viewer.md`.
- The editors' texts and dialogs are Cerea's to supply and translate.
- Each save stores the whole file again, within the conversation's existing storage limits.
