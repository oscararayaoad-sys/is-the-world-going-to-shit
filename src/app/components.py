import streamlit as st

from src.config import ANIO_FIN, ANIO_INICIO
from src.metrics.aggregations import get_resumen_30_anos, get_serie_agregada
from src.metrics.data_loader import load_dim_indicador, load_dim_pais
from src.metrics.indexing import calcular_indice_base_100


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
    """Renderiza los filtros globales y devuelve un diccionario estandarizado."""
    dim_pais = cached_dim_pais()
    regiones_disp = sorted(dim_pais["region"].dropna().unique().tolist())
    ingresos_disp = sorted(dim_pais["grupo_ingreso"].dropna().unique().tolist())

    st.sidebar.title("Filtros Globales")

    rango_anios = st.sidebar.slider(
        "Ventana temporal",
        min_value=ANIO_INICIO,
        max_value=ANIO_FIN,
        value=(ANIO_INICIO, ANIO_FIN),
        key="filtro_anios",
    )

    regiones = st.sidebar.multiselect(
        "Región (Banco Mundial)",
        options=regiones_disp,
        default=[],
        help="Aplica solo a indicadores PAIS_ANIO. Las series climáticas son globales.",
        key="filtro_regiones",
    )

    grupos_ingreso = st.sidebar.multiselect(
        "Grupo de ingreso",
        options=ingresos_disp,
        default=[],
        key="filtro_ingresos",
    )

    st.sidebar.divider()
    st.sidebar.subheader("Control Metodológico: Gini")
    incluir_imputados = st.sidebar.toggle(
        "Incluir imputados (≤ 3 años)",
        value=True,
        key="filtro_gini_imputados",
    )
    gini_opcion = st.sidebar.radio(
        "Tipo de medición (welfare_type)",
        options=["Todos", "income", "consumption"],
        index=0,
        horizontal=True,
        key="filtro_gini_tipo",
    )
    tipo_medicion_gini = None if gini_opcion == "Todos" else gini_opcion

    st.sidebar.divider()
    st.sidebar.caption("Base PPA homologada: **2021** · Granularidad climática separada (`GLOBAL_ANIO`).")

    return {
        "anio_inicio": rango_anios[0],
        "anio_fin": rango_anios[1],
        "regiones": tuple(regiones) if regiones else None,
        "grupos_ingreso": tuple(grupos_ingreso) if grupos_ingreso else None,
        "incluir_imputados": incluir_imputados,
        "tipo_medicion_gini": tipo_medicion_gini,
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

TOOLTIP_NOTAS_METODOLOGICAS = {
    "esperanza_vida": (
        "Promedio ponderado por población (UN WPP). Serie hasta 2024; incluye estimaciones "
        "demográficas en países con registro civil incompleto."
    ),
    "mort_infantil_u5": (
        "Defunciones <5 años por 1,000 nacidos vivos (UN IGME). Promedio ponderado por población; "
        "serie hasta 2024. Polaridad negativa (menor es mejor)."
    ),
    "stunting_u5": (
        "Prevalencia de retraso en crecimiento (<5 años). Serie muy dispersa (encuestas no anuales) "
        "y rezago severo en 2024 (cobertura <5%). Revisar Heatmap en Pág. 4."
    ),
    "acceso_electricidad": (
        "Porcentaje de población con acceso eléctrico (Banco Mundial). Cobertura inicial parcial "
        "en los años 90 (62.3% en 1995) y casi total desde 2010."
    ),
    "pib_pc_ppa": (
        "PIB per cápita en dólares internacionales constantes (Base PPA 2021). Ponderado por "
        "población; no captura desigualdad interna."
    ),
    "pobreza_extrema_215": (
        "Población bajo línea de pobreza extrema en Base PPA 2021 (homologada con PIB). "
        "Depende de encuestas de hogares no anuales; baja cobertura en 2024–2025 por rezago de reporte."
    ),
    "indice_gini": (
        "Escala 0–100 (WB PIP). Distingue encuestas de ingreso (income) y consumo (consumption). "
        "Permite activar/desactivar interpolación lineal acotada (≤3 años) desde el sidebar."
    ),
    "homicidios_100k": (
        "Homicidios intencionales por 100k hab. (UNODC). Excluye muertes por guerras o conflictos "
        "armados. Evaluado con MEDIANA por asimetría extrema; rezago de reporte tras 2021."
    ),
    "co2_ppm": (
        "Concentración atmosférica media anual (NOAA Mauna Loa). Granularidad GLOBAL_ANIO: "
        "no se altera con filtros regionales o de ingreso."
    ),
    "anomalia_temp_c": (
        "Anomalía térmica global anual J-D (NASA GISS) medida en °C sobre la línea base 1951–1980. "
        "Granularidad GLOBAL_ANIO: independiente de filtros geográficos."
    ),
}