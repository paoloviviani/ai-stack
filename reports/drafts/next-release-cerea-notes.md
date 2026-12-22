# Release notes: Cerea, next release (DRAFT)

Text for the version's section in `kit/CHANGELOG.md`. The entries already under "Unreleased" there stay, except "Python code blocks no longer run where `execute_code` is offered", which shipped in 0.94.1 and has to be dropped from it. The ones marked *new* are missing from it today.

**Pins:** Cerea and Pystino at their new versions, other images unchanged except that Postgres, Valkey and MongoDB are pinned by digest.
**To update:** this version rewrites the owner of every chat, file and setting once, and you cannot go back without a backup. *(Applies once the re-key migration is switched on; check the commands against `docs/dev/person-key.md` at the tag.)*

1. Stop the chat on every host, and leave MongoDB running: `docker compose stop chat`.
2. Back up: `docker compose exec backup cerea-backup now`, or without the backup sidecar `docker compose exec -T chat-mongo mongodump --quiet --archive --gzip > chat-mongo.archive.gz`. If your files are in S3, back up the bucket too.
3. Run the usual upgrade line, then `docker compose pull && docker compose up -d`.
4. Wait for `person_key_rekey_done` in `docker compose logs chat`. The chat works in the meantime. Expect about 25 minutes per 100,000 long conversations. If the chat is stopped midway, it resumes by itself, after up to about three minutes.

Update galopin on each agent machine (re-run the install line). No configuration changes needed.

Highlights:

- *new* **Files your agents show work like the chat's own.** Diagrams, React pages, code and slides open in the panel, and a page brings the files next to it. Opening a file keeps a copy with its versions, so it opens when the computer is off. You can share a link to a copy, and edit a Markdown or CSV file and save it back to the computer.
- *new* **The Auto reviewer knows what you asked for.** When Auto reviews a tool call, it now also reads your own messages and where an outside address came from, in chats and in agent sessions on your computers.
- *new* **A better PDF viewer.** Select and copy text, search, zoom, use the contents list and the links, with no 60-page limit.
- *new* **Starlight**, a moving background pattern, in Settings → Appearance. It stays still when your system asks for reduced motion.
- *new* **Expanded thinking looks different from the answer**: italic, muted, with a line on its left.
- *new* **Connecting an account from the desktop app completes.** The sign-in may finish in your normal browser, as long as you are signed in to Cerea there as the same user.
- *new* **Connector sign-in is stricter.** The provider's token address must be HTTPS and its answer must name a `token_type`. If a connector that worked can no longer sign in, check those two first.
- **A connectors computer no longer needs your approval**, and Vibe can keep its own Mistral models.
- *new* **Agents on your computers reach connectors over HTTPS.** An updated galopin calls them at `/api/v2/runs/<id>/mcp` on the chat's address. If you run your own reverse proxy, let that path through. An older galopin keeps working as before.
- **Web fetch uses the browser, where one is deployed, for pages a plain request cannot read**; `FETCH_BACKEND` is gone.
- **Sign-in library upgraded** (openid-client 6): see the note on client ids with punctuation.
- **Valkey now runs with the chat too**: the `satellite` and `generic` presets get one more small container.
- **Short share links open the shared file again.** On the app's own address (`/s/…`) they opened the sign-in page, since 0.55.0. Links on the share subdomain were not affected.
- *new* **Fewer browser approval cards.** A card offers "Allow again in this task", and Cancel and Apply ask only when they submit a form. *(Accept, Share, Reply and Post always ask: check against the follow-up to #776 once it is merged.)* A download or commit link that leads to another site now needs both sites on the administrator's allow list, so some deployments may see a new card there.
- **Pairing the desktop app with goose or Mistral Vibe now installs it.** Before, the computer was paired but the engine was missing and no agent session could start. Update the desktop app; computers already paired that way are repaired when it connects. Vibe needs uv on the computer. The Agents panel now says "Desktop app" for such computers.
- *new* **Fixes:** a chat woken by a background task no longer shows an empty answer; project cards have their outline again; a table keeps its "locked" note while the assistant is writing to it; after Mistral 5 Nano refuses Medium thinking once, Cerea remembers its levels and Retry works.
- **The new Pystino:** Eden AI decision models accept `s3://` addresses, and every response carries the id of its usage row. See its changelog.
