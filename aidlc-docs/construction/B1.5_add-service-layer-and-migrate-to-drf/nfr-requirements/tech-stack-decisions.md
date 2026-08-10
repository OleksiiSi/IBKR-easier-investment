# Tech Stack Decisions — B1.5

All decided project-wide in Requirements Analysis (`requirements.md`); this unit is where they're first actually implemented.

| Concern | Choice | Notes |
|---|---|---|
| API framework | Django REST Framework (`djangorestframework`) | `APIView` for all views (not `ModelViewSet` — see `application-design/components.md`) |
| API schema / docs | `drf-spectacular` | OpenAPI schema generation + Swagger UI |
| Test framework | `pytest` + `pytest-django` | Function-based tests, `db` fixture / `@pytest.mark.django_db` |
| Property-based testing | `hypothesis` | Full enforcement (all 10 PBT rules) per `requirements.md` NFR-8 |
| Linting | `ruff` | |
| Static type checking | `mypy` | Matches existing full-type-hints convention |
| CI | GitHub Actions | `pull_request`-only trigger, branch protection on `dev`/`master` (NFR-4/5) |
| Vulnerability scanning | `pip-audit` (CI, blocking) + GitHub Dependabot (scheduled) | New this unit — see `nfr-requirements.md` Security section |

## New Dependencies (pinned per existing `pyproject.toml` convention)

- `djangorestframework`
- `drf-spectacular`
- `pytest`
- `pytest-django`
- `hypothesis`
- `ruff` (dev dependency)
- `mypy` (dev dependency)
- `pip-audit` (CI-only, not a runtime dependency)

Exact version constraints determined at Code Generation time, following the same `">=X.Y,<X+1.0"`-style range + `poetry.lock` pattern already used for `django`, `requests`, `psycopg`, etc.
