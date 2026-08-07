# IMT — Use Case Gap Analysis & Implementation Roadmap

## Context

Months ago a Use-Case-driven plan existed for this app but the plan file was lost; only "Cluster A" (Postgres + Django↔DB wiring — now done and verified) survived in memory. The user has now supplied the full current UC-01..UC-19 backlog and wants it re-analyzed against the actual codebase and turned into a roadmap.

Decisions made with the user before finalizing this plan:
- **Async engine: Celery + Redis** (not the ad-hoc `tickle`-style backgrounded command) — needed for order retry, live status, and scheduled 3-month history cleanup.
- **Next cluster: Portfolio Fetch & Persistence** (UC-06/08/09/19) — it unblocks the most downstream UCs (allocation, rebalancing, order preview, cash checks all currently operate on a hardcoded 3-ETF stub).
- **UC-07 needs rework**: the current popup+poll login does not satisfy the spec; plan a real redirect-out/redirect-back flow.
- **Two epic stages**: **Backend first, fully, in dependency order** — data models, IBKR client calls, business logic, async execution, all as JSON APIs. **Frontend second** — a full UI redesign (visual design is explicitly TBD, not decided in this plan) that gets wired up to the Stage 1 APIs. No frontend design work happens during Stage 1.

Within Stage 1, the **next cluster (B1)** is specified at implementation-ready depth. Later backend clusters (B2–B7) are specified at roadmap depth — enough to sequence and estimate, to be detailed in their own pass when we get there, matching how "Cluster A" was originally worked.

## UC Status Summary

| UC | Title | Status | Notes |
|----|-------|--------|-------|
| UC-01 | Split investment by allocation % | **Implemented (narrow)** | `portfolio/views.py:CalculateView` does the math, but only over the hardcoded `PORTFOLIO` list in `portfolio/models.py`. Superseded by B2. |
| UC-02 | Auto-convert allocated money to position currency | **Implemented (narrow)** | Same view, multiplies by a passed-in rate. Only works for the 2 hardcoded currencies (EUR/USD). Superseded by B2. |
| UC-03 | Order preview table + confirm | **TODO** | No bid/ask/mid price fetch, no confirmation step exists. |
| UC-04 | Per-position buy price type (bid/ask/mid/manual) | **TODO** | No price-type concept anywhere in the code. |
| UC-05 | Global settings page | **TODO** | No settings model or endpoint. |
| UC-06 | Fetch portfolio from IBKR via button | **TODO** | `ibkr/client.py` only has auth-status + exchange-rate calls; no positions call. |
| UC-07 | First-visit login → redirect to IBKR → redirect home | **TODO (rework)** | Current: popup window + status polling (`ui/index.html`). Per user decision, needs to become a real redirect flow. |
| UC-08 | Support any stock instrument, not only ETFs | **TODO** | `portfolio/models.py` stub is explicitly ETF-shaped (`class ETF`). |
| UC-09 | Persist IBKR-fetched data locally | **TODO** | Postgres is wired (Cluster A) but no models exist yet to store anything in it. |
| UC-10 | Auto-rebalance using live market value, manual override | **TODO** | No rebalancing logic exists. |
| UC-11 | Configurable source currency, skip conversion if same | **TODO** | Source currency is hardcoded to PLN (`total_pln` field name baked into API/UI); no skip-if-equal branch. |
| UC-12 | Error if investing more than available | **TODO** | No concept of "available money" is fetched or checked. |
| UC-13 | Manual price-type override (order-time + settings) | **TODO** | Depends on UC-04/UC-05 groundwork. |
| UC-14 | Auto-retry cancelled orders (max 3, configurable) | **TODO** | No order submission exists yet at all. |
| UC-15 | Step-by-step order status timeline | **TODO** | No order/state model. |
| UC-16 | Order & rebalancing history, 3-month retention | **TODO** | No history model or retention job. |
| UC-17 | Async execution with live status | **TODO** | No task-queue infra in the app; only the ad-hoc `tickle` backgrounded command. |
| UC-18 | Rebalance error if amount exceeds available money | **TODO** | Depends on UC-10 + UC-19, neither exists. |
| UC-19 | Display cash balance per currency | **TODO** | No IBKR ledger/balance call, no persistence. |

**Net: 2 of 19 implemented (narrowly, against a hardcoded stub), 17 TODO.**

## Roadmap

### Stage 1 — Backend (priority; build fully, in this order)

