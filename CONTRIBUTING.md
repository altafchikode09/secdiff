# Contributing to secdiff

Thanks for your interest. secdiff is a small, deliberately simple project:
`git diff` for SEC filings, standard library only. Contributions that keep
it that way are very welcome.

## Setup

Python 3.10+ is required. There are **zero runtime dependencies** — that is
a design rule, not an accident (see `pyproject.toml`). Please do not add
runtime dependencies in a pull request; if you think one is truly needed,
open an issue first so we can talk it through.

```bash
git clone https://github.com/altafchikode09/secdiff.git
cd secdiff
python -m venv .venv
.venv/bin/pip install -e . pytest
```

## Running the tests

```bash
.venv/bin/python -m pytest
```

The suite is fully offline: diffing, section detection, XBRL matching,
ticker resolution, shortcuts and the web layer are all tested against
bundled real filings and fixtures, with no network access. Please make
sure the full suite passes before opening a PR, and add tests for any
behaviour you change or add.

## Pull request rules

- **Real data only.** Reports, demos and tests must use real SEC filings.
  Do not add sample, synthetic or made-up filing content presented as real.
- **Honest limitations.** If a change has a caveat (a heuristic that can
  misfire, a form type that is only partly handled), say so in the README's
  Limitations list or in code comments — secdiff reports what it could not
  match rather than hiding it, and contributions should do the same.
- **No investment advice.** secdiff shows what changed in a public
  document. Features that recommend, predict or score investments are out
  of scope.
- **Small and focused.** One change per PR, with a plain description of
  what changed and why.
- Match the existing code style: standard library only, readable over
  clever.

## EDGAR fair access

secdiff talks to SEC EDGAR under the SEC's fair-access rules, and any
contribution touching the EDGAR client must keep it that way:

- A declared User-Agent with a real contact email (`EDGAR_EMAIL`) on every
  request.
- Pacing well under the SEC's **10 requests/second** limit.
- The on-disk cache stays: repeat runs must not re-download filings.

Please use your own real contact email when testing against EDGAR — the
SEC may throttle placeholder identities.

## Reporting bugs and ideas

Open a GitHub issue. For a wrong diff or a missed XBRL number, include the
ticker, the form type and, if you can, the two filing dates or accession
numbers — that makes the problem reproducible. For security issues, see
[SECURITY.md](SECURITY.md) instead of opening a public issue.
