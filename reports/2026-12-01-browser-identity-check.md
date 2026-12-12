# Browser identity check: why Claude's browser passes Google and ours does not (to do 2026-12-01)

Context (2026-11-30): Google Flights fails in the Cerea desktop browser panel while signed out
("something went wrong"; Google's GetShoppingResults answers an ErrorResponse) and works once the
user signs in to Google in the panel. In tests, plain Chromium with `navigator.webdriver = true`
failed the same way and with `false` worked. Claude's own embedded browser seems not to have the
problem. We do not know how it is built; this check replaces guesses with evidence.

## The check (about 10 minutes, on the laptop)

Do each step in **both** browsers: Claude's embedded browser, then the Cerea desktop panel.
Be **signed out of Google** in both (a private profile, or sign out first).

1. Open `https://bot.sannysoft.com`. Note:
   - the `WebDriver` row (red = automation detected);
   - the user agent line;
   - any other red rows (Chrome object, plugins, permissions).
   Take a screenshot of each.
2. Open Google Flights and run the same search that failed (e.g. Turin → anywhere, a date next
   month). Note: results stay / results flash then "something went wrong" / blocked.
3. Optional: repeat step 2 in Cerea's panel while you drive by hand (Take over) with no chat
   running, to see whether the failure happens without the agent.

## How to read the result

| Claude's browser | Meaning | What we do |
|---|---|---|
| `WebDriver` false, Flights works signed out | The automation flag is the difference | Try the honest fix: attach DevTools only while the agent drives, so a page the user browses by hand sees a normal browser. No faking while the agent drives. |
| `WebDriver` true, Flights works signed out | The difference is identity or network (profile, history, IP reputation) | Login hint is the answer (see below); nothing to fix in the bridge |
| Flights fails signed out too | Same limit as ours | Login hint only |

Whatever the result: no fingerprint evasion (no webdriver faking, no stealth patches, no fake
`window.chrome`). Owner rule, 2026-11-30.

## Already agreed to propose (backlog, after the release)

- Login hint, layer 1: the browser tool's description and a one-time note in the panel: some
  sites (Google services, airlines, shops) block anonymous automated browsers; if a site fails,
  sign in to it in the panel.
- Login hint, layer 2: when a page shows a known challenge (Google `/sorry/`, reCAPTCHA or
  hCaptcha frames, Cloudflare "Just a moment…", HTTP 403/429 on the main document), the tool
  result says so and suggests signing in or taking over. Silent refusals like Flights' cannot be
  detected, which is why layer 1 exists.
- Longer term, not started: driving the user's own Chrome through an extension (the model Claude in
  Chrome uses) instead of the embedded browser. Large; its own security model.

## Result (2026-12-01, owner)

- bot.sannysoft.com: Claude's browser and Cerea's panel are identical on every row (WebDriver "missing (passed)" in both) except the user agent: Cerea adds `Electron/45.3.0` and `cerea-desktop/0.68.0`; Claude's shows only `Claude/7.37095.0`.
- A fresh Cerea panel profile, signed out of Google, with Google's cookie consent accepted: **Google Flights works**.
- Conclusion: the failure came from the old profile's stored Google state (cookies or consent), not from the automation flag or the user agent. Owner then chose to drop only the `Electron/x` token from the panel UA anyway (feat/panel-ua-no-electron). Proposed: a "Clear data for this site" item in the panel menu.
