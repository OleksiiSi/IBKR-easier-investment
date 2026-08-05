from django.urls import path

from portfolio.views import CalculateView, SyncView

urlpatterns = [
    path("calculate", CalculateView.as_view()),
    path("sync", SyncView.as_view()),
]
