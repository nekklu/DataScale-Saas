import streamlit as st


def apply_theme() -> None:
    st.set_page_config(
        page_title="DataScale — MVP",
        page_icon="📦",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.markdown(
        """
        <style>
        :root {
            color-scheme: dark;
        }
        html, body, [data-testid="stAppViewContainer"] {
            background: #0b1220;
            color: #e5e7eb;
        }
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }
        .stMetric {
            background: #ffffff;
            border-radius: 0.75rem;
            padding: 0.75rem 1rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.08);
            border: 1px solid rgba(226, 232, 240, 0.9);
        }
        .stMetric, .stMetric * {
            color: #0f172a !important;
        }
        h1, h2, h3, h4, h5, h6, p {
            color: inherit;
        }
        section[data-testid="stSidebar"] {
            background: #0f172a;
            color: #e5e7eb;
        }
        section[data-testid="stSidebar"] .stRadio label {
            color: #e5e7eb;
        }
        [data-testid="stMarkdownContainer"] {
            color: inherit;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

