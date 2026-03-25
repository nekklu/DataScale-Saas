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
        st.markdown("---")
        st.markdown("### Демо-данные")
        from datascale.db import seed_demo_data

        demo_n = st.number_input("Количество товаров", min_value=1, max_value=500, value=100, step=10)
        demo_force = st.checkbox("Перезаписать (очистить текущие товары)", value=False)
        if st.button("Сгенерировать демо-данные"):
            seed_demo_data(conn, force=bool(demo_force), n=int(demo_n))
            if demo_force:
                st.success("Демо-данные сгенерированы (склад перезаписан).")
            else:
                st.success("Демо-данные добавлены (если склад был пуст).")
            st.rerun()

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

