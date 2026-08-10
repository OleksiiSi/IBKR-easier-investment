# Requirements

## Intent Analysis

- **User Request**: Set up the AI-DLC workflow for IMT (IBKR Management Tool), a brownfield project. Restructure the existing planning document (`docs/roadmap.md` — a full UC-01..UC-19 gap analysis and dependency-ordered B1-B7 roadmap) into standard `aidlc-docs/` artifacts, treating its decisions as validated rather than re-deriving them. Delete `docs/roadmap.md` once the full roadmap is captured and confirmed accurate.
- **Request Type**: Brownfield roadmap continuation / multi-cluster feature buildout, spanning backend API expansion, a new async execution engine, a service-layer refactor, and new testing/CI/documentation infrastructure.
- **Scope Estimate**: System-wide — both Django apps (`ibkr`, `portfolio`), new infrastructure (Celery/Redis, GitHub Actions CI), a cross-cutting architecture change (service layer, DRF migration), and a full frontend rebuild in a later stage.
- **Complexity Estimate**: Complex — 19 use cases, 8 backend units of work (B1 done, B1.5 new, B2-B7 roadmap-level), real financial data via a live brokerage integration, multiple cross-cutting tooling/architecture decisions made during this pass.

## Source of Truth

This document supersedes `docs/roadmap.md`'s UC gap-analysis and requirements content. `docs/roadmap.md`'s decisions were treated as validated per the user's original instruction (not re-derived) and reconciled against the actual codebase during Reverse Engineering (`aidlc-docs/inception/reverse-engineering/`) before being transcribed here. New requirements and decisions surfaced during this Requirements Analysis pass (Questions 1-4, extension opt-ins, and ad-hoc discussion) are integrated below, not kept as a separate list.

The B1-B7 (+B1.5) cluster sequencing, dependency logic, and per-cluster scope descriptions are **not** duplicated in this document — they land in Units Generation's `unit-of-work.md` once that stage executes, per the agreed Inception sequencing (see `aidlc-state.md`).

## Functional Requirements

### UC Status (corrected against actual code state)

