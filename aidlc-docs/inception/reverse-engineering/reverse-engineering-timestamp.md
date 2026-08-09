# Reverse Engineering Metadata

**Analysis Date**: 2026-08-09T12:20:00+02:00
**Analyzer**: AI-DLC
**Workspace**: D:\repos\IBKR-easier-investment
**Total Files Analyzed**: 19 (settings.py, urls.py x2, client.py, models.py x2, views.py x2, exceptions.py x2, urls.py x2 [app-level], tickle.py, pyproject.toml, docker-compose.yml, docker-compose.override.yml, nginx.conf, index.html, migrations x2, plus docs/roadmap.md as the source planning document)

## Artifacts Generated
- [x] business-overview.md
- [x] architecture.md
- [x] code-structure.md
- [x] api-documentation.md
- [x] component-inventory.md
- [x] technology-stack.md
- [x] dependencies.md
- [x] code-quality-assessment.md

## Reconciliation Notes
This pass was a **reconciliation sweep** against `docs/roadmap.md`, not a fresh discovery — the roadmap already describes B1 as the "next" cluster to build, but B1 is actually already complete in the current codebase. Corrections made versus the roadmap's claims:
- Endpoint names: roadmap specified `POST /api/portfolio/fetch` and `GET /api/portfolio/cash`; shipped names are `POST /api/portfolio/sync` and `GET /api/portfolio/cash-balances`.
- `IBKRAccount` lives in `api/ibkr/models.py`, not `api/portfolio/models.py` as the roadmap's model sketch implied.
- The roadmap's model sketch included `IBKRAccount.base_currency`/`created_at`/`updated_at` and `Instrument.created_at`/`updated_at` — none of these fields exist in the shipped models.
- The roadmap described IBKR client calls as following a `{"status","result","error_message"}` return-shape convention; the shipped `IBKRAPIClient` now raises `IBKRGatewayError` instead (a refactor that happened after the roadmap was written — see commit `3052df4`). Callers catch the exception and return sanitized JSON errors.
- The roadmap claimed "no migrations exist anywhere in the repo"; both `ibkr` and `portfolio` apps have an `0001_initial.py` migration already applied.
- Found (not claimed either way by the roadmap): `GET /api/ibkr/rates`'s response shape changed as part of the same exception-handling refactor, but `ui/index.html`'s `loadRatesFromIbkr()` was never updated to match — the "Load rates from IBKR" button is currently broken. Logged in `code-quality-assessment.md`.
