# Component Methods

High-level method signatures only — detailed business rules are defined later, per-unit, in Functional Design (Construction phase). This covers what's concretely known now (B1.5's scope); B2-B7's own methods get defined at their own Functional Design stage.

## `portfolio/services/sync.py` (new — B1.5)

- `sync_portfolio() -> None` — public orchestrator, **no `account_id` parameter** (corrected during Code Generation — the original design doc's signature didn't match actual `SyncView` behavior, which syncs every account the gateway session can see, not one specified account; changing to a single-account signature would have been an unrequested behavior change). Performs the full sync: auth check, fetch accounts, then per account fetch positions/ledger via `IBKRAPIClient`, upsert `Instrument`/`Position`/`CashBalance`. Raises `SyncError` on failure — redesigned to carry `(message, status)` instead of a pre-built `JsonResponse` (the original shape was itself a layering violation of AD-001, embedding an HTTP response type in what must be a non-HTTP-callable service).
- `_ensure_authenticated(client: IBKRAPIClient) -> None` — private helper (module-level, not a class method — no cross-call state).
- `_fetch_accounts(client: IBKRAPIClient) -> list[dict[str, Any]]` — private helper.
- `_upsert_account(account_id: str) -> IBKRAccount` — private helper.
- `_sync_instruments_and_positions(client: IBKRAPIClient, account: IBKRAccount) -> None` — private helper.
- `_sync_cash_balances(client: IBKRAPIClient, account: IBKRAccount) -> None` — private helper. Continues excluding the `BASE` ledger key (FR-2, empirically confirmed).

Same names and granularity as today's `SyncView` staticmethods — only the orchestration entry point changes (one function instead of the view doing it), per Application Design Q4.

## `portfolio/views.py` (migrated to `APIView`)

- `CalculateView.post(request) -> Response` — parses/validates via a serializer, still reads from the legacy `PORTFOLIO` stub (unchanged until B2).
- `SyncView.post(request) -> Response` — calls `sync_portfolio()`, returns `{"status": "ok"}` via a serializer or a plain `Response` (no meaningful body to serialize beyond status).
- `PortfolioView.get(request) -> Response` — calls `Position.objects.select_related(...)`, serializes via `PositionSerializer(many=True)`.
- `CashBalancesView.get(request) -> Response` — same pattern, `CashBalanceSerializer(many=True)`.

## `portfolio/serializers.py` (new)

- `PositionSerializer` — output only, fields matching the current `PortfolioView` response shape (`account_id`, `ticker`, `name`, `currency`, `exchange`, `instrument_type`, `quantity`, `market_value`, `fetched_at`).
- `CashBalanceSerializer` — output only, matching `CashBalancesView`'s current shape.
- `CalculateRequestSerializer` — input validation for `total_pln`/`eur_rate`/`usd_rate` (replaces `CalculateView`'s current manual type-casting/positivity checks).
- `CalculateResponseSerializer` (or nested serializers for `results`/`native_totals`) — output formatting for the calculation result.

Per Application Design Q3: none of these call into `portfolio/services/` — the view calls the service directly and passes plain results to the serializer.

## `ibkr/views.py` (migrated to `APIView`)

- `AuthStatusView.get(request) -> Response` — unchanged behavior, passthrough to `IBKRAPIClient.auth_status()`.
- `RatesView.get(request) -> Response` — unchanged behavior; response now goes through `RatesSerializer` instead of a raw dict. **Correction**: this does not fix the known `ui/index.html` shape mismatch (`api-documentation.md`) — `RatesSerializer` is expected to keep the same `{"EUR": float, "USD": float}` shape (matching the current exception-based error-handling convention), not the old `{status, result, error_message}` envelope the frontend still checks for. That bug remains open, unaffected by this migration, and out of scope until Stage 2 since `ui/index.html` is frozen until then.

## `ibkr/serializers.py` (new)

- `RatesSerializer` — output only, `{"EUR": float, "USD": float}`.

## `common` (new app)

No concrete methods specified yet — see `components.md`'s note. First concrete class gets added when B1.5 identifies an actual duplication to remove (e.g. a shared error-response shape), not speculatively now.
