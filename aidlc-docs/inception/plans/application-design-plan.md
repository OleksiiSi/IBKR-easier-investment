# Application Design Plan

## Context

Two decisions were already made in principle during Requirements Analysis and backlogged here (`aidlc-state.md`):
- **AD-001**: Service layer pattern — `services.py` per Django app, decoupling business logic from views.
- **DRF adoption**: Full migration to Django REST Framework + `drf-spectacular` for Swagger UI/OpenAPI, every existing view migrated to serializers.

This plan resolves the remaining design questions those two decisions raise, then generates the mandatory Application Design artifacts.

## Plan Steps

- [x] Step 1: Resolve open design questions (Q1-Q4 below) via interactive Q&A
- [x] Step 2: Generate `aidlc-docs/inception/application-design/components.md`
- [x] Step 3: Generate `aidlc-docs/inception/application-design/component-methods.md`
- [x] Step 4: Generate `aidlc-docs/inception/application-design/services.md` (AD-001 lives here)
- [x] Step 5: Generate `aidlc-docs/inception/application-design/component-dependency.md`
- [x] Step 6: Generate `aidlc-docs/inception/application-design/application-design.md` (consolidated)
- [ ] Step 7: Present completion message, wait for approval

## Questions

### Q1: Shared/common package for cross-cutting DRF conventions
Should there be a shared Django app (e.g. `core`) for cross-cutting concerns — base serializer classes, a standard response envelope, `drf-spectacular` schema configuration — or should conventions stay duplicated per-app, consistent with the existing precedent (no shared package exists today; `portfolio` imports directly from `ibkr` instead)?

A) New shared app (e.g. `core`) for base serializer/response conventions

B) No shared app — duplicate/repeat conventions per app, consistent with the existing pattern

X) Other (please describe after [Answer]: tag below)

[Answer]: A — new shared app, named **`common`** (not `core`; `core` implies central domain/business logic which this app won't hold, `common` is the standard Django convention for shared non-domain utility code). Holds base serializer classes, response envelope, and `drf-spectacular` schema config.

### Q2: Should the flat-orchestration convention extend to services calling services?
Views today call each helper directly, flat, no helper-calls-helper chaining (e.g. `SyncView.post()`). Once business logic moves to `services.py`, should that same flat-orchestration rule apply to services too (a service function never calls another service function — composition happens in the caller), or can services call other services?

A) Extend flat orchestration to `services.py` too — every entry point (view, Celery task, management command) calls service functions directly; composing multiple operations happens in the caller, not via services calling services

B) Allow services to call other services within the same app, but not across apps

C) Allow services to freely call other services, including across apps

X) Other (please describe after [Answer]: tag below)

[Answer]: Superseded by a broader, more precise conclusion, reached via external consultation (Claude web) plus review against the roadmap's own stated design:

- **File structure**: One `.py` file per service (one per business capability, generally matching B1-B7 cluster boundaries), living in a `services/` package per app rather than a single `services.py`. Cross-app shared code (base conventions, not business logic) goes in the `common` app from Q1. Caveat: B3 (Settings) may be trivial enough (near-singleton CRUD) to not need a dedicated service file at all — reassess when B3's turn comes rather than mandating one now.
- **Class vs. plain functions**: A class is justified only by **genuine state held across multiple calls** (e.g. a circuit-breaker's failure-count/open-half-open-closed state for IBKR gateway calls — the clearest real candidate in the roadmap, likely living in `ibkr`'s client layer or `common`). "Swappable implementations for tests" was considered and **rejected** as a trigger — `pytest` monkeypatch/mock injection swaps a plain function or a passed-in argument exactly as easily as a class instance, so it doesn't actually predict anything. Complexity/multi-step orchestration alone (e.g. B5's retry state machine) does **not** justify a class either — a transition table or `match` statement does the same job as class methods, since each Celery task invocation is itself stateless (state lives in `Order`/`OrderEvent` DB rows, not in memory).
- **Service-to-service calls**: allowed, but only for **documented, intentional architectural dependencies** — not arbitrary/hidden composition. Concrete driver: the roadmap explicitly states B6 (rebalancing) "executes the resulting buy orders through B5's engine rather than duplicating submission/retry logic" — a real, named cross-service dependency that a strict "services never call services" rule (original option A) would break, forcing whatever calls B6 to manually glue B5+B6 together instead. This is closest to option C, narrowed: cross-service calls are fine when the dependency is a named part of the design (like B6→B5), not casual convenience calls invented ad hoc during implementation.

