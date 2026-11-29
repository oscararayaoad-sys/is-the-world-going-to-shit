"""Gestión de tema visual (Modo Oscuro) y paletas accesibles (Daltonismo)."""

from __future__ import annotations

import streamlit as st

PALETA_ESTANDAR: dict[str, object] = {
    "mejora": "#2E7D32",          # Verde
    "retroceso": "#C62828",       # Rojo
    "neutro": "#555555",
    "serie_primaria": "#1565C0",
    "serie_secundaria": "#E65100",
    "serie_terciaria": "#6A1B9A",
    "observado": "#2E7D32",
    "imputado": "#F9A825",
    "escala_cobertura": "RdYlGn",
    "escala_clima": "YlOrRd",
    "paleta_categorica": [
        "#1F77B4",
        "#FF7F0E",
        "#2CA02C",
        "#D62728",
        "#9467BD",
        "#17BECF",
        "#7F7F7F",
    ],
}

PALETA_DALTONISMO: dict[str, object] = {
    "mejora": "#0072B2",          # Azul Okabe-Ito
    "retroceso": "#D55E00",       # Naranja bermellón Okabe-Ito
    "neutro": "#666666",
    "serie_primaria": "#0072B2",
    "serie_secundaria": "#E69F00",
    "serie_terciaria": "#CC79A7",
    "observado": "#0072B2",
    "imputado": "#E69F00",
    "escala_cobertura": "YlGnBu",  # Perceptualmente uniforme
    "escala_clima": "YlOrRd",
    "paleta_categorica": [
        "#0072B2",  # Azul
        "#E69F00",  # Ámbar
        "#009E73",  # Verde azulado
        "#D55E00",  # Bermellón
        "#CC79A7",  # Magenta
        "#56B4E9",  # Celeste
        "#7F7F7F",  # Gris medio
    ],
}


def get_palette(colorblind_mode: bool = False) -> dict[str, object]:
    """Devuelve la paleta activa según el toggle de daltonismo."""
    return PALETA_DALTONISMO if colorblind_mode else PALETA_ESTANDAR


