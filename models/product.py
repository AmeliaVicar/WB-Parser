from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(slots=True)
class Product:
    article: int | None = None
    nm_id: int | None = None
    title: str | None = None
    product_url: str | None = None
    price: float | None = None
    description: str | None = None
    image_urls: list[str] = field(default_factory=list)
    characteristics: dict[str, Any] = field(default_factory=dict)
    seller_name: str | None = None
    seller_url: str | None = None
    sizes: list[str] = field(default_factory=list)
    stock_total: int | None = None
    rating: float | int | None = None
    reviews_count: int | None = None
    country: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
