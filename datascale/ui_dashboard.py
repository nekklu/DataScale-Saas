import plotly.express as px
import streamlit as st
import pandas as pd

from .db import compute_metrics, fetch_inventory
from .utils import format_rub


def dashboard_page(conn) -> None:
    st.subheader("📊 Дашборд (Аналитика)")

    inv = fetch_inventory(conn)
    metrics = compute_metrics(inv)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Общая стоимость склада", format_rub(metrics["total_value"]))
        st.metric("Всего единиц товара", metrics["total_units"])
    with c2:
        st.metric("Количество уникальных товаров", metrics["unique_items"])
        st.metric("Средняя цена позиции", format_rub(metrics["avg_price"]))
    with c3:
        st.metric("Товары, которые заканчиваются (qty < 5)", metrics["low_stock"])

    st.divider()
    st.markdown("#### Структура стоимости склада")

    if inv.empty:
        st.info("Пока нет товаров. Добавьте позиции в разделе «Управление запасами (SQL)».")
        return

    df = inv.copy()
    df["total"] = df["quantity"] * df["price"]
    df = df[df["total"] > 0]

    if df.empty:
        st.info("Есть товары, но их стоимость равна нулю. Укажите цену и количество.")
        return

    left, right = st.columns(2)

    with left:
        top_n = 10
        df_sorted = df.sort_values("total", ascending=False)
        if df_sorted.shape[0] > top_n:
            top = df_sorted.head(top_n)
            rest_total = float(df_sorted.iloc[top_n:]["total"].sum())
            rest = df_sorted.iloc[top_n:].assign(name="Остальные").groupby("name")[
                "total"
            ].sum().reset_index()
            chart_df = pd.concat(
                [top[["name", "total"]].reset_index(drop=True), rest],
                ignore_index=True,
            )
        else:
            chart_df = df_sorted[["name", "total"]]

        fig = px.pie(
            chart_df,
            names="name",
            values="total",
            hole=0.55,
        )
        fig.update_traces(textposition="inside", textinfo="percent+label")
        fig.update_layout(margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.markdown("#### Топ-10 по количеству")
        qty_df = df.sort_values("quantity", ascending=False).head(10)
        bar = px.bar(
            qty_df,
            x="name",
            y="quantity",
            labels={"name": "Товар", "quantity": "Количество"},
        )
        bar.update_layout(
            margin=dict(l=10, r=10, t=10, b=10),
            xaxis_tickangle=-35,
        )
        st.plotly_chart(bar, use_container_width=True)

