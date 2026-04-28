from django.urls import path

from ibkr.views import AuthStatusView, RatesView

urlpatterns = [
    path("auth/status", AuthStatusView.as_view()),
    path("rates", RatesView.as_view()),
]
