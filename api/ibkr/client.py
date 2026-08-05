from typing import Any

import requests
from django.conf import settings

from ibkr.exceptions import IBKRGatewayError


class IBKRAPIClient:
    def __init__(self, base_url: str | None = None):
        self.base_url = base_url or settings.IBKR_GATEWAY_URL

    def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        """Calls the IBKR gateway and returns the parsed JSON body. Raises IBKRGatewayError on failure."""
        try:
            response = requests.request(method, f"{self.base_url}{path}", timeout=5, **kwargs)
            response.raise_for_status()

            return response.json()

        except requests.exceptions.ConnectionError as exception:
            raise IBKRGatewayError("Could not reach the IBKR gateway (connection error).") from exception

        except requests.exceptions.Timeout as exception:
            raise IBKRGatewayError("IBKR gateway request timed out.") from exception

        except Exception as exception:
            raise IBKRGatewayError(f"IBKR gateway error: {exception}") from exception

    def auth_status(self) -> dict[str, Any]:
        try:
            return self._request("GET", "/v1/api/iserver/auth/status")
        except IBKRGatewayError as exception:
            return {"authenticated": False, "error": str(exception)}

    def fetch_rates(self) -> dict[str, float]:
        """Fetches PLN->EUR and PLN->USD via the IBKR gateway.

        Requires an authenticated gateway session. Raises IBKRGatewayError on failure.
        """
        rates: dict[str, float] = {}
        for target_currency in ("EUR", "USD"):
            data = self._request(
                "GET",
                "/v1/api/iserver/exchangerate",
                params={"source": "PLN", "target": target_currency},
            )

            if "rate" not in data:
                raise IBKRGatewayError(f"Gateway response missing 'rate' for {target_currency}: {data}")

            rates[target_currency] = float(data["rate"])

        return rates

    def fetch_portfolio_accounts(self) -> list[dict[str, Any]]:
        """Fetches the IBKR accounts for the logged-in gateway session.

        Must be called at least once per session before other /portfolio/* endpoints work.
        Raises IBKRGatewayError on failure.
        """
        return self._request("GET", "/v1/api/portfolio/accounts")

    def fetch_positions(self, account_id: str) -> list[dict[str, Any]]:
        """Fetches all positions for the given IBKR account. Raises IBKRGatewayError on failure."""
        return self._request("GET", f"/v1/api/portfolio/{account_id}/positions/0")

    def fetch_ledger(self, account_id: str) -> dict[str, Any]:
        """Fetches cash balances by currency for the given IBKR account. Raises IBKRGatewayError on failure."""
        return self._request("GET", f"/v1/api/portfolio/{account_id}/ledger")

    def tickle(self) -> None:
        self._request("POST", "/v1/api/tickle")