All work below is APIs + data + business logic only. No UI is built or redesigned in this stage — the existing `ui/index.html` stays as-is (and will likely go stale/mismatched) until Stage 2.

```
B1 Portfolio Fetch & Persistence   (UC-06, UC-08, UC-09, UC-19)   ← NEXT, detailed below
B2 Allocation Engine Rework        (UC-01, UC-02, UC-11, UC-12)
B3 Settings                        (UC-05)
B4 Order Preview & Price Types     (UC-03, UC-04, UC-13)
B5 Async Order Execution Engine    (UC-14, UC-15, UC-16 [orders], UC-17)
B6 Rebalancing Engine              (UC-10, UC-18, UC-16 [rebalances])
B7 Auth Redirect Rework            (UC-07)
```

Dependency logic: B2 needs B1's real positions/cash instead of the stub. B4 needs B1 (instruments) and B2 (currency conversion) to build a real preview payload. B5 is the shared async/retry/status/history engine that B4's confirmed orders execute through — it's built once B4 defines what an order submission looks like. B6 reuses B5's execution engine to place its resulting orders, and needs B1 (market values) + B2 (allocation math) to compute rebalance deltas. B7 is isolated — nothing else depends on it — so it's sequenced last, not because it's low priority but because it blocks nothing else.

---

#### B1 — Portfolio Fetch & Persistence (next, implementation-ready detail)

**New data models** — replace the stub in `api/portfolio/models.py`:

```python
class IBKRAccount(models.Model):
    account_id = models.CharField(max_length=32, unique=True)  # IBKR "accountId", e.g. U1234567
    base_currency = models.CharField(max_length=3, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class Instrument(models.Model):
    conid = models.BigIntegerField(unique=True)   # IBKR's stable contract id — keys pricing/orders later (B4/B5)
    ticker = models.CharField(max_length=20)
    name = models.CharField(max_length=255)
    currency = models.CharField(max_length=3)
    exchange = models.CharField(max_length=32, blank=True)
    instrument_type = models.CharField(max_length=16)  # "STK", "ETF", etc. — satisfies UC-08
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class Position(models.Model):
    account = models.ForeignKey(IBKRAccount, on_delete=models.CASCADE, related_name="positions")
    instrument = models.ForeignKey(Instrument, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=20, decimal_places=6)
    market_value = models.DecimalField(max_digits=20, decimal_places=2)  # in instrument currency
    fetched_at = models.DateTimeField(auto_now=True)
    class Meta:
        unique_together = ("account", "instrument")

class CashBalance(models.Model):
    account = models.ForeignKey(IBKRAccount, on_delete=models.CASCADE, related_name="cash_balances")
    currency = models.CharField(max_length=3)
    amount = models.DecimalField(max_digits=20, decimal_places=2)
    fetched_at = models.DateTimeField(auto_now=True)
    class Meta:
        unique_together = ("account", "currency")
```

Persisting `conid` now avoids painful rework in B4/B5, where market-data snapshots and order submission are keyed off it.

**IBKR client extensions** — add to `api/ibkr/client.py`, following the existing `{"status", "result", "error_message"}` return-shape convention already used by `fetch_rates()`:
- `fetch_portfolio_accounts()` → `GET /v1/api/portfolio/accounts` (IBKR requires this be called at least once per session before other `/portfolio/*` endpoints work)
- `fetch_positions(account_id)` → `GET /v1/api/portfolio/{accountId}/positions/0`
- `fetch_ledger(account_id)` → `GET /v1/api/portfolio/{accountId}/ledger` (returns balances broken out by currency — directly serves UC-19)

**New endpoints** — `api/portfolio/views.py` + `api/portfolio/urls.py`:
- `POST /api/portfolio/fetch` — calls the gateway (via the calls above, gated on `ibkr_auth_status()` same as existing views), upserts `IBKRAccount`/`Instrument`/`Position`/`CashBalance` rows. This is the "button" in UC-06.
- `GET /api/portfolio` — returns persisted positions from Postgres (not a live IBKR call) — this is what makes UC-09 real: the app works off saved data between fetches.
- `GET /api/portfolio/cash` — returns persisted `CashBalance` rows (UC-19).

**Migrations**: `python manage.py makemigrations portfolio && migrate` — first real migration for this app (currently there are none anywhere in the repo).

