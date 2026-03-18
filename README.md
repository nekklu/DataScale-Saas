# DataScale (MVP) — Streamlit

Это MVP облачной SaaS-платформы складского учёта для микробизнеса с гибридным хранением данных:

- **SQLite (`datascale.db`)** — строгие транзакции и остатки (таблица `inventory`)
- **TinyDB (`nosql_logs.json`)** — документоориентированные логи действий (имитация NoSQL)

## Структура проекта

- `app.py` — точка входа (навигация + подключение страниц)
- `datascale/db.py` — SQLite (инвентарь) + TinyDB (логи), CRUD и метрики
- `datascale/ui_dashboard.py` — дашборд (метрики + графики Plotly)
- `datascale/ui_inventory.py` — управление запасами (таблица, добавление/удаление, быстрое изменение количества)
- `datascale/ui_logs.py` — системные логи (NoSQL)
- `datascale/theme.py` — стили и оформление

## Запуск

### Вариант A — через Poetry (рекомендуется)

1) Установите Poetry (если ещё не установлен):

```bash
pip install poetry
```

2) Установите зависимости и создайте виртуальное окружение:

```bash
poetry install
```

3) Вход в виртуальное окружение:

```bash
poetry shell
```

4) Запуск приложения:

```bash
streamlit run app.py
```

Если не хотите «входить» в окружение, можно запускать так:

```bash
poetry run streamlit run app.py
```

### Вариант B — без Poetry (pip)

1) Установите зависимости:

```bash
pip install -r requirements.txt
```

2) Запустите приложение:

```bash
streamlit run app.py
```

После первого запуска рядом появятся файлы баз данных: `datascale.db` и `nosql_logs.json`.

