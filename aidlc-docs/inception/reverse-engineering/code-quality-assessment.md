# Code Quality Assessment

## Test Coverage
- **Overall**: None — no test files found anywhere in the repository.
- **Unit Tests**: None.
- **Integration Tests**: None.

**Context**: per prior session history, TDD was explicitly evaluated and dropped for this project in favor of manual/curl-based E2E verification against the real IBKR gateway sandbox (see B1's verification steps in the original roadmap — restart container, query Postgres directly, re-hit endpoints). This is a deliberate choice already made, not an oversight to silently reverse — but it means every future cluster (B2-B7) currently has no regression safety net, which raises the cost of the B5 async engine and B6 rebalancing logic in particular, where retry/state-machine bugs are easy to introduce and hard to spot manually.

## Code Quality Indicators
- **Linting**: Not configured (no `ruff`/`flake8`/`black` config found in `pyproject.toml` or elsewhere).
- **Code Style**: Consistent — full type hints throughout `api/`, `Decimal` preserved end-to-end for money/quantity fields (never cast to `float`), full (non-abbreviated) variable names, flat orchestration in multi-step views (no helper-calls-helper chains), per-app `exceptions.py` convention, generic error messages returned to HTTP callers with full detail logged server-side only.
- **Documentation**: Minimal by design — no docstrings beyond a few explanatory ones on non-obvious behavior (e.g. `IBKRAPIClient._request`'s error-raising contract); this matches the project's stated no-comments-unless-non-obvious convention.

## Technical Debt
- **`ui/index.html` "Load rates from IBKR" button is broken** — checks for a `{status, result}` response shape that `GET /api/ibkr/rates` no longer returns after the exception-handling refactor (commit `3052df4`). See `api-documentation.md`. Silent failure: shows "unknown error" even when the fetch actually succeeded.
- **`tickle` command has no process supervising it** — `api/ibkr/management/commands/tickle.py` exists and works, but nothing in `docker-compose.yml` runs it as a service; today it must be started manually inside the `api` container, so IBKR sessions will silently expire in normal operation. Roadmap's Celery/Redis decision (B5) is meant to replace this ad-hoc command with a proper scheduled task, but until B5 ships, the gap exists.
- **`CalculateView` operates on a hardcoded stub**, not real synced data — explicitly flagged in-code with a `TODO(B2)` comment and tracked as UC-01/02's "narrow" implementation status.
- **No migration for future clusters' models yet** — expected; each cluster generates its own migrations when built.

## Patterns and Anti-patterns
- **Good Patterns**: Flat orchestration in `SyncView`, exception-based gateway error handling with sanitized HTTP responses, `Decimal` precision preservation, dedicated per-app exception modules, `conid` persisted early to avoid rework in later clusters (B4/B5).
- **Anti-patterns**: None significant found beyond the items already listed under Technical Debt. The codebase is small and disciplined; the debt is scope-related (missing pieces, one shape mismatch) rather than structural.
