import streamlit as st

from src.app.i18n import (
    INDICADOR_UI,
    t,
    traducir_ingreso,
    traducir_pais,
    traducir_region,
)
from src.app.theme import get_palette, inject_theme_css
from src.config import ANIO_FIN, ANIO_INICIO
from src.metrics.aggregations import get_resumen_30_anos, get_serie_agregada
from src.metrics.data_loader import load_dim_indicador, load_dim_pais
from src.metrics.indexing import calcular_indice_base_100

# Compatibilidad con referencias previas
TOOLTIP_NOTAS_METODOLOGICAS = {k: v["tooltip"] for k, v in INDICADOR_UI["es"].items()}

_ORDEN_INGRESOS_RAW = [
    "High income",
    "Upper middle income",
    "Lower middle income",
    "Low income",
    "No clasificado",
]

_DEFAULTS_PERSIST = {
    "lang": "es",
    "pref_colorblind_mode": False,
    "pref_dark_mode": True,
    "pref_anios": (ANIO_INICIO, ANIO_FIN),
    "pref_regiones": [],
    "pref_ingresos": [],
    "pref_paises": [],
    "pref_gini_imputados": True,
    "pref_gini_tipo": "all",
}


@st.cache_data(show_spinner=False)
def cached_dim_indicador():
    return load_dim_indicador()


@st.cache_data(show_spinner=False)
def cached_dim_pais():
    return load_dim_pais()


@st.cache_data(show_spinner=False)
def cached_serie_agregada(
    indicador_id: str,
    regiones: tuple[str, ...] | None,
    grupos_ingreso: tuple[str, ...] | None,
    iso3_list: tuple[str, ...] | None,
    incluir_imputados: bool,
    tipo_medicion_gini: str | None,
):
    return get_serie_agregada(
        indicador_id=indicador_id,
        regiones=list(regiones) if regiones else None,
        grupos_ingreso=list(grupos_ingreso) if grupos_ingreso else None,
        iso3_list=list(iso3_list) if iso3_list else None,
        incluir_imputados=incluir_imputados,
        tipo_medicion_gini=tipo_medicion_gini,
    )


@st.cache_data(show_spinner=False)
def cached_resumen_30_anos(
    indicador_id: str,
    anio_inicio: int,
    anio_fin: int,
    usar_mediana: bool,
    regiones: tuple[str, ...] | None,
    grupos_ingreso: tuple[str, ...] | None,
    incluir_imputados: bool,
    tipo_medicion_gini: str | None,
    iso3_list: tuple[str, ...] | None = None,
):
    return get_resumen_30_anos(
        indicador_id=indicador_id,
        anio_inicio=anio_inicio,
        anio_fin=anio_fin,
        usar_mediana=usar_mediana,
        regiones=list(regiones) if regiones else None,
        grupos_ingreso=list(grupos_ingreso) if grupos_ingreso else None,
        incluir_imputados=incluir_imputados,
        tipo_medicion_gini=tipo_medicion_gini,
        iso3_list=list(iso3_list) if iso3_list else None,
    )


@st.cache_data(show_spinner=False)
def cached_indice_base_100(
    indicador_id: str,
    anio_base: int,
    usar_mediana: bool,
    regiones: tuple[str, ...] | None,
    grupos_ingreso: tuple[str, ...] | None,
    incluir_imputados: bool,
    tipo_medicion_gini: str | None,
    iso3_list: tuple[str, ...] | None = None,
):
    df = cached_serie_agregada(
        indicador_id=indicador_id,
        regiones=regiones,
        grupos_ingreso=grupos_ingreso,
        iso3_list=iso3_list,
        incluir_imputados=incluir_imputados,
        tipo_medicion_gini=tipo_medicion_gini,
    )
    return calcular_indice_base_100(df, anio_base=anio_base, usar_mediana=usar_mediana)


def _init_persistent_state() -> None:
    """Inicializa claves no atadas a widgets para que sobrevivan cambios de página."""
    for key, default_val in _DEFAULTS_PERSIST.items():
        if key not in st.session_state:
            st.session_state[key] = default_val


def _sync(widget_key: str, persist_key: str) -> None:
    """Copia el cambio del widget hacia la clave persistente."""
    st.session_state[persist_key] = st.session_state[widget_key]


