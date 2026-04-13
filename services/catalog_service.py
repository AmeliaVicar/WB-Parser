from __future__ import annotations

import logging
from typing import Iterable

from clients.base import BaseWBClient
from config import Settings
from models.product import Product
from parsers.detail_parser import enrich_product_from_detail, extract_products_from_detail
from parsers.search_parser import extract_products_from_search, parse_search_product
from utils.file_utils import write_json


def chunked(items: list[int], chunk_size: int) -> Iterable[list[int]]:
    for index in range(0, len(items), chunk_size):
        yield items[index : index + chunk_size]


class CatalogService:
    def __init__(self, client: BaseWBClient, settings: Settings, logger: logging.Logger) -> None:
        self.client = client
        self.settings = settings
        self.logger = logger

    def collect_catalog(self) -> list[Product]:
        catalog = self.collect_search_catalog(query=self.settings.query)

        if self.settings.enrich_details and catalog:
            self.enrich_catalog_with_details(catalog)

        return catalog

    def collect_search_catalog(self, query: str) -> list[Product]:
        seen_articles: set[int] = set()
        catalog: list[Product] = []

        for page in range(1, self.settings.max_pages + 1):
            payload = self.client.fetch_search_page(query=query, page=page)
            self._save_debug_payload(f"search_page_{page}_raw_response.json", payload)

            raw_products = extract_products_from_search(payload)
            self.logger.info("Search page %s returned %s raw products", page, len(raw_products))

            if not raw_products:
                self.logger.warning("Search page %s returned no products", page)
                continue

            for raw_product in raw_products:
                product = parse_search_product(raw_product)
                if product.article is None:
                    self.logger.warning("Skipping product without article: %s", raw_product)
                    continue
                if product.article in seen_articles:
                    continue

                seen_articles.add(product.article)
                catalog.append(product)

        self.logger.info("Collected %s unique products from search", len(catalog))
        return catalog

    def enrich_catalog_with_details(self, catalog: list[Product]) -> list[Product]:
        targets = catalog[: self.settings.detail_limit] if self.settings.detail_limit else catalog
        record_by_nm_id = {product.nm_id: product for product in targets if product.nm_id is not None}
        nm_ids = list(record_by_nm_id.keys())

        if not nm_ids:
            self.logger.warning("No products available for detail enrichment")
            return catalog

        total_batches = (len(nm_ids) + self.settings.detail_batch_size - 1) // self.settings.detail_batch_size
        for batch_number, nm_chunk in enumerate(chunked(nm_ids, self.settings.detail_batch_size), start=1):
            self.logger.info(
                "Fetching detail batch %s/%s for %s products",
                batch_number,
                total_batches,
                len(nm_chunk),
            )
            payload = self.client.fetch_product_details(nm_chunk)
            self._save_debug_payload(f"detail_batch_{batch_number}_raw_response.json", payload)

            cards = extract_products_from_detail(payload)
            if not cards:
                self.logger.warning("Detail batch %s returned no cards", batch_number)
                continue

            for card in cards:
                nm_id = card.get("id")
                if not isinstance(nm_id, int):
                    self.logger.warning("Skipping detail card without integer id: %s", card)
                    continue

                product = record_by_nm_id.get(nm_id)
                if product is None:
                    continue

                enrich_product_from_detail(product, card)

        self.logger.info("Detail enrichment completed")
        return catalog

    def _save_debug_payload(self, file_name: str, payload: dict) -> None:
        if not self.settings.save_debug_payloads:
            return
        write_json(self.settings.debug_dir / file_name, payload)
