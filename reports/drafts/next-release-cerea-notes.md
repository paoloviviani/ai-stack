# Release notes: Cerea, next release (DRAFT)

Text for the version's section in `kit/CHANGELOG.md`. The entries already under "Unreleased" there stay; the ones marked *new* are missing from it today.

**To update:** the usual upgrade line, then `docker compose pull && docker compose up -d`. Update galopin on each agent machine (re-run the install line). No configuration changes needed. *(To revise if the re-key migration is on: back up MongoDB and stop every replica first.)*

Highlights:

- *new* **Files your agents show work like the chat's own.** Diagrams, React pages, code and slides open in the panel, and a page brings the files next to it. Opening a file keeps a copy with its versions, so it opens when the computer is off. You can share a link to a copy, and edit a Markdown or CSV file and save it back to the computer.
- *new* **The Auto reviewer knows what you asked for.** When Auto reviews a tool call, it now also reads your own messages in the chat and where an outside address came from.
- *new* **Starlight**, a moving background pattern, in Settings → Appearance. It stays still when your system asks for reduced motion.
- *new* **Expanded thinking looks different from the answer**: italic, muted, with a line on its left.
- *new* **Connecting an account from the desktop app completes.** The sign-in may finish in your normal browser, as long as you are signed in to Cerea there as the same user.
- *new* **Connector sign-in is stricter.** The provider's token address must be HTTPS and its answer must name a `token_type`. If a connector that worked can no longer sign in, check those two first.
- **A connectors computer no longer needs your approval**, and Vibe can keep its own Mistral models.
- **Web fetch uses the browser whenever one is deployed**; `FETCH_BACKEND` is gone.
- **Sign-in library upgraded** (openid-client 6): see the note on client ids with punctuation.
- **Valkey now runs with the chat too**: the `satellite` and `generic` presets get one more small container.
- *new* **Fixes:** a chat woken by a background task no longer shows an empty answer; project cards have their outline again; Mistral 5 Nano no longer fails when Medium thinking is chosen.
