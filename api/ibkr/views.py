import logging

from django.http import HttpRequest, JsonResponse
from django.views import View

from ibkr.client import IBKRAPIClient
from ibkr.exceptions import IBKRGatewayError

logger = logging.getLogger(__name__)


class AuthStatusView(View):
    def get(self, request: HttpRequest) -> JsonResponse:
        return JsonResponse(IBKRAPIClient().auth_status())


class RatesView(View):
    def get(self, request: HttpRequest) -> JsonResponse:
        try:
            rates = IBKRAPIClient().fetch_rates()
        except IBKRGatewayError as exception:
            logger.error("Fetching rates failed: %s", exception)
            return JsonResponse({"error": "Could not fetch rates from IBKR gateway"}, status=502)

        return JsonResponse(rates)
