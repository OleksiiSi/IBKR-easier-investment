# Execution Plan

## Detailed Analysis Summary

### Transformation Scope (Brownfield)

- **Transformation Type**: Not an architectural transformation — deployment model stays the same (Django monolith behind nginx, docker-compose). It's a **multi-cluster internal-architecture transformation plus new infrastructure**: a service-layer refactor (AD-001), a full DRF/serializer migration across every endpoint (FR-3), and net-new testing/CI infrastructure (NFR-1..5), followed by 6 more roadmap-level backend clusters (B2-B7) and a later full frontend rebuild (Stage 2, out of scope for now).
- **Primary Changes**: Application Design will record AD-001 (service layer) and the DRF adoption decision. Units Generation will formalize B1 (done) → B1.5 (new) → B2-B7 as units of work with dependencies.
- **Related Components**: `api/portfolio`, `api/ibkr` (both touched by B1.5); new test suite + `.github/workflows/` (NFR-1..5); later, `config/celery.py` + `redis` service (B5, roadmap-level, not detailed yet).

### Change Impact Assessment

- **User-facing changes**: No — Stage 1 is backend/API-only; `ui/index.html` is untouched until Stage 2.
- **Structural changes**: Yes — service layer introduction, DRF serializer layer, later Celery/Redis (B5).
- **Data model changes**: Yes, across the roadmap — B1.5 itself adds no new models (pure refactor), but B2 (target-allocation model, deferred decision), B3 (Settings), B5 (Order, OrderEvent), B6 (RebalanceRun) all do.
- **API changes**: Yes, extensively — every existing endpoint gets a DRF migration + OpenAPI schema; each cluster B2-B7 adds new endpoints on top.
- **NFR impact**: Yes — testing, linting, type-checking, and CI adopted project-wide; Security Baseline enforced; Property-Based Testing enforced.

### Component Relationships (Brownfield)

- **Primary Components**: `api/portfolio`, `api/ibkr` — both get `services.py` + DRF serializers in B1.5.
- **Shared Components**: None currently exist; B1.5 doesn't introduce a shared/common package either (each app keeps its own `services.py`, matching the existing per-app pattern like `exceptions.py`).
- **Dependent Components**: B2-B6 all build on top of B1/B1.5's models and service layer; B7 is independent.
- **Supporting Components**: New — GitHub Actions CI, `pytest`/`ruff`/`mypy` config, Hypothesis test infra.

### Risk Assessment

- **Risk Level**: **Medium** overall for the full B1.5-B7 roadmap — real financial data via a live brokerage integration, and B5's async retry/state-machine logic is genuinely easy to get subtly wrong. **Low** for the immediate next steps (Application Design, Units Generation) — these are planning artifacts, easily revised, no code changes yet.
- **Rollback Complexity**: Low per-cluster (feature-branch + PR model per NFR-5 means each cluster is independently revertable before merge to `dev`); moderate for the `dev → master` release PR if multiple clusters have accumulated.
- **Testing Complexity**: Moderate — B1.5's backfill test suite (NFR-1) is new work on already-shipped code; B5's stateful PBT (NFR-8, PBT-06) is the most complex single testing task in the roadmap.

## Workflow Visualization

```mermaid
flowchart TD
    Start(["User Request"])

    subgraph INCEPTION["INCEPTION PHASE"]
        WD["Workspace Detection<br/>COMPLETED"]
        RE["Reverse Engineering<br/>COMPLETED"]
        RA["Requirements Analysis<br/>COMPLETED"]
        US["User Stories<br/>SKIPPED"]
        WP["Workflow Planning<br/>IN PROGRESS"]
        AD["Application Design<br/>EXECUTE"]
        UG["Units Generation<br/>EXECUTE"]
    end

    subgraph CONSTRUCTION["CONSTRUCTION PHASE"]
        FD["Functional Design<br/>PER-UNIT, TBD"]
        NFRA["NFR Requirements<br/>PER-UNIT, TBD"]
        NFRD["NFR Design<br/>PER-UNIT, TBD"]
        ID["Infrastructure Design<br/>PER-UNIT, TBD"]
        CG["Code Generation<br/>ALWAYS"]
        BT["Build and Test<br/>ALWAYS"]
    end

    subgraph OPERATIONS["OPERATIONS PHASE"]
        OPS["Operations<br/>PLACEHOLDER"]
    end

    Start --> WD
    WD --> RE
    RE --> RA
    RA --> US
    US --> WP
    WP --> AD
    AD --> UG
    UG --> FD
    FD --> NFRA
    NFRA --> NFRD
    NFRD --> ID
    ID --> CG
    CG --> BT
    BT -.-> OPS
    BT --> End(["Not started - awaiting Inception approval"])

    style WD fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style RE fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style RA fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style WP fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style CG fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style BT fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style US fill:#BDBDBD,stroke:#424242,stroke-width:2px,stroke-dasharray: 5 5,color:#000
    style AD fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray: 5 5,color:#000
    style UG fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray: 5 5,color:#000
    style FD fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray: 5 5,color:#000
    style NFRA fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray: 5 5,color:#000
    style NFRD fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray: 5 5,color:#000
    style ID fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray: 5 5,color:#000
    style INCEPTION fill:#BBDEFB,stroke:#1565C0,stroke-width:3px,color:#000
    style CONSTRUCTION fill:#C8E6C9,stroke:#2E7D32,stroke-width:3px,color:#000
    style OPERATIONS fill:#FFF59D,stroke:#F57F17,stroke-width:3px,color:#000
    style Start fill:#CE93D8,stroke:#6A1B9A,stroke-width:3px,color:#000
    style End fill:#CE93D8,stroke:#6A1B9A,stroke-width:3px,color:#000

    linkStyle default stroke:#333,stroke-width:2px
```