def inject_theme_css(dark_mode: bool = False) -> None:
    """Inyecta CSS base (layout compacto superior) y CSS dinámico de Modo Oscuro."""
    # 1. CSS base (siempre activo en modo claro y oscuro)
    st.markdown(
        """
        <style>
        /* Reducir espacio vacío superior y aprovechar ancho del título */
        .block-container,
        [data-testid="stMainBlockContainer"] {
            padding-top: 1.4rem !important;
            padding-bottom: 2rem !important;
        }
        [data-testid="stAppViewContainer"] h1 {
            padding-top: 0.15rem !important;
            margin-top: 0 !important;
            margin-bottom: 0.25rem !important;
        }
        /* Barra superior de autoría */
        .author-bar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 0.85rem;
            letter-spacing: 0.02em;
            color: #475569;
            border-bottom: 1px solid #E2E8F0;
            padding-bottom: 0.45rem;
            margin-bottom: 0.6rem;
        }
        .author-bar strong {
            color: #0F172A;
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    if not dark_mode:
        return

    # 2. CSS específico de Modo Oscuro
    st.markdown(
        """
        <style>
        /* Contenedores principales */
        [data-testid="stAppViewContainer"],
        [data-testid="stHeader"] {
            background-color: #0E1117 !important;
            color: #FAFAFA !important;
        }
        [data-testid="stSidebar"] {
            background-color: #161B22 !important;
            color: #FAFAFA !important;
        }
        /* Barra superior de autoría en modo oscuro */
        .author-bar {
            color: #94A3B8 !important;
            border-bottom-color: #30363D !important;
        }
        .author-bar strong {
            color: #F8FAFC !important;
        }
        /* Tipografía general */
        [data-testid="stAppViewContainer"] h1,
        [data-testid="stAppViewContainer"] h2,
        [data-testid="stAppViewContainer"] h3,
        [data-testid="stAppViewContainer"] p,
        [data-testid="stAppViewContainer"] label,
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] span {
            color: #FAFAFA !important;
        }
        /* Subtítulos y captions */
        [data-testid="stCaptionContainer"] p {
            color: #B0B8C4 !important;
        }
        /* Botones (idioma, descarga CSV, etc.) */
        [data-testid="stButton"] button,
        [data-testid="stDownloadButton"] button,
        button[data-testid="stBaseButton-secondary"] {
            background-color: #21262D !important;
            color: #FAFAFA !important;
            border: 1px solid #30363D !important;
        }
        [data-testid="stButton"] button:hover,
        [data-testid="stDownloadButton"] button:hover,
        button[data-testid="stBaseButton-secondary"]:hover {
            background-color: #30363D !important;
            border-color: #58A6FF !important;
            color: #FFFFFF !important;
        }
        /* Tarjetas con borde */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #161B22 !important;
            border-color: #30363D !important;
        }
        /* Valores, píldora delta e ícono (?) de st.metric */
        [data-testid="stMetricValue"] {
            color: #FFFFFF !important;
        }
        [data-testid="stMetricLabel"] p {
            color: #C9D1D9 !important;
        }
        [data-testid="stMetricDelta"] {
            background-color: #21262D !important;
            border: 1px solid #30363D !important;
            border-radius: 999px !important;
            padding: 2px 10px !important;
        }
        [data-testid="stMetricDelta"] > div,
        [data-testid="stMetricDelta"] p {
            color: #FAFAFA !important;
        }
        [data-testid="stMetricDelta"] svg {
            filter: brightness(1.7) !important;
        }
        [data-testid="stTooltipIcon"] svg {
            stroke: #9CA3AF !important;
            color: #9CA3AF !important;
        }
        /* Selectores (multiselect / selectbox) y lista desplegable */
        [data-baseweb="select"] > div,
        [data-baseweb="base-input"] {
            background-color: #1E2430 !important;
            border-color: #30363D !important;
            color: #FAFAFA !important;
        }
        [data-baseweb="select"] input {
            color: #FAFAFA !important;
        }
        [data-baseweb="select"] svg {
            fill: #C9D1D9 !important;
            color: #C9D1D9 !important;
        }
        [data-baseweb="popover"],
        [data-baseweb="menu"],
        ul[role="listbox"] {
            background-color: #161B22 !important;
            color: #FAFAFA !important;
            border: 1px solid #30363D !important;
        }
        li[role="option"] {
            background-color: #161B22 !important;
            color: #FAFAFA !important;
        }
        li[role="option"]:hover,
        li[role="option"][aria-selected="true"] {
            background-color: #21262D !important;
            color: #FFFFFF !important;
        }
        /* Alertas info / warning (contenedor interno incluido) */
        [data-testid="stAlert"],
        [data-testid="stAlertContainer"],
        [data-testid="stAlert"] > div {
            background-color: #1C2536 !important;
            color: #E6EDF3 !important;
            border-color: #30363D !important;
        }
        [data-testid="stAlert"] p,
        [data-testid="stAlert"] strong {
            color: #E6EDF3 !important;
        }
        /* Pestañas */
        button[data-baseweb="tab"] p {
            color: #C9D1D9 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def aplicar_estilo_plotly(fig, dark_mode: bool = False, height: int | None = None):
    """Aplica plantilla claro/oscuro, fondo transparente y tipografía legible."""
    text_color = "#FAFAFA" if dark_mode else "#1E293B"
    grid_color = "rgba(255, 255, 255, 0.12)" if dark_mode else "rgba(15, 23, 42, 0.08)"

    layout_kwargs = dict(
        template="plotly_dark" if dark_mode else "plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(size=13, color=text_color),
        hoverlabel=dict(font_size=13),
        xaxis=dict(gridcolor=grid_color),
        yaxis=dict(gridcolor=grid_color),
    )
    if height is not None:
        layout_kwargs["height"] = height
    fig.update_layout(**layout_kwargs)
    return fig