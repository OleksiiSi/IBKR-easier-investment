from django.http import JsonResponse
from django.views import View

from ibkr.client import fetch_rates, ibkr_auth_status


class AuthStatusView(View):
    def get(self, request):
        return JsonResponse(ibkr_auth_status())


class RatesView(View):
    def get(self, request):
        return JsonResponse(fetch_rates())
