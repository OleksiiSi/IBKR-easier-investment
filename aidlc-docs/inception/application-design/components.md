# Components

## `ibkr` (existing Django app)

- **Purpose**: Gateway integration — the only part of the system that talks to the IBKR Client Portal Gateway.
- **Responsibilities**: `IBKRAPIClient` (HTTP boundary), auth-status/rates read endpoints, `IBKRAccount` identity model, the `tickle` keep-alive command.
- **New in this design pass**: `ibkr/serializers.py` (DRF serializers for `RatesView`'s output and any future gateway-facing request/response shapes); existing views migrate from `View` to `APIView`.

## `portfolio` (existing Django app)

- **Purpose**: The owner's investable data and (today) the legacy allocation calculator.
- **Responsibilities**: `Instrument`/`Position`/`CashBalance` models, portfolio sync orchestration, read endpoints, `CalculateView`.
- **New in this design pass**:
  - `portfolio/services/` package (not a single `services.py`) — one module per business capability, per-service. First module: `sync.py`, covering B1.5's extraction of `SyncView`'s orchestration logic.
  - `portfolio/serializers.py` — DRF serializers for `Position`, `CashBalance`, and the calculate request/response shapes.
  - Existing views migrate from `View` to `APIView`.

## `common` (new Django app)

- **Purpose**: Shared, cross-cutting API conventions used by every app — not business logic, not a "shared services" dumping ground.
- **Responsibilities**: base serializer/response conventions and `drf-spectacular` schema configuration touchpoints, so `portfolio`, `ibkr`, and future apps (B3-B7) don't each reinvent them.
- **Initial content is intentionally thin**: no concrete classes are mandated yet beyond the app's existence — the first concrete need (e.g. a base error-response serializer) gets added when B1.5 actually needs it, not spec'd speculatively now.
- **Rationale**: resolved in Application Design Q1 — matches the existing precedent of no prior shared package, extended only because DRF adoption introduces real cross-app duplication risk (every app would otherwise redefine the same response/schema conventions).

## Design Note: Service File Structure (applies to all apps, current and future)

Resolved in Application Design Q2 (see `services.md` for full rationale):
- One `.py` file per service, in a `services/` package per app — not a single `services.py`.
- A service is a class only if it holds genuine state across calls (e.g. a future IBKR-call circuit breaker). Stateless services (the common case) are plain module-level functions — one public orchestrator function plus private helper functions, regardless of how many steps the orchestration has.
- Services may call other services only for documented, intentional architectural dependencies (e.g. B6 reusing B5's execution engine, per the roadmap) — not ad hoc convenience calls invented during implementation.

## Design Note: View Layer (applies to all apps, current and future)

Resolved in Application Design Q3 discussion:
- All current and near-future endpoints (auth status, rates, calculate, sync, portfolio/cash-balances reads, B2 allocation, B3 settings, B4 order preview) use DRF's `APIView` — they're bespoke actions, not standard collection CRUD.
- `ModelViewSet` + routers is deferred as a per-unit decision, specifically for B5's `Order` and B6's `RebalanceRun` — both have genuine list/retrieve/history semantics per the roadmap. Decide at those units' own turn, not now.
- DRF `authentication_classes`/`permission_classes` are N/A project-wide — IMT has no user accounts of its own; all auth is delegated to the IBKR gateway.
