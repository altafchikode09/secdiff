# Security Policy

## Reporting a vulnerability

Please report security issues privately through GitHub's private
vulnerability reporting:

1. Go to the repository's **Security** tab:
   https://github.com/altafchikode09/secdiff/security
2. Click **Report a vulnerability** and describe the issue.

Please do not open a public issue for a security problem, and please do
not include real user credentials, API keys or personal data in a report.

## What to expect

secdiff is a small open-source project maintained by one person, so there
is no formal SLA. Reports are read and acted on as quickly as the
maintainer reasonably can, and fixes are released as a new tagged version
with the issue described in the release notes once a fix is available.

## Scope notes

- The CLI runs locally and talks only to SEC EDGAR (plus, only if you
  configure it yourself, your own LLM provider for `--summarize`).
- The web version is standard-library only. If you self-host it, you are
  responsible for your own deployment, accounts and data.
- Filing content comes from SEC EDGAR public filings; secdiff does not
  verify the truth of what a company filed.
