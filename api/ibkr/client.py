from typing import Any

import requests
from django.conf import settings


def ibkr_auth_status() -> dict[str, Any]:
    try:
        resp = requests.get(
            f"{settings.IBKR_GATEWAY_URL}/v1/api/iserver/auth/status",
            timeout=5,
        )

        if resp.status_code == 200:
            return resp.json()
        else:
            return {"authenticated": False, "error": f"gateway returned {resp.status_code}"}

    except requests.exceptions.RequestException as e:
        return {"authenticated": False, "error": str(e)}


def fetch_rates() -> dict[str, Any]:
    """Fetches PLN->EUR and PLN->USD via the IBKR gateway.

    Returns {"status": "ok"|"error", "result": {...}|None, "error_message": str|None}.
    Requires an authenticated gateway session.
    """
    try:
        rates: dict[str, float] = {}
        for ccy in ("EUR", "USD"):
            resp = requests.get(
                f"{settings.IBKR_GATEWAY_URL}/v1/api/iserver/exchangerate",
                params={"source": "PLN", "target": ccy},
                timeout=5,
            )
            resp.raise_for_status()
            data = resp.json()
            if "rate" not in data:
                return {"status": "error", "result": None,
                        "error_message": f"Gateway response missing 'rate' for {ccy}: {data}"}
            rates[ccy] = float(data["rate"])
        return {"status": "ok", "result": rates, "error_message": None}

    except requests.exceptions.ConnectionError:
        return {"status": "error", "result": None,
                "error_message": "Could not reach the IBKR gateway (connection error)."}

    except requests.exceptions.Timeout:
        return {"status": "error", "result": None,
                "error_message": "IBKR gateway request timed out."}

    except Exception as e:
        return {"status": "error", "result": None,
                "error_message": f"IBKR gateway error: {e}"}
