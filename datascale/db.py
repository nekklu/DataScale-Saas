from __future__ import annotations

import sqlite3
import random
import string
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

import pandas as pd
from tinydb import TinyDB

APP_DIR = Path(__file__).resolve().parent.parent
SQLITE_PATH = APP_DIR / "datascale.db"
TINYDB_PATH = APP_DIR / "nosql_logs.json"

Action = Literal["CREATE", "DELETE", "UPDATE"]


@dataclass(frozen=True)
class LogRecord:
    action: Action
    item: str
    timestamp: str
    meta: dict[str, Any]


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def get_db() -> TinyDB:
    return TinyDB(TINYDB_PATH.as_posix(), ensure_ascii=False, indent=2)


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(SQLITE_PATH.as_posix(), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_sqlite(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            sku TEXT NOT NULL UNIQUE,
            quantity INTEGER NOT NULL CHECK(quantity >= 0),
            price REAL NOT NULL CHECK(price >= 0)
        );
        """
    )
    conn.commit()


def log_action(action: Action, item: str, meta: dict[str, Any]) -> None:
    db = get_db()
    record = LogRecord(action=action, item=item, timestamp=now_iso(), meta=meta)
    db.insert(asdict(record))


def fetch_inventory(conn: sqlite3.Connection) -> pd.DataFrame:
    rows = conn.execute(
        "SELECT id, name, sku, quantity, price FROM inventory ORDER BY id DESC"
    ).fetchall()
    if not rows:
        return pd.DataFrame(columns=["id", "name", "sku", "quantity", "price"])
    return pd.DataFrame([dict(r) for r in rows])


def create_item(
    conn: sqlite3.Connection, *, name: str, sku: str, quantity: int, price: float
) -> None:
    conn.execute(
        "INSERT INTO inventory (name, sku, quantity, price) VALUES (?, ?, ?, ?)",
        (name.strip(), sku.strip(), int(quantity), float(price)),
    )
    conn.commit()

    log_action(
        "CREATE",
        name.strip(),
        {"sku": sku.strip(), "quantity": int(quantity), "price": float(price)},
    )


def delete_item(conn: sqlite3.Connection, *, item_id: int) -> None:
    row = conn.execute(
        "SELECT id, name, sku, quantity, price FROM inventory WHERE id = ?",
        (int(item_id),),
    ).fetchone()
    if row is None:
        return

    conn.execute("DELETE FROM inventory WHERE id = ?", (int(item_id),))
    conn.commit()

    log_action(
        "DELETE",
        str(row["name"]),
        {
            "id": int(row["id"]),
            "sku": str(row["sku"]),
            "quantity": int(row["quantity"]),
            "price": float(row["price"]),
        },
    )


def update_quantity(conn: sqlite3.Connection, *, item_id: int, new_quantity: int) -> None:
    row = conn.execute(
        "SELECT id, name, sku, quantity FROM inventory WHERE id = ?",
        (int(item_id),),
    ).fetchone()
    if row is None or int(new_quantity) < 0:
        return

    conn.execute(
        "UPDATE inventory SET quantity = ? WHERE id = ?",
        (int(new_quantity), int(item_id)),
    )
    conn.commit()

    log_action(
        "UPDATE",
        str(row["name"]),
        {
            "id": int(row["id"]),
            "sku": str(row["sku"]),
            "old_quantity": int(row["quantity"]),
            "new_quantity": int(new_quantity),
        },
    )


def compute_metrics(inv: pd.DataFrame) -> dict[str, Any]:
    if inv.empty:
        return {
            "total_value": 0.0,
            "unique_items": 0,
            "low_stock": 0,
            "total_units": 0,
            "avg_price": 0.0,
        }
    total_value = float((inv["quantity"] * inv["price"]).sum())
    unique_items = int(inv.shape[0])
    low_stock = int((inv["quantity"] < 5).sum())
    total_units = int(inv["quantity"].sum())
    avg_price = float(inv["price"].mean()) if unique_items > 0 else 0.0
    return {
        "total_value": total_value,
        "unique_items": unique_items,
        "low_stock": low_stock,
        "total_units": total_units,
        "avg_price": avg_price,
    }


def is_inventory_empty(conn: sqlite3.Connection) -> bool:
    row = conn.execute("SELECT COUNT(1) AS c FROM inventory").fetchone()
    return row is None or int(row["c"]) == 0


def seed_demo_data(conn: sqlite3.Connection, *, force: bool = False, n: int = 100) -> None:
    """
    Заполняет БД демо-данными для презентации.

    - Идемпотентность: если товары уже есть и force=False — ничего не делаем.
    - Демонстрирует Polyglot Persistence: записи в SQLite + документы логов в TinyDB.
    """
    init_sqlite(conn)

    if not force and not is_inventory_empty(conn):
        return

    if force:
        conn.execute("DELETE FROM inventory")
        conn.commit()

    def make_sku(prefix: str) -> str:
        tail = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
        return f"{prefix}-{tail}"

    adjectives = [
        "Премиум",
        "Классический",
        "Компактный",
        "Усиленный",
        "Эконом",
        "Профессиональный",
        "Универсальный",
        "Смарт",
        "Эко",
        "Стандарт",
    ]
    nouns = [
        "Кофе",
        "Чай",
        "Сироп",
        "Молоко",
        "Сахар",
        "Крышки",
        "Стаканы",
        "Салфетки",
        "Топпинг",
        "Термокружка",
        "Фильтры",
        "Ложки",
        "Перчатки",
        "Пакеты",
        "Вода",
        "Лента кассовая",
        "Снэк",
        "Шоколад",
        "Печенье",
        "Панини",
        "Терминал оплаты",
        "Сканер штрихкода",
        "Принтер этикеток",
        "Этикетки",
        "Маркер",
    ]
    units = ["шт.", "уп.", "кг", "л", "мл", "г"]
    prefixes = ["INV", "SKU", "PRD", "ITM", "DS"]

    demo_items: list[dict[str, Any]] = []
    used_skus: set[str] = set()
    target = max(1, int(n))

    while len(demo_items) < target:
        noun = random.choice(nouns)
        adj = random.choice(adjectives)
        unit = random.choice(units)
        amount = random.choice([50, 100, 200, 250, 300, 500, 750, 1000, 1500])
        name = f"{noun} {adj} {amount}{unit}"
        prefix = random.choice(prefixes)
        sku = make_sku(prefix)
        if sku in used_skus:
            continue
        used_skus.add(sku)

        quantity = random.randint(0, 40)
        price = round(random.uniform(25.0, 19999.0), 2)
        demo_items.append({"name": name, "sku": sku, "quantity": quantity, "price": price})

    # Заполняем SQLite и пишем CREATE-логи в TinyDB.
    for item in demo_items:
        try:
            create_item(conn, **item)
        except sqlite3.IntegrityError:
            # Если пользователь вручную уже добавлял эти SKU — просто пропускаем.
            continue

    # Несколько UPDATE для демонстрации истории изменений.
    rows = conn.execute("SELECT id, sku, quantity FROM inventory ORDER BY id ASC").fetchall()
    sku_to_id = {str(r["sku"]): int(r["id"]) for r in rows}
    sku_to_qty = {str(r["sku"]): int(r["quantity"]) for r in rows}

    if sku_to_id:
        sample_skus = random.sample(list(sku_to_id.keys()), k=min(12, len(sku_to_id)))
        for sku in sample_skus:
            current = sku_to_qty[sku]
            delta = random.choice([-5, -2, -1, +1, +2, +5, +10])
            new_q = max(0, current + int(delta))
            update_quantity(conn, item_id=sku_to_id[sku], new_quantity=new_q)

