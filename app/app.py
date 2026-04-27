import os
import threading
import time
from typing import Any, Optional

import requests
import urllib3
from flask import Flask, jsonify, render_template, request

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)

IBKR_GATEWAY_URL: str = os.environ.get("IBKR_GATEWAY_URL", "https://ibkr-gateway:5000")
TICKLE_INTERVAL_SECONDS: int = 55


def ibkr_auth_status() -> dict[str, Any]:
    try:
        resp = requests.get(
            f"{IBKR_GATEWAY_URL}/v1/api/iserver/auth/status",
            verify=False,
            timeout=5,
        )

        if resp.status_code == 200:
            return resp.json()
        else:
            return {"authenticated": False, "error": f"gateway returned {resp.status_code}"}
    
    except requests.exceptions.RequestException as e:
        return {"authenticated": False, "error": str(e)}


def tickle_loop() -> None:
    while True:
        time.sleep(TICKLE_INTERVAL_SECONDS)

        if not ibkr_auth_status().get("authenticated"):
            continue
        
        try:
            requests.post(f"{IBKR_GATEWAY_URL}/v1/api/tickle", verify=False, timeout=5)
        except requests.exceptions.RequestException:
            pass


@app.route("/ibkr/auth/status")
def ibkr_auth_status_route() -> Any:
    return jsonify(ibkr_auth_status())


@app.route("/ibkr/rates")
def ibkr_rates_route() -> Any:
    return jsonify(fetch_rates())

PORTFOLIO: list[dict[str, Any]] = [
    {"name": "iShares Core S&P 500 UCITS ETF", "ticker": "SXR8", "currency": "EUR", "allocation": 0.60},
    {"name": "Xtrackers MSCI World UCITS ETF 1C", "ticker": "XDWD", "currency": "USD", "allocation": 0.30},
    {"name": "Xtrackers MSCI Emerging Markets UCITS ETF 1C", "ticker": "XMME", "currency": "USD", "allocation": 0.10},
]

def fetch_rates() -> dict[str, Any]:
    """Fetches PLN->EUR and PLN->USD via the IBKR gateway.

    Returns {"status": "ok"|"error", "result": {...}|None, "error_message": str|None}.
    Requires an authenticated gateway session.
    """
    try:
        rates: dict[str, float] = {}
        for ccy in ("EUR", "USD"):
            resp = requests.get(
                f"{IBKR_GATEWAY_URL}/v1/api/iserver/exchangerate",
                params={"source": "PLN", "target": ccy},
                verify=False,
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


def calculate(total_pln: float, rates: dict[str, float]) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []

    for etf in PORTFOLIO:
        pln_allocated: float = total_pln * etf["allocation"]
        rate: float = rates[etf["currency"]]
        native_amount: float = pln_allocated * rate

        results.append({
            **etf,
            "pln_allocated": pln_allocated,
            "native_amount": native_amount,
            "rate": rate,
        })

    return results


@app.route("/", methods=["GET", "POST"])
def index() -> str:
    if request.method == "GET":
        return render_template(
            "index.html",
            eur_rate="",
            usd_rate="",
            total_pln="",
            results=None,
        )

    total_pln_str: str = request.form.get("total_pln", "").strip()
    eur_rate_str: str = request.form.get("eur_rate", "").strip()
    usd_rate_str: str = request.form.get("usd_rate", "").strip()

    def re_render(form_error: str) -> str:
        return render_template(
            "index.html",
            eur_rate=eur_rate_str,
            usd_rate=usd_rate_str,
            total_pln=total_pln_str,
            results=None,
            form_error=form_error,
        )

    try:
        total_pln: float = float(total_pln_str.replace(",", "."))
        if total_pln <= 0:
            raise ValueError
    except ValueError:
        return re_render("Please enter a valid positive PLN amount.")

    try:
        eur_rate: float = float(eur_rate_str.replace(",", "."))
        usd_rate: float = float(usd_rate_str.replace(",", "."))
        if eur_rate <= 0 or usd_rate <= 0:
            raise ValueError
    except ValueError:
        return re_render("Please enter valid positive values for both exchange rates.")

    rates = {"EUR": eur_rate, "USD": usd_rate}
    results = calculate(total_pln, rates)

    native_totals: dict[str, float] = {}
    for row in results:
        native_totals[row["currency"]] = native_totals.get(row["currency"], 0.0) + row["native_amount"]

    return render_template(
        "index.html",
        eur_rate=eur_rate_str,
        usd_rate=usd_rate_str,
        total_pln=total_pln,
        results=results,
        native_totals=native_totals,
    )


if __name__ == "__main__":
    threading.Thread(target=tickle_loop, daemon=True).start()
    app.run(host="0.0.0.0", port=8080, debug=False)