def render_sidebar() -> dict:
    """Renderiza controles de accesibilidad y filtros globales persistentes entre páginas."""
    _init_persistent_state()
    lang: str = st.session_state["lang"]

    # Restaurar widgets desde claves persistentes antes de renderizar
    st.session_state["_w_colorblind_mode"] = st.session_state["pref_colorblind_mode"]
    st.session_state["_w_dark_mode"] = st.session_state["pref_dark_mode"]
    st.session_state["_w_anios"] = st.session_state["pref_anios"]
    st.session_state["_w_regiones"] = st.session_state["pref_regiones"]
    st.session_state["_w_ingresos"] = st.session_state["pref_ingresos"]
    st.session_state["_w_paises"] = st.session_state["pref_paises"]
    st.session_state["_w_gini_imputados"] = st.session_state["pref_gini_imputados"]
    st.session_state["_w_gini_tipo"] = st.session_state["pref_gini_tipo"]

    # ==========================================================================
    # 1. PANEL DE ACCESIBILIDAD Y VISTA
    # ==========================================================================
    st.sidebar.subheader(t("sb_access_header", lang))

    btn_label = "Switch to English (EN)" if lang == "es" else "Cambiar a Español (ES)"
    if st.sidebar.button(btn_label, use_container_width=True, key="_w_btn_lang"):
        st.session_state["lang"] = "en" if lang == "es" else "es"
        st.rerun()

    colorblind_mode = st.sidebar.toggle(
        t("sb_colorblind", lang),
        help=t("sb_colorblind_help", lang),
        key="_w_colorblind_mode",
        on_change=_sync,
        args=("_w_colorblind_mode", "pref_colorblind_mode"),
    )
    dark_mode = st.sidebar.toggle(
        t("sb_dark_mode", lang),
        help=t("sb_dark_mode_help", lang),
        key="_w_dark_mode",
        on_change=_sync,
        args=("_w_dark_mode", "pref_dark_mode"),
    )

    inject_theme_css(dark_mode)

    st.sidebar.divider()

    # ==========================================================================
    # 2. FILTROS GLOBALES PERSISTENTES
    # ==========================================================================
    dim_pais = cached_dim_pais().copy()
    regiones_raw = sorted(
        dim_pais["region"].dropna().unique().tolist(),
        key=lambda r: traducir_region(r, lang),
    )
    ingresos_raw = sorted(
        dim_pais["grupo_ingreso"].dropna().unique().tolist(),
        key=lambda g: _ORDEN_INGRESOS_RAW.index(g) if g in _ORDEN_INGRESOS_RAW else 99,
    )

    dim_pais["pais_ui"] = [
        traducir_pais(iso, nom, lang)
        for iso, nom in zip(dim_pais["iso3"], dim_pais["nombre_pais"])
    ]
    dim_pais_sorted = dim_pais.sort_values("pais_ui")
    iso3_to_name = dict(zip(dim_pais_sorted["iso3"], dim_pais_sorted["pais_ui"]))
    paises_options = dim_pais_sorted["iso3"].tolist()

    st.sidebar.title(t("sb_title", lang))
    st.sidebar.caption(t("sb_caption", lang))

    rango_anios = st.sidebar.slider(
        t("sb_period", lang),
        min_value=ANIO_INICIO,
        max_value=ANIO_FIN,
        help=t("sb_period_help", lang),
        key="_w_anios",
        on_change=_sync,
        args=("_w_anios", "pref_anios"),
    )

    regiones_sel = st.sidebar.multiselect(
        t("sb_regions", lang),
        options=regiones_raw,
        format_func=lambda r: traducir_region(r, lang),
        placeholder=t("sb_regions_ph", lang),
        help=t("sb_regions_help", lang),
        key="_w_regiones",
        on_change=_sync,
        args=("_w_regiones", "pref_regiones"),
    )

    ingresos_sel = st.sidebar.multiselect(
        t("sb_income", lang),
        options=ingresos_raw,
        format_func=lambda g: traducir_ingreso(g, lang),
        placeholder=t("sb_income_ph", lang),
        help=t("sb_income_help", lang),
        key="_w_ingresos",
        on_change=_sync,
        args=("_w_ingresos", "pref_ingresos"),
    )

    paises_sel = st.sidebar.multiselect(
        "Países específicos" if lang == "es" else "Specific countries",
        options=paises_options,
        format_func=lambda iso: iso3_to_name.get(iso, iso),
        placeholder="Todos los países" if lang == "es" else "All countries",
        help=(
            "Aísla uno o más países en todo el dashboard. Las métricas climáticas globales no cambian."
            if lang == "es"
            else "Isolates one or more countries across the dashboard. Planetary climate metrics remain unchanged."
        ),
        key="_w_paises",
        on_change=_sync,
        args=("_w_paises", "pref_paises"),
    )

    st.sidebar.divider()
    st.sidebar.subheader(t("sb_gini_header", lang))

    incluir_imputados = st.sidebar.toggle(
        t("sb_gini_imp", lang),
        help=t("sb_gini_imp_help", lang),
        key="_w_gini_imputados",
        on_change=_sync,
        args=("_w_gini_imputados", "pref_gini_imputados"),
    )

    gini_labels = {
        "all": t("sb_gini_all", lang),
        "income": t("sb_gini_inc", lang),
        "consumption": t("sb_gini_con", lang),
    }
    gini_opcion = st.sidebar.radio(
        t("sb_gini_type", lang),
        options=["all", "income", "consumption"],
        format_func=lambda opt: gini_labels[opt],
        horizontal=True,
        help=t("sb_gini_type_help", lang),
        key="_w_gini_tipo",
        on_change=_sync,
        args=("_w_gini_tipo", "pref_gini_tipo"),
    )
    tipo_medicion_gini = None if gini_opcion == "all" else gini_opcion

    st.sidebar.divider()
    st.sidebar.caption(t("sb_footer", lang))

    return {
        "lang": lang,
        "colorblind_mode": colorblind_mode,
        "dark_mode": dark_mode,
        "palette": get_palette(colorblind_mode),
        "anio_inicio": rango_anios[0],
        "anio_fin": rango_anios[1],
        "regiones": tuple(regiones_sel) if regiones_sel else None,
        "grupos_ingreso": tuple(ingresos_sel) if ingresos_sel else None,
        "paises": tuple(paises_sel) if paises_sel else None,
        "incluir_imputados": incluir_imputados,
        "tipo_medicion_gini": tipo_medicion_gini,
    }


def format_valor(valor: float | None, unidad: str, lang: str = "es") -> str:
    if valor is None:
        return "N/D" if lang == "es" else "N/A"
    if "USD" in unidad:
        return f"${valor:,.0f}"
    if "%" in unidad:
        return f"{valor:.1f}%"
    if "°C" in unidad:
        return f"{valor:+.2f} °C"
    return f"{valor:,.2f}"