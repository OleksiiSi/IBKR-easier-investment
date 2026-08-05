import time
from typing import Any

from django.conf import settings
from django.core.management.base import BaseCommand

from ibkr.client import IBKRAPIClient
from ibkr.exceptions import IBKRGatewayError


class Command(BaseCommand):
    help = "Sends periodic tickle requests to keep the IBKR gateway session alive."

    def handle(self, *args: Any, **options: Any) -> None:
        self.stdout.write("Starting IBKR tickle loop...")

        client = IBKRAPIClient()

        while True:
            time.sleep(settings.TICKLE_INTERVAL_SECONDS)

            if not client.auth_status().get("authenticated"):
                continue

            try:
                client.tickle()
            except IBKRGatewayError:
                continue
