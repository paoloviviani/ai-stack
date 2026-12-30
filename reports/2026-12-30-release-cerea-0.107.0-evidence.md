# Release evidence: Cerea 0.107.0

- **Date:** 2026-12-30.
- **Status:** released 2026-12-30: tag `v0.107.0` on `ce7860d4c` (the merge of release PR #985, main with #986), CI green on the release PR (one cancelled Mac job re-run), images pull with no login, the fresh-kit test printed `E2E_OK`, the upgrade check from v0.50.0 printed `UPGRADE_OK` (on a re-run: the first stopped on a host port that was briefly in use, so `stable` and the GitHub release were done by hand with the script's own commands), the API file and the desktop builds are attached. The owner said on 2026-12-29 "fix these, release and then stop", which covers Pystino first (0.52.0), then Cerea pinned to it, then the Mac app. The live stack is not part of it and was not touched (still Cerea 0.106.0, Pystino 0.51.2).
- **Tested commit:** `2d698b542`, the head of the last open PR (#984) with everything on main before it. Main after #984 is `8bbdd440e`, and `git diff` between the two is empty: the same content. #986 was added afterwards (main `785a39eb2`): main differs from the tested commit by #986 only (`ops.go` of galopin's ACP backend, its tests, one changelog line), which was tested separately (below). The PR #984 checks were green on the tested commit, except the Intel Mac build, cancelled there for lack of a runner (it passed on the PR's previous head); the release PR's CI covers the Mac builds.
- **Gateway:** Pystino 0.52.0 (released 2026-12-30, [evidence](2026-12-29-release-pystino-0.52.0-evidence.md)); the Cerea pin moves to it, and `deploy/ci/pystino-contract.env` too.

## What is in it

| PR | Summary |
|---|---|
| #978 | Dark theme padding fix (from a contributor; merged with the owner's yes). |
| #979 | Shorter text under Fetching a URL on the Web admin page. |
| #980 | A schedule could run a coding agent on another model without saying so (Vibe, goose): now the prompt is not sent and the run is marked failed. |
| #981 | Pairing a computer again with opencode kept its old engine: the command names the engine. galopin checks the options chosen together with the existing ones, and one more fix in galopin (the release notes only say to update galopin; details are in the private security reports). |
| #982 | "Sign out everywhere else" lasts in the chat: a signed-out browser is asked for the password again. |
| #983 | Schedules of a coding agent have one choice: Plan, Ask or Auto; a schedule saved with agent mode `plan` runs on Plan. |
| #984, #986 | A schedule that reuses a Vibe session works after galopin restarts: #984 for a schedule without a mode, #986 for one saved on Ask or Auto (as the editor saves it). These need the new galopin on that computer. |
| Pystino 0.52.0 | Pinned by this release: users change their own password in the console, quotas on users' own providers, costs reported in any currency, OpenRouter requests recorded. Tested in [its own report](2026-12-29-release-pystino-0.52.0-evidence.md). The kit README now says so. |

## Test round (scratch stack: the candidate image, Pystino 0.52.0, Nano; real opencode 2.6.0 and Vibe 3.2.9 computers with the galopin of the commit)

| Case | Result |
|---|---|
| **#982** | **Passed** (bundled sign-in provider). After "Sign out everywhere else" from the first browser: its own console and chat stayed signed in; the second browser's console answered 401 at once; its chat answered 200 inside the first minute and 401 after it; the chat's sign-in sent it back for a new sign-in, and a browser then showed the provider's password form. |
| **#981, the command** | **Passed.** The Pair a computer dialog shows `--engine opencode` in both the install and the enroll parts. |
| **#981, pairing again** | **Passed.** A computer paired with Vibe, paired again with `--engine opencode` and started, offers opencode (the pairing made a second entry, as expected). galopin said it kept the machine's settings except the options passed. Not run: a real sign-in, and the galopin options checks beyond its own tests. |
| **#983** | **Passed for the server.** A coding-agent schedule saved with mode `build` and Auto ran "with Allow permissions" in a real opencode session (Nano) and made its file. A schedule saved with mode `plan` ran on Plan and made no file. Not run: the editor in a browser (the editor's saved values were read in its code: it saves `build` for Ask and Auto, `plan` for Plan). A schedule made through the API with no mode on opencode runs on Plan; the editor does not send that. |
| **#984** | **Passed.** A schedule reusing a Vibe session with a named model ran; galopin was restarted; the next run was sent, not failed. (That schedule had no mode in its step; with a mode saved on Ask or Auto the fault was still there: see #986.) |
| **#986, Vibe schedule as the editor saves it** | **Passed.** Two schedules reusing a Vibe session, with mode `ask` in the step, one on Ask and one on Auto: with galopin built from #986's head both ran before and after a galopin restart (status `sent`). Control with the galopin of the tested commit after the same restart: both failed (`session/set_mode: Session not found`). Scratch stack with the published Cerea 0.106.0 and Pystino 0.52.0; Nano as the model. Not run: the editor in a browser, goose. #986's own checks passed except the macOS smoke job, cancelled for lack of a runner (it had passed on #984); the release PR's CI covers it. |
| **Sign-in exchange with the built image** | Same answer as before (400 from the provider's side of the callback). |
| **Chat log** | No error-level line during the round. |

## Not verified

- A sign-in provider set up like the live one (only the bundled one ran), a real sign-in for #981.
- The schedule editor, the Computers page and the pairing dialog on a phone or in Safari.
- #978 on screen (dark theme padding), the Mac builds of the desktop app (the release PR's CI covers them).
- Anything in #979 beyond its text.
- The live stack: not part of this release.

## Upgrade note found during the release

The images `cerea-sandbox-python` and `galopin-hosted` of a release are not pulled by `docker compose pull`, because no compose service uses them as its image: the sandbox manager pulls the Python image on the first sandbox after an update (about 220 MB, 10 minutes allowed). The changelog now says so, with the optional `docker pull`. Read from the live configuration without any change: both 0.106.0 tags exist in the registry, and `galopin-hosted` is not used while cloud environments are off.

## Risks

- #983: schedules saved with agent mode `plan` run read-only; the changelog tells users to check their schedules.
- #981 and #984 need an updated galopin on the computers; the notes say so.
- With Pystino 0.52.0, a cost quota on a provider billed at its reported cost may be reached sooner than before, and the costs recorded for new requests change.
