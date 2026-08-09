# Component Dependencies

## Dependency Matrix (B1.5 scope — concretely known now)

| From | To | Type | Reason |
|---|---|---|---|
| `portfolio` views (`APIView`) | `portfolio/serializers.py` | Direct call | Input validation, output formatting |
| `portfolio` views (`APIView`) | `portfolio/services/sync.py` | Direct call | `SyncView.post()` calls `sync_portfolio(account_id)` |
| `portfolio/services/sync.py` | `ibkr.client.IBKRAPIClient` | Direct call | The only HTTP boundary to the gateway |
| `portfolio/services/sync.py` | `portfolio.models` (`Instrument`, `Position`, `CashBalance`) | Direct call | Persistence (upsert) |
| `portfolio/services/sync.py` | `ibkr.models.IBKRAccount` | Direct call | Upsert account identity (unchanged from today) |
| `ibkr` views (`APIView`) | `ibkr/serializers.py` | Direct call | Output formatting (`RatesSerializer`) |
| `ibkr` views (`APIView`) | `ibkr.client.IBKRAPIClient` | Direct call | Unchanged from today |
| `portfolio/serializers.py`, `ibkr/serializers.py` | `common` | Direct call (as needed) | Base serializer/response conventions, once concrete classes exist there |
| `portfolio`, `ibkr` (via `config/settings.py`) | `drf-spectacular` | Framework integration | Schema generation for Swagger UI |

## Dependency Matrix (documented future exception, not built yet)

| From | To | Type | Reason |
|---|---|---|---|
| B6's rebalancing service | B5's order-execution service | Direct call (documented exception, per `services.md`) | Roadmap: B6 "executes the resulting buy orders through B5's engine rather than duplicating submission/retry logic" |

## Communication Patterns

- **Views → Serializers → Services**: strict separation (Application Design Q3). A view parses/validates the request via a serializer, calls a service with plain arguments, then passes the service's result to a (possibly different) serializer for response formatting. Services never import DRF; serializers never call services.
- **Services → external boundary**: only `ibkr.client.IBKRAPIClient` talks HTTP to the gateway. No service outside `ibkr` calls the gateway directly — `portfolio`'s services depend on `ibkr`'s client, not on `requests` directly (unchanged from today's `SyncView`).
- **Cross-service calls**: default is none. The only sanctioned exception path is a documented architectural dependency decided at a unit's own Functional Design stage (see `services.md`) — not a general pattern.

## Data Flow (B1.5, unchanged from current behavior — only the code organization changes)

```mermaid
flowchart LR
    View["portfolio APIView<br/>(SyncView)"]
    Serializer["portfolio/serializers.py"]
    Service["portfolio/services/sync.py<br/>sync_portfolio()"]
    Client["ibkr.client.IBKRAPIClient"]
    Gateway["IBKR Gateway"]
    DB[("Postgres")]

    View -->|"validate (if any input)"| Serializer
    View -->|"call"| Service
    Service -->|"auth/accounts/positions/ledger"| Client
    Client -->|"HTTP"| Gateway
    Service -->|"upsert"| DB
    Service -->|"result"| View
    View -->|"format response"| Serializer
    Serializer -->|"Response()"| View
```
