# Unit of Work

Backend units (Stage 1), dependency-ordered. B1 is complete; B1.5 is implementation-ready (Application Design done); B2-B7 are roadmap-level — detailed at their own Functional Design stage when their turn comes, per the project's original approach (matching how B1 itself was originally worked). This document is the authoritative source for B2-B7's scope, superseding `docs/roadmap.md`.

---

## B1 — Portfolio Fetch & Persistence — **COMPLETE**

**UCs**: UC-06, UC-08, UC-09, UC-19

**Delivered**: `IBKRAccount`, `Instrument`, `Position`, `CashBalance` models; `POST /api/portfolio/sync`, `GET /api/portfolio`, `GET /api/portfolio/cash-balances`. Verified end-to-end against the real IBKR gateway.

**Known corrections carried into B1.5** (not yet applied): FR-1 (switch `fetch_positions` to the live, non-paginated `/positions` endpoint).

---

## B1.5 — Service Layer & DRF Migration — **Implementation-ready** (Application Design complete)

**Not a roadmap UC cluster** — cross-cutting groundwork required before B2 builds new logic, per AD-001 and the full-DRF-adoption decision (both made during this Inception pass, not in the original roadmap).

**Scope** (per `aidlc-docs/inception/application-design/`):
- New `common` Django app (thin — cross-cutting DRF conventions).
- `portfolio/services/sync.py` — `sync_portfolio(account_id)` orchestrator + private helpers, extracted from `SyncView`. `CalculateView`'s allocation math also moves to a service (module TBD at this unit's own Functional Design — likely `portfolio/services/allocation.py`, though B2 will rework this logic regardless).
- `portfolio/serializers.py`, `ibkr/serializers.py` — DRF serializers for all existing responses/requests.
- All 6 existing views (`AuthStatusView`, `RatesView`, `CalculateView`, `SyncView`, `PortfolioView`, `CashBalancesView`) migrate `View` → `APIView`.
- `drf-spectacular` wired in `config/settings.py` + `config/urls.py` for Swagger UI/OpenAPI schema.
- FR-1: `IBKRAPIClient.fetch_positions()` switches from `/v1/api/portfolio/{accountId}/positions/0` (paginated/cached) to `/v1/api/portfolio/{accountId}/positions` (live).
- NFR-1 backfill: baseline `pytest`/`pytest-django`/Hypothesis test suite for the `portfolio`/`ibkr` code being touched.
- NFR-2/3: `ruff` + `mypy` adopted repo-wide as part of this unit (first unit to run under the new tooling).
- NFR-4/5: GitHub Actions CI + branch protection set up as part of this unit (first unit to go through the new branching model, `cluster/b1.5-add-service-layer-and-migrate-to-drf` → PR → `dev`).

**Why bundled into one unit**: AD-001, FR-1, FR-3 (DRF), and NFR-1's backfill all touch the same files (`portfolio/views.py`, `ibkr/client.py`) — see `execution-plan.md`'s Module Update Strategy.

---

## B2 — Allocation Engine Rework — roadmap-level

**UCs**: UC-01, UC-02, UC-11, UC-12

Replace `CalculateView`'s hardcoded-PLN, hardcoded-portfolio math with logic driven by B1's persisted `Position`/`Instrument` data: a selectable source currency (UC-11, skip conversion when `source == instrument.currency`), and a check against B1's `CashBalance` before allowing an amount larger than what's available (UC-12).

