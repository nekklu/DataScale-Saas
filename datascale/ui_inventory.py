import sqlite3

import pandas as pd
import streamlit as st

from .db import create_item, delete_item, fetch_inventory, update_quantity


def inventory_page(conn: sqlite3.Connection) -> None:
    st.subheader("📦 Управление запасами (SQL)")

    inv = fetch_inventory(conn)
    if not inv.empty:
        view = inv.copy()
        view["total"] = view["quantity"] * view["price"]
        view = view.rename(
            columns={
                "id": "ID",
                "name": "Название",
                "sku": "Артикул",
                "quantity": "Количество",
                "price": "Цена (₽)",
                "total": "Стоимость позиции (₽)",
            }
        )
        st.dataframe(view, use_container_width=True, hide_index=True)

        low_stock = inv[inv["quantity"] < 5]
        if not low_stock.empty:
            st.markdown("#### Товары с низким остатком")
            st.dataframe(
                low_stock.rename(
                    columns={
                        "id": "ID",
                        "name": "Название",
                        "sku": "Артикул",
                        "quantity": "Количество",
                        "price": "Цена (₽)",
                    }
                ),
                use_container_width=True,
                hide_index=True,
            )
    else:
        st.info("Склад пуст. Добавьте первый товар ниже.")

    st.divider()
    st.markdown("#### Добавить товар")

    with st.form("create_item", clear_on_submit=True):
        col1, col2 = st.columns(2)
        name = col1.text_input("Название", placeholder="Например: Клавиатура")
        sku = col2.text_input("Артикул", placeholder="Например: KB-123")
        col3, col4 = st.columns(2)
        quantity = col3.number_input("Количество", min_value=0, step=1, value=0)
        price = col4.number_input("Цена", min_value=0.0, step=10.0, value=0.0, format="%.2f")
        submitted = st.form_submit_button("Добавить")

        if submitted:
            if not name.strip() or not sku.strip():
                st.error("Заполните «Название» и «Артикул».")
            else:
                try:
                    create_item(
                        conn,
                        name=name,
                        sku=sku,
                        quantity=int(quantity),
                        price=float(price),
                    )
                    st.success("Товар добавлен.")
                    st.rerun()
                except sqlite3.IntegrityError:
                    st.error("Артикул должен быть уникальным. Такой артикул уже существует.")

    st.divider()
    st.markdown("#### Удалить товар")

    inv2 = fetch_inventory(conn)
    if inv2.empty:
        st.info("Нечего удалять — склад пуст.")
        return

    options = [
        {"id": int(r["id"]), "label": f'#{int(r["id"])} — {r["name"]} (Арт: {r["sku"]})'}
        for r in inv2.to_dict(orient="records")
    ]
    selected_label = st.selectbox(
        "Выберите товар для удаления",
        options=[o["label"] for o in options],
    )
    selected_id = next(o["id"] for o in options if o["label"] == selected_label)

    if st.button("Удалить", type="primary"):
        delete_item(conn, item_id=selected_id)
        st.success("Товар удалён.")
        st.rerun()

    st.divider()
    st.markdown("#### Быстрое изменение количества")

    inv3 = fetch_inventory(conn)
    if inv3.empty:
        st.info("Нет товаров для изменения остатков.")
        return

    options2 = [
        {"id": int(r["id"]), "label": f'#{int(r["id"])} — {r["name"]} (Арт: {r["sku"]}, сейчас {r["quantity"]})'}
        for r in inv3.to_dict(orient="records")
    ]
    selected_label2 = st.selectbox(
        "Выберите товар",
        options=[o["label"] for o in options2],
        key="update_select",
    )
    selected_id2 = next(o["id"] for o in options2 if o["label"] == selected_label2)

    current_row = inv3[inv3["id"] == selected_id2].iloc[0]
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        new_qty = st.number_input(
            "Новое количество",
            min_value=0,
            step=1,
            value=int(current_row["quantity"]),
            key="new_qty_input",
        )
    with col_b:
        if st.button("Сохранить количество"):
            update_quantity(conn, item_id=selected_id2, new_quantity=int(new_qty))
            st.success("Количество обновлено.")
            st.rerun()
    with col_c:
        st.caption("Все изменения пишутся в журнал логов (NoSQL).")

