# Services

## AD-001: Service Layer Pattern per Django App

**Decision**: IMT uses a service layer pattern instead of putting business logic in `views.py`.

**Rationale**: Decouple business logic from the request/response layer. Views stay thin — parse input, call a service, return a response. Business logic (calculations, IBKR sync, etc.) lives separately and independently of HTTP concerns.

**Consequence**: A new unit of work (B1.5) refactors the already-shipped `portfolio` app's business logic (`CalculateView`'s allocation math, `SyncView`'s IBKR sync orchestration) into the service layer described below, before B2 builds new logic on top of it. See `unit-of-work.md` (Units Generation) for sequencing.

## Service File Structure

Resolved in Application Design Q1/Q2, refined through external consultation and cross-checked against the roadmap's own B6→B5 dependency.

- **One `.py` file per service**, living in a `services/` package per app (`portfolio/services/`, and any future app that needs one) — not a single `services.py`. One file per business capability, generally matching B1-B7 roadmap cluster boundaries (e.g. `sync.py` for B1.5, `allocation.py` for B2).
- **Trivial services still get their own file — no size threshold, no catch-all module.** A candidate "small_services.py" grab-bag for trivial clusters (e.g. B3's Settings) was considered and rejected: "small" is a fuzzy, recurring judgment call (same failure mode already rejected once for the class-vs-function rule's "testability" trigger), it breaks the one-capability-one-file discoverability the whole convention exists for, and it bets on a cluster staying small — B3's reset-endpoint scope is still an open roadmap-deferred decision, so calling it "trivial" today isn't safe. A small *file* costs nothing; unlike an unnecessary class (constructor/`self` boilerplate, false statefulness signal), a small module is just a normal, unremarkable outcome. B3 gets `settings.py`, however small it turns out to be.
- **Cross-app shared conventions** (not business logic) go in the new `common` app, not in any single service file.

## Class vs. Plain Functions

**Default: plain functions.** A service becomes a class only when it holds **genuine state across multiple calls** — not for grouping, not for "testability" (rejected as a trigger — `pytest` monkeypatch/mock injection swaps a plain function or a passed argument exactly as easily as a class instance, so it isn't actually predictive), and not for orchestration complexity alone (a multi-step orchestration is still expressible as one function calling private helper functions — no class needed, verified against B5's retry state machine specifically: a transition table or `match` statement does the same job as class methods, since each Celery task invocation is itself stateless — state lives in DB rows, not in memory).

**Concrete example of a real class trigger**: an IBKR-call circuit breaker (from the Resiliency backlog) — tracking consecutive-failure count and open/half-open/closed state *does* need to persist across calls. That would be the clearest class candidate in the roadmap, likely living in `ibkr`'s client layer or `common`, not inside a B-cluster's own service file.

**B1.5 concretely**: `sync_portfolio()` and its helpers are stateless (each takes `client`/`account_id` as an explicit argument today, same as they will as module functions) — plain functions, no class, per this rule.

## Service-to-Service Calls

Allowed, but only for **documented, intentional architectural dependencies** — not arbitrary or hidden composition invented during implementation.

**Why not "never"**: the roadmap explicitly states B6 (rebalancing) "executes the resulting buy orders through B5's engine rather than duplicating submission/retry logic" — a named, intentional cross-service dependency. A strict "services never call services" rule would break this, forcing whatever calls B6's rebalance flow to manually glue B5 and B6's services together itself instead of B6 legitimately depending on B5.

**Why not "anything goes"**: this isn't a general license for services to import each other freely — each cross-service call should be a documented part of a unit's design (like B6→B5), decided at that unit's Functional Design stage, not an ad hoc convenience import.

## Entry-Point Reuse (the actual point of AD-001)

Every service function must be callable identically from any entry point — an `APIView`, a future Celery task (B5), or the existing `tickle` management command — without that entry point reimplementing orchestration logic. This is why B1.5's `sync_portfolio(account_id)` collapses `SyncView`'s current 5-step orchestration into one function (Application Design Q4) rather than leaving the orchestration in the view and only extracting individual steps — the latter would mean a future Celery task has to reimplement the step order itself, defeating AD-001's purpose.

## DRF Boundary

`services.py` (and every module in a `services/` package) **never imports DRF**. Serializers validate input and format output only; they never call services directly (Application Design Q3 — rejected the `ModelSerializer.create()`-calls-service idiom specifically to keep services reusable outside any DRF context).
