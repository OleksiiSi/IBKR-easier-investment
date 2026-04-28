from django.urls import path

from portfolio.views import CalculateView

urlpatterns = [
    path("calculate", CalculateView.as_view()),
]
