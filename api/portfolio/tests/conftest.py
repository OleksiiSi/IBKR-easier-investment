from typing import Any
from unittest.mock import MagicMock


def build_mock_client(
    *,
    authenticated: bool = True,
    accounts: list[dict[str, Any]] | None = None,
    positions: list[dict[str, Any]] | None = None,
    ledger: dict[str, Any] | None = None,
) -> MagicMock:
    """Shared test helper — a plain function, not a pytest fixture. Hypothesis's
    @given flags any function-scoped fixture used in a property test (fixtures
    resolve once per test call, not once per generated example) — a plain
    function avoids that entirely while still being importable from both the
    example-based and property-based test files.
    """
    client = MagicMock()
    client.auth_status.return_value = {"authenticated": authenticated}
    client.fetch_portfolio_accounts.return_value = accounts or []
    client.fetch_positions.return_value = positions or []
    client.fetch_ledger.return_value = ledger or {}
    return client
