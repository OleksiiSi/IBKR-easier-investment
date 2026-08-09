# AI-DLC State Tracking

## Project Information
- **Project Name**: IMT (IBKR Management Tool)
- **Project Type**: Brownfield
- **Start Date**: 2026-08-09T12:04:00+02:00
- **Current Stage**: INCEPTION - Reverse Engineering

## Workspace State
- **Existing Code**: Yes
- **Reverse Engineering Needed**: Yes (no prior artifacts)
- **Workspace Root**: D:\repos\IBKR-easier-investment

## Code Location Rules
- **Application Code**: Workspace root (NEVER in aidlc-docs/)
- **Documentation**: aidlc-docs/ only
- **Structure patterns**: See code-generation.md Critical Rules

## Extension Configuration
| Extension | Enabled | Decided At |
|---|---|---|
| Resiliency Baseline | No | Requirements Analysis 2026-08-09T16:20:00+02:00 — mismatch between cloud/multi-zone/team-oriented framework and solo-dev single-host deployment; would trigger 6 more mandatory cloud-DR-oriented questions. 3 useful ideas backlogged instead (see Backlog). |
| Security Baseline | Yes (blocking) | Requirements Analysis 2026-08-09T16:13:00+02:00 — ~1/3 of rules directly relevant (input validation, dependency scanning, safe error handling, no-secrets logging); rest expected N/A (no cloud IaC, no app-level user accounts). |
| Property-Based Testing | Yes (full enforcement, all 10 rules) | Requirements Analysis 2026-08-09T16:47:00+02:00 — strong fits: B2 invariants, B5 stateful retry engine, DRF round-trips, SyncView idempotency. Framework: Hypothesis. |

## Stage Progress

### 🔵 INCEPTION PHASE
- [x] Workspace Detection
- [x] Reverse Engineering (approved 2026-08-09T15:13:00+02:00)
- [x] Requirements Analysis (approved 2026-08-09T16:58:00+02:00)
- [x] User Stories (SKIPPED — user confirmed, backend-only Stage 1; revisit at Stage 2)
- [x] Workflow Planning (approved 2026-08-09T17:29:00+02:00)
- [x] Application Design (approved 2026-08-09T23:36:00+02:00)
- [ ] Units Generation — EXECUTE, in progress
- [ ] User Stories
- [ ] Workflow Planning
- [ ] Application Design
- [ ] Units Generation

### 🟢 CONSTRUCTION PHASE
- [ ] Per-unit stages (not started)
- [ ] Build and Test

### 🟡 OPERATIONS PHASE
- [ ] Operations - PLACEHOLDER

## Backlog — Deferred Topics
Topics raised during Inception that belong to a later stage than the one in progress. Revisit each at its target stage — do not lose them to conversation history.

| Topic | Target Stage | Notes |
|---|---|---|
| AD-001: Service layer pattern (`services.py` per Django app, decouple business logic from views) | Application Design (`services.md`) | Decided in principle 2026-08-09; formal recording deferred until Application Design executes. |
| B1.5 unit: refactor `portfolio/views.py` (CalculateView math, IBKR sync) into `portfolio/services.py`; sequence before B2; update B2 to target `services.py` from the start | Units Generation (`unit-of-work.md`, `unit-of-work-dependency.md`) | Depends on AD-001. Must land in the unit sequence before B2. |
| Full DRF adoption: migrate all views (`CalculateView`, `SyncView`, `PortfolioView`, `CashBalancesView`, `AuthStatusView`, `RatesView`) to DRF serializers + `drf-spectacular` for Swagger UI/OpenAPI schema | Application Design (`services.md` / `component-dependency.md`, alongside AD-001) | Decided (not just "how" anymore) in Requirements Analysis Question 4: full adoption chosen. Touches the same views as AD-001/B1.5 — must be sequenced together with B1.5 in Units Generation, not as a separate later unit, since both are pre-B2 groundwork on the same files. |
| Explicit timeouts + circuit-breaking on external calls (IBKR gateway) | NFR Requirements/Design, likely relevant at B1.5 (touches `ibkr/client.py`) and especially B5 (async retry engine) | Surfaced during Resiliency extension discussion (RESILIENCY-10). Partially already true (`_request()` has `timeout=5`); formalizing circuit-breaking is net-new. |
| `/health` endpoint (checks DB + IBKR gateway connectivity) | NFR Requirements/Design, candidate for B1.5 or its own small unit | Surfaced during Resiliency extension discussion (RESILIENCY-06). Cheap, currently doesn't exist. |
| Automated Postgres backups for the `db-data` volume | NFR Requirements/Design or Infrastructure Design, not yet assigned to a specific unit | Surfaced during Resiliency extension discussion (RESILIENCY-12). **No backup mechanism exists today** for the real trading data — flagged as the most important of the 3 resiliency ideas. |

## Current Status
- **Lifecycle Phase**: INCEPTION
- **Current Stage**: Units Generation (starting)
- **Next Stage**: CONSTRUCTION phase (per-unit loop), pending final user approval of the whole Inception plan
- **Status**: Application Design approved (AD-001, full DRF/APIView adoption with ModelViewSet deferred to B5/B6, services/ package-per-app structure with no size-based exceptions, class-vs-function rule, documented-dependency-only service-to-service calls, strict serializer/service separation, new `common` app). `docs/roadmap.md` deletion still deferred until Units Generation captures the full B2-B7 cluster detail. Do not begin Construction until user explicitly approves the full aidlc-docs/ plan (per user instruction).
