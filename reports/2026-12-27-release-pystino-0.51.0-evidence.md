# Release evidence: Pystino 0.51.0

- **Date:** 2026-12-27, written before the tag, updated after it.
- **Status:** released on 2026-12-27 as `v0.51.0` (`433c0d19`), on the owner's go. Not live yet: a live upgrade needs its own go.
- **Tested commits:** all of [#157](https://github.com/paoloviviani/Pystino/pull/157), which holds main, the version, the regenerated deploy files, the notes and the fixes below. `0a0472fb` for the full round; `9d12da8c` for the fix found in it. `00cc7619` came after them: it makes the reading of a decision model's answer stricter still, and has its own tests; the upgrade from 0.50.0 and back, chat, opencode and Vibe with Nano, with and without a privacy rule, and the 59 judge cases (none allowed) passed on it before the release. The tag adds only a docs page to it.
- **Paired with** Cerea 0.101.0 in its own deploy files. [Cerea 0.102.0](2026-12-27-release-cerea-0.102.0-evidence.md) pins this release.

## What is in it

| PR | Summary |
|---|---|
| #154 | Numbers in the arguments of tool calls are screened, and come back as numbers. |
| #155 | More kinds of conversation item are screened: tool results, documents, search results, citations. |
| #156 | Predictions and prompt variables are screened too; repairs from the reviews of the other two. |
| #159 | Discovery reads what Mistral says about its models; "Fill missing prices" finds Mistral and Nebius prices. |
| #160 | Mistral's reasoning models work with coding agents. |
| #157 | Three faults found in this test, see below. |

## Verified

A separate stack, built from source, with Mistral 5 Nano (`mistral-5-nano`) through a relay that records what the test gateway sends out. No hidden value left the gateway in any test.

- **The live redaction check** (`scripts/test_redaction_live.py`): all checks passed.
- **VAT numbers** (`vat_cases.py`): 15 of 15 with each of the three policies.
- **Numbers in tool-call arguments:** 8 of 8 never left the gateway; those in earlier calls went out as placeholders, 4 of 4.
- **Restored for the tool, as a number where the tool takes one:** Responses, streamed and not, and chat completions, streamed and not. 16 of 16 in two runs with the fix.
- **The whole path with a rule that restores:** one chat, one opencode session and one Vibe session, each with a tool call whose argument holds a hidden value. The tool got the real values.
- **Upgrade from the published 0.50.0, back, and forward again:** no database step (revision 0101 throughout); models, policies, users, keys, prices and usage identical each time.
- **Mistral (direct),** against a stand-in that refuses every field missing from Mistral's published schema (except `stream_options`): opencode and Vibe, two messages with a tool step each, and a chat in Cerea, with a rule that hides and restores a value; opencode and Vibe also without. No 422, reasoning shown as reasoning, no hidden value at the stand-in, the real ones in the tool and the answer.
- **Discovery** against the same stand-in: kinds, windows, tools, reasoning and prices; the moderation model is not offered; a model already added does not change.
- **Logs:** no unexpected errors.
- **CI** of #157: green on `00cc7619`.
- **Reviews:** #157 was reviewed by Opus apart from its author: the notes, each fix, and how they work together with #159 and #160. All findings that this release could cause are fixed.

## Found in the test and fixed in #157

- **Streamed tool calls of Mistral 5 Nano arrived cut off when a rule had hidden a value and restored it.** Nano ends a call with two pieces in one frame, and the first was lost with the text held back. Only streamed chat completions were affected. 0.50.0 has the same fault: three recorded streams break in both, and are whole with the fix.
- **What counts as the answer of a decision model** on an OpenAI-compatible provider is stricter: one word, yes or no, and nothing else. Checked with Nano registered as a decision model on 59 standard cases: it allows none, as intended for a model that thinks first.
- **Every message from opencode failed on a Mistral (direct) provider.** opencode names the output limit `max_completion_tokens`; Mistral's schema has only `max_tokens`. It is now sent under that name.

## Not verified

- **Mistral's real API,** for the requests, the model list and the prices. Other fields its schema does not have, such as `seed`, are still passed on when a client sends them.
- A real Claude conversation with thinking, open during the update (covered by tests with recorded shapes).
- The new decision parsing on a raw answer of a running Granite Guardian: the gateway of the test does not give raw answers. It is covered by tests with the shapes Granite is documented to answer. If it were wrong, there would be no verdict and the user would be asked.
- The spaCy and GLiNER images built in full from the release commit.
- Tool calls from a provider that sends no `index`: some frame shapes break when a value is restored, as before (backlog P76).

## Risks

- **More is screened, so more can be hidden or blocked.** A rule that blocks can refuse a conversation that passed before, and a long number in a tool call can be taken for a phone number.
- **A judge that adds words to its yes or no** no longer gives a verdict; Cerea then asks the user each time. After an upgrade, run the console's test of each decision model.

## Going back

Put the files of 0.50.0 back. No database step. Redaction then reads fewer parts again, and the faults above return.