**Open decision (roadmap-deferred, resolve at this unit's Functional Design)**: whether "allocation %" becomes its own persisted target-allocation model or stays a request parameter — likely the former, since B6 (rebalancing) needs a durable target allocation to rebalance against.

**Must target `services.py` from the start** (B1.5's pattern), per the explicit instruction that motivated B1.5's insertion.

---

## B3 — Settings — roadmap-level

**UCs**: UC-05

New `Settings` model/table (likely a singleton row): default buy price type, max retry attempts (default 3), price display format, decimal precision, language.

**Open decision (roadmap-deferred, resolve at this unit's Functional Design)**: exactly what a "reset" endpoint clears (settings only, vs. also positions/orders/history) — revisit once B1/B5/B6 models all exist so the reset manifest is complete.

**File structure note**: gets its own `settings.py` service file regardless of how small it turns out to be — no size-based exception (per Application Design's resolved service-file-structure rule).

---

## B4 — Order Preview & Price Types — roadmap-level

**UCs**: UC-03, UC-04, UC-13

New IBKR client call for market-data snapshots (bid/ask/mid) keyed by `conid` (from B1). Preview endpoint returns, per position: ticker, source-currency amount, target-currency amount (via B2), mid/bid/ask price. Per-position price-type field (bid/ask/mid/manual, defaulting from B3's setting). An explicit "confirm" action that hands off to B5 rather than submitting inline — this is where UC-03's "double-check" requirement lives, as a required confirm step in the API contract, not just a UI dialog.

**Depends on**: B1 (instruments), B2 (currency conversion).

---

## B5 — Async Order Execution Engine — roadmap-level

**UCs**: UC-14, UC-15, UC-16 (orders side), UC-17

The largest cluster. **Infra**: `redis` service in `docker-compose.yml`, `celery`/`redis` in `api/pyproject.toml`, `config/celery.py` app + worker/beat services in compose (beat needed for the UC-16 3-month retention purge job). **Data**: `Order` (one row per position being bought, price type, target price, status), `OrderEvent` (append-only timeline entries — maps to the UC-15 states: Scheduled / Ordered / Waiting / Attempt N/3 / FAIL-Cancelled / SUCCESS), retry logic re-submitting with the same buy type up to `Settings.max_retry_attempts` (UC-14). Status readable via polling — `GET /api/orders/{id}` returning current status + full event timeline. History retention: a Celery Beat periodic task purging `Order`/`OrderEvent` rows older than 3 months (UC-16).

**Depends on**: B4 (defines what an order submission looks like, before B5 is built to execute it).

**Application Design notes applying here**: strongest `ModelViewSet`+router candidate in the roadmap (real list/retrieve/history semantics); the clearest stateful-PBT target (PBT-06); a genuine circuit-breaker class candidate for IBKR calls (per the Resiliency backlog) likely belongs in `ibkr`'s client layer, not here.

---

## B6 — Rebalancing Engine — roadmap-level

**UCs**: UC-10, UC-18, UC-16 (rebalancing side)

Computes deltas between current `Position` market values (B1, refreshed) and target allocation (B2) using available `CashBalance` (B1), allowing manual override of target allocation values (UC-10). Errors if requested investment exceeds available same-currency cash (UC-18, same validation shape as UC-12 in B2). Executes the resulting buy orders through B5's engine rather than duplicating submission/retry logic, and produces its own history entries via B5's `OrderEvent`/history models (UC-16, rebalancing side) plus a `RebalanceRun` grouping record.

**Depends on**: B1 (market values), B2 (allocation math), B5 (execution engine reuse — the documented cross-service-call exception recorded in `services.md`).

---

## B7 — Auth Redirect Rework — roadmap-level

**UCs**: UC-07

Replace the popup+poll flow in `ui/index.html` and `ibkr/views.py` with a real redirect-out (to the gateway's login URL) / redirect-back-to-home-on-success flow.

**Open decision (roadmap-deferred, resolve at this unit's start)**: what redirect/callback mechanism IBKR's Client Portal Gateway actually supports (its `conf.yaml`/login page behavior) — flagged as research, not assumed solved.

**Isolated**: nothing else depends on it — sequenced last because it blocks nothing else, not because it's low priority.

---

## Stage 2 — Frontend (out of scope for this Inception pass)

Full UI redesign after all of Stage 1 (B1-B7) completes. Visual/UX design explicitly TBD. Per the earlier "rerun Inception for Stage 2" discussion (`audit.md`), this will trigger a fresh Reverse Engineering pass (RE artifacts will be stale by then) and likely an EXECUTE decision for User Stories (skipped for Stage 1, but Stage 2 is exactly the user-facing case it's meant for).
