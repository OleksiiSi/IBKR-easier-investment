import json

from django.http import JsonResponse
from django.views import View

from portfolio.models import get_portfolio


class CalculateView(View):
    def post(self, request):
        try:
            body = json.loads(request.body)
        except (json.JSONDecodeError, ValueError):
            return JsonResponse({"error": "Request body must be JSON"}, status=400)

        try:
            total_pln = float(body.get("total_pln", 0))
            eur_rate = float(body.get("eur_rate", 0))
            usd_rate = float(body.get("usd_rate", 0))
        except (TypeError, ValueError):
            return JsonResponse({"error": "Invalid numeric values"}, status=400)

        if total_pln <= 0 or eur_rate <= 0 or usd_rate <= 0:
            return JsonResponse({"error": "All values must be positive numbers"}, status=400)

        rates = {"EUR": eur_rate, "USD": usd_rate}
        portfolio = get_portfolio()
        results = []

        for etf in portfolio:
            pln_allocated = total_pln * etf["allocation"]
            rate = rates[etf["currency"]]
            native_amount = pln_allocated * rate

            results.append({
                **etf,
                "pln_allocated": pln_allocated,
                "native_amount": native_amount,
                "rate": rate,
            })

        native_totals: dict[str, float] = {}
        for row in results:
            native_totals[row["currency"]] = native_totals.get(row["currency"], 0.0) + row["native_amount"]

        return JsonResponse({
            "total_pln": total_pln,
            "results": results,
            "native_totals": native_totals,
        })
