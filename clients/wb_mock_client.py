from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Sequence

from clients.base import BaseWBClient
from utils.file_utils import read_json


def _extract_products(payload: dict[str, Any]) -> list[dict[str, Any]]:
    return payload.get("products", []) or payload.get("data", {}).get("products", []) or []


class WBMockClient(BaseWBClient):
    def __init__(self, fixtures_dir: Path, logger: logging.Logger) -> None:
        self.fixtures_dir = fixtures_dir
        self.logger = logger
        self._detail_payload_cache: dict[str, Any] | None = None

    def fetch_search_page(self, query: str, page: int = 1) -> dict[str, Any]:
        fixture_path = self.fixtures_dir / f"search_page_{page}.json"
        if not fixture_path.exists():
            raise FileNotFoundError(f"Mock search fixture not found: {fixture_path}")

        self.logger.info("Loading mock search page %s for query '%s'", page, query)
        return read_json(fixture_path)

    def fetch_product_details(self, nm_ids: Sequence[int]) -> dict[str, Any]:
        if self._detail_payload_cache is None:
            fixture_path = self.fixtures_dir / "detail_products.json"
            if not fixture_path.exists():
                raise FileNotFoundError(f"Mock detail fixture not found: {fixture_path}")
            self._detail_payload_cache = read_json(fixture_path)

        requested_ids = {int(nm_id) for nm_id in nm_ids}
        cards = [
            card
            for card in _extract_products(self._detail_payload_cache)
            if isinstance(card.get("id"), int) and card["id"] in requested_ids
        ]

        self.logger.info("Loading %s mock detail cards", len(cards))
        return {"data": {"products": cards}}