| UC | Title | Status | Notes |
|----|-------|--------|-------|
| UC-01 | Split investment by allocation % | Implemented (narrow) | `portfolio/views.py:CalculateView`, hardcoded 3-ETF stub only. Superseded by B2. |
| UC-02 | Auto-convert allocated money to position currency | Implemented (narrow) | Same view, 2 hardcoded currencies (EUR/USD). Superseded by B2. |
| UC-03 | Order preview table + confirm | TODO | B4. |
| UC-04 | Per-position buy price type (bid/ask/mid/manual) | TODO | B4. |
| UC-05 | Global settings page | TODO | B3. |
| UC-06 | Fetch portfolio from IBKR via button | **Implemented** | B1, complete. `POST /api/portfolio/sync` (shipped name differs from roadmap's original `fetch`). |
| UC-07 | First-visit login → redirect to IBKR → redirect home | TODO (rework) | B7. Current popup+poll flow needs to become a real redirect flow — decided, mechanism to be researched at B7's start. |
| UC-08 | Support any stock instrument, not only ETFs | **Implemented** | B1, complete. `Instrument.instrument_type` is free-text, not ETF-locked. |
| UC-09 | Persist IBKR-fetched data locally | **Implemented** | B1, complete. `GET /api/portfolio` reads Postgres, no live IBKR call. |
| UC-10 | Auto-rebalance using live market value, manual override | TODO | B6. |
| UC-11 | Configurable source currency, skip conversion if same | TODO | B2. |
| UC-12 | Error if investing more than available | TODO | B2. |
| UC-13 | Manual price-type override (order-time + settings) | TODO | B4, depends on UC-04/UC-05. |
| UC-14 | Auto-retry cancelled orders (max 3, configurable) | TODO | B5. |
| UC-15 | Step-by-step order status timeline | TODO | B5. |
| UC-16 | Order & rebalancing history, 3-month retention | TODO | B5 (orders side), B6 (rebalancing side). |
| UC-17 | Async execution with live status | TODO | B5. |
| UC-18 | Rebalance error if amount exceeds available money | TODO | B6, same validation shape as UC-12. |
| UC-19 | Display cash balance per currency | **Implemented** | B1, complete. `GET /api/portfolio/cash-balances` (shipped name differs from roadmap's original `cash`). BASE rollup intentionally excluded — see FR-2. |

**Net: 4 of 19 fully implemented (UC-06, 08, 09, 19 — B1, complete), 2 narrowly implemented against a stub (UC-01, 02 — superseded by B2), 13 TODO.**

### Corrections and New Functional Requirements (this pass)

- **FR-1**: `IBKRAPIClient.fetch_positions()` must call the live, non-paginated `GET /v1/api/portfolio/{accountId}/positions` endpoint instead of the current paginated/cached `GET /v1/api/portfolio/{accountId}/positions/0`. User-directed correction (no pagination needed; live data required instead of cache). To be implemented as part of the B1.5/DRF-adoption unit (touches the same `ibkr`/`portfolio` code).
- **FR-2**: Cash-balance sync continues to exclude the `BASE` ledger entry from `CashBalance` persistence (current behavior, confirmed correct). Empirically verified against the live, authenticated gateway (2026-08-09): `fetch_ledger()` returned exactly `["EUR", "PLN", "USD", "BASE"]` for the real account; `BASE` is a computed rollup (total net liquidation value converted to the account's base currency), not a distinct held currency.
- **FR-3**: The API must expose OpenAPI/Swagger UI documentation with standardized, serializer-driven responses across all endpoints. Full adoption of Django REST Framework + `drf-spectacular`, migrating every existing view (`CalculateView`, `SyncView`, `PortfolioView`, `CashBalancesView`, `AuthStatusView`, `RatesView`) to DRF serializers, not just new endpoints going forward.

## Non-Functional Requirements

- **NFR-1 (Testability)**: Automated test coverage adopted going forward for every new unit of work, plus a backfill baseline suite for the already-shipped `portfolio`/`ibkr` code before B2 starts. Framework: `pytest` + `pytest-django`.
- **NFR-2 (Code quality)**: Linting via `ruff`.
- **NFR-3 (Type safety)**: Static type checking via `mypy`, consistent with the codebase's existing full-type-hints convention.
- **NFR-4 (CI)**: GitHub Actions (repo: `github.com/OleksiiSi/IBKR-easier-investment`), running pytest + ruff + mypy together. `pull_request`-only trigger (no `push` trigger anywhere) — safe because branch protection disallows direct pushes.
- **NFR-5 (Branching/release process)**: One branch per cluster, prefixed `cluster/` (not `feature/` — a unit of work bundles multiple related changes, not one discrete feature; e.g. `cluster/b1.5-add-service-layer-and-migrate-to-drf`) → PR into `dev`. A separate "release" PR merges `dev` into `master` when ready, running the full check suite as an integration gate. Both `dev` and `master` get GitHub branch protection (PRs required, status checks required to pass before merge). See `common/unit-naming-convention.md` for the full branch/folder naming rule.
- **NFR-6 (API documentation/consistency)**: See FR-3 — Swagger UI/OpenAPI schema generation via `drf-spectacular`, standardized response shapes via DRF serializers.
- **NFR-7 (Security)**: **Security Baseline extension enabled, enforced as blocking.** Genuinely applicable rules for this project: SECURITY-03 (no-secrets logging), SECURITY-05 (input validation on all API parameters), SECURITY-09 (safe/generic error responses), SECURITY-10 (dependency pinning + vulnerability scanning), SECURITY-13 (data-integrity/auditability, given real financial data), SECURITY-15 (fail-safe exception handling). Rules assuming cloud IaC or app-level user accounts (SECURITY-04, 06, 07, 08, 12, 14) are expected to evaluate N/A — this app has no cloud infrastructure and no login of its own (auth is entirely delegated to the IBKR gateway).
- **NFR-8 (Property-based testing)**: **Property-Based Testing extension enabled, full enforcement (all 10 rules).** Framework: **Hypothesis**. Identified strong fits: PBT-03 invariants for B2's allocation/currency math and UC-12/UC-18 cash-availability checks; PBT-02 round-trip for DRF serializers (NFR-6); PBT-04 idempotency for `SyncView`'s upsert logic; PBT-06 stateful testing for B5's order-retry state machine.
- **NFR-9 (Resiliency — informal, not extension-enforced)**: The formal Resiliency Baseline extension was evaluated and declined (see Extension Decisions below) as a poor fit for a solo-developer, single-host deployment. Three concrete practices it surfaced are adopted as ordinary backlog NFR items instead, not blocking: explicit timeouts + circuit-breaking on IBKR gateway calls (partially already true — `_request()` has `timeout=5`), a `/health` endpoint verifying DB + gateway connectivity, and automated Postgres backups for the `db-data` volume (currently: **no backup mechanism exists**, the most significant of the three).

## Extension Decisions

| Extension | Decision | Rationale |
|---|---|---|
| Resiliency Baseline | **No** | Framework assumes cloud-hosted, multi-zone, team-operated production systems (AWS Well-Architected Reliability Pillar). Would trigger 6 more mandatory questions (RTO/RPO+DR strategy, change management, rollback mechanism, deployment style, regional topology, DR testing, incident response) and generate ongoing N/A/non-compliant findings for infrastructure (multi-zone, auto-scaling, distributed tracing, chaos engineering) this project won't have. See NFR-9 for the 3 useful ideas it surfaced, kept as ordinary backlog items. |
| Security Baseline | **Yes, blocking** | See NFR-7. |
| Property-Based Testing | **Yes, full enforcement** | See NFR-8. |

## Roadmap-Validated Decisions (from `docs/roadmap.md`, treated as validated, not re-derived)

- **Async engine**: Celery + Redis (not the ad-hoc `tickle`-style backgrounded command) — needed for order retry, live status, and scheduled 3-month history cleanup (B5).
- **Build order**: Two epic stages. **Stage 1 — Backend, fully, in dependency order** (data models, IBKR client calls, business logic, async execution, all as JSON APIs). **Stage 2 — Frontend**, a full UI redesign (visual design explicitly TBD) wired to Stage 1's finished API contract. No frontend design work happens during Stage 1; `ui/index.html` stays as-is (and will go stale/mismatched) until Stage 2.
- **B1 priority reasoning**: Portfolio Fetch & Persistence unblocks the most downstream UCs (allocation, rebalancing, order preview, cash checks all previously operated on a hardcoded 3-ETF stub). **Now complete** — see UC Status above.
- **UC-07 rework**: The current popup+poll login does not satisfy the spec; a real redirect-out/redirect-back flow is needed (B7).
- **Cluster dependency logic**: B2 needs B1's real positions/cash. B4 needs B1 (instruments) and B2 (currency conversion). B5 is the shared async/retry/status/history engine B4's confirmed orders execute through. B6 reuses B5's execution engine and needs B1 (market values) + B2 (allocation math). B7 is isolated — sequenced last because it blocks nothing else, not because it's low priority.

## Roadmap-Deferred Decisions (still open — resolve when each cluster's turn comes, per the roadmap's own design)

- **B2**: whether "allocation %" becomes its own persisted target-allocation model or stays a request parameter (likely the former, since B6 needs a durable target allocation to rebalance against).
- **B3**: exactly what a "reset" endpoint clears (settings only vs. also positions/orders/history) — revisit once B1/B5/B6 models all exist.
- **B7**: what redirect/callback mechanism IBKR's Client Portal Gateway actually supports — flagged as research, not assumed solved.

## Architecture/Design Decisions Carried Forward (Backlog — see `aidlc-state.md`)

These were decided in principle during this Requirements Analysis pass but are formally recorded in Application Design / Units Generation, not here, since that's where AI-DLC's artifact templates for this content live:

- **AD-001**: Service layer pattern (`services.py` per Django app) — decouples business logic from views.
- **New unit B1.5**: Refactor `portfolio/views.py`'s business logic (CalculateView math, IBKR sync) into `portfolio/services.py`, sequenced before B2. Merged with the FR-1 (live positions endpoint) fix and FR-3 (DRF migration) since all three touch the same files and are pre-B2 groundwork.

## Summary

IMT is a personal IBKR account management tool, currently with a working backend foundation (B1: portfolio sync, persistence, cash balances) and a legacy allocation calculator that needs to be rebuilt against real data (B2) and extended with order preview/execution/rebalancing (B3-B7) before a full frontend rebuild (Stage 2). This pass corrected two stale claims in the prior roadmap (B1's actual endpoint names and shape), confirmed one functional behavior empirically against the live gateway (BASE currency exclusion), and added four cross-cutting decisions not previously in scope: a service-layer architecture pattern, full DRF/Swagger adoption, a testing+linting+CI+branching strategy, and two extension opt-ins (Security enforced, Resiliency declined in favor of 3 lighter-weight backlog items).
