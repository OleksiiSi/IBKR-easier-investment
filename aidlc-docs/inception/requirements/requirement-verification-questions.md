# Requirements Clarification Questions

Per your original instruction, this file does **not** re-ask anything `docs/roadmap.md` already answered (async engine choice, B1 priority, UC-07 rework need, two-stage build order, etc.) — those are treated as validated and will be transcribed into `requirements.md` as-is. It also does **not** re-ask the three roadmap-deferred decisions (B2's target-allocation model-vs-parameter, B3's reset scope, B7's redirect mechanism) — those stay open, to be resolved when each cluster's turn comes, per the roadmap's own design.

What's below are the genuinely open items: your Topic 3 and Topic 4 from the last message, plus the three extension opt-in questions this stage is required to ask. (Your Topic 2 — switching `positions/0` to `positions` — reads as a decision you've already made, not a question; it's being recorded directly in `requirements.md` as a functional-requirement correction, not asked about here.)

Please fill in each `[Answer]:` tag and let me know when done.

## Question 1: BASE currency in cash-balance sync

`SyncView._sync_cash_balances` currently skips the `"BASE"` key from the IBKR ledger response (`ibkr/client.py:fetch_ledger` → `portfolio/views.py`). In IBKR's ledger API, `BASE` is not a real currency you hold cash in — it's a computed rollup: the account's total ledger value across all currencies, converted into the account's base currency, for at-a-glance reporting. The actual held-currency balances (e.g. `EUR`, `USD`, `PLN`) are the other keys, and those are already persisted as `CashBalance` rows.

Should the sync also persist the `BASE` rollup value?

A) No, keep skipping it (current behavior) — it's a derived/computed total, not a real currency holding; storing it as a `CashBalance` row would conflate a rollup metric with actual per-currency cash and risk being double-counted by anything that later sums `CashBalance` rows

B) Yes, persist it, but as a distinct field/concept (not a `CashBalance` row) — e.g. an `IBKRAccount.total_cash_base_currency` snapshot — useful for a future "total available cash" display without changing what `CashBalance` means

C) Yes, persist it as a regular `CashBalance` row too (currency code `"BASE"`), accepting that downstream consumers must know to exclude it when summing real currency holdings

X) Other (please describe after [Answer]: tag below)

[Answer]: A — confirmed empirically against the live gateway (2026-08-09): `fetch_ledger()` on the real account returned exactly `["EUR", "PLN", "USD", "BASE"]`. `BASE.netliquidationvalue` (3335.32) is the account total converted to its base currency (USD, per `fetch_portfolio_accounts()`), not a 4th real currency holding. User's stated condition ("if it has PLN/USD/EUR, skipping BASE is acceptable") is met.

## Question 2: Unit test adoption scope

`code-quality-assessment.md` flags that no tests exist anywhere in the repo — a deliberate prior choice (manual/curl-based E2E verification), not an oversight. Given B5's async retry/state-machine logic (B5) and B6's rebalancing math are exactly the kind of logic that's easy to get subtly wrong and hard to verify by hand, should test coverage be adopted going forward?

A) Yes, going forward only — every new unit of work from here on (starting with whichever unit comes next) includes tests for its own new code; existing B1 code stays untested unless touched for another reason

B) Yes, going forward, plus backfill B1 — same as A, but also add a baseline test suite for the already-shipped `portfolio`/`ibkr` code before B2 starts, since B2 builds directly on top of it

C) No, keep relying on manual/E2E verification as before — explicit continuation of the existing choice

X) Other (please describe after [Answer]: tag below)

[Answer]: B — adopt tests going forward for every new unit, and also backfill a baseline test suite for the already-shipped `portfolio`/`ibkr` code before B2 starts.

## Question 3: Test framework, linting, type-checking, CI, and branching

If tests and/or linting are adopted (per your answer above), what should be used?

