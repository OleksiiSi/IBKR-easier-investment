from unittest.mock import patch

import pytest

from ibkr.exceptions import IBKRGatewayError
from ibkr.models import IBKRAccount
from portfolio.exceptions import SyncError
from portfolio.models import CashBalance, Instrument, Position
from portfolio.services.sync import sync_portfolio
from portfolio.tests.conftest import build_mock_client

# Example-based tests only — pin concrete, known scenarios (PBT-10).
# Property-based tests live in test_services_sync_properties.py.


@pytest.mark.django_db
def test_sync_portfolio_raises_when_not_authenticated():
    client = build_mock_client(authenticated=False)

    with patch("portfolio.services.sync.IBKRAPIClient", return_value=client), pytest.raises(SyncError) as exc_info:
        sync_portfolio()

    assert exc_info.value.status == 401
    assert exc_info.value.message == "Not authenticated with IBKR gateway"


@pytest.mark.django_db
def test_sync_portfolio_creates_account_instrument_position():
    client = build_mock_client(
        accounts=[{"accountId": "U123"}],
        positions=[
            {
                "conid": 111,
                "contractDesc": "AAPL",
                "name": "Apple Inc",
                "currency": "USD",
                "listingExchange": "NASDAQ",
                "assetClass": "STK",
                "position": 10,
                "mktValue": 1500.0,
            }
        ],
    )

    with patch("portfolio.services.sync.IBKRAPIClient", return_value=client):
        sync_portfolio()

    account = IBKRAccount.objects.get(account_id="U123")
    instrument = Instrument.objects.get(conid=111)
    position = Position.objects.get(account=account, instrument=instrument)
    assert instrument.ticker == "AAPL"
    assert position.quantity == 10


@pytest.mark.django_db
def test_sync_portfolio_persists_cash_balances_excluding_base():
    client = build_mock_client(
        accounts=[{"accountId": "U123"}],
        ledger={
            "USD": {"cashbalance": 100.0},
            "EUR": {"cashbalance": 50.0},
            "BASE": {"cashbalance": 999.0},
        },
    )

    with patch("portfolio.services.sync.IBKRAPIClient", return_value=client):
        sync_portfolio()

    account = IBKRAccount.objects.get(account_id="U123")
    currencies = set(CashBalance.objects.filter(account=account).values_list("currency", flat=True))
    assert currencies == {"USD", "EUR"}


@pytest.mark.django_db
@pytest.mark.parametrize(
    "failing_method",
    ["fetch_portfolio_accounts", "fetch_positions", "fetch_ledger"],
)
def test_sync_portfolio_raises_syncerror_on_gateway_failure(failing_method):
    client = build_mock_client(accounts=[{"accountId": "U123"}])
    getattr(client, failing_method).side_effect = IBKRGatewayError("boom")

    with patch("portfolio.services.sync.IBKRAPIClient", return_value=client), pytest.raises(SyncError) as exc_info:
        sync_portfolio()

    assert exc_info.value.status == 502
    assert exc_info.value.message == "Could not sync with IBKR gateway"
