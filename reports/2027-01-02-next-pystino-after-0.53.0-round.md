# Test round: the Pystino after 0.53.0

- **Date:** 2027-01-02.
- **Status:** tested, not released. The release waits for the owner's go.
- **Tested commit:** main `b98f8d54` (PRs #186 and #187 after 0.53.0), its CI green.
- **Where:** a cloud machine with the real images of the deploy kit, first under Cerea 0.109.0, then under the next Cerea (`93ca677ef`). Models were stand-ins. The public model and price lists of Ollama, Chutes, LiteLLM and models.dev were the real ones.

## Verified

| Case | Result |
|---|---|
| **Upgrade from 0.53.0** | **Passed.** Healthy, no database step (the schema stays at `0103`), chats, a knowledge base and a project work as before. |
| **Back to 0.53.0 on the same data, and forward again** | **Passed after one step**, which the notes do not have yet: see "Release notes" below. Prices filled from the public lists are stored in a form that 0.53.0 reads. An Ollama Cloud provider left in place does no harm: 0.53.0 starts and lists it, but its **Test** then passes with a wrong key too. |
| **Ollama Cloud as a built-in provider** | **Passed, without a real key.** A wrong key is refused with a message that says where to check it. Discovery on the real list: 31 models, all with a context window, 22 that take pictures, two Clef models recognised as decision models. |
| **Fill missing prices** | **Passed.** For those 31 models: "Both" fills 28, models.dev alone 28, LiteLLM alone 7. "Both" was the higher of the two prices every time, for input, output and cached input. beam, clef-2 and clef:27b stay without a price, as documented. |
| **Import** | **Passed.** A model with a public price is imported with it. beam is refused until a price is typed. |
| **Recorded cost** | **Passed.** One chat of 50 tokens in and 5 out, none of them cached, through the Ollama type pointed at a stand-in, was recorded at exactly tokens times price. |
| **A provider from a file** | **Passed.** The Chutes example of the docs on the real list: 42 models, all with price and context window. |
| **Console** | **Add provider** shows **Ollama Cloud (OpenAI-compatible)** and, for the file, the group **From your files**. |

## Known fault of one engine, not of Pystino

- **With spark.cu, cached tokens are counted twice on `/v1/messages`.** The same prompt of 3,037 tokens is recorded as 6,074 once it is cached, on released 0.53.0 too. Anthropic's API leaves cached tokens out of `input_tokens`, and so do vLLM, SGLang and LiteLLM, so Pystino's sum is right for them. spark.cu leaves them in. Until this is fixed, usage, costs and quotas of a spark.cu model come out too high for clients of `/v1/messages`, such as Claude Code. `/v1/chat/completions` is right. Found on the real machine and explained by separate sessions, not repeated here: the stand-in models never reported cached tokens. Where to fix it is the owner's choice.

## Small faults found, none stops the release

- **clef:27b asks for an output price at import**, although the docs say it is billed on input only. Typing 0 works.
- **Complete opencode requests are labelled `client_disconnected`**, as in released versions. Spend, reports and quotas count them. Backlog P92.

## Not verified

- Ollama Cloud with a real key in this round. The feature's author tried it with one (PR #187).
- The decision request with a picture that is now refused (Melious, Eden AI): covered by Pystino's own tests only.
- A chat through a provider file, and `thinking_field`.
- Safari, a phone.

## Risks

- **Going back with a new provider file in place:** 0.53.0 does not start. The note below prevents it.
- **Outgoing traffic:** with "Both" or models.dev the gateway downloads `https://models.dev/api.json`. Where that is blocked, nothing is filled. The notes say so.
- **Cost on Ollama Cloud is an estimate**, as the notes say.

## Release notes

The Unreleased section matches what was seen. It lacks a "going back" entry. Proposed text:

> - **Going back to 0.53.0** needs no database step. First look at your files in `providers.d`: 0.53.0 does not start if one of them uses a field that is new in this version (`model_list`, `models`, `price_file_tag`, `models_dev_tag`, `thinking_field`). Remove those fields, or move the files out of the folder. Then put the 0.53.0 files back and run `docker compose up -d --wait`. An **Ollama Cloud** provider can stay, but 0.53.0 does not check its key.

Tried with `model_list` and with the file moved out of the folder. The other four fields are named because 0.53.0 does not know them either; they were not tried one by one.
