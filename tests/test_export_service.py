from __future__ import annotations

import unittest
from pathlib import Path
from zipfile import ZipFile

from models.product import Product
from services.export_service import save_products_xlsx


class ExportServiceTests(unittest.TestCase):
    def test_save_products_xlsx_creates_workbook_archive(self) -> None:
        product = Product(
            article=12345678,
            nm_id=12345678,
            title="Шерстяное пальто Aurora",
            product_url="https://www.wildberries.ru/catalog/12345678/detail.aspx",
            price=15999.0,
            seller_name="Aurora Wool",
            stock_total=12,
            country="Россия",
        )

        xlsx_path = Path(__file__).resolve().parents[1] / "output" / "test_products.xlsx"
        save_products_xlsx([product], xlsx_path)

        self.assertTrue(xlsx_path.exists())

        with ZipFile(xlsx_path) as workbook:
            members = set(workbook.namelist())
            self.assertIn("[Content_Types].xml", members)
            self.assertIn("xl/workbook.xml", members)
            self.assertIn("xl/worksheets/sheet1.xml", members)


if __name__ == "__main__":
    unittest.main()
