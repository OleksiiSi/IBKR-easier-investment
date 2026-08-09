# Business Overview

## Business Context Diagram

```mermaid
flowchart LR
    Owner["Account Owner (sole user)"]
    IMT["IMT (IBKR Management Tool)"]
    IBKR["Interactive Brokers<br/>Client Portal Gateway"]

    Owner -->|"logs in, requests allocation calc"| IMT
    IMT -->|"REST calls (auth, rates, portfolio, ledger)"| IBKR
    IBKR -->|"account/position/cash data"| IMT
    IMT -->|"allocation results, portfolio view"| Owner
```

## Business Description

- **Business Description**: IMT is a personal investment-management tool that sits in front of an Interactive Brokers (IBKR) account. It authenticates against IBKR's Client Portal Gateway, pulls the owner's real portfolio (positions, cash balances) and market data (FX rates, later: bid/ask/mid prices), and helps the owner decide how to allocate new money across their holdings, preview and place orders, and rebalance — replacing what used to be a manual, spreadsheet-driven process.
- **Business Transactions**:
  - **Sync portfolio from IBKR** — pull current positions and cash balances from the live IBKR account and persist them locally (implemented — `POST /api/portfolio/sync`).
  - **View persisted portfolio / cash balances** — read the last-synced snapshot without hitting IBKR again (implemented — `GET /api/portfolio`, `GET /api/portfolio/cash-balances`).
  - **Calculate allocation** — split a lump sum of money across a portfolio by percentage and currency (implemented, but only against a hardcoded 3-ETF stub, not the real synced portfolio — `POST /api/portfolio/calculate`).
  - **Fetch live FX rates** — pull PLN→EUR / PLN→USD rates from IBKR to prefill the calculator (implemented — `GET /api/ibkr/rates`).
  - **Check IBKR auth status / log in** — the owner must authenticate against the gateway (via a popup) before any portfolio/rates call succeeds (implemented — `GET /api/ibkr/auth/status`, popup-based login in `ui/index.html`).
  - **Preview and confirm an order** — not yet built (UC-03/04/13).
  - **Place and track an order (async, with retry)** — not yet built (UC-14/15/16/17).
  - **Rebalance a portfolio** — not yet built (UC-10/18).
  - **Configure global settings** (price type, retry count, source currency, etc.) — not yet built (UC-05).
- **Business Dictionary**:
  - **Gateway**: IBKR's Client Portal Gateway, a vendored local service (`services/ibkr-gateway/`) that brokers all real IBKR API calls; requires an interactive login and periodic keep-alive ("tickle") or the session expires.
  - **Sync**: pulling live data from the gateway and upserting it into Postgres, as opposed to reading the already-persisted copy.
  - **Position**: a holding of one `Instrument` in one `IBKRAccount`, with quantity and market value.
  - **Allocation**: the target percentage of new money assigned to a given instrument.
  - **conid**: IBKR's stable numeric contract identifier for an instrument — the key that later features (price snapshots, order submission) will be keyed on.

## Component Level Business Descriptions

### `api/ibkr` (Django app)
- **Purpose**: Owns the relationship with the IBKR gateway itself — authentication status, FX rates, keep-alive, and the account/positions/ledger client calls used by `portfolio`.
- **Responsibilities**: `IBKRAPIClient` (the only code path that talks HTTP to the gateway), auth-status/rates endpoints, the `IBKRAccount` identity model, the `tickle` background command.

### `api/portfolio` (Django app)
- **Purpose**: Owns the owner's investable universe — instruments, positions, cash, and (today) the allocation calculator.
- **Responsibilities**: `Instrument`/`Position`/`CashBalance` models, `POST /sync` orchestration (calls `ibkr` client, persists results), read endpoints over the persisted data, and the legacy hardcoded-stub `CalculateView`.

### `ui/index.html`
- **Purpose**: The only user-facing surface today — a single static page with an IBKR login/status bar and the allocation calculator form.
- **Responsibilities**: Popup-based IBKR login + status polling, manual/IBKR-sourced FX rate entry, allocation calculation display. Explicitly slated for a full redesign in Stage 2; not touched during Stage 1 backend work.

### `services/ibkr-gateway`
- **Purpose**: Vendored IBKR Client Portal Gateway binary/config, run as its own container — the actual bridge to Interactive Brokers' servers.
- **Responsibilities**: TLS-terminated login page, session management, proxies all `/v1/api/*` calls IMT's backend makes to real IBKR endpoints.
