import json

from django.http import JsonResponse
from django.views import View

from ibkr.client import IBKRAPIClient
from ibkr.models import IBKRAccount
from portfolio.exceptions import SyncError
from portfolio.models import CashBalance, Instrument, Position, get_portfolio


class CalculateView(View):
    def post(self, request):
        try:
            body = json.loads(request.body)
        except (json.JSONDecodeError, ValueError):
            return JsonResponse({"error": "Request body must be JSON"}, status=400)

        try:
            total_pln = float(body.get("total_pln", 0))
            eur_rate = float(body.get("eur_rate", 0))
            usd_rate = float(body.get("usd_rate", 0))
        except (TypeError, ValueError):
            return JsonResponse({"error": "Invalid numeric values"}, status=400)

        if total_pln <= 0 or eur_rate <= 0 or usd_rate <= 0:
            return JsonResponse({"error": "All values must be positive numbers"}, status=400)

        rates = {"EUR": eur_rate, "USD": usd_rate}
        portfolio = get_portfolio()
        results = []

        for etf in portfolio:
            pln_allocated = total_pln * etf["allocation"]
            rate = rates[etf["currency"]]
            native_amount = pln_allocated * rate

            results.append({
                **etf,
                "pln_allocated": pln_allocated,
                "native_amount": native_amount,
                "rate": rate,
            })

        native_totals: dict[str, float] = {}
        for row in results:
            native_totals[row["currency"]] = native_totals.get(row["currency"], 0.0) + row["native_amount"]

        return JsonResponse({
            "total_pln": total_pln,
            "results": results,
            "native_totals": native_totals,
        })


class SyncView(View):
    def post(self, request):
        client = IBKRAPIClient()

        try:
            self._ensure_authenticated(client)
            accounts = self._fetch_accounts(client)

            for account_data in accounts:
                account_id = account_data["accountId"]
                ibkr_account = self._upsert_account(account_id)
                self._sync_instruments_and_positions(client, ibkr_account)
                self._sync_cash_balances(client, ibkr_account)

        except SyncError as failure:
            return failure.response

        return JsonResponse({"status": "ok"})

    @staticmethod
    def _ensure_authenticated(client):
        if not client.auth_status().get("authenticated"):
            raise SyncError(JsonResponse({"error": "Not authenticated with IBKR gateway"}, status=401))

    @staticmethod
    def _fetch_accounts(client):
        accounts_response = client.fetch_portfolio_accounts()
        if accounts_response["status"] != "ok":
            raise SyncError(JsonResponse({"error": accounts_response["error_message"]}, status=502))

        return accounts_response["result"]

    @staticmethod
    def _upsert_account(account_id):
        ibkr_account, _ = IBKRAccount.objects.update_or_create(account_id=account_id)
        return ibkr_account

    @staticmethod
    def _sync_instruments_and_positions(client, ibkr_account):
        positions_response = client.fetch_positions(ibkr_account.account_id)
        if positions_response["status"] != "ok":
            raise SyncError(JsonResponse({"error": positions_response["error_message"]}, status=502))

        for position_data in positions_response["result"]:
            instrument, _ = Instrument.objects.update_or_create(
                conid=position_data["conid"],
                defaults={
                    "ticker": position_data.get("contractDesc", ""),
                    "name": position_data.get("name", position_data.get("contractDesc", "")),
                    "currency": position_data.get("currency", ""),
                    "exchange": position_data.get("listingExchange", ""),
                    "instrument_type": position_data.get("assetClass", ""),
                },
            )

            Position.objects.update_or_create(
                account=ibkr_account,
                instrument=instrument,
                defaults={
                    "quantity": position_data.get("position", 0),
                    "market_value": position_data.get("mktValue", 0),
                },
            )

    @staticmethod
    def _sync_cash_balances(client, ibkr_account):
        ledger_response = client.fetch_ledger(ibkr_account.account_id)
        if ledger_response["status"] != "ok":
            raise SyncError(JsonResponse({"error": ledger_response["error_message"]}, status=502))

        for currency_code, ledger_data in ledger_response["result"].items():
            if currency_code == "BASE":
                continue

            CashBalance.objects.update_or_create(
                account=ibkr_account,
                currency=currency_code,
                defaults={"amount": ledger_data.get("cashbalance", 0)},
            )


class PortfolioView(View):
    def get(self, request):
        positions = Position.objects.select_related("account", "instrument").all()

        return JsonResponse({
            "positions": [
                {
                    "account_id": position.account.account_id,
                    "ticker": position.instrument.ticker,
                    "name": position.instrument.name,
                    "currency": position.instrument.currency,
                    "exchange": position.instrument.exchange,
                    "instrument_type": position.instrument.instrument_type,
                    "quantity": position.quantity,
                    "market_value": position.market_value,
                    "fetched_at": position.fetched_at.isoformat(),
                }
                for position in positions
            ],
        })


class CashBalancesView(View):
    def get(self, request):
        cash_balances = CashBalance.objects.select_related("account").all()

        return JsonResponse({
            "cash_balances": [
                {
                    "account_id": cash_balance.account.account_id,
                    "currency": cash_balance.currency,
                    "amount": cash_balance.amount,
                    "fetched_at": cash_balance.fetched_at.isoformat(),
                }
                for cash_balance in cash_balances
            ],
        })
