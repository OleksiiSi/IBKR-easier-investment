# Application Design (Consolidated)

Consolidates `components.md`, `component-methods.md`, `services.md`, and `component-dependency.md`. See those files for full detail — this is the summary.

## What Was Decided

Two decisions carried in from Requirements Analysis got formalized here, plus four design questions resolved through discussion:

1. **AD-001 — Service layer pattern**: business logic moves out of views into a service layer, decoupling it from HTTP concerns so it's reusable from views, future Celery tasks (B5), and the `tickle` command. (`services.md`)
2. **Full DRF adoption**: every view migrates to `APIView` (not `ModelViewSet` — none of the current/near-future endpoints are standard collection CRUD), serializers handle validation/formatting, `drf-spectacular` generates the OpenAPI schema for Swagger UI. `ModelViewSet` + routers deferred as a per-unit decision for B5's `Order` and B6's `RebalanceRun` specifically. (`components.md`)
3. **Service file structure**: one file per service in a `services/` package per app (not a single `services.py`), matching B-cluster boundaries. No size threshold and no catch-all module for trivial clusters — every cluster (including a small one like B3) gets its own file regardless of size; a "small_services.py" grab-bag was considered and rejected. (`services.md`)
4. **Class vs. function**: plain functions by default; a class only for genuine cross-call state (e.g. a future IBKR circuit breaker) — not for grouping, not for testability, not for orchestration complexity alone. (`services.md`)
5. **Service-to-service calls**: allowed only for documented architectural dependencies (e.g. B6 reusing B5's execution engine per the roadmap), not ad hoc composition. (`services.md`)
6. **Serializer/service boundary**: strict separation — serializers never call services, services never import DRF. (`component-dependency.md`)
7. **New `common` app**: holds cross-cutting DRF conventions shared across apps, intentionally thin until a concrete need arises. (`components.md`)

## New Components

- `common` (new Django app) — cross-cutting API conventions.
- `portfolio/services/` (new package) — starting with `sync.py` (B1.5).
- `portfolio/serializers.py`, `ibkr/serializers.py` (new files).

## What This Unblocks

This design is what B1.5 (Units Generation, next) gets built against, and what B2 onward must target from the start per the original instruction. The concrete method signatures for B1.5 are in `component-methods.md`; B2-B7's own components/services get designed at their own Functional Design stage, per the roadmap's original "detail each cluster when its turn comes" approach — this pass deliberately did not speculate on B2-B7's internals beyond the structural conventions (file layout, class rule, serializer boundary) that apply to all of them.
