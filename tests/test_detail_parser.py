from __future__ import annotations

import unittest
from pathlib import Path

from models.product import Product
from parsers.detail_parser import (
    build_image_urls,
    enrich_product_from_detail,
    extract_characteristics,
    extract_country,
    extract_products_from_detail,
    extract_sizes_and_stock,
)
from utils.file_utils import read_json


FIXTURES_DIR = Path(__file__).resolve().parents[1] / "debug" / "fixtures"


class DetailParserTests(unittest.TestCase):
    def test_extract_characteristics_and_country(self) -> None:
        payload = read_json(FIXTURES_DIR / "detail_products.json")
        card = extract_products_from_detail(payload)[0]
        characteristics = extract_characteristics(card)

        self.assertEqual(characteristics["Состав"], "шерсть 70%, полиэстер 30%")
        self.assertEqual(extract_country(characteristics), "Россия")

    def test_extract_sizes_and_stock(self) -> None:
        payload = read_json(FIXTURES_DIR / "detail_products.json")
        card = extract_products_from_detail(payload)[1]
        sizes, stock_total = extract_sizes_and_stock(card)

        self.assertEqual(sizes, ["44", "46"])
        self.assertEqual(stock_total, 4)

    def test_enrich_product_from_detail(self) -> None:
        payload = read_json(FIXTURES_DIR / "detail_products.json")
        card = extract_products_from_detail(payload)[0]
        product = Product(article=12345678, nm_id=12345678, title="Шерстяное пальто Aurora")

        enrich_product_from_detail(product, card)

        self.assertIn("Демисезонное пальто", product.description)
        self.assertEqual(product.country, "Россия")
        self.assertEqual(product.seller_name, "Aurora Wool")
        self.assertEqual(len(product.image_urls), 3)

    def test_build_image_urls(self) -> None:
        image_urls = build_image_urls(12345678, count=2)

        self.assertEqual(len(image_urls), 2)
        self.assertTrue(image_urls[0].endswith("/1.webp"))


if __name__ == "__main__":
    unittest.main()