### Q3: Where do DRF serializers sit relative to services?
Should serializers strictly validate input / format output (services stay pure Python, never import DRF), or can serializers call services directly from `.create()`/`.update()`/custom `.save()` methods — the common DRF `ModelSerializer` idiom?

A) Strict separation — serializers only validate/format; views call services with plain arguments and pass results to serializers for response formatting; `services.py` never imports DRF

B) Serializers may call services directly in `.create()`/`.update()`/`.save()`, standard DRF `ModelSerializer` style

X) Other (please describe after [Answer]: tag below)

[Answer]: A — strict separation. Serializer validates input -> the view (an `APIView`, not `ViewSet`) calls the service with plain arguments -> the service's result gets passed to a serializer for response formatting. `services.py` never imports DRF, so it stays callable from Celery tasks/management commands without dragging DRF along — consistent with AD-001's reuse rationale.

**Related, resolved alongside this question**: views migrate from Django's `View` to DRF's `APIView` (not `ViewSet`/`ModelViewSet`) for all current and near-future bespoke-action endpoints (auth status, rates, calculate, sync, portfolio/cash-balances reads, B2's allocation, B3's settings, B4's order preview) — these aren't standard collection CRUD. `ModelViewSet` + routers is deferred as a per-unit decision for B5's `Order` and B6's `RebalanceRun` specifically, both of which have genuine list/retrieve/history semantics per the roadmap (`GET /api/orders/{id}` + status timeline, UC-16 history) — decide when those units start, not now. DRF's `authentication_classes`/`permission_classes` are N/A — IMT has no user accounts of its own; all auth is delegated to the IBKR gateway (same reason SECURITY-08 came back N/A in Requirements Analysis).

### Q4: Sync orchestration granularity in the new services.py
`SyncView` today has 5 `@staticmethod` helpers (`_ensure_authenticated`, `_fetch_accounts`, `_upsert_account`, `_sync_instruments_and_positions`, `_sync_cash_balances`) called flat from `post()`. AD-001's stated rationale is reuse across entry points (views, future Celery tasks, the `tickle` command). If the view keeps doing the orchestration and only delegates individual steps to `services.py`, a Celery task would have to reimplement that same orchestration order — undermining the reuse goal. Should the whole orchestration move into one service function instead?

A) **Recommended** — Collapse into one `sync_portfolio(account_id)` service function that itself performs the full orchestration internally; the view (and later, any Celery task) just calls that single function. This is what actually satisfies AD-001's stated reuse rationale.

B) Keep the same granularity as today — 5 separate top-level functions in `services.py`, with the *view* still doing the orchestration by calling each one in sequence

X) Other (please describe after [Answer]: tag below)

[Answer]: A, applying the Q2 file/class conclusions directly — sync gets its own module, `portfolio/services/sync.py` (per Q2's "one file per service"). No class wrapper (SyncView's helpers have no cross-call state — each already takes `client`/`account_id` as an explicit argument — so per Q2's refined class trigger, statelessness rules out a class). Structure: one public orchestrator function (e.g. `sync_portfolio(account_id)`) performing the full orchestration internally, calling private module-level helper functions (`_ensure_authenticated`, `_fetch_accounts`, `_upsert_account`, `_sync_instruments_and_positions`, `_sync_cash_balances` — same granularity/names as today's staticmethods, just module-private functions instead of class methods). The `APIView`'s `post()` (and later, any Celery task or the `tickle` command) calls only `sync_portfolio(account_id)` — satisfying AD-001's reuse rationale, since no caller needs to reimplement the orchestration order.
