from typing import Any

from django.db import models

from ibkr.models import IBKRAccount


class Instrument(models.Model):
    id = models.SmallAutoField(primary_key=True)
    conid = models.BigIntegerField(unique=True)
    ticker = models.CharField(max_length=20)
    name = models.CharField(max_length=255)
    currency = models.CharField(max_length=3)
    exchange = models.CharField(max_length=32, blank=True)
    instrument_type = models.CharField(max_length=16)

    def __str__(self) -> str:
        return self.ticker


class Position(models.Model):
    id = models.SmallAutoField(primary_key=True)
    account = models.ForeignKey(IBKRAccount, on_delete=models.CASCADE, related_name="positions")
    instrument = models.ForeignKey(Instrument, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=20, decimal_places=6)
    market_value = models.DecimalField(max_digits=20, decimal_places=2)
    fetched_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("account", "instrument")


class CashBalance(models.Model):
    id = models.SmallAutoField(primary_key=True)
    account = models.ForeignKey(IBKRAccount, on_delete=models.CASCADE, related_name="cash_balances")
    currency = models.CharField(max_length=3)
    amount = models.DecimalField(max_digits=20, decimal_places=2)
    fetched_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("account", "currency")


# TODO(B2): CalculateView still reads from this hardcoded stub. Replace with
# real Instrument/Position-driven allocation logic in the Allocation Engine
# Rework cluster.
PORTFOLIO: list[dict[str, Any]] = [
    {"name": "iShares Core S&P 500 UCITS ETF", "ticker": "SXR8", "currency": "EUR", "allocation": 0.60},
    {"name": "Xtrackers MSCI World UCITS ETF 1C", "ticker": "XDWD", "currency": "USD", "allocation": 0.30},
    {"name": "Xtrackers MSCI Emerging Markets UCITS ETF 1C", "ticker": "XMME", "currency": "USD", "allocation": 0.10},
]


def get_portfolio() -> list[dict[str, Any]]:
    return PORTFOLIO
