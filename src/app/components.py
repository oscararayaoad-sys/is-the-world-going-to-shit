import streamlit as st

from src.app.i18n_es import (
    INDICADOR_UI,
    traducir_ingreso,
    traducir_region,
)
from src.config import ANIO_FIN, ANIO_INICIO
from src.metrics.aggregations import get_resumen_30_anos, get_serie_agregada
from src.metrics.data_loader import load_dim_indicador, load_dim_pais
from src.metrics.indexing import calcular_indice_base_100

# Compatibilidad con referencias previas a los tooltips
TOOLTIP_NOTAS_METODOLOGICAS = {k: v["tooltip"] for k, v in INDICADOR_UI.items()}

_GINI_OPCIONES = {
    "Todas": None,
    "Por ingresos": "income",
    "Por consumo": "consumption",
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
):
    df = cached_serie_agregada(
        indicador_id=indicador_id,
        regiones=regiones,
        grupos_ingreso=grupos_ingreso,
        iso3_list=None,
        incluir_imputados=incluir_imputados,
        tipo_medicion_gini=tipo_medicion_gini,
    )
    return calcular_indice_base_100(df, anio_base=anio_base, usar_mediana=usar_mediana)


def render_sidebar() -> dict:
    """Renderiza los filtros globales en español y devuelve valores internos para DuckDB."""
    dim_pais = cached_dim_pais()

    regiones_raw = sorted(dim_pais["region"].dropna().unique().tolist())
    regiones_es_a_raw = {traducir_region(r): r for r in regiones_raw}
    regiones_es_opts = sorted(regiones_es_a_raw.keys())

    orden_ingresos = [
        "Ingreso alto",
        "Ingreso mediano alto",
        "Ingreso mediano bajo",
        "Ingreso bajo",
        "No clasificado",
    ]
    ingresos_raw = dim_pais["grupo_ingreso"].dropna().unique().tolist()
    ingresos_es_a_raw = {traducir_ingreso(g): g for g in ingresos_raw}
    ingresos_es_opts = sorted(
        ingresos_es_a_raw.keys(),
        key=lambda x: orden_ingresos.index(x) if x in orden_ingresos else 99,
    )

    st.sidebar.title("¿Qué datos quieres explorar?")
    st.sidebar.caption("Ajusta el período, las regiones o el nivel de ingreso.")

    rango_anios = st.sidebar.slider(
        "Período de análisis",
        min_value=ANIO_INICIO,
        max_value=ANIO_FIN,
        value=(ANIO_INICIO, ANIO_FIN),
        help=(
            "Define el rango de años. El primer año seleccionado actúa como base (100) "
            "en los gráficos comparativos."
        ),
        key="filtro_anios",
    )

    regiones_sel_es = st.sidebar.multiselect(
        "Regiones del mundo",
        options=regiones_es_opts,
        default=[],
        placeholder="Todas las regiones",
        help=(
            "Filtra indicadores por país. El CO₂ y la temperatura son mediciones "
            "planetarias y no cambian con este filtro."
        ),
        key="filtro_regiones_es",
    )

    ingresos_sel_es = st.sidebar.multiselect(
        "Nivel de ingreso del país",
        options=ingresos_es_opts,
        default=[],
        placeholder="Todos los niveles",
        help="Clasificación del Banco Mundial según ingreso nacional bruto por habitante.",
        key="filtro_ingresos_es",
    )

    st.sidebar.divider()
    st.sidebar.subheader("Opciones para desigualdad (Gini)")
    incluir_imputados = st.sidebar.toggle(
        "Rellenar vacíos entre encuestas (máx. 3 años)",
        value=True,
        help=(
            "Actívalo para estimar años sin encuesta usando los datos inmediatamente "
            "anteriores y posteriores (máximo 3 años de brecha)."
        ),
        key="filtro_gini_imputados",
    )
    gini_opcion_es = st.sidebar.radio(
        "¿Cómo se mide la desigualdad?",
        options=list(_GINI_OPCIONES.keys()),
        index=0,
        horizontal=True,
        help=(
            "Las encuestas de ingresos suelen dar valores más altos que las de consumo. "
            "Filtra aquí si quieres ver solo un tipo."
        ),
        key="filtro_gini_tipo_es",
    )

    st.sidebar.divider()
    st.sidebar.caption("Precios comparables en **USD PPA 2021** · Clima medido a escala global.")

    regiones_out = tuple(regiones_es_a_raw[r] for r in regiones_sel_es) if regiones_sel_es else None
    ingresos_out = tuple(ingresos_es_a_raw[g] for g in ingresos_sel_es) if ingresos_sel_es else None

    return {
        "anio_inicio": rango_anios[0],
        "anio_fin": rango_anios[1],
        "regiones": regiones_out,
        "grupos_ingreso": ingresos_out,
        "incluir_imputados": incluir_imputados,
        "tipo_medicion_gini": _GINI_OPCIONES[gini_opcion_es],
    }


def format_valor(valor: float | None, unidad: str) -> str:
    if valor is None:
        return "N/D"
    if "USD" in unidad:
        return f"${valor:,.0f}"
    if "%" in unidad:
        return f"{valor:.1f}%"
    if "°C" in unidad:
        return f"{valor:+.2f} °C"
    return f"{valor:,.2f}"