import pandas as pd
import streamlit as st

from .db import get_db


def logs_page() -> None:
    st.subheader("📝 Системные логи (NoSQL)")
    st.info(
        "Эта вкладка демонстрирует документоориентированную (NoSQL) базу данных TinyDB. "
        "Логи хранятся отдельно от транзакционной SQL-базы, чтобы не нагружать её "
        "операциями аудита и истории изменений (паттерн Polyglot Persistence)."
    )

    db = get_db()
    records = db.all()
    if not records:
        st.info("Логи пусты. Добавьте или удалите товары в разделе «Управление запасами (SQL)».")
        return

    df = pd.DataFrame(records)
    if "timestamp" in df.columns:
        df = df.sort_values("timestamp", ascending=False)
    st.dataframe(df, use_container_width=True, hide_index=True)

