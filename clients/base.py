from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Sequence


class BaseWBClient(ABC):
    def __enter__(self) -> "BaseWBClient":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def close(self) -> None:
        return None

    @abstractmethod
    def fetch_search_page(self, query: str, page: int = 1) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def fetch_product_details(self, nm_ids: Sequence[int]) -> dict[str, Any]:
        raise NotImplementedError
