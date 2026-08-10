# Unit Naming Convention

**Purpose**: Defines how a unit of work's cluster ID (e.g. `B1.5`) gets a descriptive slug attached, and exactly where that slug does and doesn't apply.

## The Rule

Every unit of work has two names:
- **Short ID** — the cluster identifier alone (e.g. `B1.5`, `B2`). This is what `{unit-name}` means everywhere else in the AI-DLC ruleset (plan file names, `aidlc-state.md`, `audit.md`, `unit-of-work.md` cross-references, conversation).
- **Slug** — a descriptive, kebab-case name derived from the unit's own title in `unit-of-work.md`, attached to the short ID in exactly two places:
  1. **Construction folder**: `aidlc-docs/construction/{ID}_{slug}/` (e.g. `aidlc-docs/construction/B1.5_add-service-layer-and-migrate-to-drf/`)
  2. **Git branch**: `cluster/{id-lowercase}-{slug}` (e.g. `cluster/b1.5-add-service-layer-and-migrate-to-drf`)

Nowhere else gets the slug. `aidlc-state.md`, `audit.md`, `unit-of-work.md` body text, PR/commit prose, and the `aidlc-docs/construction/plans/{unit-name}-*.md` plan-file names all keep using the short ID alone — those are fast-moving state-tracking or already-indexed contexts where brevity matters more than at-a-glance browsing. The folder and the branch are the two places someone browses without necessarily having `unit-of-work.md` open first, which is what the slug is for.

## Branch Prefix: `cluster/`, not `feature/`

Use `cluster/` as the branch prefix, not the git-flow-conventional `feature/`. A unit of work in this project is a roadmap cluster bundling multiple related changes (e.g. B1.5 bundles a service-layer refactor, a DRF migration, an endpoint fix, and a test backfill) — calling it a "feature branch" misdescribes what it actually contains. `cluster/` names the real thing being branched.

## Slug Format

- kebab-case
- Prioritize clarity over brevity — up to 6-7 words is fine if it removes ambiguity. A short slug that misreads (e.g. `service-layer-drf`, which reads as "DRF on the service layer" rather than "service layer AND DRF migration, two separate things") is worse than a longer, unambiguous one.
- Use connector words (`and`, `to`, `for`) where bare noun concatenation would create a misleading adjacency — don't rely on hyphens alone to imply the right relationship between words.
- Derive from the unit's own title/summary in `unit-of-work.md`, not reinvented independently.

## Scope

Applies from Units Generation onward, to every unit of work's construction folder and branch. Not applied retroactively to already-completed units unless the user requests it for a specific one.
