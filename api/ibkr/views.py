from django.http import JsonResponse
from django.views import View

from ibkr.client import IBKRAPIClient


class AuthStatusView(View):
    def get(self, request):
        return JsonResponse(IBKRAPIClient().auth_status())


class RatesView(View):
    def get(self, request):
        return JsonResponse(IBKRAPIClient().fetch_rates())
