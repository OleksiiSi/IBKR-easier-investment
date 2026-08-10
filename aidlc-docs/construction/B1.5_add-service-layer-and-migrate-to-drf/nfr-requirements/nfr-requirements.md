# NFR Requirements — B1.5

## Scalability, Performance, Availability
N/A. Single-host deployment, no SLA/uptime target, no load/growth target set anywhere for this unit's endpoints. B1.5 doesn't change the performance characteristics of any existing call — same IBKR calls, same DB queries, just reorganized into services/serializers.

## Security
- **SECURITY-05 (input validation)**: satisfied by the DRF serializers introduced in this unit (`portfolio/serializers.py`, `ibkr/serializers.py`) — replaces `CalculateView`'s manual type-casting/positivity checks.
- **SECURITY-10 (dependency pinning + vulnerability scanning)**:
  - New dependencies (`djangorestframework`, `drf-spectacular`, `pytest`, `pytest-django`, `ruff`, `mypy`, `hypothesis`) follow the existing `pyproject.toml` convention (version-range constraint + `poetry.lock` for exact resolution) — no new pinning policy needed.
  - Vulnerability scanning: **both** `pip-audit` (blocking GitHub Actions step, runs against `poetry.lock` on every PR) and **GitHub Dependabot** (scheduled, activity-independent monitoring — catches CVEs disclosed during quiet periods that `pip-audit` alone would miss). Decided given this app holds live brokerage credentials and moves real money — the risk doesn't shrink because it's a solo project, only the process overhead would.
- **SECURITY-13 (data integrity/auditability)**: N/A for B1.5 — sync operations are already logged (SECURITY-03's existing `logging` convention), and there's no per-user concept beyond the single account owner.

## Tech Stack Selection
Already decided project-wide in `requirements.md` (NFR-1 through NFR-8) — this unit formalizes it into `tech-stack-decisions.md`, doesn't re-decide it. B1.5 is the first unit to actually set up the tooling.

## Reliability
- **Timeouts**: B1.5 verifies/extends the existing explicit-timeout pattern (`IBKRAPIClient._request()`'s `timeout=5`) consistently across all client methods — no gaps introduced by the refactor.
- **Circuit breaker**: explicitly **out of scope** for B1.5. Deferred to B5, where the payoff (avoiding compounding retry-budget waste across many pending orders during a gateway outage) actually exists — B1.5 is a single user-triggered request at a time, no compounding-failure risk to guard against.

## Maintainability
Covered by the ruff/mypy/pytest adoption (see `tech-stack-decisions.md`) — no additional unit-specific requirement.

## Usability
N/A. Backend-only unit, no UI changes.
