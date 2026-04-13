from __future__ import annotations

import unittest
from pathlib import Path

from parsers.search_parser import extract_products_from_search, parse_search_product
from utils.file_utils import read_json


FIXTURES_DIR = Path(__file__).resolve().parents[1] / "debug" / "fixtures"


class SearchParserTests(unittest.TestCase):
    def test_extract_products_from_search(self) -> None:
        payload = read_json(FIXTURES_DIR / "search_page_1.json")
        products = extract_products_from_search(payload)

        self.assertEqual(len(products), 3)
        self.assertEqual(products[0]["id"], 12345678)

    def test_parse_search_product(self) -> None:
        payload = read_json(FIXTURES_DIR / "search_page_1.json")
        raw_product = extract_products_from_search(payload)[0]
        product = parse_search_product(raw_product)

        self.assertEqual(product.article, 12345678)
        self.assertEqual(product.nm_id, 12345678)
        self.assertEqual(product.title, "Шерстяное пальто Aurora")
        self.assertEqual(product.price, 15999.0)
        self.assertEqual(product.seller_name, "Aurora Wool")
        self.assertEqual(product.sizes, ["42", "44"])
        self.assertEqual(product.stock_total, 12)


if __name__ == "__main__":
    unittest.main()
