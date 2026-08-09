# Dependencies

## Internal Dependencies

```mermaid
flowchart TD
    portfolio["api/portfolio"] --> ibkr["api/ibkr"]
    ui["ui/index.html"] --> nginx["nginx"]
    nginx --> portfolio
    nginx --> ibkr
    nginx --> gateway["services/ibkr-gateway"]
    ibkr --> gateway
    portfolio --> db[("Postgres")]
    ibkr --> db
```

### `portfolio` depends on `ibkr`
- **Type**: Runtime (Python import)
- **Reason**: `portfolio/views.py` imports `IBKRAPIClient`, `IBKRGatewayError`, and `IBKRAccount` directly from `ibkr`. `portfolio` has no gateway-facing code of its own.

### `ibkr` / `portfolio` depend on `db`
- **Type**: Runtime
- **Reason**: Django ORM models in both apps persist to the same Postgres database (`imt_db`).

### `nginx` depends on `api` and `services/ibkr-gateway`
- **Type**: Runtime (network proxy)
- **Reason**: Single public entry point; routes `/api/*` to the Django app and `:5000` straight through to the gateway for the login popup.

## External Dependencies

### Django
- **Version**: `>=5.2,<6.0.0`
- **Purpose**: Web framework, ORM, migrations.
- **License**: BSD-3-Clause.

### requests
- **Version**: `>=2.33.1,<3.0.0`
- **Purpose**: HTTP client for all `IBKRAPIClient` calls to the gateway.
- **License**: Apache-2.0.

### psycopg[binary]
- **Version**: `>=3.2,<4.0.0`
- **Purpose**: Postgres driver.
- **License**: LGPL-3.0.

### dj-database-url
- **Version**: `>=2.3,<3.0.0`
- **Purpose**: Parses `DATABASE_URL` env var into Django's `DATABASES` setting.
- **License**: BSD-3-Clause.

### gunicorn
- **Version**: `>=23.0,<24.0.0`
- **Purpose**: WSGI server for the `api` container.
- **License**: MIT.

### IBKR Client Portal Gateway (vendored binary)
- **Version**: as checked into `services/ibkr-gateway/clientportal.gw/`
- **Purpose**: The only supported way to call IBKR's Client Portal Web API; requires interactive login + periodic tickle.
- **License**: Per IBKR's distribution terms (not an open-source package).
