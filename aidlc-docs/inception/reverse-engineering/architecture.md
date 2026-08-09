# System Architecture

## System Overview

IMT is a small containerized monolith: a Django API (two apps: `ibkr`, `portfolio`) behind nginx, a Postgres database, and a vendored IBKR Client Portal Gateway container that brokers all real Interactive Brokers calls. A static single-page UI is served by nginx alongside the API. Everything runs via `docker-compose.yml` (+ a dev-only bind-mount override).

## Architecture Diagram

```mermaid
flowchart TD
    Browser["Browser<br/>(ui/index.html)"]
    Nginx["nginx<br/>:8080 app, :5000 gateway passthrough"]
    API["Django api<br/>(gunicorn, apps: ibkr + portfolio)"]
    Gateway["IBKR Client Portal Gateway<br/>(vendored container, :5000)"]
    DB[("Postgres 17<br/>imt_db")]
    Tickle["tickle management command<br/>(keep-alive loop)"]
    IBKR["Interactive Brokers<br/>(external)"]

    Browser -->|"HTTP :8080 (/ and /api/*)"| Nginx
    Browser -->|"popup login :5000"| Nginx
    Nginx -->|"proxy /api/*"| API
    Nginx -->|"proxy :5000"| Gateway
    API -->|"REST via IBKRAPIClient"| Gateway
    Tickle -->|"periodic tickle"| Gateway
    Gateway -->|"brokered session"| IBKR
    API -->|"Django ORM"| DB
```

## Component Descriptions

### `api/ibkr` (Django app)
- **Purpose**: Gateway integration layer.
- **Responsibilities**: `IBKRAPIClient` (single HTTP boundary to the gateway), auth-status/rates read endpoints, `IBKRAccount` identity model, `tickle` keep-alive command.
- **Dependencies**: `requests`, Django settings (`IBKR_GATEWAY_URL`, `TICKLE_INTERVAL_SECONDS`).
- **Type**: Application (Django app).

### `api/portfolio` (Django app)
- **Purpose**: Owner's investable data + allocation calculation.
- **Responsibilities**: `Instrument`/`Position`/`CashBalance` models, portfolio sync orchestration, read endpoints, legacy `CalculateView`.
- **Dependencies**: `ibkr` app (`IBKRAPIClient`, `IBKRAccount`, `IBKRGatewayError`).
- **Type**: Application (Django app).

### `api/config`
- **Purpose**: Django project wiring — settings, root URLconf, WSGI entrypoint.
- **Responsibilities**: `INSTALLED_APPS = [ibkr, portfolio]`, `ROOT_URLCONF` mounting `api/ibkr/` and `api/portfolio/` under `/api/`, `DATABASE_URL`-driven DB config, console logging (always on, independent of `DEBUG`).
- **Dependencies**: `dj_database_url`.
- **Type**: Application (config).

### `services/ibkr-gateway`
- **Purpose**: Vendored IBKR Client Portal Gateway.
- **Responsibilities**: Owns the actual IBKR login/session; every `/v1/api/*` path the app calls is this gateway's API surface, not IMT's own.
- **Dependencies**: None internal — external boundary to Interactive Brokers.
- **Type**: Infrastructure / vendored client.

### `ui/index.html`
- **Purpose**: Static single-page UI — IBKR login/status bar + allocation calculator.
- **Responsibilities**: Popup login + polling (`/api/ibkr/auth/status`), manual/IBKR-sourced rates, calculator form/results (`/api/portfolio/calculate`).
- **Dependencies**: `nginx` for serving and `/api/*` proxying.
- **Type**: Application (static frontend). Frozen as-is until Stage 2.

### `nginx`
- **Purpose**: Single entry point — serves the static UI, proxies `/api/*` to Django, and proxies port 5000 straight through to the gateway (for the login popup).
- **Type**: Infrastructure.

### `db` (Postgres 17)
- **Purpose**: Persistence for `ibkr`/`portfolio` app models.
- **Type**: Data store.

## Data Flow

### Portfolio sync (`POST /api/portfolio/sync`)

```mermaid
sequenceDiagram
    participant U as Browser
    participant N as nginx
    participant A as Django API (SyncView)
    participant G as IBKR Gateway
    participant D as Postgres

    U->>N: POST /api/portfolio/sync
    N->>A: proxy
    A->>G: GET iserver/auth/status
    G-->>A: authenticated true/false
    A->>G: GET portfolio/accounts
    G-->>A: accounts[]
    loop each account
        A->>D: upsert IBKRAccount
        A->>G: GET portfolio/{accountId}/positions/0
        G-->>A: positions[]
        A->>D: upsert Instrument, Position (per position)
        A->>G: GET portfolio/{accountId}/ledger
        G-->>A: ledger by currency
        A->>D: upsert CashBalance (per currency, skips "BASE")
    end
    A-->>N: 200 {status: ok}
    N-->>U: 200
```

### IBKR login (current, pre-B7 rework)

```mermaid
sequenceDiagram
    participant U as Browser
    participant N as nginx
    participant A as Django API (AuthStatusView)
    participant G as IBKR Gateway

    U->>U: window.open popup to :5000
    U->>N: GET /api/ibkr/auth/status (polled, 500ms while popup open)
    N->>A: proxy
    A->>G: GET iserver/auth/status
    G-->>A: authenticated true/false
    A-->>U: JSON
    U->>U: on authenticated=true, close popup, drop poll to 30s
```

## Integration Points

- **External APIs**: Interactive Brokers Client Portal Web API, brokered entirely through the vendored `services/ibkr-gateway` container — the Django app never talks to IBKR directly.
- **Databases**: Postgres 17 (`imt_db`), one schema for both `ibkr` and `portfolio` app tables.
- **Third-party Services**: None beyond IBKR itself.

## Infrastructure Components

- **Containers**: `ibkr-gateway`, `db` (Postgres 17-alpine), `api` (gunicorn on :8080), `nginx` (public :8080 + :5000).
- **Deployment Model**: `docker-compose.yml` for all four services; `docker-compose.override.yml` bind-mounts `./api:/app` for live-reload in dev only.
- **Networking**: Compose's default network; nginx is the only container exposing host ports (8080 app, 5000 gateway passthrough for the login popup).
