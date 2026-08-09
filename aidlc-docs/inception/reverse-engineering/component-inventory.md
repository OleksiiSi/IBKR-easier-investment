# Component Inventory

## Application Packages
- `api/ibkr` - Gateway integration: auth status, FX rates, keep-alive, `IBKRAccount` identity, `IBKRAPIClient`
- `api/portfolio` - Owner's investable data: instruments/positions/cash models, sync orchestration, read endpoints, legacy allocation calculator
- `api/config` - Django project wiring (settings, urls, wsgi)
- `ui` - Static single-page frontend (login bar + calculator), frozen until Stage 2

## Infrastructure Packages
- `services/ibkr-gateway` - Docker/Compose - vendored IBKR Client Portal Gateway
- `nginx` - Docker/Compose - reverse proxy / static file server
- `db` (Postgres 17-alpine, no dedicated package dir) - Docker/Compose - persistence

## Shared Packages
- None — `ibkr` and `portfolio` are the only two Django apps; `portfolio` depends directly on `ibkr`'s client/models/exceptions (no separate shared/common package).

## Test Packages
- None exist in the repository.

## Total Count
- **Total Packages**: 6 (2 application Django apps + config + ui + 2 infra services with dedicated dirs; `db` has no dedicated package dir)
- **Application**: 4 (`ibkr`, `portfolio`, `config`, `ui`)
- **Infrastructure**: 2 (`services/ibkr-gateway`, `nginx`)
- **Shared**: 0
- **Test**: 0
