# ADR 0182: Describing an LLM provider with a file

- **Status:** Accepted (owner, 2027-01-01): "three new fields, console and docs". Being built for the Pystino release after the one in progress.
- **Backlog:** P90.
- **Changes:** extends the provider catalogue in YAML (backlog P4). [ADR 0032](0032-provider-plugins.md) stands; its Python entry point is not developed further for now.

## Context

A YAML file in `providers.d` can add a provider: name, address, type, region, retention and prices. Chat works for a provider that speaks OpenAI's or Anthropic's API. Importing its models mostly does not: of the public model lists of eight hosted services read on 2027-01-01 (Chutes, SambaNova, Cerebras, Novita, Venice, DeepInfra, Hugging Face, Ollama Cloud), the generic type read no price from any, and lost the context window or the features of most. Prices were there in six of them, without a currency, per single token, or under other names.

The owner wants providers described by files for now, limited to the two APIs Pystino speaks, and wants this easier to find. A provider with another API still needs a translation layer in Pystino.

## Decision

Three fields are added to a catalogue entry. Points marked (ours) are implementation choices.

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
3. A field that is not named is read as today. A price that is missing, negative or not a number leaves the model unpriced, which the import refuses; it is never read as free. (ours)
4. The result is the same listing the reader gets from any provider, rewritten before it is read, so prices, limits and features keep one reader. (ours)
5. It is accepted only for a type that reads its list the generic way. A type that fetches its own list (Mistral, Anthropic and others) refuses it at start. (ours)

### `models`: facts written by hand, per model

```yaml
models:
  "clef:27b":
    kind: chat
    context_window: 262144
    max_output_tokens: 65536
    input_modalities: [text, image]
    features: [tools, reasoning]
    reasoning_efforts: [low, medium, high]
```

6. The names are the provider's. A fact written here replaces what the list says. It describes a model the provider lists and never adds one: the provider is the only authority on what it offers ([ADR 0053](0053-model-pricing-sources.md)). (ours)
7. Prices stay in `prices`, which are dated.

### `price_file_tag`: the provider's name in LiteLLM's price file

8. *Fill missing prices* looks there under this name instead of the type's. An entry whose input and output prices are both 0 is ignored, because that file lists local models as free under the same name as a hosted service. (ours)

### Around the fields

9. **Test** says when the key was not checked: if the list also comes without the key, the result still passes and says so. This is for every provider and needs no field.
10. The console groups the operator's own entries under **From your files** in **Add provider**, and the generic type links to the how-to page.
11. Files are read at start and only from the server. They hold no code and no key, so who may add one needs no rule of its own.
12. *Refresh prices* uses `model_list` too, since those are the provider's own prices. It still uses neither `prices` nor LiteLLM's file, except where a type already does. (ours)

## Not decided or left out

- A field for the name under which earlier thinking is sent back (`reasoning` instead of `reasoning_content`). Only Ollama is known to need it.
- The cost a provider reports in its replies, and lists with one price per underlying host (Hugging Face).
- Python plugins.

## Consequences

- The file format is a promise: a field cannot change meaning in a later release without a note to operators.
- A wrong `price_per` or currency bills wrongly. The import shows each price before it is accepted, and the how-to page says to check one against the provider's price page.
