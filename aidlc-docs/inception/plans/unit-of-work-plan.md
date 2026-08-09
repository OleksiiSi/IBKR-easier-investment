# Unit of Work Plan

## Context

B1 is already complete. B1.5 (service layer + DRF migration + live-positions fix + test backfill) was already scoped as one coordinated unit in `execution-plan.md`'s Module Update Strategy. B2-B7 are roadmap-level, per the original instruction not to re-derive them — this stage transcribes their scope from `docs/roadmap.md` into the formal unit artifacts (satisfying the condition for that file's eventual deletion), it doesn't re-litigate their content.

## Plan Steps

- [x] Step 1: Resolve open question (Q1 below)
- [x] Step 2: Generate `aidlc-docs/inception/application-design/unit-of-work.md`
- [x] Step 3: Generate `aidlc-docs/inception/application-design/unit-of-work-dependency.md`
- [x] Step 4: Generate `aidlc-docs/inception/application-design/unit-of-work-story-map.md` (UC-mapped, since User Stories was skipped — see Category Evaluation)
- [x] Step 5: Validate all UCs (01-19) are assigned to a unit
- [ ] Step 6: Present completion message, wait for approval

## Category Evaluation (per units-generation.md, all categories considered)

- **Story Grouping**: N/A as "stories" — User Stories was skipped (backend-only Stage 1). Substituting UC-01..UC-19 (already the requirements.md granularity) as what gets mapped to units in `unit-of-work-story-map.md`. No question needed — this is a direct, non-ambiguous artifact-format substitution, not a design decision.
- **Dependencies**: Already resolved. `docs/roadmap.md`'s dependency logic (validated, not re-derived) plus `execution-plan.md`'s B1.5 insertion point (before B2) fully determine the sequence. No question needed.
- **Team Alignment**: N/A — solo developer, no team-boundary decisions apply.
- **Technical Considerations**: Already resolved across `requirements.md` (NFR-1..9: testing, CI, branching) and Application Design (`services.md`, `component-dependency.md`). No new question needed.
- **Business Domain**: Already established — unit boundaries match the roadmap's own B-cluster boundaries, which already reflect business-capability groupings (portfolio sync, allocation, settings, order preview, order execution, rebalancing, auth). No question needed.
- **Code Organization (greenfield multi-unit)**: N/A — brownfield project, existing structure (`api/portfolio`, `api/ibkr`, new `api/common`) already established in Application Design.

## Questions

### Q1: Unit naming for the new pre-B2 unit
This session has referred to the new service-layer/DRF/live-positions/test-backfill unit as "B1.5" throughout (also used in `execution-plan.md`'s branch-naming example, `feature/b1.5`). Confirming before it's written into the formal unit artifacts and becomes the actual branch/PR name.

A) Keep **B1.5** — communicates "sits between B1 and B2" at a glance, no renumbering of B2-B7 needed

B) Rename to **B1a** — same meaning, avoids implying decimal/fractional versioning

C) Renumber sequentially — this becomes **B2**, and current B2-B7 shift to **B3-B8** (touches every reference across `requirements.md`, `execution-plan.md`, and this session's history)

X) Other (please describe after [Answer]: tag below)

[Answer]: A — keep **B1.5**.
