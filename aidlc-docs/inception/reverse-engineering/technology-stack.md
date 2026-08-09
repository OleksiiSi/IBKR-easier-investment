# Technology Stack

## Programming Languages
- Python - `>=3.14` - Django backend (`api/`)
- JavaScript (vanilla, inline) - N/A - `ui/index.html` client-side logic
- SQL - Postgres 17 dialect - via Django ORM/migrations

## Frameworks
- Django - `>=5.2,<6.0.0` - Web framework, ORM, migrations, management commands
- (None for frontend — static HTML/CSS/JS, no build step, no framework)

## Infrastructure
- Docker Compose - orchestrates `ibkr-gateway`, `db`, `api`, `nginx` services
- Postgres 17-alpine - primary data store (`imt_db`)
- nginx - reverse proxy (`/api/*` → `api:8080`) + static file server + `:5000` passthrough to the gateway
- IBKR Client Portal Gateway (vendored) - brokers all real Interactive Brokers API calls

## Build Tools
- Poetry - `poetry-core>=2.0.0,<3.0.0` - Python dependency management (`package-mode = false`, single non-packaged project)
- Docker - multi-service builds per `docker-compose.yml`

## Testing Tools
- None configured. No test runner, no test files, no CI pipeline found in the repository.
