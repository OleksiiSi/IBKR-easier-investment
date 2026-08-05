from django.urls import path

from portfolio.views import CalculateView, CashBalancesView, PortfolioView, SyncView

urlpatterns = [
    path("calculate", CalculateView.as_view()),
    path("sync", SyncView.as_view()),
    path("cash-balances", CashBalancesView.as_view()),
    path("", PortfolioView.as_view()),
]
