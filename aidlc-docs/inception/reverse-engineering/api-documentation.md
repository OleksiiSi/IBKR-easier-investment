# API Documentation

All endpoints are JSON over HTTP, mounted under `/api/` by `api/config/urls.py`. None require authentication of their own (the app itself has no user accounts — "auth" always means IBKR gateway auth).

## REST APIs

### Auth status
- **Method**: GET
- **Path**: `/api/ibkr/auth/status`
- **Purpose**: Passthrough to the gateway's own auth-status check; drives the UI's login bar.
- **Response**: Gateway's raw JSON on success, e.g. `{"authenticated": true, ...}`. On gateway error, `IBKRAPIClient.auth_status()` itself catches `IBKRGatewayError` and returns `{"authenticated": false, "error": "<message>"}` (this view never raises).

### FX rates
- **Method**: GET
- **Path**: `/api/ibkr/rates`
- **Purpose**: Fetch live PLN→EUR / PLN→USD rates from IBKR.
- **Response (success)**: `{"EUR": <float>, "USD": <float>}` — a flat dict, **not** wrapped in `{"status","result",...}`.
- **Response (failure)**: `{"error": "Could not fetch rates from IBKR gateway"}`, HTTP 502.
- **⚠️ Known frontend/backend mismatch**: `ui/index.html`'s `loadRatesFromIbkr()` checks `s.status === 'ok' && s.result`, which no longer exists in the response shape above (this endpoint used to return that shape before the exception-handling refactor in commit `3052df4`). Today the "Load rates from IBKR" button always falls into its error branch, even on a successful fetch, and reports "unknown error" instead of populating the rate fields. Not yet fixed — flagged here as a pre-existing bug for Stage 2 (or an earlier ad-hoc fix) to address, out of scope for this Inception pass.

### Calculate allocation (legacy stub)
- **Method**: POST
- **Path**: `/api/portfolio/calculate`
- **Purpose**: Splits `total_pln` across the hardcoded `PORTFOLIO` stub (3 ETFs) by allocation %, converting to native currency via caller-supplied rates. Superseded by B2 once real positions/target-allocation exist.
- **Request**: `{"total_pln": number, "eur_rate": number, "usd_rate": number}` (all must be positive).
- **Response (success)**: `{"total_pln": ..., "results": [{name, ticker, currency, allocation, pln_allocated, native_amount, rate}, ...], "native_totals": {"EUR": ..., "USD": ...}}`
- **Response (failure)**: `{"error": "<message>"}`, HTTP 400.

### Sync portfolio from IBKR
- **Method**: POST
- **Path**: `/api/portfolio/sync`
- **Purpose**: The "button" behind UC-06. Checks gateway auth, fetches accounts/positions/ledger, upserts `IBKRAccount`/`Instrument`/`Position`/`CashBalance`. (Roadmap originally called this `POST /api/portfolio/fetch`; the shipped name is `sync`.)
- **Request**: none (no body).
- **Response (success)**: `{"status": "ok"}`
- **Response (failure)**:
  - `{"error": "Not authenticated with IBKR gateway"}`, HTTP 401 — gateway session not logged in.
  - `{"error": "Could not sync with IBKR gateway"}`, HTTP 502 — any `IBKRGatewayError` during accounts/positions/ledger fetch (specific exception detail is logged server-side only, per the app's error-sanitization convention).

### Get persisted portfolio
- **Method**: GET
- **Path**: `/api/portfolio` (registered as the empty-string route in `portfolio/urls.py`)
- **Purpose**: Read the last-synced positions from Postgres — no live IBKR call. This is what makes UC-09 real. (Roadmap originally called this the same path but did not anticipate the empty-path routing convention.)
- **Response**: `{"positions": [{account_id, ticker, name, currency, exchange, instrument_type, quantity, market_value, fetched_at}, ...]}`

### Get persisted cash balances
- **Method**: GET
- **Path**: `/api/portfolio/cash-balances`
- **Purpose**: Read the last-synced cash balances from Postgres — serves UC-19. (Roadmap originally called this `GET /api/portfolio/cash`; the shipped name is `cash-balances`.)
- **Response**: `{"cash_balances": [{account_id, currency, amount, fetched_at}, ...]}`

## Internal APIs

### `IBKRAPIClient` (`api/ibkr/client.py`)
- **Methods**:
  - `auth_status() -> dict[str, Any]` — never raises; catches its own `IBKRGatewayError` and returns a fallback dict.
  - `fetch_rates() -> dict[str, float]` — raises `IBKRGatewayError`.
  - `fetch_portfolio_accounts() -> list[dict[str, Any]]` — raises `IBKRGatewayError`. Per IBKR's own API contract, must be called at least once per session before other `/portfolio/*` endpoints work.
  - `fetch_positions(account_id: str) -> list[dict[str, Any]]` — raises `IBKRGatewayError`.
  - `fetch_ledger(account_id: str) -> dict[str, Any]` — raises `IBKRGatewayError`; returns per-currency dicts keyed by currency code plus a `"BASE"` entry (skipped by `SyncView`).
  - `tickle() -> None` — raises `IBKRGatewayError`.
- **Parameters/Return Types**: All gateway-facing methods share the `_request(method, path, **kwargs)` wrapper, which raises `IBKRGatewayError` uniformly on connection error, timeout, or any other exception (including non-2xx HTTP status).

## Data Models

### `IBKRAccount` (`api/ibkr/models.py`)
- **Fields**: `id` (SmallAutoField, PK), `account_id` (CharField(32), unique).
- **Relationships**: Referenced by `portfolio.Position.account` and `portfolio.CashBalance.account` (both `on_delete=CASCADE`).
- **Validation**: `account_id` uniqueness enforced at the DB level.

### `Instrument` (`api/portfolio/models.py`)
- **Fields**: `id` (SmallAutoField, PK), `conid` (BigIntegerField, unique — IBKR's stable contract id), `ticker`, `name`, `currency` (3 chars), `exchange` (blank-ok), `instrument_type` (e.g. IBKR's `assetClass`, satisfies UC-08's "not ETF-only" requirement since it's a free-text field, not an enum locked to ETFs).
- **Relationships**: Referenced by `Position.instrument` (`on_delete=PROTECT` — an instrument can't be deleted while a position references it).

### `Position` (`api/portfolio/models.py`)
- **Fields**: `id`, `account` (FK), `instrument` (FK), `quantity` (Decimal, 20/6), `market_value` (Decimal, 20/2, in instrument currency), `fetched_at` (auto_now).
- **Relationships**: `unique_together = ("account", "instrument")` — one row per account/instrument pair, upserted on every sync.

### `CashBalance` (`api/portfolio/models.py`)
- **Fields**: `id`, `account` (FK), `currency` (3 chars), `amount` (Decimal, 20/2), `fetched_at` (auto_now).
- **Relationships**: `unique_together = ("account", "currency")`.

**Note vs. original roadmap sketch**: the shipped models drop the roadmap's proposed `IBKRAccount.base_currency`, `IBKRAccount.created_at/updated_at`, and `Instrument.created_at/updated_at` fields, and use `SmallAutoField` PKs with `DEFAULT_AUTO_FIELD = "django.db.models.AutoField"` in settings (the default field applies to future new models, not retroactively to these). None of that affects any UC — noted here so B2+ doesn't assume fields that don't exist.
