# ParserWB

Парсер каталога Wildberries по поисковому запросу с разделением на независимые слои:

- получение сырых данных;
- парсинг и нормализация;
- экспорт и debug-артефакты.

Проект доведен до состояния тестового задания с воспроизводимым `mock`-режимом. Он позволяет показать рабочий пайплайн даже в среде, где live-доступ к Wildberries ограничен антибот-защитой.

## Возможности

- поиск товаров по запросу;
- сбор базовых полей из search-ответа;
- обогащение товара деталями карточки;
- экспорт результата в JSON, CSV и XLSX;
- debug-логи и сохранение raw payload-файлов;
- три режима источника данных: `mock`, `http`, `browser`.

## Текущее состояние live-доступа

В проекте зафиксирован реальный инфраструктурный блокер:

- актуальные search/detail URL были найдены и проверены;
- логика парсинга JSON отделена от транспорта;
- прямой доступ к боевым данным Wildberries в текущей среде нестабилен из-за антибот-защиты;
- `requests` может получать `498` или HTML вместо JSON;
- `Playwright` в текущей среде тоже может попадать на антибот-страницу.

Поэтому:

- `mock`-режим является стабильным и демонстрационным;
- `http` и `browser` оставлены как расширяемые live-режимы с честной диагностикой;
- core-логика парсинга и экспорта проверяется локально без сети.

## Структура проекта

```text
ParserWB/
├── main.py
├── config.py
├── requirements.txt
├── README.md
├── .gitignore
├── clients/
├── parsers/
├── services/
├── models/
├── utils/
├── debug/
│   └── fixtures/
├── output/
└── tests/
```

Ключевые папки:

- `clients/` — источники данных (`mock`, `http`, `browser`);
- `parsers/` — чистый разбор search/detail JSON;
- `services/` — orchestration и экспорт;
- `models/` — единая модель товара;
- `debug/` — fixtures, логи и raw payload-файлы;
- `output/` — итоговые артефакты;
- `tests/` — unit-тесты парсеров.

## Установка

```bash
pip install -r requirements.txt
```

## Запуск

Базовый воспроизводимый запуск:

```bash
python main.py
```

По умолчанию используется `mock`-режим.

## Конфигурация

Настройка идет через `config.py` и переменные окружения.

Основные параметры:

- `WB_QUERY` — поисковый запрос;
- `WB_SOURCE_MODE` — `mock`, `http`, `browser`;
- `WB_MAX_PAGES` — число страниц поиска;
- `WB_DETAIL_LIMIT` — лимит карточек для обогащения;
- `WB_ENRICH_DETAILS` — включить детализацию;
- `WB_HEADLESS` — headless-режим браузера;
- `WB_HTTP_SEARCH_ENDPOINT` — JSON endpoint для search в `http`-режиме;
- `WB_HTTP_DETAIL_ENDPOINT` — JSON endpoint для detail в `http`-режиме.

Примеры:

```bash
set WB_SOURCE_MODE=mock
set WB_QUERY=шерстяное пальто
python main.py
```

```bash
set WB_SOURCE_MODE=http
set WB_HTTP_SEARCH_ENDPOINT=https://...
set WB_HTTP_DETAIL_ENDPOINT=https://...
python main.py
```

## Режимы источника данных

### `mock`

Читает сохраненные fixtures из `debug/fixtures/`.

Используется для:

- локальной разработки;
- тестирования парсеров без сети;
- демонстрации законченного пайплайна.

### `http`

Работает через `requests`, но требует актуальных JSON endpoint-ов и может упираться в антибот-защиту.

Что происходит при проблемах:

- сохраняется debug-ответ;
- логируется код статуса;
- при HTML/498 выбрасывается понятная ошибка.

### `browser`

Работает через Playwright и пытается перехватить JSON при открытии страниц поиска и карточек.

Режим экспериментальный:

- в некоторых средах помогает;
- в некоторых тоже получает антибот-страницу.

## Ограничения

- Wildberries использует антибот-защиту;
- live scraping через `requests` может возвращать `498`;
- browser-режим может требовать прогретый профиль, cookies, прокси или другую инфраструктуру;
- стабильность тестового задания обеспечивается через `mock`-режим.

## Пример результата

Основной файл для отправки можно брать из `output/products.xlsx`.

JSON-файл `output/products.json` содержит список объектов вида:

```json
{
  "article": 12345678,
  "nm_id": 12345678,
  "title": "Шерстяное пальто Aurora",
  "product_url": "https://www.wildberries.ru/catalog/12345678/detail.aspx",
  "price": 15999.0,
  "description": "Демисезонное пальто из смесовой шерсти с поясом.",
  "image_urls": [
    "https://basket-123.wbbasket.ru/vol12345/part123456/12345678/images/big/1.webp"
  ],
  "characteristics": {
    "Состав": "шерсть 70%, полиэстер 30%"
  },
  "seller_name": "Aurora Wool",
  "seller_url": "https://www.wildberries.ru/seller/10001",
  "sizes": [
    "42",
    "44"
  ],
  "stock_total": 12,
  "rating": 4.8,
  "reviews_count": 127,
  "country": "Россия"
}
```

## Тесты

```bash
python -m unittest discover -v
```

## Рекомендованный порядок сдачи в GitHub

1. Проверить `python main.py`.
2. Проверить `python -m unittest discover -v`.
3. Убедиться, что README честно описывает ограничения.
4. Добавить `.gitignore`.
5. Сделать осмысленные коммиты.
6. Загрузить проект в GitHub.