A) `pytest` + `pytest-django` for tests, `ruff` for linting (fast, modern, matches the Python 3.14 / minimal-dependency style already in `pyproject.toml`)

B) Django's built-in `TestCase`/`unittest` for tests, `ruff` for linting (no new test dependency, standard Django convention)

C) Tests only for now, decide on linting separately later

D) Not applicable — no tooling change (if Question 2 was answered "No")

X) Other (please describe after [Answer]: tag below)

[Answer]: Expanded beyond the original options during discussion — final decision:
- **Tools**: `pytest` + `pytest-django` (tests), `ruff` (linting), `mypy` (static type-checking — fits the existing full-type-hints convention).
- **CI**: GitHub Actions (repo remote: `github.com/OleksiiSi/IBKR-easier-investment`), running pytest + ruff + mypy together.
- **Trigger design**: `pull_request` only, no `push` trigger anywhere — safe because branch protection (see below) disallows direct pushes, so `pull_request` already covers every commit landing on a protected branch.
- **Branching model**: one feature branch per cluster (e.g. `feature/b1.5`, `feature/b2`), PR'd into `dev`; a separate "release" PR merges `dev` into `master` when ready. Both `dev` and `master` get GitHub branch protection (PRs required, direct pushes disallowed, status checks required to pass before merge). The `dev -> master` release PR still runs the full check suite — individual cluster PRs each passing doesn't guarantee they still pass combined by release time (migration ordering, cross-cluster mypy conflicts, etc.).

## Question 4: API documentation / Swagger UI + standardized responses

Every endpoint today is a hand-written `View` subclass building `JsonResponse` dicts by hand — no schema, no interactive docs, no enforced response consistency. You raised adding Swagger UI (OpenAPI) for convenient manual testing, with standardized/serialized responses as a bonus.

This has two layers worth separating: **what** is wanted (this question, Requirements Analysis) vs. **how** to build it (an architecture/tech-stack decision, to be recorded in Application Design alongside AD-001 — since serializers interacting with the new `services.py` layer is a design concern, not just a requirement).

Should the API adopt OpenAPI/Swagger UI + standardized serialized responses?

A) Yes, full adoption — migrate to Django REST Framework (DRF) with `drf-spectacular` (or equivalent) for schema generation + Swagger UI, and move every view to DRF serializers for consistent request/response shapes. Most complete option; touches every existing view (`CalculateView`, `SyncView`, `PortfolioView`, `CashBalancesView`, `AuthStatusView`, `RatesView`)

B) Yes, but incrementally — adopt DRF (or a lighter alternative like `django-ninja`) for new endpoints going forward (starting with whichever unit is next), leaving existing views as plain `JsonResponse` until they're touched for another reason anyway

C) Yes, but keep current views as-is — layer on just an OpenAPI spec/Swagger UI (hand-authored or introspected) without migrating response-building to a serializer framework; "standardized responses" would then need its own separate, lighter convention (e.g. a shared response-shape helper) rather than a framework migration

D) Not now — defer until more of the API surface (B2-B7) exists, to avoid documenting/redesigning around endpoints that are still changing

X) Other (please describe after [Answer]: tag below)

[Answer]: A — full adoption. Migrate to Django REST Framework with `drf-spectacular` for schema generation + Swagger UI, and move every existing view (`CalculateView`, `SyncView`, `PortfolioView`, `CashBalancesView`, `AuthStatusView`, `RatesView`) to DRF serializers. The "how" (DRF + drf-spectacular specifically, vs. alternatives) is recorded as a confirmed Application Design decision in `aidlc-state.md`'s Backlog — no longer open, since "full adoption" was chosen here. Given this touches the same views as AD-001/B1.5, it needs to be sequenced together with B1.5 (both are pre-B2 groundwork), not as a separate later unit.

## Question: Resiliency Extensions
Should the resiliency baseline be applied to this project?

