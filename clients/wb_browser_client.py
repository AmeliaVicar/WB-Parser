from __future__ import annotations

import logging
import time
from typing import Any, Sequence
from urllib.parse import quote_plus

from clients.base import BaseWBClient
from config import Settings
from utils.file_utils import write_text


def _extract_products(payload: dict[str, Any]) -> list[dict[str, Any]]:
    return payload.get("products", []) or payload.get("data", {}).get("products", []) or []


class WBBrowserClient(BaseWBClient):
    SEARCH_API_HINTS = (
        "/__internal/search/",
        "/search/exactmatch/",
        "/search",
    )
    CARD_API_HINTS = (
        "/__internal/card/cards/",
        "/card/cards/",
        "/detail",
    )

    def __init__(self, settings: Settings, logger: logging.Logger) -> None:
        self.settings = settings
        self.logger = logger
        self._playwright = None
        self._browser = None
        self._context = None
        self._page = None

    def __enter__(self) -> "WBBrowserClient":
        try:
            from playwright.sync_api import sync_playwright
        except ModuleNotFoundError as exc:
            raise RuntimeError(
                "Browser mode requires the 'playwright' package. Install dependencies first."
            ) from exc

        self._playwright = sync_playwright().start()
        self._browser = self._playwright.chromium.launch(
            headless=self.settings.headless,
            args=["--disable-blink-features=AutomationControlled"],
        )
        self._context = self._browser.new_context(
            locale="ru-RU",
            user_agent=self.settings.http_user_agent,
            viewport={"width": 1440, "height": 900},
        )
        self._page = self._context.new_page()
        self._page.set_default_timeout(30000)
        return self

    def close(self) -> None:
        try:
            if self._context is not None:
                self._context.close()
            if self._browser is not None:
                self._browser.close()
        finally:
            if self._playwright is not None:
                self._playwright.stop()

    @property
    def page(self):
        if self._page is None:
            raise RuntimeError("Browser client is not initialized. Use it inside a context manager.")
        return self._page

    def fetch_search_page(self, query: str, page: int = 1) -> dict[str, Any]:
        url = self.settings.search_url_template.format(query=quote_plus(query), page=page)
        self.logger.info("Opening search page in browser: %s", url)
        payload = self._navigate_and_extract_json(url=url, url_hints=self.SEARCH_API_HINTS)
        if payload is None:
            debug_path = self.settings.debug_dir / f"browser_search_page_{page}_debug.html"
            write_text(debug_path, self.page.content())
            raise RuntimeError(
                f"Browser mode did not capture search JSON for page {page}. Debug saved to {debug_path}."
            )
        return payload

    def fetch_product_details(self, nm_ids: Sequence[int]) -> dict[str, Any]:
        products: list[dict[str, Any]] = []

        for nm_id in nm_ids:
            url = self.settings.product_url_template.format(nm_id=nm_id)
            self.logger.info("Opening product page in browser: %s", url)
            payload = self._navigate_and_extract_json(url=url, url_hints=self.CARD_API_HINTS)
            if payload is None:
                debug_path = self.settings.debug_dir / f"browser_card_{nm_id}_debug.html"
                write_text(debug_path, self.page.content())
                raise RuntimeError(
                    f"Browser mode did not capture detail JSON for nm_id={nm_id}. Debug saved to {debug_path}."
                )
            products.extend(_extract_products(payload))

        return {"data": {"products": products}}

    def _navigate_and_extract_json(self, url: str, url_hints: Sequence[str]) -> dict[str, Any] | None:
        responses: list[Any] = []

        def on_response(response) -> None:
            response_url = response.url.lower()
            if any(hint.lower() in response_url for hint in url_hints):
                responses.append(response)
                self.logger.info("Captured response %s %s", response.status, response.url)

        self.page.on("response", on_response)

        try:
            try:
                self.page.goto(url, wait_until="domcontentloaded")
                self.page.wait_for_load_state("networkidle", timeout=15000)
            except Exception as exc:
                self.logger.warning("Browser navigation warning for %s: %s", url, exc)

            time.sleep(self.settings.browser_wait_seconds)

            for response in responses:
                content_type = response.headers.get("content-type", "")
                if "application/json" not in content_type.lower():
                    continue
                try:
                    return response.json()
                except Exception as exc:
                    self.logger.warning("Failed to decode browser JSON from %s: %s", response.url, exc)

            return None
        finally:
            try:
                self.page.remove_listener("response", on_response)
            except Exception:
                pass
