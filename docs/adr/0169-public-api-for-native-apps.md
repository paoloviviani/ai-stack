# ADR 0169: One public API for native apps and the web interface

- **Status:** Accepted (owner, 2026-12-22, "Approve as proposed"). Released in Cerea 0.97.0 as a preview: step 0 (#802 to #805), with the [table of routes](https://github.com/paoloviviani/Cerea/blob/main/docs/dev/public-api-routes.md) that section 14 asks for; step 1, chat (#813 to #816 and #824), which the web interface uses (#827, #829, #830 and #832), and step 2, connectors and computers (#840, #844 to #846). The API of step 3 (agents) is on Cerea's main: its groundwork (#848) is in 0.97.0, the rest (#849, #850, #856, #861, #862 and #865 to #867) is not released. Also on main, unreleased: agent sessions in the event feed (#874) and the web interface's coding-agent pages (#875), which also follow that feed and list which chat started a session (#876). Step 3 was tried with a real galopin and opencode over HTTP/2, with a scripted model; the faults found are fixed (#877). The API of step 4 (documents, projects and the rest) is on main, unreleased (#881). The web interface's move onto it is written (#886, open) and comes one release after the API's. The points marked **Owner** below were decided with this approval, as written. **Changed while building (2026-12-22)**, each in its section: no OAuth library (5), the issuer in every answer (5), and no change to stored data for messages (7) and file ids (11). **Changed while building step 3 (2026-12-23):** what an answer to an agent's approval is tied to (7), and how long and how many terminal connections last (12). **Changed on 2026-12-24:** the web interface opens the event feed only over HTTP/2 or later and otherwise asks every few seconds as before, because over HTTP/1.1 a browser has six connections for all its windows (#876). A computer with coding agents is confirmed only in the web interface (6). The download of all own data stays outside the API (14).
- **Backlog:** C367.
- **Builds on:**
  - ADR 0165: one zod description per endpoint, checked in tests. This ADR extends that pattern from the code panel to the public API;
  - ADR 0157 and ADR 0160: one SSE writer, one request id, doorbells between processes and no payloads on the bus;
  - ADR 0163: a maintained library for OAuth instead of our own code;
  - ADR 0152: one file registry and one transfer primitive. Section 11 does not wait for its step 3 (chat files in the registry);
  - ADR 0135: file versions are snapshots, and a save never overwrites;
  - ADR 0130: cloud environments and their own tokens, which stay separate.
- **Verified against:** Cerea main `1bc3a49`, cerea-app `175d9fa`, by reading the code. No prototype was run.

## Context

Cerea has an API, but only its own web interface can rely on it:

- **It is spread out.** `/api/v2` has 204 route files, 26 of them for administration. Sending a message, following a reply, stopping it and saving a file edit live elsewhere, under `/conversation`.
- **Its formats differ.** About half of the `/api/v2` files answer in superjson, which only JavaScript clients read easily, and the rest in plain JSON. Errors come in three shapes. Lists use page numbers.
- **It accepts only the session cookie of the web interface.** The existing native app copies that cookie out of a web view and imitates a browser's `Origin` header.
- **It makes no promise.** The README says it may change at any time. The 20 kinds of update in a reply are described only by TypeScript types.
- **One part shows the way.** The code panel's 71 endpoints have a zod description that the tests check (ADR 0165).

A fully native app needs almost everything the web interface needs. A second API beside the first would mean building and securing every feature twice.

## Decision

### 1. One API, two kinds of client

- The public API lives under **`/api/v3`**, relative to the address Cerea is served from. `v2` is today's internal API, and `/v1` on the same origin can be the gateway.
- Native apps and Cerea's web interface use the same routes. An app sends a bearer token; the web interface keeps its cookie. Instances without sign-in and signed-out pages keep working through the web session, as today; only app tokens need a signed-in user.
- **The web interface moves area by area.** When it no longer uses an old route, that route is removed, except the ones other programs call (section 14). A route is not finished until the web interface uses it, so the API is exercised every day. **Owner.**
- Bodies are plain JSON with ISO 8601 dates in UTC. No superjson.
- The API carries the product's features. Plain model calls stay at the gateway's own API.

### 2. The contract is generated from the code and published

- Each endpoint has one entry: method, path, whether it needs a recent sign-in, parameters, body, responses, error codes, and the events of a stream. One wrapper reads the entry to check the caller and the input. A route without an entry cannot be registered under `/api/v3`.
- The entries generate an **OpenAPI 3.1** file, committed to the repository, attached to each release and served by Cerea at `/api/v3/openapi.json`. OpenAPI 3.1 has no way to describe the events inside an SSE stream, so their JSON Schemas sit in the same file and the reference text links them to their stream.
- The Swift app can generate its client from that file: Apple's generator (Apache-2.0) reads OpenAPI 3.1. It does not cover security schemes, so the app adds the token itself.
- **Tests that fail when the contract breaks:**
  1. the committed file differs from what the code generates;
  2. `oasdiff breaking` (Apache-2.0) finds a breaking change against the last released file;
  3. the event schemas, which oasdiff does not see as part of a response, are compared with the last released ones by our own check, and recorded streams from the last release must still parse;
  4. a response in the unit or end-to-end tests does not match its schema;
  5. a small client that knows only the OpenAPI file and holds only a token signs in, chats, reconnects and is revoked, against the built image.

### 3. Versions

- **Allowed without a new version:** new endpoints, new optional inputs, new response fields, new event kinds, new error codes. Clients must ignore fields and event kinds they do not know, and treat an unknown error code by its HTTP status. Fields that may gain values are marked as open in the contract.
- **Anything else** needs `/api/v4` beside `/api/v3`, for the areas that change.
- **Preview first.** Until the native app covers what the desktop app does today, `v3` is marked `preview`: breaking changes are possible, listed in the release notes, and the discovery document gives the contract's revision so that an app can say "update me". Then it is frozen as `stable`.
- **After a replacement, a stable version keeps working for at least 6 months**, and responses carry the `Deprecation` and `Sunset` headers. A security fix may shorten this. **Owner.**

### 4. Finding the server and its features

- `GET /api/v3/discovery` needs no sign-in. It gives the API versions with their state, the sign-in endpoints and the name of the instance. The app finds it from the address the user types, with the same rules the desktop app uses today for sites under a sub-path. It does not give the exact Cerea version, users or models.
- `GET /api/v3/me` needs a token. It gives the user, the Cerea version, the limits (upload size, message rate) and which features are on for this user. A client hides what is not listed and never guesses from a version number.

### 5. Sign-in for apps

Cerea issues its own tokens to apps, on top of its existing web sign-in, so it works with every identity provider Cerea supports and needs no new registration there.

1. The app opens the **system browser** at Cerea. The user signs in as usual.
2. Cerea shows a consent page: the name the app gives itself, marked as not verified by Cerea, the device name, the address the answer goes to, and what the app will be able to do. It is shown every time, needs a real click, is protected against forged requests, and can never be shown inside another page, whatever the instance's framing setting.
3. The browser returns to the app with a one-time code, which the app exchanges for tokens. PKCE (S256) is mandatory and there are no client secrets. The only accepted return addresses are `127.0.0.1` or `[::1]` with any port, and an app-specific scheme written as a reversed domain name (RFC 8252). Schemes that a website can register or a browser handles itself are refused.

- **Which apps:** any native app, with the user's consent. Apps are not registered. The return address stays on the user's device, so the answer does not go to a website. What remains is a program already running on that device which gives itself a trusted name; PKCE does not stop that, only the user's attention on the consent page does. The alternative is a list of allowed apps kept by the administrator, which stops an honest unknown app more than a dishonest one, because a public app cannot prove its name. **Owner.**
- **Tokens:** random, stored only as hashes. The access token lasts 15 minutes. The refresh token is replaced at every use; an old one used again ends that sign-in, with a short allowance for a lost answer (RFC 9700). A sign-in unused for 30 days ends.
- **One record per sign-in**, with the app's and the device's name, listed in Settings with the last use and a **Remove** button. Removing it refuses the next call at once; the streams and terminals of later steps must close within seconds. It also ends when the account is merged or erased, when the account is deactivated (where the gateway is called with the user's own token, which is how Cerea learns of it), and when the gateway reports that the user's sign-ins from before a certain time are no longer valid. Signing out of the web interface does not end it, and the Settings page says so.
- **Calls to the gateway** are made by the server with the user's stored background grant, as scheduled runs do today. The identity provider's tokens never reach the app. There is one grant per user. Where there is none, because the provider issues no refresh token or the instance has no secret key, an app's sign-in lasts only as long as the provider's token. If the provider later refuses the grant, every app of that user receives `reauth_required`.
- **No library.** The plan was `@node-oauth/oauth2-server` after a short trial. In the trial it revoked the old refresh token and stored the new one in two separate steps, so two refreshes at the same moment could not be told apart from a stolen token used twice. It also refused app names outside ASCII. The code exchange, refresh and revocation are therefore our own, small, and covered by tests for the refusals and the races. This departs from ADR 0163, which stays the rule where Cerea is the client.
- **Who answered.** Every answer to the app names the Cerea it comes from (`iss`, RFC 9207), and discovery publishes the same address. An app compares the two, and refuses a server whose published address is not the one it asked (RFC 8414). Otherwise a hostile server that the user also added could pass on a sign-in at the real one.
- **Losing the background grant ends the access it gave.** If the grant is lost and made again later, the app needs a new consent. A sign-in in the web interface alone does not bring old tokens back.

### 6. What a token can do

**The first version has one level of access: the app acts as the user, including on the user's computers.** The consent page says that in plain words. Narrower levels, such as "chat only", are left out on purpose. A chat can itself use the user's computers, start agents, create schedules and change how approvals work. A "chat only" token would be a false promise until every reply, background task and schedule carries the limits of the token that started it. The contract records the area of each endpoint, so narrower levels can be added later without a new version.

**One exception (owner, 2026-12-24): a computer with coding agents is confirmed only in the web interface.** Cerea cannot tell a user's click in an app from the app acting by itself. An app shows the computers that wait and opens the page where the user confirms them; its own attempt is answered with 403 and the code `confirm_in_browser`. A computer that offers connectors only needs no confirmation, as before.

- **One caller object everywhere.** The code behind the routes receives "this web session" or "this app sign-in", each with its own time of real sign-in. It never looks at another sign-in of the same user instead.
- **Recent sign-in.** Everything that needs a sign-in from the last 7 days today keeps that rule: agents, computers, terminals, all schedules, and turning on shared folders or the browser for a computer. Whether an endpoint needs it is a required field of its entry, so it cannot be forgotten. Refreshing a token does not count as signing in.
- **Signing in again.** When it is too old, the answer is a 401 with the code `reauth_required` and a `max_age` challenge (RFC 9470). The app opens the browser and the user signs in. The consent page is shown again with the app's name and the reason, and it must be the same user. The result reaches the app only through a new code exchange, which ends the old tokens, so a stolen token does not become valid again by itself when the user signs in.
- **A token never has administrator rights**, even when its user is an administrator.
- **Never in the API:** administration, the gateway passthrough, debug information, internal service routes, and account erasure. The app opens those pages in the browser. Listing and removing app sign-ins also needs the web interface, so a stolen token cannot remove the others; an app can remove only itself.
- **The approval reviewer.** The automatic reviewer trusts what the user typed. A message sent through an app is recorded as coming from that app. The first version treats it as the user's words, because the user approved the app, and the record allows a stricter rule later.
- When a request carries a token, its cookies are ignored. Cookie requests keep today's `Origin` check. `/api/v3` sends no cross-origin permission, not even for localhost.
- Limits per user, per app sign-in and per address apply to sign-in, sending, uploads and the number of open streams. Tokens are never written to logs or accepted in a URL; the terminal's single-use ticket is the one exception (section 12).

### 7. Sending a message and following the reply

**Sending**

- `POST /api/v3/conversations/{id}/messages` answers `202` with the ids. Before it answers, the message, the state of the reply and its event log are stored; if that fails, the send fails. So a client that follows immediately always finds the reply, and a stop sent immediately always reaches it. Today the log is created after the message, and a reply can run without one.
- **Safe to repeat.** The client chooses the message ids. An id is claimed once, atomically, with a fingerprint of the content. The same ids with the same content return the first answer, and different content is refused with 409. Today every repeat is refused.
- **Several devices.** Today a conversation's messages are saved as one list, so two devices writing at the same time can overwrite each other. So each writer now changes only what is its own: new messages are added together with their link in the parent, and a reply is saved by its id. The stored format stays the same, with no migration, and an older version can read everything. This is a prerequisite of step 1.
- A send on a branch whose reply is still running gets 409 `reply_running`. The client waits or stops the reply. Editing a message or asking again makes a new branch, as today.

**Following**

- The reply is an SSE stream with event numbers, separate from the send, so starting, reconnecting and watching from a second device all work the same way. The end is an explicit event; a connection that just closes means "reconnect".
- Reading a conversation gives each unfinished message with the event number it includes, and the client follows from there.
- Events are kept for 24 hours. A client that asks for older ones gets `events_expired` and reads the conversation again.
- **Kinds and names** stay as they are, because stored messages use them too, except for text. Each kind gets a schema, and one serializer sends only the fields in it, so internal fields cannot leak.
- **Text comes in typed parts.** Artifacts and thinking are today marks inside the text, which the web interface parses. The API sends a part's start with its id and type, its pieces, and its end, so each app does not write its own parser. A client that reconnects in the middle of a part first receives that part from its start.
- **Drafts.** Text of a tool call or an artifact while it is being written is not in the event log today. A draft holds the whole text so far, so it must not travel on the bus (ADR 0160). The latest draft is kept in Valkey for a short time and the bus only says that it changed. Drafts have no number and are not replayed; the finished item replaces them. Their size and rate are limited.
- **Token sizes.** The present request pads each piece of text so that a reply cannot be guessed from packet sizes. Every stream of the new API does the same.
- Agent sessions follow the same rules and use the same events.
- **Accepting an agent's request names what was shown.** The answer carries a digest of the request as the app listed it. If the request changed, the answer is refused and the app lists it again. Declining needs no digest.

### 8. One feed for everything that happens

`GET /api/v3/events` is one stream per user: replies running, finished or waiting, approvals and questions, agent sessions, background tasks, schedules and renamed conversations. It carries ids and states, not message text. After a reconnect the client receives the current state, not the history.

A running app shows its own system notifications from this feed, following the user's existing notification choices. Notifications while the app is closed need Apple's push service and are out of this version. The web interface keeps web push.

### 9. What the app can do itself

When it sends a message, a client says what it can run; the first such ability is `python`. Today, where Python runs in the browser, a reply waits for a web page to run it, and an instance with a server sandbox falls back to the browser when the sandbox fails.

- The abilities are stored with the reply, so a reply that pauses and continues keeps them.
- If the client cannot run Python, the server's sandbox is used where the administrator turned it on. Otherwise Python is not offered to the model in that reply, and the model is told so.
- If the sandbox fails during such a reply, the call ends at once with an error instead of waiting for a browser.
- A client that says nothing is treated as unable.

### 10. Errors, lists and limits

- **Errors:** one shape, `application/problem+json` (RFC 9457), with a stable `code`, a readable message and the request id. 429 and 503 carry `Retry-After`.
- **Lists:** an opaque `cursor` and a `limit`; the answer has `items` and `nextCursor`.
- **Edits** of settings and projects change only the fields sent.

### 11. Files

- **Every file of a chat has a stable id**, and so has every version. The ids are computed from what is stored, so nothing is migrated. One exception until files are in the registry: in a chat with branches, a result named like a pasted text can have an id that is known only together with its branch. When step 3 of ADR 0152 moves chat files into the registry, it stores the same ids. Renaming a file has to wait for that, because today's id depends on the name.
- **A version can still change while a reply runs**, because everything the assistant writes to one file in one reply is one version (ADR 0135). A version therefore also has a content key. Downloads use it as their ETag, and a save sends it together with the version id.
- **Uploading comes first**, then the message refers to the file by its id. No base64. Large files use the resumable transfer that exists (tus, ADR 0152). Today only machines can use it, so the user needs a way to start an upload. An upload that no message uses is deleted after a day.
- **Downloads** support ranges, are served as attachments and check the owner every time.
- **A new version of an existing file:** `POST /api/v3/conversations/{id}/files/{fileId}/versions` with the bytes, the version it started from and its content key, the branch of the conversation, and an id that makes a repeat safe. While the assistant is working on the file it answers 409 `file_locked`, and the app keeps the user's copy and tries again later. If a newer version appeared meanwhile, or the file is open in the built-in Office editor, the save is kept as the newest version and names the version it started from (ADR 0135 and ADR 0168). This is what editing in the user's own Word or Pages needs.
- **Pictures and PDFs made by the server:** Office previews, Mermaid diagrams as pictures and slides as PDF, where the server has the service that draws them. `me` says so.

### 12. Terminals

The terminal's single-use ticket and its WebSocket messages become part of the contract, written beside the OpenAPI file with recorded examples as tests. Three things change: the connection accepts a ticket made for an app without an `Origin` header (one that is present must still match), the ticket is bound to the app's sign-in, and removing that sign-in closes the connection through the bus instead of at the next check. The ticket stays in the address, because it works once and for seconds only.

An app's connection lasts 30 minutes. Then the app asks for a new ticket, which asks the gateway again whether the user may use agents, and goes on where it was. So an app can keep a terminal for up to about 36 minutes after an administrator takes that right away. A user has at most 32 open terminal connections per server process, 24 of them for apps and 16 for one app sign-in.

### 13. Order

The web interface moves with each step, and each step can be released on its own.

| Step | Contents | What the app can do then |
|---|---|---|
| 0 | contract, OpenAPI file, tests, discovery, app sign-in, Settings list, errors, one caller object. Underneath: messages written one by one, file ids (no stored data changes) | sign in |
| 1 | conversations with search and branches, sending, following and stopping, files, models and custom models, settings, approvals and questions, sub-agents and background tasks, events, dictation, switching connectors on or off, a list of projects | chat |
| 2 | the user's computers, offering this computer, adding connectors and their sign-in, the choice of browser | replace the chat side of the desktop app |
| 3 | agents, workspaces, git, terminals, cloud environments, schedules | agents |
| 4 | artifacts and their edits, MCP apps (page, network rules, tool calls), new file versions, drawn previews, projects, knowledge, memory, skills, sharing, file transcription and text extraction, usage | everything the desktop app does today |

In step 1 the web interface keeps some old routes, for example the model catalogue, the live feed of running replies, dictation, reading the settings at start, file bytes and editors. Cerea's table of routes marks those it no longer calls. An old route is removed one release after the web interface stopped using it, because pages can stay open during an upgrade, and only when no other program calls it.

`v3` becomes stable after step 4. No code goes to Cerea's main branch before 0.96.0 is released.

### 14. Routes that stay outside

Some routes serve programs that users update at another time than the server, or services on the server. They are not part of this API and are not removed by the move:

- the machine link, machine and cloud-environment enrolment and tokens, machine transfers, and the tool server of a running reply, all used by galopin;
- the route by which the present desktop app offers its computer, until that app is retired;
- the Office document server's callbacks, internal service routes, administration, and web-push subscriptions;
- public share pages;
- the download of all of one's own data (a zip), which only administrators can use, and an app never acts as one (changed while building step 4, 2026-12-24).

Step 0 begins with a table that gives every existing route a step or a place in this list.

## What a native app still cannot do

- **Some content is a web page.** HTML and React artifacts and MCP apps need a sealed web view for that content. The built-in Office editor is also a web page; the app uses the user's own Office program instead (section 11).
- **Python without a server sandbox** does not run from a native app.
- **Instances without sign-in** are not covered in this version: there is no user to give a token to.

## Alternatives considered

- **Document today's routes as they are.** Fastest, but it would freeze three error shapes, superjson and the cookie.
- **A separate API for apps, with the web interface left alone.** Less work at first. Every feature and every access check would then exist twice, and the one we do not use ourselves would fall behind.
- **GraphQL or gRPC.** Neither solves sign-in, streaming or files, and both would replace a pattern that works (ADR 0165).
- **The identity provider's own tokens.** Some providers issue opaque tokens and others signed ones, they cannot be limited to Cerea, and the same token would also work at the gateway.
- **Long-lived personal keys that users paste.** Simple, but they do not expire, end up in files and do not record a recent sign-in. They could come later for scripts, as a separate decision.
- **Typing a code on another device (device flow).** Easy to abuse by sending someone a code. A desktop app can open a browser.
- **`oidc-provider`.** A complete OpenID provider (MIT). More than is needed, and it brings its own web framework.

## Consequences

- One API to maintain and secure, and any native app can use it.
- The web interface has to be moved, which is most of the work and the main risk of regressions. During the move, old and new routes exist side by side and share the same functions underneath.
- Cerea becomes responsible for issuing tokens. That part needs its own security review before it is released.
- Once stable, an API change is a promise to others: some clean-ups will wait for the next version.
- The existing native app uses internal routes and stops working as they are removed. The release notes announce each removal.
- Two pieces of groundwork come first: messages written one by one, and stable file ids. Neither changes stored data.
- About 60 server files read the web session's id directly. They have to accept "a session or an app sign-in" before step 1 is complete.
