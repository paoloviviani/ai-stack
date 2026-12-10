# ADR 0136: native documents, and the model picks the body (amends ADR 0103 and ADR 0111)

- Status: **accepted** by the owner 2026-12-07/08 (decisions below); released in Cerea 0.79.0 (2026-12-08)
  (exports #536, routing #537, editor #539, all merged; issues #532, #534, #535, #538). Backlog C273.
- Amends: ADR 0103 (document service: what the model makes by default; PDF engine), ADR 0111 (slides: which deck is the
  default). Builds on ADR 0135 (turn-based editing with the assistant).
- Sources: `reports/2026-12-07-document-strategy-review.md` (advisor review), `reports/2026-12-08-native-docs-spike.md`
  (editor spike).

## Context

Users need four things: style-preserving editing of complex Office files, creation of styled documents, and creation
and editing of simpler documents. A real Office engine (Euro-Office, ADR 0103 §4) serves the first two but is heavy for
a memo and absent on small hosts; until now users could not edit a Cerea-made document by hand without it. Cerea
already had light in-chat bodies for decks (slides artifact) and tables (table artifact) next to `.pptx` and `.xlsx`;
prose had none that a user could edit.

## Decision

1. **A native document is the Markdown artifact, promoted.** Users edit it in the side pane with **Milkdown Crepe**
   (MIT), strictly WYSIWYG: never a source view, never source and rendering side by side; a fixed toolbar (Crepe's
   top bar, all features) plus the selection toolbar and slash menu; math (KaTeX) and code highlighting included.
   Markdown is the storage only. One `user` version per editing session; the same turn-based lock as Office files
   (ADR 0135).
2. **Exports handle every editor feature.** Outside Cerea a native document exists as `.docx` (through `doc_create`'s
   `markdown` shorthand: math as real Word equations (OMML), pictures, task lists, strikethrough, dividers) and `.pdf`
   (through **Gotenberg**, printing the chat's own rendering; without Gotenberg, `doc_create format=pdf` as the
   fallback). A feature an export cannot do is named, never dropped silently. No WeasyPrint.
3. **The model picks the body; it never asks.** One rule (Cerea `DOCUMENT_ROUTING_RULE`):
   > Which body a document takes: native by default. A document to read, share or iterate on is an artifact here: a
   > "markdown" artifact for prose, a "table" artifact for plain tabular data, a Markdown "slides" artifact for a deck
   > to show. Make an Office file (doc_create) only when the user names Word, Excel or PowerPoint or a file extension
   > (.docx, .xlsx, .pptx), uploads a file to change, gives or asks for a template, needs tracked changes for someone
   > else, needs formulas or a workbook (formulas, formatting, several sheets, charts), or wants a deck to edit in
   > PowerPoint. An HTML (reveal.js) deck only when the user explicitly asks for something interactive, animated or
   > like a web page. Never ask which; once, in a few words, say they can ask for the other.
4. **Spreadsheets:** the table artifact gets hand editing and "Export to Excel"; anything with formulas, formatting,
   several sheets or charts is an `.xlsx`. **No formula engine** in Cerea: formulas are computed only by Euro-Office
   where it is deployed.
5. **Slides:** Markdown decks are the default deck (edited in the native editor, exported to an editable `.pptx`);
   HTML (reveal.js) decks only on explicit request, changed by asking the model; no picture-slide `.pptx` export. The
   slides PDF goes through Gotenberg (a JavaScript-free print page) where deployed, otherwise the browser fallbacks;
   it no longer depends on the `fetch` profile, which stays for web access.
6. **Deployment tiers:** Gotenberg is on by default in the `team` and `enterprise` presets (not `homelab`, `satellite`,
   `generic`); Euro-Office stays opt-in. Existing deployments are not changed by a re-run of `./configure`.
7. **Closed for good:** other browser Office editors (eigenpal, CryptPad, SuperDoc, Univer, ZetaOffice), IronCalc;
   live co-editing stays parked (ADR 0135 amendment). Spike branches are kept.

## Consequences

- A small host (chat + documents service) can create, hand-edit, version, share and export everything Cerea makes; a
  work deployment adds Gotenberg (previews, conversions, print-quality PDFs) and Euro-Office (style-preserving editing).
- The editor chunk is about 500 KB gzip, loaded only on Edit (math and code highlighting kept by owner choice).
- A wrong body costs one export click, not a conversation; the routing hit rate is checked locally with
  `scripts/routing-eval.ts`, never in CI.
- Open: C269 (Gotenberg next to Euro-Office) stays parked.

## Amendment: fancy decks as templates (owner, 2026-12-08; Cerea #557)

- A "fancy" PowerPoint deck is made **template-first**: the sandbox makes only the template (the powerpoint skill's bundled `make_template.py`: theme colours and fonts, backgrounds, master motifs, real layouts), and the deck is built with `doc_create` from it (`theme.template`), so it stays an editable PowerPoint file whose new slides match. No question is asked.
- Hand-drawn sandbox slides are the last resort, only for designs that cannot be a template, and the model **asks the user first** unless they asked for free-form.
- A user's own deck is always the base (`theme.template` or `doc_edit` in place); decks containing charts are accepted as templates.
- The engine takes the theme's colours for charts and tables, fits titles, and warns about untitled slides. Euro-Office built-in themes were evaluated and dropped (`reports/2026-12-08-eo-themes-spike.md`).
- Loaded skills are replayed whole (up to 60,000 characters) and bundled skill files are never cut.

## Amendment: fancy decks in one call (owner, 2026-12-09; Cerea #574)

Fancy decks are one `doc_create` call: `spec.theme.design` (mode, accents, fonts, background, motifs) makes the documents service build the template in memory (`cerea_documents/template_design.py`, formerly the skill's `make_template.py`) and the deck on it, so the sandbox is not used for decks except the ask-first hand-drawn fallback. The template is an intermediate product, saved only on request (`theme.save_template`, returned as `<deck>-template.pptx`). `design` and `template` are mutually exclusive. This supersedes the sandbox-template step of the previous amendment.
