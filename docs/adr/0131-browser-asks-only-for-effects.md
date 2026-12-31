# ADR 0131: the browsing agent asks only for real effects

- Status: **accepted** (2026-12-02; shipped in Cerea v0.69.1, v0.69.0 tagged but never published; moved from Cerea `docs/dev` at the owner's direction). Owner decision of 2026-12-01
  ("Ask only for real effects"). Changes an approval rule of ADR 0116 section 4. Numbers 0129
  (session cleanup) and 0130 (cloud environments) are taken; 0131 was free on `main` and on every
  open branch when this was written.

## Context

The classifier (`src/lib/server/browser/classifier.ts`) judged a click on a button whose name, or
whose hint when it has no name, had no Latin letters (a chevron glyph, an icon font, a name in
another script) as a **commit** with the reason `unclassified`: "the browser could not tell what
this button does". On a real timesheet app the owner was asked to approve every click on a row's
expand chevron. The card taught nothing: the arrow only shows or hides what the page already has.

## Decision

A card is asked for these, and only these:

- a commit verb in the name or, with no name, the hint (pay, send, delete, save, publish ...);
- a form submit (a GET search form stays a read);
- a download;
- an upload;
- leaving the site;
- an element whose facts the runtime could not read (`metaUnknown`, which stays fail-closed).

A symbol-only button (`⌄`, `▸`, `⋯`, `+`, an icon with no text) is a read, like any unnamed
control. It still asks when it submits a form, is titled or hinted with a commit verb, leads to
another site, or downloads. Typing (a fill without submit, a select) never asks, as before.

The reason `unclassified` is removed from `CommitReason`: nothing produces it any more. Its card
text (`chat.approval.browse.reason.unclassified`) and its "allow on this site" key
(`click:unclassified:<hash>`, the only click scope) are removed with it; an allowance stored under
that key by an earlier version is never read again and expires with its chat. The press scope
(`press:unknown-element`) is unchanged.

## Before and after

| Click on...                                                | Before                                | After                  |
| ---------------------------------------------------------- | ------------------------------------- | ---------------------- |
| a chevron, arrow or dots button (`⌄`, `▸`, `⋯`)            | asks (`unclassified`)                 | runs                   |
| an icon button with no name and a symbol hint              | asks (`unclassified`)                 | runs                   |
| a button named in another script (`送信`, `Оплатить`)      | asks (`unclassified`)                 | runs                   |
| an icon titled "Delete"                                    | asks (verb)                           | asks (verb)            |
| a symbol-only button that submits a form                   | asks (submit)                         | asks (submit)          |
| a symbol-only link to another site                         | asks (new domain)                     | asks (new domain)      |
| a symbol-only download link                                | asks (download)                       | asks (download)        |
| a control whose facts could not be read                    | asks (unknown element)                | asks (unknown element) |
| the fixture's whole copy task (open project, picker, Save) | one card per Save, plus chevron cards | one card per Save      |

## Residual risk

- A symbol-only (or foreign-script) button wired to a script that sends a request of its own, with
  no form, no verb in its name or hint and no link, no longer asks. The verb rule and the form
  rules catch the common cases, and the runtime still refuses any commit-class action without a
  signed grant; it does not make a read into a commit.
- A name in a script the verb list does not cover (the list has English, Italian, Spanish, French
  and German verbs) is a read. Non-Latin verbs ("送信", "Оплатить") therefore do not ask. If that
  matters for a deployment, the answer is more verbs in the list, not the old catch-all.
- Site rules (the administrator's deny list) and the ceilings are unchanged.

## Tests

`classifier.spec.ts`: symbol-only buttons read; a verb title asks; a form submit asks; another
site asks; `metaUnknown` asks. `spaTask.e2e.spec.ts`: the fixture's copy task gets exactly one card,
for Save.

## Amendment (2026-12-22, owner: "yes, go ahead and build them"; backlog C216)

Built in Cerea PR [#776](https://github.com/paoloviviani/Cerea/pull/776).

**1. Cancel and Apply no longer ask by name** (Annulla, Applica). They ask when they submit a form,
whatever its method (a bulk "Apply" is often a GET form that deletes). Cancelling something the user
has ("Cancel subscription", "Cancel order") still asks, like "Unsubscribe".

Accept, Share, Reply and Post were relaxed the same way in #776 and put back before any release
(owner, 2026-12-22; Cerea PR [#788](https://github.com/paoloviviani/Cerea/pull/788)): many sites
publish from a plain script button, with no form, so those clicks ran unasked. They ask by name.

**2. "Allow again in this task"** on the card.

- **A task** is one reply of the assistant, with the helpers it starts, or one background task. The
  grant is held in memory for that run and that computer. A reply that pauses and resumes asks again.
- **What it covers** is exact: the same control (role, name, form) on the same kind of page (the
  address with ids, numbers and dates replaced) with the same destination and the same chosen action;
  the same other site; or the same question from the page.
- **Not offered** for uploads, drags, scripts (which keep "Allow scripts in this chat"), key presses,
  typing followed by Enter, the user's own tabs, controls inside an embedded frame, controls with
  no name or that could not be read, and anything that looks like it is about money.
- **Order:** the deny list, the unattended rule and the ceiling are decided before a grant is read.

**3. Corrections made on the way.** A commit link or download that leads to another site now names
that site on the card and is held against the deny list. On an allow-listed site it runs unasked only
if both sites are on the list. A link that opens inside an embedded frame leaves only if it leaves both the
tab's site and the frame's; one that opens in another tab or the whole page is judged against the
tab's site. Pressing Enter in a form is also judged by the form's submit button,
except in a search box or a form that states `method="get"`.

**Residual risk.**

- A plain script button named "Cancel" or "Apply", outside a form or a `type="button"` inside one,
  runs unasked.
- Two buttons with the same name on the same kind of page, outside any form, share one grant.
- "About money" is a word and address list, so it cannot be complete.

**Backlog C180 is closed by ADR 0144.** The runtime that stopped a task with `approval_required` is
retired. The gate shows a card instead, and a denial is a tool error the turn survives.

## Amendment (2026-12-27, owner: "this is a bit too strict"; backlog C432)

A click on a date field on a flight search raised a card saying that the browser could not tell what
it does. The page had renumbered its elements when a pop-up opened, the assistant used an old
reference, and the gate turned "not found" into a card. After an Allow, the click could only fail.

1. **An element that is not there never asks.** When the gate's own read is answered with "not
   found", a selector that matches nothing or several elements, or an open dialog, the call is
   refused with a sentence of Cerea's and the assistant looks at the page again. Nothing runs. Any
   other failed read still asks.
2. **Four clicks run whatever their name says**, because by themselves they do nothing: the cursor in
   a text field, opening a list, a tab in a tab list, and the minus of a passenger or guest counter.
   Not when they submit a form, sit inside another control, hold one, or are a read-only or scripted
   field; the name decides then.
3. **Enter is judged by the field that really has the focus.** On a suggestion highlighted in a list
   it is judged by the suggestion's words. It still asks in a form that submits.
4. **Three Italian phrases stop asking**, with a short list of nouns: "Carica altri" (load more),
   "Attiva/disattiva la sezione" (fold), "Ordina per prezzo" (sort).
5. The card's title is in the user's language and shows plain quotes.
6. **An element that is there but cannot be read keeps asking, on Allow too** (owner, 2026-12-27).
   Running it when its name looks harmless, and asking the reviewer model first, were offered and not
   chosen: either could let a "Continue" that places an order through, and the case is rare (none of
   about 470 elements on 19 sites).

Paying, sending, deleting, Post, Share, Reply, Accept, uploads and leaving for another site ask as
before. Three separate reviews tried to get such an action past the new rules in a real browser; each
way they found is closed and has a test, except the contrived ones below.

**Residual risk.** A tab, list or field that a page wires to an action of its own, with nothing in the
page saying so, runs. So does Enter on a suggestion whose verb is only in its description, its group's
label or its style.

## Amendment (2026-12-31, owner: "this shouldn't ask"; backlog C481)

**Opening another site never asks.** A link, an address the assistant opens and a new tab run, whatever
the address holds, in every approval mode and in scheduled chats. "Leaving the site" is no longer on the
list of what asks. The owner chose this over asking when the assistant itself had written text into the
address. That check would have been weak: a chat's first address, any address on the current site and
typing into an open page never asked, so a page could reach the same end in two steps.

**What still asks:** a form sent to another site (GET or POST, a search included), a link marked as a
download, uploads, scripts, and everything else above. The card's sentence now says "It sends a form to
another site."

**The administrator's deny list** is now the only limit on where the browser goes, so it covers more:

- the host a link or form leads to within the same site too (a listed subdomain), a listed site's
  frame, and an address written without `https://`;
- a link found where the click lands, when the assistant clicked something around it.

**What a click lands on counts.** The gate reads the point the browser will click, not only the element
the assistant named. A link or a block around a submit button is judged as that button. A link whose
page library sends it as a POST, PUT, PATCH or DELETE (`data-method`, `data-turbo-method`) asks like a
form, and Alt with a click on a link asks as a download.

**Residual risk.**

- A page can trick the assistant into carrying something from the chat to another site, in an address
  or typed into a page, with no card. The user guide says so.
- A page or link that answers with a file, without being marked as a download, downloads it unasked.
- The deny list checks the address asked for. A site that redirects to a listed one opens it; the next
  action there is refused.
- A link or button whose own script sends a form runs unless its name or form says so, as before.
