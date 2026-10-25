# Phase 6 — Glassy restyle (A-Z) — 100-case log

User order (2026-10-25): convert the whole secdiff website to the
style of the Instagram reel he shared (code.xr "Glassy Dashboard
V2" demo), with all pages A-Z. He confirmed "pura website chahiye
with all pages".

## What the reel actually is

A dashboard UI demo, not a website and not secdiff code: warm
off-white page, translucent white glass cards (rounded corners,
soft shadows, thin light borders), clean sans-serif, charcoal text,
teal chart accents, black title/code bands top and bottom. The
black bands were NOT copied to the website (they are reel framing,
not website chrome). No code was copied from the reel — the CSS in
`src/secdiff/theme.py` is written from scratch for secdiff, from
the observed style description only.

## What changed (theme.py only — no page logic touched)

All pages share `SITE_CSS` / `REPORT_CSS` via `theme.py`, so one
restyle covers every route: home (search card, Biggest deletes,
pricing, waitlist), report (meta, del/add/mod blocks, score,
charts, search banner, share box, pattern notes), company,
trending, sectors, watchlist, API docs, signup/login/account/
change-password/forgot-password/forgot-username, stats, paywall,
waitlist-thanks and error pages — plus the shared sticky glass
header and footer on all of them.

- Light palette: bg `#f2ede6` (reel off-white), text `#1f2937`
  (charcoal), accent/link `#0f766e` (dark teal — white button text
  passes WCAG at 5.47), chart bars `#0d9488`, pos `#166534`,
  neg `#b91c1c`.
- Dark palette: bg `#0b0f14` (reel near-black), accent (buttons)
  `#0f766e`, link `#2dd4bf`, chart bars `#2dd4bf`.
- Glass layer (`GLASS_CSS`, rgba/gradient values kept outside
  PALETTES so the hex contrast checks still apply): page gradient
  wash, `--glass` card fill (light rgba white .72, dark rgba
  .62), `backdrop-filter: blur(14px) saturate(1.25)`, 16px card
  corners, 12px buttons/inputs, soft shadows, sticky glass header.
- Diff meaning unchanged: deletions still red-left-border, additions
  green, modifications amber, EDGAR links blue/teal — now as tinted
  glass blocks (`--glass-del/add/mod`) instead of solid tints.
- Dark mode toggle, OS-preference fallback, mobile breakpoints,
  44px tap targets, PWA manifest/icons, no service worker, no
  external resources — all unchanged in behaviour.

## Test cycles (standing 100-case rule)

- Suite: `tests/test_phase6_cases.py` G001–G100 (parametrised
  cases count as cases): A site glass markers (20), B report glass
  markers (15), C palettes + WCAG contrast (20), D pages glass in
  light (12), E pages glass in dark (12), F report anchors + glass
  report (6), G mobile/PWA/purity/limits (15).
- Cycle 1: 96/100. All 4 failures were test-side, not product:
  `/report?ticker=` honestly returns 400 (not in the allowed list),
  and company/stats page functions emit `class="tablewrap"` with
  double quotes, not single quotes. Fixed the suite, not the site.
- Cycle 2: 100/100.
- Phase 5 suite: 4 intentional marker updates (light bg
  `#ffffff` → `#f2ede6`, dark bg `#0b1220` → `#0b0f14`, diff/card
  rules to their glass variables) — documented in the test file as
  the Phase 6 supersession.
- Full suite: **691 passed in 20.18s** (591 previous + 100 new
  Phase 6 cases), zero failures.

## What is NOT done by this phase

- No function, limit, pricing, account, stats or report logic
  changed. Payments still "opening soon — waitlist". Email alerts
  still blocked on the paused email activation. Domain still
  unresolved (secdiff.org, user to do himself).
- Downloads (summary PDF, share-card PNG) keep their fixed designs;
  only the HTML pages are glassy.
