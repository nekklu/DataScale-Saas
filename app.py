import streamlit as st

from datascale.db import SQLITE_PATH, TINYDB_PATH, get_conn, init_sqlite
from datascale.theme import apply_theme
from datascale.ui_dashboard import dashboard_page
from datascale.ui_inventory import inventory_page
from datascale.ui_logs import logs_page


def main() -> None:
    apply_theme()

    st.title("DataScale — складской учёт для микробизнеса (MVP)")

    conn = get_conn()
    init_sqlite(conn)

    with st.sidebar:
        st.markdown("### Навигация")
        section = st.radio(
            "Раздел",
            options=[
                "📊 Дашборд (Аналитика)",
                "📦 Управление запасами (SQL)",
                "📝 Системные логи (NoSQL)",
            ],
            label_visibility="collapsed",
        )
        st.divider()
        st.caption(f"SQLite: `{SQLITE_PATH.name}`")
        st.caption(f"TinyDB: `{TINYDB_PATH.name}`")

    if section == "📊 Дашборд (Аналитика)":
        dashboard_page(conn)
    elif section == "📦 Управление запасами (SQL)":
        inventory_page(conn)
    else:
        logs_page()


if __name__ == "__main__":
    main()

