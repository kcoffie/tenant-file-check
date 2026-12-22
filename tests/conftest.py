"""Every test must name the requirement it covers: @pytest.mark.req("REQ-00x")."""

import pytest


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    missing = [item.nodeid for item in items if item.get_closest_marker("req") is None]
    if missing:
        raise pytest.UsageError(
            "Tests with no @pytest.mark.req(...) marker:\n  " + "\n  ".join(missing)
        )