**Verification**:
1. `docker compose up`, log into the gateway via the existing popup flow.
2. Hit `POST /api/portfolio/fetch` (curl or the existing UI once a temporary trigger is added) and confirm `Instrument`/`Position`/`CashBalance` rows are created: `docker compose exec db psql -U admin -d imt_db -c "select * from portfolio_position;"`
3. Restart the `api` container and call `GET /api/portfolio` / `GET /api/portfolio/cash` again — data must still be returned from Postgres without re-hitting IBKR, proving persistence (UC-09) rather than passthrough.
4. Confirm an instrument with `instrument_type != "ETF"` can be stored (even if none is in the current test account, insert one via shell to prove the schema isn't ETF-locked — UC-08).

---

#### B2 — Allocation Engine Rework (roadmap-level)

Replace `CalculateView`'s hardcoded-PLN, hardcoded-portfolio math with logic driven by B1's persisted `Position`/`Instrument` data: a selectable source currency (UC-11, skip conversion when `source == instrument.currency`), and a check against B1's `CashBalance` before allowing an amount larger than what's available (UC-12). Needs a decision (to make when this cluster is picked up) on whether "allocation %" becomes its own persisted target-allocation model or stays a request parameter — likely the former, since B6 (rebalancing) needs a durable target allocation to rebalance against.

#### B3 — Settings (roadmap-level)

New `Settings` model/table (likely a singleton row): default buy price type, max retry attempts (default 3), price display format, decimal precision, language. Reset endpoint needs a decision at implementation time on exactly what "clears all data" wipes (settings only, vs. also positions/orders/history) — revisit once B1/B5/B6 models exist so the reset manifest is complete.

#### B4 — Order Preview & Price Types (roadmap-level)

New IBKR client call for market-data snapshots (bid/ask/mid) keyed by `conid` (from B1). Preview endpoint returns, per position: ticker, source-currency amount, target-currency amount (via B2), mid/bid/ask price. Per-position price-type field (bid/ask/mid/manual, defaulting from B3's setting). An explicit "confirm" action that hands off to B5 rather than submitting inline — this is the point where UC-03's "double-check" requirement lives, as a required confirm step in the API contract, not just a UI dialog.

#### B5 — Async Order Execution Engine (roadmap-level)

This is the largest cluster. Infra: add `redis` service to `docker-compose.yml`, add `celery`/`redis` to `api/pyproject.toml`, standard `config/celery.py` app + worker/beat services in compose (beat needed for the UC-16 3-month retention purge job). Data: `Order` (one row per position being bought, price type, target price, status), `OrderEvent` (append-only timeline entries — maps directly to the UC-15 states: Scheduled / Ordered / Waiting / Attempt N/3 / FAIL-Cancelled / SUCCESS), retry logic re-submitting with the same buy type up to `Settings.max_retry_attempts` (UC-14). Status must be readable via polling (reuse the existing auth-status polling pattern from `ui/index.html` conceptually, for Stage 2 to consume) — a `GET /api/orders/{id}` returning current status + full event timeline. History retention: a Celery Beat periodic task purging `Order`/`OrderEvent` rows older than 3 months (UC-16).

#### B6 — Rebalancing Engine (roadmap-level)

Computes deltas between current `Position` market values (B1, refreshed) and target allocation (B2) using available `CashBalance` (B1), allowing manual override of target allocation values (UC-10). Errors if requested investment exceeds available same-currency cash (UC-18, same validation shape as UC-12 in B2). Executes the resulting buy orders through B5's engine rather than duplicating submission/retry logic, and produces its own history entries via B5's `OrderEvent`/history models (UC-16, rebalancing side) plus a `RebalanceRun` grouping record.

#### B7 — Auth Redirect Rework (roadmap-level)

Replace the popup+poll flow in `ui/index.html` and `ibkr/views.py` with a real redirect-out (to the gateway's login URL) / redirect-back-to-home-on-success flow. Needs research at implementation time into what redirect/callback mechanism IBKR's Client Portal Gateway actually supports (its `conf.yaml` / login page behavior) — flagged as an open question to resolve when this cluster starts, not assumed solved here.

---

### Stage 2 — Frontend (after Stage 1 is complete)

Full UI redesign. **Visual/UX design is explicitly TBD and out of scope for this plan** — no time is spent on it during Stage 1. When Stage 1's APIs exist, Stage 2 designs and builds the UI fresh (replacing `ui/index.html`) against the finished backend contract: portfolio view, cash balances, settings page, order preview/confirm, live order-status timeline, rebalancing UI, history view, and the reworked login redirect flow.

## Immediate Next Step

Start implementation on **B1 — Portfolio Fetch & Persistence**, as detailed above.
