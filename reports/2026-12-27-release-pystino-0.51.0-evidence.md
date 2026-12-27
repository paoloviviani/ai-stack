# Release evidence: Pystino 0.51.0

- **Date:** 2026-12-27, written before the tag.
- **Status:** in test. What is below is done; more changes join this release; the owner gave the go for when all is merged and tested (2026-12-27, 00:58 UTC).
- **Tested commit:** `8909be446`, the last commit of [#157](https://github.com/paoloviviani/Pystino/pull/157), for the decision models, the three recorded streams and the numbers in tool calls. The rest ran on earlier commits of the same pull request; what came after them changes only the reading of a decision model's answer, documentation and notes. It holds main (#154, #155, #156 and the documentation pictures of #158), the version, the regenerated deploy files, the notes, and the two fixes below.
- **Paired with** Cerea 0.101.0 in its own deploy files. [Cerea 0.102.0](2026-12-27-release-cerea-0.102.0-evidence.md) pins this release.

## What is in it

| PR | Summary |
|---|---|
| #154 | Numbers in the arguments of tool calls are screened, and come back as numbers. |
| #155 | More kinds of conversation item are screened: tool results, documents, search results, citations. |
| #156 | Predictions and prompt variables are screened too; repairs from the reviews of the other two. |
| #157 | Two faults found in this test, see below. |

## Verified

A separate stack, built from source, with Mistral 5 Nano (`mistral-5-nano`) through a relay that records what the test gateway sends out. No hidden value left the gateway in any test.

- **The live redaction check** (`scripts/test_redaction_live.py`): all checks passed.
- **VAT numbers** (`vat_cases.py`): 15 of 15 with each of the three policies.
- **Numbers in tool-call arguments:** 8 of 8 never left the gateway; those in earlier calls went out as placeholders, 4 of 4.
- **Restored for the tool, as a number where the tool takes one:** Responses, streamed and not, and chat completions, streamed and not. 16 of 16 in two runs with the fix.
- **The whole path with a rule that restores:** one chat, one opencode session and one Vibe session, each with a tool call whose argument holds a hidden value. The tool got the real values.
- **Upgrade from the published 0.50.0, back, and forward again:** no database step (revision 0101 throughout), nothing lost.
- **CI** of #157. PENDING
- **Reviews:** #157 was reviewed by Opus apart from its author: the notes once, the first fix once, the second three times. All findings that this release could cause are fixed.

## Found in the test and fixed in #157

- **Streamed tool calls of Mistral 5 Nano arrived cut off when a rule had hidden a value and restored it.** Nano ends a call with two pieces in one frame, and the first was lost with the text held back. Only streamed chat completions were affected. 0.50.0 has the same fault: three recorded streams break in both, and are whole with the fix.
- **What counts as the answer of a decision model** on an OpenAI-compatible provider is stricter: one word, yes or no, and nothing else. Checked with Nano registered as a decision model on 59 standard cases: it allows none, as intended for a model that thinks first.

## Not verified

- A real Claude conversation with thinking, open during the update (covered by tests with recorded shapes).
- The new decision parsing on a raw answer of a running Granite Guardian: the gateway of the test does not give raw answers. It is covered by tests with the shapes Granite is documented to answer. If it were wrong, there would be no verdict and the user would be asked.
- The spaCy and GLiNER images built in full from the release commit.
- Tool calls from a provider that sends no `index`: some frame shapes break when a value is restored, as before (backlog P76).

## Risks

- **More is screened, so more can be hidden or blocked.** A rule that blocks can refuse a conversation that passed before, and a long number in a tool call can be taken for a phone number.
- **A judge that adds words to its yes or no** no longer gives a verdict; Cerea then asks the user each time. After an upgrade, run the console's test of each decision model.

## Going back

Put the files of 0.50.0 back. No database step. Redaction then reads fewer parts again, and the two faults above return.
