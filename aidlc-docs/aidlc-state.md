# AI-DLC State Tracking

## Project Information
- **Project Name**: IMT (IBKR Management Tool)
- **Project Type**: Brownfield
- **Start Date**: 2026-08-09T12:04:00+02:00
- **Current Stage**: CONSTRUCTION - Per-Unit Loop (B1.5). See "Current Status" below for full detail.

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
- [x] Units Generation (approved 2026-08-09T23:47:00+02:00) — **INCEPTION COMPLETE**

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
- **Lifecycle Phase**: CONSTRUCTION
- **Current Stage**: Per-Unit Loop starting for **B1.5**
- **Status**: INCEPTION approved in full (Workspace Detection, Reverse Engineering, Requirements Analysis, User Stories [skipped], Workflow Planning, Application Design, Units Generation). `docs/roadmap.md` deleted 2026-08-09T23:47:00+02:00 (condition met, user confirmed) — `aidlc-docs/` is now the single source of truth. User explicitly approved proceeding to Construction.

## Per-Unit Loop — B1.5
- [x] Functional Design — SKIPPED (user confirmed 2026-08-10T00:00:00+02:00). No new data models/business logic; Application Design's component-methods.md already fully specifies signatures/orchestration/file layout.
- [x] NFR Requirements — approved 2026-08-10T10:26:00+02:00. Vulnerability scanning: pip-audit (CI, blocking) + Dependabot. Circuit breaker deferred to B5; B1.5 keeps timeouts only.
- [x] NFR Design — approved 2026-08-10T10:51:00+02:00. CI: 3 parallel jobs (lint-and-typecheck, test, security-scan) in ci.yml; dependabot.yml separate, weekly. Branch protection: manual, instructions in logical-components.md.
- [x] Infrastructure Design — SKIPPED (user confirmed). No deployment-architecture/cloud-resource change.
- [ ] Code Generation — Part 2 in progress. Chunks 1-4/17 done (4 awaiting review): Foundation; DRF/settings wiring; sync_portfolio() extraction; sync_portfolio() tests (9 tests, ruff+mypy clean repo-wide, also fixed 3 pyproject.toml config bugs found via verification: EXE002 excluded, django-stubs section corrected, migrations excluded from lint). Branch: `cluster/b1.5-add-service-layer-and-migrate-to-drf`. Plan: `aidlc-docs/construction/plans/B1.5-code-generation-plan.md`.
