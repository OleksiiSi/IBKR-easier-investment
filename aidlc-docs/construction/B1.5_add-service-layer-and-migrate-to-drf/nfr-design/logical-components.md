# Logical Components — B1.5

## `.github/workflows/ci.yml`

Trigger: `pull_request` only (no `push` trigger — see `requirements.md` NFR-5).

### Job: `lint-and-typecheck`
- Checkout, set up Python + Poetry, `poetry install`
- `ruff check .`
- `mypy .`

### Job: `test`
- Checkout, set up Python + Poetry, `poetry install`
- Postgres service container (for `pytest-django`'s `db` fixture)
- `pytest` (runs example-based tests and Hypothesis property tests together — no separate invocation)

### Job: `security-scan`
- Checkout, set up Python + Poetry (lock file only, no full app install needed)
- `pip-audit` against the resolved `poetry.lock`

All 3 jobs run in parallel, each a distinct required status check under branch protection (NFR-5).

## `.github/dependabot.yml`

Not a workflow job — a separate, sibling GitHub-native config:
- `package-ecosystem: "pip"` (covers Poetry's `pyproject.toml`/`poetry.lock`)
- `directory: "/api"`
- `schedule.interval: "weekly"`
- Opens PRs on its own schedule; those PRs then go through the normal `ci.yml` checks like any other PR.

## GitHub Branch Protection (manual setup, not a generated file)

Unlike `ci.yml`/`dependabot.yml`, this is a **GitHub repository setting**, not a committed file — nothing for Code Generation to write. Applied manually via GitHub's web UI (Settings → Branches), in two steps, once per branch (`dev`, then `master`), because required-status-check names can't be selected until GitHub has seen them run at least once.

### Step 1 — do this first, no dependency
For **each** of `dev` and `master`:
1. Repo → **Settings → Branches → Add branch protection rule** (or **Rulesets**, on repos where GitHub shows the newer UI instead — same effect).
2. Branch name pattern: `dev` (then repeat the whole rule separately for `master`).
3. Check **"Require a pull request before merging."** Required approvals can stay at **0** — solo project, no second reviewer exists; this still blocks direct pushes and enforces PR-based merges.
4. Optional: check **"Do not allow bypassing the above settings"** if you want it enforced even against repo admins (i.e., yourself).
5. Save.

### Step 2 — after B1.5's own PR has run `ci.yml` at least once
Check names are tracked at the repo level, not per-branch — so once `lint-and-typecheck`/`test`/`security-scan` have run on B1.5's `cluster/b1.5-add-service-layer-and-migrate-to-drf → dev` PR, they become selectable for **both** branch rules (`dev` and `master`), even though `master` won't see its own PR until the later `dev → master` release.
1. Edit each branch's rule again → check **"Require status checks to pass before merging."**
2. Search for and select: `lint-and-typecheck`, `test`, `security-scan`.
3. Optional: **"Require branches to be up to date before merging"** — prevents merging against a stale `dev`, at the cost of occasional extra CI reruns. Not critical at solo-dev PR volume; your call.
4. Save.
