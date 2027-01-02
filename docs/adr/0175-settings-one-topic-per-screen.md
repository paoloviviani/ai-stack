# ADR 0175: Settings, Resources and Administration are a list, with one topic per screen

- **Status:** Accepted (2026-12-27, by the owner), released in Cerea 0.103.0. Amended 2026-12-28: Tools too.
- **Backlog:** C441.
- **Builds on:** ADR 0022 (administration is an API; the pages are only its clients). It replaces the page layout of these three areas in Cerea, not their settings.

## Context

The owner found Resources and Administration hard to use, mostly on a phone: sections were difficult to tell apart, some parts had a Save button and others did not, and it was hard to find one's way. The code explained most of it:

- a section's title had the size and weight of the labels under it;
- one page mixed two ways of saving: some fields waited for a Save button halfway down, others saved by themselves;
- Administration > Assistant stacked 12 unrelated sections, and on a phone nothing said what was further down.

## Decision

1. **One list, one topic per screen.** Each area opens on a grouped list. A row shows its name and its current value. On a phone the list and the topic are separate screens. From 1024 px the list is a menu on the left with the topic beside it.
2. **The way back to the chat is on every screen.** "Back to chat" returns to the chat, or the agent session, the user came from. It is separate from the arrow that goes up to the list. The browser's Back goes up one level at a time, and an item opened inside a topic is a level too.
3. **One rule for saving.** Switches and choices are saved when made, with a brief "Saved". Only typed text waits, for one bar with Discard and Save at the bottom. Leaving with unsaved text asks first.
4. **Saving at once holds in Administration too,** where it applies to all users. Two changes ask first: letting chat tools run without asking, and ending "Never expire" for produced files, which deletes files.
5. **Settings that only make sense together are saved together.** A reviewer is not switched on until it has a model; an embedding model is saved with its prefixes.
6. **Two administrators at once.** A screen sends only the fields that were changed. Before typed text is saved, the screen checks that nobody has changed it since, and says so if they have.
7. **Old addresses keep working,** with their tabs and anchors.
8. **Lists of items are plain rows** (added 2026-12-27, after the owner saw before and after pictures): models, knowledge bases, connectors, skills, projects and schedules. A row has the name, one line, a quieter line of facts where the list needs one, and a short state where there is something to know. Colour marks a problem, and the default model. A switch may work from the row. Every other action on one item, and its details, are on the item's own screen; Projects can also select several and delete them together. This also covers Projects and Schedules, which are outside the three areas.

Tools kept its tabs in 0.103.0; see the amendment. No setting was added or removed.

## Options not taken

- **Keep the long pages,** with one saving rule, larger titles and links to the sections. Less work, but the pages stay long, and on a phone length was the main problem.
- **A Save button on every screen.** Consistent too, but a switch that looks on and is not saved is the mistake users made.

## Consequences

- A new setting is a row and a card in an existing topic, or a new topic in the list. A screen does not draw its own frame, title or Save button.
- Reaching a setting by scrolling is gone; the list and its values take its place.
- Administration's list reads the current values, so opening it makes about a dozen small requests. A value that cannot be read leaves its row without one.
- Three areas (four since the amendment) share one frame, so a fault in it shows in all of them.

## Amendment (2026-12-28): Tools has the same structure

The owner asked for Tools to follow Resources. Tools (Schedules, Document extraction, Transcription, Speech) opens on the list on a phone, has it as the left menu from 1024 px, and has "Back to chat" on every screen. A schedule's page and its editor are one level below Schedules, and unsaved typing in the editor asks before it is lost. An item that has an address of its own, as a schedule has, uses the browser's history as it is; the others keep their entry in it.

[Cerea #944](https://github.com/paoloviviani/Cerea/pull/944), for the release after 0.103.0. The tab strip and the phone's section switcher had no other user and are removed.

## Amendment (2026-12-31): fewer settings, and pages by what the user looks for (owner)

The owner went through every screen and removed what they called unnecessary knobs.

- **Settings > Chats** lost how replies appear, pasting text directly, hidden values ([ADR 0112](0112-redaction-visibility.md)), background access for schedules (always there now; a schedule says when it is missing) and the choice of document reader.
- **The document reader is the administrator's.** "Default reader" moved from Administration > Knowledge to the Models group, and works with knowledge off. A choice appears only for users whose own provider serves a reader, which Pystino does not offer yet. Knowledge bases follow the same rule; the Extraction tool keeps its full choice. A stored choice of an administrator's reader counts as the default, and files already read stay as they are.
- **Resources > Connectors is two pages,** Remote connectors and Local connectors.
- **"What Auto may do", "Reviewer" and "Reviewer policy" are one page,** Approval model ([ADR 0109](0109-one-person-one-selector.md)). "Other computers" is Agent coordination permissions.
- **Old addresses keep working.** API clients that still send a removed setting are not refused; the setting is ignored (API revision 9).

[Cerea #988](https://github.com/paoloviviani/Cerea/pull/988) and [#994](https://github.com/paoloviviani/Cerea/pull/994), backlog C480, for the release after 0.107.0.

## Amendment (2027-01-02): the Mac app follows

The native Mac app has the same lists since 0.9.0 (2027-01-01), backlog C456. Two things differ: Settings opens in the main window and has a group "This Mac", and Administration and Console open in the browser.
