from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent


def _get_bool(name: str, default: bool) -> bool:
    raw_value = os.getenv(name)
    if raw_value is None:
        return default
    return raw_value.strip().lower() not in {"0", "false", "no", "off"}


def _get_optional_int(name: str) -> int | None:
    raw_value = os.getenv(name)
    if raw_value is None or raw_value.strip() == "":
        return None
    return int(raw_value)


@dataclass(frozen=True, slots=True)
class Settings:
    query: str = os.getenv("WB_QUERY", "пальто из натуральной шерсти")
    source_mode: str = os.getenv("WB_SOURCE_MODE", "mock").strip().lower()
    max_pages: int = int(os.getenv("WB_MAX_PAGES", "1"))
    detail_limit: int | None = _get_optional_int("WB_DETAIL_LIMIT")
    detail_batch_size: int = int(os.getenv("WB_DETAIL_BATCH_SIZE", "20"))
    enrich_details: bool = _get_bool("WB_ENRICH_DETAILS", True)
    headless: bool = _get_bool("WB_HEADLESS", True)
    save_debug_payloads: bool = _get_bool("WB_SAVE_DEBUG_PAYLOADS", True)
    debug_dir: Path = BASE_DIR / "debug"
    fixtures_dir: Path = BASE_DIR / "debug" / "fixtures"
    output_dir: Path = BASE_DIR / "output"
    app_log_path: Path = BASE_DIR / "debug" / "app.log"
    browser_wait_seconds: float = float(os.getenv("WB_BROWSER_WAIT_SECONDS", "6"))
    http_timeout_seconds: float = float(os.getenv("WB_HTTP_TIMEOUT_SECONDS", "20"))
    search_url_template: str = os.getenv(
        "WB_SEARCH_URL_TEMPLATE",
        "https://www.wildberries.ru/catalog/0/search.aspx?search={query}&page={page}",
    )
    product_url_template: str = os.getenv(
        "WB_PRODUCT_URL_TEMPLATE",
        "https://www.wildberries.ru/catalog/{nm_id}/detail.aspx",
    )
    http_search_endpoint: str = os.getenv("WB_HTTP_SEARCH_ENDPOINT", "")
    http_detail_endpoint: str = os.getenv("WB_HTTP_DETAIL_ENDPOINT", "")
    http_user_agent: str = os.getenv(
        "WB_HTTP_USER_AGENT",
        (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
    )


settings = Settings()
