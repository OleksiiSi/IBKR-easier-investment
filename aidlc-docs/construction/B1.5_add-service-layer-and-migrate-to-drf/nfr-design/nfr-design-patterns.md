# NFR Design Patterns — B1.5

## Resilience: Timeouts
Already satisfied by construction — every `IBKRAPIClient` method routes through the shared `_request()` wrapper, which applies `timeout=5` uniformly. Code Generation verifies this holds (no new call path bypasses `_request()`), rather than designing a new pattern.

## Resilience: Circuit Breaker
Out of scope for B1.5 (deferred to B5) — see `nfr-requirements.md`.

## Security: CI-Enforced Vulnerability Scanning
`pip-audit` runs as a blocking step in the `security-scan` job (see `logical-components.md`) — a finding fails the job, which fails the required PR status check (per NFR-5's branch protection), blocking merge. No override/allowlist mechanism is introduced — consistent with Security Baseline's "blocking by default" rule.

## Security: Dependency Monitoring
GitHub Dependabot, configured for the `pip` ecosystem (covers Poetry's `pyproject.toml`/`poetry.lock`), weekly schedule. Opens PRs independently of active development — the activity-independent monitoring gap `pip-audit` alone leaves (see `nfr-requirements.md`).

## Pattern: Job Parallelism for Fast, Unambiguous Feedback
3 independent jobs instead of 1 sequential job or 4 fully-separated jobs — grouped by whether they need the app installed/DB available (`test`) vs. pure static analysis (`lint-and-typecheck`) vs. lock-file-only (`security-scan`). Each job's pass/fail is a distinct, named PR status check.
