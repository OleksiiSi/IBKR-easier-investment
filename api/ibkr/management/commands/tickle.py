import time

import requests
from django.conf import settings
from django.core.management.base import BaseCommand

from ibkr.client import ibkr_auth_status


class Command(BaseCommand):
    help = "Sends periodic tickle requests to keep the IBKR gateway session alive."

    def handle(self, *args, **options):
        self.stdout.write("Starting IBKR tickle loop...")
        while True:
            time.sleep(settings.TICKLE_INTERVAL_SECONDS)

            if not ibkr_auth_status().get("authenticated"):
                continue

            try:
                requests.post(
                    f"{settings.IBKR_GATEWAY_URL}/v1/api/tickle",
                    timeout=5,
                )
            except requests.exceptions.RequestException:
                pass
