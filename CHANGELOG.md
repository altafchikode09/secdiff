# Changelog

All notable changes to secdiff are documented here. Dates are the commit
dates from the project's git history.

## [1.0.1] - 2026-12-16

Maintenance polish. No behaviour changes to the diff/XBRL pipeline.

### Added

- `CONTRIBUTING.md`, `SECURITY.md` (GitHub private vulnerability
  reporting) and this `CHANGELOG.md`.
- GitHub repository topics and homepage link to the live site.

### Changed

- `pyproject.toml`: Homepage now points to the live site
  (https://secdiff.onrender.com) instead of the old placeholder, the
  repository URL is declared, and the author name is corrected.
- README: live-site link at the top; the name/trademark note moved down
  next to Limitations (content unchanged).

### Website improvements since 1.0.0 (October 2026, previously untagged)

These were built and deployed to the live site in October 2026 but never
tagged as a release; they are included in this version.

- **Phase 6 (2026-10-25):** "Glassy" glassmorphism restyle across all
  pages, light and dark, in the project's own CSS.
- **Phase 5 (2026-10-19):** professional redesign — one design system,
  dark mode, mobile layout and PWA basics (manifest + icons, deliberately
  no service worker).
- **Phase 4 (2026-10-19):** company pages, trending, biggest deletes,
  watchlist, JSON API with docs, repeat-deletion patterns, sectors.
- **Phase 3 (2026-10-19):** search-in-report, summary PDF download, share
  links, PNG share card.
- **Phase 2 (2026-10-19):** change-intensity ("Chhupaya") score, risk-word
  highlighter, multi-year trend charts.
- **Phase 1 (2026-10-19):** compare any two filing years, DEF 14A proxy
  and 8-K diffs, XBRL table CSV/Excel export.
- **2026-10-18:** account system (signup, login, forgot username/password),
  free limit of 4 distinct companies per user per day with paid tiers and
  waitlist, owner-only stats page.

## [1.0.0] - 2026-10-17

First release.

- `git diff` for SEC filings: latest 10-K vs prior 10-K from SEC EDGAR,
  words and XBRL numbers, deletions first, HTML + Markdown reports.
- 100 tracked XBRL concepts with measured coverage and honest
  not-applicable reporting.
- Zero runtime dependencies (Python standard library only); offline demo
  on bundled real Apple 10-K filings.
- Self-hostable web version reusing the same pipeline as the CLI.
- Ticker resolution fixes the same day: class-share tickers (BRK.B →
  BRK-B), company-name lookup, and same-CIK share classes counted as one
  company.
