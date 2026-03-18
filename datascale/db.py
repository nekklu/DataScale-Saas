from __future__ import annotations

import sqlite3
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

