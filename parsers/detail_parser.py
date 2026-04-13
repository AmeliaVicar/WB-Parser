from __future__ import annotations

from typing import Any

from models.product import Product
from parsers.search_parser import extract_price


def extract_products_from_detail(payload: dict[str, Any]) -> list[dict[str, Any]]:
    return payload.get("products", []) or payload.get("data", {}).get("products", []) or []


def build_image_urls(article: int | None, count: int = 5) -> list[str]:
    if not isinstance(article, int):
        return []

    basket = article // 100000
    vol = article // 1000
    part = article // 100

    return [
        f"https://basket-{basket:02d}.wbbasket.ru/vol{vol}/part{part}/{article}/images/big/{index}.webp"
        for index in range(1, count + 1)
    ]


def extract_characteristics(product: dict[str, Any]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    options = product.get("options") or product.get("characteristics") or []

    if isinstance(options, dict):
        return {str(key): value for key, value in options.items()}

    for item in options:
        if not isinstance(item, dict):
            continue

        name = item.get("name") or item.get("key")
        value = item.get("value") or item.get("text")
        if name:
            result[str(name)] = value

    return result


def extract_sizes_and_stock(product: dict[str, Any]) -> tuple[list[str], int | None]:
    sizes: list[str] = []
    total_stock = product.get("totalQuantity") if isinstance(product.get("totalQuantity"), int) else None

    summed_stock = 0
    has_stock_data = False

    for size_item in product.get("sizes") or []:
        size_name = size_item.get("name") or size_item.get("origName")
        if size_name:
            sizes.append(str(size_name))

        for stock in size_item.get("stocks") or []:
            qty = stock.get("qty")
            if isinstance(qty, int):
                summed_stock += qty
                has_stock_data = True

    if total_stock is None and has_stock_data:
        total_stock = summed_stock

    return list(dict.fromkeys(sizes)), total_stock


def extract_country(characteristics: dict[str, Any]) -> str | None:
    for key, value in characteristics.items():
        if "страна" in str(key).strip().lower():
            return str(value) if value is not None else None
    return None


def enrich_product_from_detail(product: Product, raw_detail: dict[str, Any]) -> Product:
    characteristics = extract_characteristics(raw_detail)
    sizes, stock_total = extract_sizes_and_stock(raw_detail)
    country = extract_country(characteristics)

    product.description = raw_detail.get("description") or product.description
    product.characteristics = characteristics or product.characteristics
    product.sizes = sizes or product.sizes
    product.stock_total = stock_total
    product.country = country

    if product.price is None:
        product.price = extract_price(raw_detail)

    product.rating = (
        raw_detail.get("reviewRating")
        or raw_detail.get("nmReviewRating")
        or raw_detail.get("rating")
        or product.rating
    )
    product.reviews_count = raw_detail.get("feedbacks") or raw_detail.get("nmFeedbacks") or product.reviews_count
    product.seller_name = raw_detail.get("supplier") or product.seller_name

    supplier_id = raw_detail.get("supplierId")
    if isinstance(supplier_id, int):
        product.seller_url = f"https://www.wildberries.ru/seller/{supplier_id}"

    image_count = raw_detail.get("pics")
    if isinstance(image_count, int) and image_count > 0:
        product.image_urls = build_image_urls(product.article, image_count)
    elif not product.image_urls:
        product.image_urls = build_image_urls(product.article, 5)

    return product