### Text Alternative

```
INCEPTION PHASE
- Workspace Detection: COMPLETED
- Reverse Engineering: COMPLETED
- Requirements Analysis: COMPLETED
- User Stories: SKIPPED (backend-only Stage 1; revisit at Stage 2)
- Workflow Planning: IN PROGRESS (this document)
- Application Design: EXECUTE (AD-001 service layer + DRF adoption)
- Units Generation: EXECUTE (B1 done, B1.5 new, B2-B7 roadmap-level)

CONSTRUCTION PHASE (not started; per-unit stages decided when each unit begins)
- Functional Design / NFR Requirements / NFR Design / Infrastructure Design: PER-UNIT, TBD
- Code Generation: ALWAYS (per unit)
- Build and Test: ALWAYS (after all units in scope complete)

OPERATIONS PHASE
- Operations: PLACEHOLDER
```

## Phases to Execute

### 🔵 INCEPTION PHASE
- [x] Workspace Detection (COMPLETED)
- [x] Reverse Engineering (COMPLETED)
- [x] Requirements Analysis (COMPLETED)
- [x] User Stories (SKIPPED)
  - **Rationale**: Stage 1 is backend/API-only, no user-facing changes; UC descriptions already carry acceptance-criteria detail. Revisit at Stage 2 (frontend rebuild).
- [x] Workflow Planning (this document)
- [ ] Application Design — **EXECUTE**
  - **Rationale**: AD-001 (service layer pattern) and full DRF/serializer adoption are exactly "service layer design" and "component dependency" concerns per `application-design.md`'s own definition. Both were decided in principle during Requirements Analysis but have no formal artifact yet.
- [ ] Units Generation — **EXECUTE**
  - **Rationale**: New data models (B2-B7), API changes (all clusters), complex business logic (B2 allocation math, B6 rebalancing), state management (B5's order state machine), and multiple-file changes (B1.5 spans both apps) all independently trigger this per `workflow-planning.md`'s Units Generation criteria. B1 (done), B1.5 (new), and B2-B7 (roadmap-level) need to be formally sequenced with dependencies — this is also where the full B2-B7 per-cluster scope content still living in `docs/roadmap.md` gets transcribed, satisfying the condition for that file's eventual deletion.

### 🟢 CONSTRUCTION PHASE
- [ ] Per-unit Functional Design / NFR Requirements / NFR Design / Infrastructure Design — **PER-UNIT, decided at each unit's start**
  - **Rationale**: These are evaluated per the Per-Unit Loop when each unit of work begins Construction, not globally now. Much of the NFR groundwork (testing, linting, CI, security, PBT) is already decided project-wide in `requirements.md` and will simply be applied at each unit's NFR stages, not re-litigated.
- [ ] Code Generation — EXECUTE (ALWAYS, per unit, when Construction starts)
- [ ] Build and Test — EXECUTE (ALWAYS, after all units in a given Construction pass complete)

### 🟡 OPERATIONS PHASE
- [ ] Operations — PLACEHOLDER

## Module Update Strategy (Brownfield)

- **Update Approach**: Sequential. B1.5 is a single coordinated unit (not split further) because AD-001 (services.py), FR-1 (live positions endpoint fix), FR-3 (DRF migration), and the NFR-1 test backfill all touch the same files (`portfolio/views.py`, `ibkr/client.py`, and their new `services.py`/serializer counterparts) — splitting them into separate units would mean repeatedly touching the same views for unrelated-looking reasons.
- **Critical Path**: B1.5 blocks B2 (B2's new logic must target `services.py` from the start, per the user's explicit instruction). B2 blocks B4 and B6. B4 blocks B5. B5 blocks B6 (shared execution engine). B7 is isolated — blocks nothing, sequenced last.
- **Coordination Points**: `services.py` pattern (shared convention across all future units), DRF serializer conventions (shared across all future endpoints), `conid` as the shared key between `Instrument` (B1) and future order/price-snapshot models (B4/B5).
- **Testing Checkpoints**: B1.5 is also where NFR-1's "backfill B1" test suite naturally lands (same files, same PR) — bundling avoids two separate touches of the same code for related reasons.
- **Rollback Strategy**: Per NFR-5's branching model — each cluster is its own feature branch + PR into `dev`, independently revertable before the `dev → master` release PR. No cluster is released to `master` until its own PR (and the cumulative `dev → master` release PR) passes full CI.

## Estimated Timeline

- **Total Phases Remaining in Inception**: 2 (Application Design, Units Generation)
- **Estimated Duration**: Both are planning/documentation artifacts (no code) — a single session each, assuming no major rework requested at their approval gates.

## Success Criteria

- **Primary Goal**: A complete, accurate `aidlc-docs/` capture of the full B1(done)-B7 roadmap plus the cross-cutting architecture/tooling decisions made during this Inception pass, ready for the user to review and approve before any Construction work begins.
- **Key Deliverables**: `application-design/` artifacts (components, methods, services, dependencies — including AD-001 and DRF adoption), `unit-of-work.md` + `unit-of-work-dependency.md` (B1.5, B2-B7 formally sequenced).
- **Quality Gates**: User approval at both the Application Design and Units Generation completion gates; `docs/roadmap.md` deletion only after Units Generation is confirmed accurate (per earlier agreement).
- **Integration Testing**: N/A at this stage — no code changes yet.
- **Operational Readiness**: N/A — Operations remains a placeholder; not relevant until Construction/deployment.
