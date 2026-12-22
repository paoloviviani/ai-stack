# Release evidence: Pystino 0.46.1

- **Date:** 2026-12-22. Tested at the release commit `7a43b4c1` ([#134](https://github.com/paoloviviani/Pystino/pull/134)).
- **Owner go:** 2026-12-22, 14:43 UTC: "yes", to the question whether the fix for the stray thinking block should go out as 0.46.1 together with Cerea 0.96.0. The upgrade of the live stack is not part of it.
- **Status:** written before the tag.
- **Paired with:** Cerea 0.95.1, the newest release when it was made. Cerea 0.96.0 is to pin it.

## What is in it

| PR | Summary |
|---|---|
| [#133](https://github.com/paoloviviani/Pystino/pull/133) | When the privacy pipeline had replaced something, the last characters of the model's reasoning arrived after its answer. They now come before it. |
| [#130](https://github.com/paoloviviani/Pystino/pull/130) | `deploy/` is generated from the Cerea deploy kit (ADR 0162 step 4). It was already merged, so it goes out with this release. It changes something only for deployments made from the Pystino repository: every container is recreated once, and users sign in to Authelia again. |

No database migration and no new required setting.

## Verified

- **CI** passed on the release commit `7a43b4c1` (the console's job was skipped, because nothing in it changed) and on `b5256512`, the commit before it.
- **An independent review** of the release commit, of the streaming change and of the changelog found nothing that must be fixed before the tag. The pinned digest of the Cerea image matches the registry, and the generator reports `deploy/` as current for kit v0.95.1.
- **The fix, on built images,** with a scripted provider and an email address replaced by the pipeline, in 12 streams:
  - on 0.46.0 the fault shows in all 12;
  - on 0.46.1, 10 of 12 have exactly the order of the same stream without the pipeline. The other two are the first and third points under "Known limits";
  - on both, the text is complete and restored in all 12.
- **Random streams,** 6,000 per setting, through the restoring step of both images: with one choice, no text was lost, doubled or left unrestored. Text in the wrong order fell from 3,052 streams to 14. In 12 of the 14 one frame carries both reasoning and answer, and in the other two one frame carries reasoning and the start of a tool call. There, the last characters of an earlier piece of answer can come after that frame's reasoning.
- **The Pystino-only deployment, upgraded from 0.46.0** as `docs/deployment.md` says: all services healthy after 29 seconds, with the data intact and the same API key working. All 9 containers were recreated, and the gateway was not healthy for about 24 seconds. Sign-in through Authelia works. A console session that was open before the upgrade stays valid; only the next sign-in asks for the password again. The proxy answers 404 on `/internal/*`, browsers get the new "Page not found" page, and API paths still answer JSON.
- **Going back to 0.46.0** on the same database: sign-in, data and a completion work.

## Not verified

- A live provider that streams reasoning, through the privacy pipeline.
- The `acme` and `upstream` TLS modes of the generated `deploy/` with real containers.
- Mail and password reset in Authelia with both new settings present.
- The console's screens were not clicked through.

## Known limits

None of these blocks the release. None drops or doubles text, but the second can show a placeholder where the original text belongs.

- A provider that sends a blank piece of answer beside a piece of reasoning gets that blank placed too early, before the reasoning still being held back. New in this release.
- With more than one choice (`n` above 1), a placeholder can stay unrestored in one choice when another one finishes. The user then sees the placeholder instead of the original text. In random streams with two choices, built to provoke it, this happened in 2,709 of 6,000, the same number on 0.46.0. To be fixed.
- The end of a tool call's arguments is held until the end of the reply. The same in 0.46.0; clients that follow the call's index are not affected.
- When a provider goes back from answer to reasoning, and sends that reasoning in one frame with more answer or with a tool call, the last characters of the earlier answer can arrive after it. Seen only in the random streams above.

## Risks

- The change is in the path of every streamed answer that goes through a privacy pipeline.
- Operators who deploy from the Pystino repository should upgrade at a quiet moment, because the gateway is briefly down.

## Rollback

Pystino 0.46.0. No schema change, and the step back was run.
