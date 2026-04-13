from __future__ import annotations

import logging
from typing import Sequence
from urllib.parse import quote_plus

from clients.base import BaseWBClient
from config import Settings
from utils.file_utils import write_json, write_text


class WBHttpClient(BaseWBClient):
    def __init__(self, settings: Settings, logger: logging.Logger) -> None:
        self.settings = settings
        self.logger = logger
        self._session = None

    @property
    def session(self):
        if self._session is None:
            try:
                import requests
            except ModuleNotFoundError as exc:
                raise RuntimeError(
                    "HTTP mode requires the 'requests' package. Install dependencies first."
                ) from exc

            self._session = requests.Session()
            self._session.headers.update(
                {
                    "Accept": "application/json,text/plain,*/*",
                    "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8",
                    "User-Agent": self.settings.http_user_agent,
                }
            )

        return self._session

    def close(self) -> None:
        if self._session is not None:
            self._session.close()

    def fetch_search_page(self, query: str, page: int = 1) -> dict:
        if not self.settings.http_search_endpoint:
            raise RuntimeError(
                "HTTP mode is configured, but WB_HTTP_SEARCH_ENDPOINT is empty. "
                "Add the actual JSON endpoint before using live HTTP mode."
            )

        url = self.settings.http_search_endpoint.format(query=quote_plus(query), page=page)
        return self._fetch_json(url=url, debug_name=f"http_search_page_{page}")

    def fetch_product_details(self, nm_ids: Sequence[int]) -> dict:
        if not self.settings.http_detail_endpoint:
            raise RuntimeError(
                "HTTP mode is configured, but WB_HTTP_DETAIL_ENDPOINT is empty. "
                "Add the actual JSON endpoint before using live HTTP mode."
            )

        ids = ",".join(str(nm_id) for nm_id in nm_ids)
        url = self.settings.http_detail_endpoint.format(ids=ids, nm_ids=ids)
        return self._fetch_json(url=url, debug_name="http_detail_batch")

    def _fetch_json(self, url: str, debug_name: str) -> dict:
        self.logger.info("HTTP GET %s", url)
        response = self.session.get(url, timeout=self.settings.http_timeout_seconds)
        content_type = response.headers.get("Content-Type", "")

        if response.status_code == 498:
            debug_path = self.settings.debug_dir / f"{debug_name}_498_response.html"
            write_text(debug_path, response.text)
            raise RuntimeError(
                f"Wildberries anti-bot returned HTTP 498 for {url}. Debug saved to {debug_path}."
            )

        if "application/json" not in content_type.lower():
            debug_path = self.settings.debug_dir / f"{debug_name}_unexpected_response.html"
            write_text(debug_path, response.text)
            raise RuntimeError(
                f"Expected JSON from {url}, got '{content_type or 'unknown'}'. Debug saved to {debug_path}."
            )

        payload = response.json()
        if self.settings.save_debug_payloads:
            write_json(self.settings.debug_dir / f"{debug_name}_raw_response.json", payload)
        return payload
