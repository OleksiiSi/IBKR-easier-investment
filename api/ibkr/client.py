from typing import Any

import requests
from django.conf import settings


class IBKRAPIClient:
    def __init__(self, base_url: str | None = None):
        self.base_url = base_url or settings.IBKR_GATEWAY_URL

    def _request(self, method: str, path: str, **kwargs: Any) -> dict[str, Any]:
        """Calls the IBKR gateway, wrapping the result in the status/result/error_message shape."""
        try:
            response = requests.request(method, f"{self.base_url}{path}", timeout=5, **kwargs)
            response.raise_for_status()

            return {"status": "ok", "result": response.json(), "error_message": None}

        except requests.exceptions.ConnectionError:
            return {"status": "error", "result": None,
                    "error_message": "Could not reach the IBKR gateway (connection error)."}

        except requests.exceptions.Timeout:
            return {"status": "error", "result": None,
                    "error_message": "IBKR gateway request timed out."}

        except Exception as exception:
            return {"status": "error", "result": None,
                    "error_message": f"IBKR gateway error: {exception}"}

    def auth_status(self) -> dict[str, Any]:
        response = self._request("GET", "/v1/api/iserver/auth/status")

        if response["status"] == "ok":
            return response["result"]

        return {"authenticated": False, "error": response["error_message"]}

    def fetch_rates(self) -> dict[str, Any]:
        """Fetches PLN->EUR and PLN->USD via the IBKR gateway.

        Returns {"status": "ok"|"error", "result": {...}|None, "error_message": str|None}.
        Requires an authenticated gateway session.
        """
        rates: dict[str, float] = {}
        for target_currency in ("EUR", "USD"):
            response = self._request(
                "GET",
                "/v1/api/iserver/exchangerate",
                params={"source": "PLN", "target": target_currency},
            )

            if response["status"] != "ok":
                return response

            data = response["result"]
            if "rate" not in data:
                return {"status": "error", "result": None,
                        "error_message": f"Gateway response missing 'rate' for {target_currency}: {data}"}

            rates[target_currency] = float(data["rate"])

        return {"status": "ok", "result": rates, "error_message": None}

    def fetch_portfolio_accounts(self) -> dict[str, Any]:
        """Fetches the IBKR accounts for the logged-in gateway session.

        Must be called at least once per session before other /portfolio/* endpoints work.
        Returns {"status": "ok"|"error", "result": [...]|None, "error_message": str|None}.
        """
        return self._request("GET", "/v1/api/portfolio/accounts")

    def fetch_positions(self, account_id: str) -> dict[str, Any]:
        """Fetches all positions for the given IBKR account.

        Returns {"status": "ok"|"error", "result": [...]|None, "error_message": str|None}.
        """
        return self._request("GET", f"/v1/api/portfolio/{account_id}/positions/0")

    def fetch_ledger(self, account_id: str) -> dict[str, Any]:
        """Fetches cash balances by currency for the given IBKR account.

        Returns {"status": "ok"|"error", "result": {...}|None, "error_message": str|None}.
        """
        return self._request("GET", f"/v1/api/portfolio/{account_id}/ledger")

    def tickle(self) -> None:
        self._request("POST", "/v1/api/tickle")
