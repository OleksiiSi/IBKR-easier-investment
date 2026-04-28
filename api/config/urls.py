from django.urls import include, path

urlpatterns = [
    path("api/ibkr/", include("ibkr.urls")),
    path("api/portfolio/", include("portfolio.urls")),
]
