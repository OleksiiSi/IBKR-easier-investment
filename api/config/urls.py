from django.urls import include, path
from drf_spectacular.renderers import OpenApiJsonRenderer
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("api/ibkr/", include("ibkr.urls")),
    path("api/portfolio/", include("portfolio.urls")),
    # drf-spectacular's default renderer_classes put YAML first, so it wins content
    # negotiation for a generic Accept header. Reordered so JSON is the default.
    path(
        "api/schema/",
        SpectacularAPIView.as_view(renderer_classes=[OpenApiJsonRenderer]),
        name="schema",
    ),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
]
