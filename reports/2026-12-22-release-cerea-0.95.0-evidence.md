# Release evidence: Cerea 0.95.0

> **After the release:** chat sign-in through GitLab fails in 0.95.0 with HTTP 500. The fix is for [0.95.1](2026-12-22-release-cerea-0.95.1-evidence.md).

- **Date:** 2026-12-22. Final tests on the code of Cerea main at `5637cc473`, with Pystino `3e131222` unless noted. After that commit come only documentation (#790) and the release commit (#789: versions, changelog, one test).
- **Owner go:** 2026-12-22, 08:46 UTC: "don't wait for me, go asap", for this release once #786, #787 and #788 were merged and the final tests had passed. The live stack is not part of it.
- **Pins:** Pystino 0.46.0 (released before it, [evidence](2026-12-22-release-pystino-0.46.0-evidence.md)).

## What is in it

| PRs | Summary |
|---|---|
| #752, #751, #765, #742 | Sign-in on openid-client 6; connector OAuth on the MCP SDK; a connector's sign-in completes from the desktop app; galopin on `golang.org/x/oauth2` (ADR 0163). |
| #737, #756, #759, #761, #748 | Files an agent shows: every kind the chat has, a copy kept in Cerea with versions, share links, and editing Markdown and CSV back to the computer (ADR 0150), on one file store and transfer (ADR 0152). |
| #741 | The Auto reviewer reads the user's own messages and where outbound targets came from, in chats and in agent sessions on users' computers (ADR 0156). |
| #746, #739, #762 | Valkey for the chat's stop, turn and live-feed signals, in every kit profile with the chat (ADR 0160 step 1); one SSE writer and one request id (ADR 0157); the answer is saved before the turn is marked done. |
| #745 | Web fetch falls back to the headless browser; `FETCH_BACKEND` is gone (ADR 0167). |
| #740, #738 | Connectors-only computers pair without a Confirm; Vibe can keep its own Mistral provider. |
| #774, #758, #766, #750 | Starlight background; expanded thinking looks different from the answer; project cards drawn as one box; Mistral 5 Nano's thinking levels are learned. |
| #743, #744, #747, #763, #764, #767, #775 | Internal: one jobs module, typed configuration, one approval decision function, the machine protocol and the code panel API under one contract, run tools as one MCP server (ADR 0153, 0154, 0155, 0165, 0166 steps 1-2); tests that pin the two chat agent loops (#775, ADR 0164). |
| #749, #755, #757, #769, #770, #773, #781, #785, #786, #787, #790 | User data is filed under the gateway's id for the user (ADR 0161). **The migration is on: it rewrites the chat's database at the first start.** With it, the upgrade and going-back instructions. |
| #771 | Agent machines call run tools over HTTPS with a run token (ADR 0166 step 4). An older galopin keeps the previous path. |
| #776, #788 | Fewer browser approval cards (backlog C216 and C180): "Allow again in this task", and a plain Cancel or Apply asks only when it could submit a form. Accept, Post, Share and Reply ask as before (owner, 2026-12-22). |
| #777 | PDF viewer: select, search, zoom, contents and links, no page limit. |
| #779 | The desktop app installs the goose or Vibe engine it pairs with. |
| #778 | Two fixes found by these tests, below. |
| #753, #768 | The kit generates Pystino's deployment; Postgres, Valkey and MongoDB pinned by digest (ADR 0162). |
| #754, #760, #784 | Flaky tests fixed at their cause; two were in the app: a table being edited keeps its "locked" note while the assistant writes, and stopping a run closes its approval card at once. |

**Found by these tests and fixed in #778:**

- Cerea refused every copy of a file an agent showed, so sharing and editing it failed too. It compared galopin's machine id with the pairing row's id. Never released.
- Short share links on the app's own address (`/s/…`) opened the sign-in page instead of the shared file, since 0.55.0. Caddy applies `rewrite` before `uri strip_prefix`. Links on the share subdomain were not affected. The kit's tests of these routes were skipped in CI until now.

**Not in this release** (owner, 2026-12-22): the shared agent loop (ADR 0164) and step 3 of the tool server (ADR 0166). They go in the one after.

## The release itself

Run by the release thread, which reported these results:

- `release.sh` printed `released v0.95.0` for `87fe70d55`, with CI and the kit workflow green on that commit.
- The fresh-kit sign-in with the published images printed `E2E_OK`, and the upgrade check from 0.50.0 printed `UPGRADE_OK`.
- Checked again afterwards: the tag and the `stable` branch point at `87fe70d55`, the GitHub release is published, and the `cerea` and `cerea-documents` images can be read without a login.
- **The desktop builds were not attached yet** when this was written: their workflow on the tag was waiting for a macOS runner. The fix for goose and Vibe pairing (#779) reaches users only with them.

## Verified on the final code

On images built with the kit's build arguments, unless noted, on a scratch machine. They were built before the last merges from a local merge of the same branches, whose files are identical to `5637cc473`. The live stack was not used.

- **Full CI on main at `5637cc473`**, with the full end-to-end suite: passed. ([run](https://github.com/paoloviviani/Cerea/actions/runs/51022143301))
- **The browser spec that CI skips** (`tests/playwright-browser-e2e.spec.ts`: real galopin, pinned Playwright MCP, headless Chromium), against a local server, not an image: 9 of 9.
- **The re-key on agent data**, upgrading from a build in the middle of this batch (`b56f6abc4`, before the re-key), because 0.94.1 keeps no copies of shown files: a session opened before stays signed in, its background grant refreshes, kept files open, the computer stays paired, and a scan of every collection finds no row still owned by an old user id, apart from rows left on purpose.
- **Sign-in with an identity provider on another origin** (Keycloak 26.4, private CA), the case that broke in 0.94.0: chat and console sign-in, token refresh and sign-out.
- **A real agent session** through the kit's Caddy: connector call over HTTPS, a shown file kept in Cerea, a public link, an edit written back, a stale edit refused. The model was scripted.
- **Valkey stopped and started again:** sign-in and sign-out still work, and the chat reconnects.
- **Killed midway through the re-key**, also from `b56f6abc4`, with 4,050 conversations and 6 accounts: resumed alone and finished 246 seconds after the kill, with no conversation lost. One account without a gateway id moved at its first sign-in, and one merge without a target was left alone, both as designed. The last step, a second start, ran out of time here; it passed on the same migration code at `840548fbf`.
- **`scripts/release/upgrade-check.sh v0.94.1 main`:** `UPGRADE_OK`, the re-key done with nothing left over, a chat with an attachment, a knowledge base and a project intact. This run used Pystino 0.45.1, which the kit still pinned; the next one used the pair being released.
- **The kit README's upgrade from 0.94.1 and going-back steps with the restic sidecar, as written in #790:** the block that fetches the backup stops with no id or a wrong one, and ends with `FETCHED: now upgrade` for the id the backup printed. The upgrade finished the re-key, and going back from those files, after a later backup had also run, gave 0.94.1 with the same data and no migration record.
- **In a browser** (Chromium) on that upgraded stack, as a new user: sign in, send a message, get the answer; the settings, projects, resources and agents pages open. The service worker did not register there, which I put down to the test certificate and did not look into.

## Verified earlier in the batch

On images built from `5827bbaaf` and `3e131222` unless another commit is named.

- **Sign-in with an identity provider on another origin** (Keycloak 26.4 over HTTPS with a private CA), the case that broke in 0.94.0: the whole path through the provider's form and the callback, for the chat and the console; token refresh through the background grant, twice, with rotation; sign-out at both ends, after which the provider asks for the password again. The client id and secret held `-`, `.`, `~` and `!`, which openid-client 6 now escapes, and Keycloak accepted them. 0.94.1 run side by side gives the same requests and answers, step by step.
- **Sign-in with the bundled Authelia**, three times in one browser session as `signin_check.py` does.
- **Upgrade from 0.94.1** (`upgrade-check.sh`, changed only to build Pystino from main too): `UPGRADE_OK`. A chat with an attachment, a knowledge base with a file and a project survive.
- **A session opened on 0.94.1 stays signed in** after the upgrade, and the grant 0.94.1 stored still refreshes.
- **Rollback** of the upgraded stack to 0.94.1 and Pystino 0.45.1, before the re-key was switched on: the same data checks pass.
- **Valkey:** stopped, sign-in, the main page and sign-out still work and the chat logs one warning; started again, the chat reconnects by itself. The `generic` preset, which had no Valkey before, starts healthy with it on a fresh install.
- **galopin** from the built image enrolled with the device flow against Keycloak, refreshed its token, and appeared paired as a connectors-only computer with no Confirm. The 0.94.1 galopin connects to the new Cerea.
- **A real agent session**, on images of `ba18e29f8` (with #771) and then of #778's branch, through the kit's Caddy: galopin with opencode 2.5.1 enrolled as an agent machine, confirmed in Cerea; the agent listed the connectors, called one over HTTPS after its approval card, and showed a Markdown file. With #778, Cerea kept a copy with the same bytes, the copy opened from a public link without signing in, an edit was written to the file on the computer, and a second edit from the old version was refused. The model was scripted.

### Rehearsals of the re-key migration

Run on images built from the safety branch (#785), before it was merged, with the switch turned on locally: `f185917f5` for the first four checks, `e950e7f46` for the others. The last three, from the kill onwards, were repeated on `9b9b6e0dc`, which changes how the lock is waited for. All data was synthetic, except in the run described last.

- **Upgrade from 0.94.1** with a chat, an attachment, a knowledge base and a project: the migration ends as `done`, the data checks pass, and a second start changes nothing.
- **Agent data**, from `b56f6abc4`: a session opened before the upgrade stays signed in, its background grant refreshes, cross-origin sign-in and sign-out work, old share links and kept files open, the computer stays paired, and a new agent session works.
- **A scan of every collection** found no row still owned by an old user id, apart from rows left on purpose.
- **Going back:** restoring the MongoDB backup and starting the previous image works, and upgrading again afterwards works.
- **First start with no gateway configured:** nothing is written. Once the gateway is configured, the migration runs normally.
- **Killed midway**, with 4,050 conversations of about 31 KB and 6 accounts: Docker restarted the chat, which waited for the old lock, resumed, and finished 195 to 230 seconds after the kill in three runs. In the one on `9b9b6e0dc`, MongoDB was also restarted during the wait. No conversation was lost. During the wait, a user with chats under both keys saw all 3,000 of them.
- **A half-finished account merge** is completed. One whose target account is gone is left alone and logged for the operator.
- **An account with no gateway id yet** is moved at its first sign-in, with all its chats, settings, projects and memories.

**On a copy of a real deployment's database** (first run, by another session, on `e950e7f46` with the switch on; isolated from the live stack, with the owner's agreement; 28 conversations, 51,397 documents in 72 collections, MongoDB 8.0.34):

- From 0.94.1 data the migration took 0.94 seconds and ended as `done`, with no leftovers, pending accounts, merges or collisions. The app answered about 4 seconds after the container started.
- Every document was compared field by field: 534 owner fields moved to the right gateway id. The rest was identical, except 7 conversation statistics, which starting 0.94.1 also changes, and one expired lock. No collection lost or gained rows, apart from the migration's own records.
- A second start changed nothing. Restoring the dump and starting 0.94.1 took 25 seconds, and upgrading again worked.
- Not tested there: sign-in and anything a signed-in user sees, the real gateway, the knowledge chunks in Postgres, account merges, an interrupted run, and the image as CI builds it.
- With the migration's author: a log line that counts 15 built-in skills as left (reworded in #786), and 3 `mcpElicitations` rows that keep an old user id.

The same session repeated it on `e90df7dd2` (#786, built unmodified, the switch on): 0.91 seconds, the same 534 owner fields and nothing else moved, a second start changed nothing, and killed midway it finished 199 seconds after the restart with the same data. It then followed the kit README's way back to 0.94.1, as written at `d3f9b4bee`, in 62 seconds: rows added after the backup were gone, all 49,685 MongoDB documents were identical to the backup, and all 44 Postgres tables had the same row counts. A Postgres dump differed from the backup in 20 lines. 16 are CHECK constraints, and the 6 of those inspected look like the same rule printed differently. The other 4 lines were not looked at. Authelia's SQLite database was not compared.

**The operator's path, on a scratch stack** with the bundled Authelia and synthetic data:

- `scripts/release/upgrade-check.sh v0.94.1 claude/td-rekey-on`, as written at `d3f9b4bee`: `UPGRADE_OK`, the re-key done with nothing left over, and the user's data checked before and after it.
- The kit README's "Upgrading to the release that moves to the gateway's user ids", with a backup by hand and with the restic sidecar. Going back gave a 0.94.1 that signs in, with the same data, no migration record, and without the chat made after the backup. The commands changed twice while they were tested, and the version tested here is in #787 (`b831c22b5`). The only changes made for the test were local images in `.env` and naming the snapshot to fetch.
- With a missing backup directory, or an old release that does not exist, the commands that remove the databases stop and delete nothing.
- **Found and fixed on the way:** the sidecar's default retention keeps one snapshot a day, so another backup on the day of the upgrade deleted the one taken before it, which was the only way back. The instructions now fetch the backup's files before the upgrade, and going back from those files worked after a later backup had run.

## Not verified

- On the published images: only the release script's own checks above. The other tests used images built from the same code.
- A file version uploaded in the moments its account is being merged can be lost (backlog C366, known limit).
- The re-key migration on a large real database (the real copy was small), with files in S3, with several chat replicas, or killed during an account merge or while files are moved.
- The upgrade instructions' steps for an S3 bucket, and going back across a Pystino database change: both sides were at migration 0099.
- The agent session in a browser: it was driven through the chat's API. Shown files other than Markdown, and pages with their files.
- Code mode in a real sandbox on this build; CI's `sandbox` job covers it.
- Connector OAuth against a real provider, and the sign-in started from the desktop app.
- Web fetch falling back to the browser on the built image (the `fetch` profile was not started).
- Upgrading an existing `generic` or `satellite` install (only a fresh `generic` one was started).
- An identity provider other than Keycloak and Authelia; one that does not URL-decode Basic credentials could refuse a client id with punctuation.
- MongoDB 4.4 with this batch. The stacks ran MongoDB 8, and CI does not test 4.4.
- #779 on a real Mac, on arm64 Linux, and a pairing against a real server followed by a real Vibe session. Its author ran it on Linux x86_64 (Go suite, desktop tests, three Electron smoke scripts, real installs of Vibe 3.1.3 and goose 1.63.0), and CI's macOS builds and smoke test passed.
- #777 in Firefox and Safari, on a real phone, with a screen reader, and with a real JBIG2 or JPEG 2000 scan. Its author ran `tests/pdf-viewer.spec.ts` (10 of 10); the macOS smoke test got no runner.
- Starlight in Safari and Firefox.
- The macOS smoke test on the release commit: the job got no runner on main and was cancelled, as on several earlier commits. The macOS builds passed there. The smoke test last passed on the release pull request, one documentation change earlier, and on #779's branch.

## Risks

- **#741 went in with a mixed evaluation** ([report](2026-12-21-reviewer-context-eval.md)): one reviewer model passed the gate, the other failed it (`s3://` errors, which Pystino #129 addresses, and two more routine calls sent to the user). The owner chose to merge.
- **#771 has no fallback:** with an updated galopin, a reverse proxy that breaks `POST /api/v2/runs/<id>/mcp` breaks connectors in agent sessions. The kit's own proxy passes it.
- **The re-key migration goes forward only.** Stop every replica, back up, fetch the backup's files, then upgrade. The way back is that backup, restored into empty databases, and the previous release.
- #776 can add cards on existing deployments: a download or commit link that leads to another site now needs both sites on the administrator's allow list.
- Connector sign-in is stricter: a provider whose token answer has no `token_type`, or whose token endpoint is not HTTPS, is refused.
- A desktop app update that brings a new Vibe version replaces it under a Vibe still open in a terminal (#779), as the install script already does.
- A deployment that runs the headless browser but had `FETCH_BACKEND=direct` now uses the browser for pages a plain request cannot read.
- The release gate still signs in only with the bundled provider on the chat's own origin. The cross-origin check above is run by hand.

## Rollback

By restoring the backup taken before the upgrade into empty databases and starting 0.94.1, as the kit README says; anything written since is lost. Tested on synthetic data and on a copy of a real database.
