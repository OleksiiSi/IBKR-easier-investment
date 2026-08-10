# Chunked Code Generation Review

**Purpose**: Default execution model for Code Generation's Part 2 (Generation) — split a unit's approved code-generation plan into small, individually-reviewed, individually-committed chunks, rather than executing the entire plan in one pass before any review.

## Why

`code-generation.md`'s Part 2, as originally written, executes every step of the approved plan in one continuous pass and only presents a completion message — and asks for approval — once, at the very end. For any unit beyond a handful of files, that means one large diff spanning multiple unrelated concerns (new business logic, its tests, an unrelated fix, new CI config, ...), which is hard to review well and defeats the purpose of having a per-step plan in the first place. Every other AI-DLC stage in practice already gets broken into individually-approved pieces (clarifying questions one at a time, artifacts reviewed section by section) — this rule brings Code Generation in line with that.

## The Rule

After a unit's code-generation plan is approved (Part 1), do **not** execute all steps in one pass. Instead:

1. **Chunk by concern, not by phase.** A chunk is one distinct piece of work — not "all business logic" followed by "all tests" as two giant phases, and not one chunk per file either. Concretely:
   - Each distinct feature/function/fix is its own chunk.
   - Its own test immediately follows as a **separate** chunk, right after the code it tests — not bundled into a later "testing phase" covering multiple unrelated pieces at once.
   - A fix or refactor that happens to touch a file another chunk also touches, but is conceptually unrelated (e.g. an unrelated bug fix sitting in the same client module as a larger extraction), is its own chunk — proximity in the codebase doesn't make two things the same concern.
   - Distinct-but-adjacent setup concerns (e.g. CI enforcement vs. dependency-vulnerability monitoring) get separate chunks even if they'd naturally be described under one umbrella like "deployment artifacts."
   - **Exception**: a mechanically identical transformation applied repeatedly (e.g. migrating N views from `View` to `APIView` using the same pattern each time) is one chunk, not N — it's repetition of one concern, not N distinct concerns. Pure setup/scaffolding with no independently-testable behavior of its own (e.g. adding a dependency to `pyproject.toml`) is also one chunk even if it touches multiple files.
   - When it's genuinely ambiguous which of these two cases a piece of work falls into, ask rather than assume.

2. **Execute one chunk, then stop.** Generate exactly the chunk's files, present them for review (same completion-message format `code-generation.md` already defines, scoped to just this chunk), and wait for explicit approval (Request Changes / Continue) before starting the next chunk.

3. **Commit each approved chunk before moving to the next one.** Propose the commit — don't silently auto-commit — consistent with normal git-safety practice elsewhere in this ruleset. Small, reviewable commits are the point of this rule; batching approved chunks into one later commit defeats it.

4. **Sequencing must respect real dependencies, not just the plan's original step order.** If a later concern actually needs to exist before an earlier-listed one can function (e.g. framework settings/wiring needs to exist before code using that framework can be meaningfully tested), reorder the chunk sequence accordingly — the plan's step order is a starting point, not a constraint that overrides actual dependency order.

5. **Intermediate states between chunks don't need to be fully working.** A service's code chunk landing before its test chunk is expected, not a defect. If the unit's branch already has an open PR, CI may show red on an intermediate push (e.g. a fix committed before its corresponding test) — that's expected mid-cluster, not something to react to until the unit's final chunk lands and the whole thing is coherent.

## Scope

Applies to Code Generation's Part 2 specifically — the stage with by far the highest artifact volume. Other stages' outputs are typically small enough (a handful of design docs) that this isn't needed; if any stage's output grows unusually large in practice, the same instinct (smaller reviewable output, explicit gate per piece) applies regardless of which stage it is.

This rule doesn't force artificial fragmentation on small units — a unit whose plan only has 2-3 genuinely distinct concerns produces 2-3 chunks, not an arbitrary minimum count.
