# Code Structure

## Build System

- **Type**: Poetry (`api/pyproject.toml`, `package-mode = false`), Python `>=3.14`, Django `>=5.2,<6.0`.
- **Configuration**: Single `api/` package containing two Django apps (`ibkr`, `portfolio`) plus `config/` project wiring. No separate frontend build — `ui/index.html` is static, served directly by nginx.

## Key Classes/Modules

```mermaid
flowchart TD
    subgraph ibkr["api/ibkr"]
        IBKRClient["IBKRAPIClient (client.py)"]
        IBKRExc["IBKRGatewayError (exceptions.py)"]
        IBKRModels["IBKRAccount (models.py)"]
        IBKRViews["AuthStatusView, RatesView (views.py)"]
        Tickle["tickle command (management/commands/tickle.py)"]
    end

    subgraph portfolio["api/portfolio"]
        PModels["Instrument, Position, CashBalance,<br/>PORTFOLIO stub (models.py)"]
        PExc["SyncError (exceptions.py)"]
        PViews["SyncView, PortfolioView,<br/>CashBalancesView, CalculateView (views.py)"]
    end

    PViews --> IBKRClient
    PViews --> IBKRExc
    PViews --> IBKRModels
    PViews --> PModels
    PViews --> PExc
    IBKRViews --> IBKRClient
    Tickle --> IBKRClient
```

### Existing Files Inventory

- `api/config/settings.py` — Django settings; `IBKR_GATEWAY_URL`, `TICKLE_INTERVAL_SECONDS`, `DATABASE_URL`-driven DB config, always-on console logging.
- `api/config/urls.py` — mounts `api/ibkr/` and `api/portfolio/` under `/api/`.
- `api/ibkr/client.py` — `IBKRAPIClient`: single HTTP boundary to the gateway (`_request()` wrapper + `auth_status`, `fetch_rates`, `fetch_portfolio_accounts`, `fetch_positions`, `fetch_ledger`, `tickle`).
- `api/ibkr/exceptions.py` — `IBKRGatewayError(Exception)`, raised by `_request()` on any gateway failure.
- `api/ibkr/models.py` — `IBKRAccount` (id, `account_id` unique).
- `api/ibkr/views.py` — `AuthStatusView` (GET, passthrough), `RatesView` (GET, catches `IBKRGatewayError` → 502).
- `api/ibkr/urls.py` — `auth/status`, `rates`.
- `api/ibkr/management/commands/tickle.py` — infinite loop, sleeps `TICKLE_INTERVAL_SECONDS`, calls `tickle()` only if currently authenticated; swallows `IBKRGatewayError` and continues. Not wired into `docker-compose.yml` as its own service — must be run manually (`manage.py tickle`) today.
- `api/ibkr/migrations/0001_initial.py` — `IBKRAccount` table.
- `api/portfolio/models.py` — `Instrument`, `Position` (FK `IBKRAccount`, FK `Instrument`), `CashBalance` (FK `IBKRAccount`); legacy `PORTFOLIO` hardcoded 3-ETF list + `get_portfolio()`, explicitly flagged with a `TODO(B2)` comment in the code.
- `api/portfolio/exceptions.py` — `SyncError(Exception)`: carries a pre-built `JsonResponse`, used to short-circuit `SyncView` on any failure.
- `api/portfolio/views.py` — `CalculateView` (POST, stub-driven allocation math), `SyncView` (POST, orchestrates fetch+persist via staticmethod helpers — flat orchestration, no helper-calls-helper chaining), `PortfolioView` (GET, reads persisted positions), `CashBalancesView` (GET, reads persisted cash balances).
- `api/portfolio/urls.py` — `calculate`, `sync`, `cash-balances`, `""` (→ `PortfolioView`, i.e. `GET /api/portfolio`).
- `api/portfolio/migrations/0001_initial.py` — `Instrument`/`Position`/`CashBalance` tables.
- `ui/index.html` — single static page: IBKR auth bar (popup login + polling), rate inputs (manual or IBKR-loaded), calculator form + results table. All logic inline `<script>`.
- `nginx/nginx.conf` — serves `ui/index.html` on :8080, proxies `/api/*` to `api:8080`, proxies :5000 straight to `ibkr-gateway:5000`.
- `docker-compose.yml` — `ibkr-gateway`, `db` (Postgres 17-alpine), `api`, `nginx` services.
- `docker-compose.override.yml` — dev-only bind mount of `./api:/app` into the `api` service.

**No test files exist anywhere in the repository** (confirmed: no `test*.py` under `api/`). See `code-quality-assessment.md`.

## Design Patterns

### Flat orchestration (no helper-calls-helper chains)
- **Location**: `portfolio/views.py:SyncView`.
- **Purpose**: `post()` calls each `@staticmethod` helper (`_ensure_authenticated`, `_fetch_accounts`, `_upsert_account`, `_sync_instruments_and_positions`, `_sync_cash_balances`) directly from the view method; helpers never call each other. Keeps the control flow readable in one place.
- **Implementation**: Each helper raises `SyncError` (carrying a ready-made `JsonResponse`) on failure; `post()` catches `SyncError` once at the top level.

### Exception-based gateway error handling
- **Location**: `ibkr/client.py`, all callers.
- **Purpose**: `IBKRAPIClient._request()` raises `IBKRGatewayError` on any transport/HTTP failure instead of returning a `{"status", "result", "error_message"}` sentinel dict. Callers catch it, log the full exception server-side, and return a generic message to the HTTP caller (`ibkr/views.py:RatesView`, `portfolio/views.py:SyncView` helpers).
- **Note for later clusters**: this superseded an earlier `{"status","result","error_message"}` return-shape convention. Any new gateway client method (B4's market-data snapshot call, B5's order submission calls) should follow the current exception-based convention, not the older shape.

### Per-app exceptions module
- **Location**: `ibkr/exceptions.py`, `portfolio/exceptions.py`.
- **Purpose**: Each Django app gets its own dedicated `exceptions.py`, even when it currently defines only one exception class.

## Critical Dependencies

### Django
- **Version**: `>=5.2,<6.0`
- **Usage**: Web framework, ORM, migrations.
- **Purpose**: Core application framework.

### requests
- **Version**: `>=2.33.1,<3.0.0`
- **Usage**: `ibkr/client.py` — the only HTTP client in the codebase, used exclusively to call the IBKR gateway.

### psycopg[binary] + dj-database-url
- **Version**: `psycopg >=3.2,<4.0.0`, `dj-database-url >=2.3,<3.0.0`
- **Usage**: Postgres driver + `DATABASE_URL` parsing for Django's `DATABASES` setting.

### gunicorn
- **Version**: `>=23.0,<24.0.0`
- **Usage**: WSGI server running the Django app in the `api` container.
