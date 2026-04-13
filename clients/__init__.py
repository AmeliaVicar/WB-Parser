from __future__ import annotations

import logging

from clients.base import BaseWBClient
from config import Settings


def build_client(settings: Settings, logger: logging.Logger) -> BaseWBClient:
    if settings.source_mode == "mock":
        from clients.wb_mock_client import WBMockClient

        return WBMockClient(fixtures_dir=settings.fixtures_dir, logger=logger)

    if settings.source_mode == "http":
        from clients.wb_http_client import WBHttpClient

        return WBHttpClient(settings=settings, logger=logger)

    if settings.source_mode == "browser":
        from clients.wb_browser_client import WBBrowserClient

        return WBBrowserClient(settings=settings, logger=logger)

    raise ValueError(
        f"Unsupported source mode: {settings.source_mode}. Expected one of: mock, http, browser."
    )