**What this extension is.** Enabling it applies a set of **directional, design-time best practices** for building resilient systems, derived from the **AWS Well-Architected Framework (Reliability Pillar)** and resilience-review guidance. It steers requirements, design, and code toward fault tolerance, high availability, observability, and recoverability — covering 15 practice areas across business goals, change management, observability, high availability, disaster recovery, and continuous improvement.

**What this extension is NOT.** Enabling it does **not** make your workload production-ready, nor does it certify or guarantee any availability, RTO, or RPO target. It is a **starting point** that scaffolds good resiliency decisions early — it is not a substitute for a formal **AWS Well-Architected Review** of the built system.

Treat the output as a well-grounded **first draft of your resiliency posture** to build on and validate — not a finished, production-certified result.

A) Yes — apply the resiliency baseline as directional best practices and design-time guidance (recommended for business-critical workloads, as an informed starting point that you can validate and harden before go-live)

B) No — skip the resiliency baseline (suitable for PoCs, prototypes, and experimental projects where rapid iteration matters more than reliability)

X) Other (please describe after [Answer]: tag below)

[Answer]: B — skip the formal extension. It's written for cloud-hosted, multi-zone, team-operated production systems (AWS Well-Architected Reliability Pillar); IMT is a solo-developer, single-host `docker-compose` deployment. Enabling it would trigger 6 more mandatory clarifying questions (RTO/RPO+DR strategy, change management process, rollback mechanism, deployment style, regional topology, resiliency testing approach, incident response process) and generate ongoing N/A/non-compliant findings for infrastructure this project won't have (multi-zone, auto-scaling, distributed tracing, chaos engineering). The 3 genuinely useful ideas surfaced during discussion — explicit timeouts/circuit-breaking on external calls, a `/health` endpoint, and automated Postgres backups (currently: none exist) — are backlogged as ordinary NFR items in `aidlc-state.md`, outside the formal extension.

## Question: Security Extensions
Should security extension rules be enforced for this project?

A) Yes — enforce all SECURITY rules as blocking constraints (recommended for production-grade applications)

B) No — skip all SECURITY rules (suitable for PoCs, prototypes, and experimental projects)

X) Other (please describe after [Answer]: tag below)

[Answer]: A — enforce as blocking. Roughly a third of the 15 rules are directly relevant (SECURITY-05 input validation, SECURITY-10 dependency pinning + vulnerability scanning, SECURITY-09 safe error handling, SECURITY-03 no-secrets logging, SECURITY-15 fail-safe exception handling, SECURITY-13's data-integrity/auditability clause given real money moves through this app). The rest (SECURITY-04, 06, 07, 08, 12, 14 — HTTP security headers, IAM/network ACLs, per-user object-level auth, password/MFA policy, security alerting/dashboards) will land N/A since IMT has no cloud IaC and no user accounts of its own (auth is entirely delegated to the IBKR gateway) — that's expected, not a project gap.

## Question: Property-Based Testing Extension
Should property-based testing (PBT) rules be enforced for this project?

A) Yes — enforce all PBT rules as blocking constraints (recommended for projects with business logic, data transformations, serialization, or stateful components)

B) Partial — enforce PBT rules only for pure functions and serialization round-trips (suitable for projects with limited algorithmic complexity)

C) No — skip all PBT rules (suitable for simple CRUD applications, UI-only projects, or thin integration layers with no significant business logic)

X) Other (please describe after [Answer]: tag below)

[Answer]: A — full enforcement (all 10 rules blocking). Strong fits identified: PBT-03 (invariants) for B2's allocation math and UC-12/UC-18 cash-availability checks; PBT-02 (round-trip) for DRF serializers once adopted; PBT-04 (idempotency) for `SyncView`'s upsert logic; PBT-06 (stateful) for B5's order-retry state machine — the clearest fit in the whole roadmap. Framework: **Hypothesis** (PBT-09), for its `pytest`/Django integration matching the Question 3 tooling decision.
