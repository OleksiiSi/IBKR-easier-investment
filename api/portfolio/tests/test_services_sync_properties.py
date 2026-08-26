import string
from unittest.mock import patch

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from ibkr.models import IBKRAccount
from portfolio.models import CashBalance, Instrument, Position
from portfolio.services.sync import sync_portfolio
from portfolio.tests.conftest import build_mock_client

# Property-based tests only (PBT-03 invariants, PBT-04 idempotency). Example-based
# tests pinning concrete scenarios live in test_services_sync.py (PBT-10).

_CURRENCY_CODES = st.sampled_from(["USD", "EUR", "PLN", "GBP", "CHF", "BASE"])
_CASH_AMOUNTS = st.floats(min_value=0, max_value=1_000_000, allow_nan=False, allow_infinity=False)


@st.composite
def _ledger_strategy(draw: st.DrawFn) -> dict[str, dict[str, float]]:
    currencies = draw(st.lists(_CURRENCY_CODES, min_size=1, max_size=6, unique=True))
    return {currency: {"cashbalance": draw(_CASH_AMOUNTS)} for currency in currencies}


@st.composite
def _positions_strategy(draw: st.DrawFn) -> list[dict]:
    count = draw(st.integers(min_value=0, max_value=5))
    conids = draw(st.lists(st.integers(min_value=1, max_value=999_999), min_size=count, max_size=count, unique=True))
    return [
        {
            "conid": conid,
            "contractDesc": draw(st.text(alphabet=string.ascii_uppercase, min_size=1, max_size=6)),
            "name": "Test Instrument",
            "currency": draw(st.sampled_from(["USD", "EUR", "PLN"])),
            "listingExchange": "TEST",
            "assetClass": "STK",
            "position": draw(st.integers(min_value=1, max_value=10_000)),
            "mktValue": draw(_CASH_AMOUNTS),
        }
        for conid in conids
    ]


@pytest.mark.django_db
@settings(deadline=None)
@given(ledger=_ledger_strategy())
def test_base_currency_never_persisted(ledger: dict) -> None:
    CashBalance.objects.all().delete()
    IBKRAccount.objects.all().delete()
    client = build_mock_client(accounts=[{"accountId": "U123"}], ledger=ledger)

    with patch("portfolio.services.sync.IBKRAPIClient", return_value=client):
        sync_portfolio()

    persisted = set(CashBalance.objects.values_list("currency", flat=True))
    assert "BASE" not in persisted


@pytest.mark.django_db
@settings(deadline=None)
@given(ledger=_ledger_strategy())
def test_sync_twice_is_idempotent_for_cash_balances(ledger: dict) -> None:
    CashBalance.objects.all().delete()
    IBKRAccount.objects.all().delete()
    client = build_mock_client(accounts=[{"accountId": "U123"}], ledger=ledger)

    with patch("portfolio.services.sync.IBKRAPIClient", return_value=client):
        sync_portfolio()
        first_state = sorted(CashBalance.objects.values_list("currency", "amount"))
        sync_portfolio()
        second_state = sorted(CashBalance.objects.values_list("currency", "amount"))

    assert first_state == second_state


@pytest.mark.django_db
@settings(deadline=None)
@given(positions=_positions_strategy())
def test_sync_creates_one_position_per_input_position(positions: list[dict]) -> None:
    Position.objects.all().delete()
    Instrument.objects.all().delete()
    IBKRAccount.objects.all().delete()
    client = build_mock_client(accounts=[{"accountId": "U123"}], positions=positions)

    with patch("portfolio.services.sync.IBKRAPIClient", return_value=client):
        sync_portfolio()

    assert Position.objects.count() == len(positions)
