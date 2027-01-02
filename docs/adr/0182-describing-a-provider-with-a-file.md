# ADR 0182: Describing an LLM provider with a file

- **Status:** Accepted (owner, 2027-01-01). Four fields, the console group and the how-to page are merged in [Pystino #186](https://github.com/paoloviviani/Pystino/pull/186). `models_dev_tag`, the public price sources and the Ollama Cloud type are merged in [Pystino #187](https://github.com/paoloviviani/Pystino/pull/187).
- **Backlog:** P90.
- **Changes:** extends the provider catalogue in YAML (backlog P4). [ADR 0032](0032-provider-plugins.md) stands; its Python entry point is not developed further for now.

## Context

A YAML file in `providers.d` can add a provider: name, address, type, region, retention and prices. Chat works for a provider that speaks OpenAI's or Anthropic's API. Importing its models mostly does not: of the public model lists of eight hosted services read on 2027-01-01 (Chutes, SambaNova, Cerebras, Novita, Venice, DeepInfra, Hugging Face, Ollama Cloud), the generic type read no price from any, and lost the context window or the features of most. Six of them had one price per model, without a currency, per single token, or under other names.

The owner wants providers described by files for now, limited to the two APIs Pystino speaks, and wants this easier to find. A provider with another API still needs a translation layer in Pystino.

## Decision

Ollama Cloud, which started this, becomes a built-in type, because a file cannot describe its key test, its second feature list or the requests it refuses. Five fields are added to a catalogue entry. Points marked (ours) are implementation choices.

### `model_list`: how to read the provider's own list

```yaml
model_list:
  currency: USD
  price_per: million_tokens        # or: token
  fields:
    input_price: pricing.prompt
    output_price: pricing.completion
    cache_read_price: pricing.input_cache_read
    cache_write_price: pricing.input_cache_write
    context_window: limits.max_context_length
    max_output_tokens: limits.max_completion_tokens
    reasoning_efforts: reasoning.supported_efforts
  inputs:
    image: capabilities.vision
  features:
    tools: capabilities.function_calling
    reasoning: capabilities.reasoning
    json_mode: capabilities.json_mode
```

1. Every part is optional, but `currency` and `price_per` come together, and a price field needs both. There is no default unit: a price per token read as a price per million is wrong by a million, in the dangerous direction. (ours)
2. A path is names separated by dots. In `inputs` and `features`, a value counts when it is `true`, and where the path reaches a list, the rest of the path is looked up in the list (`tags.vision`). There are no expressions, defaults or templates.
3. A field that is not named is read as today. An input or output price that is missing, negative or not a number leaves the model unpriced, which the import refuses; it is never read as free. An embedding or rerank model needs no output price. A missing cache price leaves cached tokens at the input price. A currency stated by the list itself wins over the file's, and two that disagree leave the model unpriced. Input and output prices that are both 0 also leave it unpriced, because lists say 0 for models billed another way, unless the list also gives, in its own currency, the rate that kind of model is billed by (per page for OCR, for example); a model that really is free is imported by typing 0 or writing it under `prices`. (ours)
4. The result is the same listing the reader gets from any provider, rewritten before it is read, so prices, limits and features keep one reader. (ours)
5. It is accepted only for a type that reads its list the generic way. A type that fetches its own list (Mistral, Anthropic and others) refuses it at start. The types for a server of one's own (vLLM, SGLang, llama.cpp) refuse its price part, because their models are free by default and a wrong path would go unnoticed. (ours)

### `models`: facts written by hand, per model

```yaml
models:
  "gemma4:31b":
    kind: chat
    context_window: 262144
    input_modalities: [text, image]
    features: [tools, reasoning]
    reasoning_efforts: [none, medium]
```

6. The names are the provider's. A fact written here replaces what the list says. It describes a model the provider lists and never adds one: the provider is the only authority on what it offers ([ADR 0053](0053-model-pricing-sources.md)). (ours)
7. Prices stay in `prices`, which are dated.

### `price_file_tag`: the provider's name in LiteLLM's price file

8. *Fill missing prices* looks there under this name instead of the type's. An entry whose input and output prices are both 0 is ignored, because that file lists local models as free under the same name as a hosted service. (ours)

### `thinking_field`: where the provider reads earlier thinking

9. Clients send a model's earlier thinking back as `reasoning_content`. An Ollama server of one's own reads only `reasoning` (read in its public code) and drops the other without an error, so in a long task the model no longer sees why it made its earlier calls. With `thinking_field: reasoning`, Pystino moves the text to that name in the requests it sends to this provider. Ollama's hosted service reads both names (measured), so its type does not need the field.
10. The value is one of the three names Pystino already knows and redacts: `reasoning_content`, `reasoning`, `reasoning_text`. A message that already carries the named field is left alone. Without the field, requests do not change. It applies to chat completions only, and a fallback to another provider uses that provider's own setting. (ours)
11. It is refused for types that translate thinking themselves (Anthropic, Mistral). (ours)

### `models_dev_tag`, and filling prices from public sources

[models.dev](https://models.dev) is a public list of models and prices (MIT licence), kept by volunteers and not by the providers. `models_dev_tag: groq` names the provider's entry there, as `price_file_tag` does for LiteLLM's file. Without it, a provider of the generic type is not looked up on models.dev, so "Both" means LiteLLM alone. The types for a server of one's own refuse it at start.

- **The choice:** for every provider, *Fill missing prices* takes them from public sources: **Both, the higher price** (default), LiteLLM, or models.dev (owner). The higher of the two is an upper bound where the lists disagree, for example when one holds only an off-peak rate.
- **Order:** the provider's own list, then, when the box is ticked, `prices` in the file and after them the public sources. Anthropic and Mistral use `prices` without the tick. (ours)
- **Never free, never silently lower:** an entry without a price, or with 0 for both input and output, gives no price. Where models.dev has a higher price for long prompts, the highest is used. With "Both", if a list that applies cannot be read, nothing is filled from either and the administrator is told; a model that models.dev bills in another unit, whose cost there cannot be read, or whose audio costs more (unless the provider's list says the model has no audio), is not filled from LiteLLM alone. (ours)
- **Refresh prices** is unchanged: it reads only the provider's own prices (owner).
- No price is copied from a provider's web page (owner). A model in neither list needs a price typed at import or written in the file.

### Ollama Cloud as a built-in type

- It uses Ollama's OpenAI-compatible endpoint and is named for it, "Ollama Cloud (OpenAI-compatible)" (owner). A translation layer for Ollama's own API would not add the cost, which that API does not report either.
- **Cost is an estimate:** Ollama returns token counts but no cost, so the cost is those counts times static token prices. The documentation says so. Ollama charges DeepSeek half outside 12:00 to 18:00 UTC on weekdays. With "Both", a DeepSeek model that LiteLLM also lists is estimated at the full rate at all hours (all of them on 2027-01-01). One that only models.dev lists, or any with models.dev alone, is estimated at the lower rate, so its price needs checking.
- On 2027-01-01, "Both" priced 28 of its 31 models, LiteLLM alone 7 and models.dev alone 28.
- **Test** checks the key against an address that needs one, and says so when that address does not answer and the key stays unchecked. Context, tools, pictures and thinking levels are read from Ollama. (ours)
- Its decision models (Clef) answer on Pystino's decision endpoints. (ours)
- Requests Ollama refuses though they are valid are adjusted: an earlier reply without content, and `true` or `false` as a schema under `properties` or inside `anyOf`. `true` becomes `{}`, which means the same. A `false` branch is left out, unless it is the only one. A `false` property is left out too, so it is no longer forbidden, only not described. (ours)

### Around the fields

12. **Test** says when the key was not checked: if the list also comes without the key, the result still passes and says so. This is for every provider tested through its model list, and needs no field.
13. The console groups the operator's own entries under **From your files** in **Add provider**, and the generic type links to the how-to page.
14. Files are read at start and only from the server. They hold no code and no key, so who may add one needs no rule of its own.
15. *Refresh prices* uses `model_list` too, since those are the provider's own prices. It uses neither `prices` nor the public sources. (ours)

## Not decided or left out

- The cost a provider reports in its replies, and lists with one price per underlying host (Hugging Face).
- Python plugins.
- Prices that change with the time of day.
- Comparing Pystino's costs with the totals a provider reports: only as a general approach for all providers, not now (owner; C295, [ADR 0140](0140-provider-bill-reconciliation.md)).

## Consequences

- The file format is a promise: a field cannot change meaning in a later release without a note to operators.
- A wrong `price_per` or currency bills wrongly. The import shows each price before it is accepted, and the how-to page says to check one against the provider's price page.
