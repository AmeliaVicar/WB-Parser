from __future__ import annotations

from typing import Any

from models.product import Product


def extract_products_from_search(payload: dict[str, Any]) -> list[dict[str, Any]]:
    return payload.get("products", []) or payload.get("data", {}).get("products", []) or []


def extract_price(product: dict[str, Any]) -> float | None:
    direct_price = product.get("salePriceU") or product.get("priceU")
    if isinstance(direct_price, (int, float)) and direct_price > 0:
        return round(direct_price / 100, 2)

    prices: list[float] = []
    for size_item in product.get("sizes") or []:
        price_info = size_item.get("price") or {}
        product_price = price_info.get("product")
        basic_price = price_info.get("basic")

        if isinstance(product_price, (int, float)) and product_price > 0:
            prices.append(product_price / 100)
        elif isinstance(basic_price, (int, float)) and basic_price > 0:
            prices.append(basic_price / 100)

    if not prices:
        return None
    return round(min(prices), 2)


def extract_size_names(product: dict[str, Any]) -> list[str]:
    sizes: list[str] = []
    for size_item in product.get("sizes") or []:
        size_name = size_item.get("name") or size_item.get("origName")
        if size_name:
            sizes.append(str(size_name))
    return list(dict.fromkeys(sizes))


def parse_search_product(raw_product: dict[str, Any]) -> Product:
    article = raw_product.get("id")
    supplier_id = raw_product.get("supplierId")

    return Product(
        article=article if isinstance(article, int) else None,
        nm_id=article if isinstance(article, int) else None,
        title=raw_product.get("name"),
        product_url=(
            f"https://www.wildberries.ru/catalog/{article}/detail.aspx"
            if isinstance(article, int)
            else None
        ),
        price=extract_price(raw_product),
        description=None,
        image_urls=[],
        characteristics={},
        seller_name=raw_product.get("supplier"),
        seller_url=(
            f"https://www.wildberries.ru/seller/{supplier_id}"
            if isinstance(supplier_id, int)
            else None
        ),
        sizes=extract_size_names(raw_product),
        stock_total=raw_product.get("totalQuantity")
        if isinstance(raw_product.get("totalQuantity"), int)
        else None,
        rating=raw_product.get("reviewRating")
        or raw_product.get("nmReviewRating")
        or raw_product.get("rating"),
        reviews_count=raw_product.get("feedbacks") or raw_product.get("nmFeedbacks"),
        country=None,
    )
