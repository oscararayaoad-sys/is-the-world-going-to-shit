import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st

from src.app.components import render_sidebar
from src.app.i18n import t

st.set_page_config(
    page_title="¿El mundo está mejor o peor? (1995–2025)",
    layout="wide",
)

# Sidebar y CSS del tema se ejecutan una sola vez antes de pg.run()
filtros = render_sidebar()
st.session_state["filtros"] = filtros
lang = filtros["lang"]

# Barra superior fija de autoría (en todas las páginas)
autor_label = (
    "Creado por <strong>Oscar Araya D.</strong>"
    if lang == "es"
    else "Created by <strong>Oscar Araya D.</strong>"
)
st.markdown(
    f"""
    <div class="author-bar">
        <span>{autor_label}</span>
        <span>Global Indicators Dashboard · 1995–2025</span>
    </div>
    """,
    unsafe_allow_html=True,
)

pg = st.navigation([
    st.Page(
        "pages/1_Resumen_Global.py",
        title=t("nav_home", lang),
        url_path="resumen",
        default=True,
    ),
    st.Page(
        "pages/2_Progreso_Humano.py",
        title=t("nav_p2", lang),
        url_path="progreso",
    ),
    st.Page(
        "pages/3_Tension_y_Clima.py",
        title=t("nav_p3", lang),
        url_path="clima",
    ),
    st.Page(
        "pages/4_Explorador_y_Cobertura.py",
        title=t("nav_p4", lang),
        url_path="explorador",
    ),
])
pg.run()