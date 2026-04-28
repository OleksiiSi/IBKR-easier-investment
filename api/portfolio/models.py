from typing import Any

# TODO: Replace with DB query when PostgreSQL is added:
#   from django.db import models
#
#   class ETF(models.Model):
#       name = models.CharField(max_length=255)
#       ticker = models.CharField(max_length=10)
#       currency = models.CharField(max_length=3)
#       allocation = models.FloatField()
#
#   def get_portfolio():
#       return list(ETF.objects.values("name", "ticker", "currency", "allocation"))

PORTFOLIO: list[dict[str, Any]] = [
    {"name": "iShares Core S&P 500 UCITS ETF", "ticker": "SXR8", "currency": "EUR", "allocation": 0.60},
    {"name": "Xtrackers MSCI World UCITS ETF 1C", "ticker": "XDWD", "currency": "USD", "allocation": 0.30},
    {"name": "Xtrackers MSCI Emerging Markets UCITS ETF 1C", "ticker": "XMME", "currency": "USD", "allocation": 0.10},
]


def get_portfolio() -> list[dict[str, Any]]:
    return PORTFOLIO
