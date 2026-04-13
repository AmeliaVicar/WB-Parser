from __future__ import annotations

from clients import build_client
from config import settings
from services.catalog_service import CatalogService
from services.export_service import save_products_csv, save_products_json, save_products_xlsx
from utils.logger import configure_logging


def main() -> None:
    logger = configure_logging(settings.app_log_path)
    logger.info("Starting ParserWB in %s mode", settings.source_mode)
    logger.info("Query: %s", settings.query)

    with build_client(settings=settings, logger=logger) as client:
        service = CatalogService(client=client, settings=settings, logger=logger)
        products = service.collect_catalog()

    json_path = save_products_json(products, settings.output_dir / "products.json")
    csv_path = save_products_csv(products, settings.output_dir / "products.csv")
    xlsx_path = save_products_xlsx(products, settings.output_dir / "products.xlsx")

    logger.info("Exported %s products to %s, %s, and %s", len(products), json_path, csv_path, xlsx_path)
    print(
        f"Collected {len(products)} products in {settings.source_mode} mode. "
        f"JSON: {json_path} | CSV: {csv_path} | XLSX: {xlsx_path}"
    )


if __name__ == "__main__":
    main()
