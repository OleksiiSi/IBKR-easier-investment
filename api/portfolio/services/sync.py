import logging
from typing import Any

from ibkr.client import IBKRAPIClient
from ibkr.exceptions import IBKRGatewayError
from ibkr.models import IBKRAccount
from portfolio.exceptions import SyncError
from portfolio.models import CashBalance, Instrument, Position

logger = logging.getLogger(__name__)


def sync_portfolio() -> None:
    """Syncs every IBKR account visible to the current gateway session: accounts,
    positions, and cash balances. Raises SyncError on failure.
    """
    client = IBKRAPIClient()

    _ensure_authenticated(client)
    accounts = _fetch_accounts(client)

    for account_data in accounts:
        account_id = account_data["accountId"]
        ibkr_account = _upsert_account(account_id)
        _sync_instruments_and_positions(client, ibkr_account)
        _sync_cash_balances(client, ibkr_account)


def _ensure_authenticated(client: IBKRAPIClient) -> None:
    if not client.auth_status().get("authenticated"):
        raise SyncError("Not authenticated with IBKR gateway", status=401)


def _fetch_accounts(client: IBKRAPIClient) -> list[dict[str, Any]]:
    try:
        return client.fetch_portfolio_accounts()
    except IBKRGatewayError as exception:
        logger.error("Portfolio sync failed while fetching accounts: %s", exception)
        raise SyncError("Could not sync with IBKR gateway", status=502) from exception


def _upsert_account(account_id: str) -> IBKRAccount:
    ibkr_account, _ = IBKRAccount.objects.update_or_create(account_id=account_id)
    return ibkr_account


def _sync_instruments_and_positions(client: IBKRAPIClient, ibkr_account: IBKRAccount) -> None:
    try:
        positions = client.fetch_positions(ibkr_account.account_id)
    except IBKRGatewayError as exception:
        logger.error("Portfolio sync failed while fetching positions: %s", exception)
        raise SyncError("Could not sync with IBKR gateway", status=502) from exception

    for position_data in positions:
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


def _sync_cash_balances(client: IBKRAPIClient, ibkr_account: IBKRAccount) -> None:
    try:
        ledger = client.fetch_ledger(ibkr_account.account_id)
    except IBKRGatewayError as exception:
        logger.error("Portfolio sync failed while fetching ledger: %s", exception)
        raise SyncError("Could not sync with IBKR gateway", status=502) from exception

    for currency_code, ledger_data in ledger.items():
        if currency_code == "BASE":
            continue

        CashBalance.objects.update_or_create(
            account=ibkr_account,
            currency=currency_code,
            defaults={"amount": ledger_data.get("cashbalance", 0)},
        )
