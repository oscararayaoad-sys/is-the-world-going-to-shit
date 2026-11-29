import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.app.components import (
    cached_dim_indicador,
    cached_serie_agregada,
)
from src.app.i18n import (
    get_meta_ui,
    t,
    traducir_pais,
    traducir_region,
)
from src.app.theme import aplicar_estilo_plotly
from src.metrics.data_loader import get_connection

INDICADORES_PROGRESO = [
    "esperanza_vida",
    "mort_infantil_u5",
    "stunting_u5",
    "acceso_electricidad",
    "pib_pc_ppa",
    "pobreza_extrema_215",
]

INDICADORES_GAPMINDER = [
    "esperanza_vida",
    "mort_infantil_u5",
    "stunting_u5",
    "acceso_electricidad",
    "pobreza_extrema_215",
]


@st.cache_data(show_spinner=False)
def load_gapminder_data(
    y_ind: str,
    anio_inicio: int,
    anio_fin: int,
    regiones: tuple[str, ...] | None,
    grupos_ingreso: tuple[str, ...] | None,
    iso3_list: tuple[str, ...] | None = None,
) -> pd.DataFrame:
    where = ["p.anio BETWEEN ? AND ?"]
    params: list = [anio_inicio, anio_fin]

    if regiones:
        ph = ", ".join(["?"] * len(regiones))
        where.append(f"d.region IN ({ph})")
        params.extend(regiones)

    if grupos_ingreso:
        ph = ", ".join(["?"] * len(grupos_ingreso))
        where.append(f"d.grupo_ingreso IN ({ph})")
        params.extend(grupos_ingreso)

    if iso3_list:
        ph = ", ".join(["?"] * len(iso3_list))
        where.append(f"d.iso3 IN ({ph})")
        params.extend(iso3_list)

    where_clause = " AND ".join(where)

    query = f"""
    SELECT
        p.anio,
        d.iso3,
        d.nombre_pais,
        d.region,
        d.grupo_ingreso,
        p.poblacion_total,
        gdp.valor AS pib_pc_ppa,
        y.valor AS valor_y
    FROM fact_poblacion p
    INNER JOIN dim_pais d ON p.iso3 = d.iso3
    INNER JOIN fact_indicadores_pais gdp
        ON p.iso3 = gdp.iso3 AND p.anio = gdp.anio AND gdp.indicador_id = 'pib_pc_ppa'
    INNER JOIN fact_indicadores_pais y
        ON p.iso3 = y.iso3 AND p.anio = y.anio AND y.indicador_id = ?
    WHERE {where_clause}
      AND p.poblacion_total > 0
      AND gdp.valor > 0
      AND y.valor IS NOT NULL
    ORDER BY p.anio, d.nombre_pais
    """
    with get_connection() as con:
        return con.execute(query, [y_ind] + params).df()


filtros = st.session_state["filtros"]
lang = filtros["lang"]
dark_mode = filtros["dark_mode"]
paleta = filtros["palette"]

dim_ind = cached_dim_indicador().set_index("indicador_id")

st.title(t("p2_title", lang))
st.caption(t("p2_caption", lang, ini=filtros["anio_inicio"], fin=filtros["anio_fin"]))

# 1. Panel 2x3 de tendencias ponderadas
st.subheader(t("p2_sec1_header", lang))
st.caption(t("p2_sec1_caption", lang))

for row_idx in range(0, len(INDICADORES_PROGRESO), 3):
    cols = st.columns(3)
    for col_idx, ind_id in enumerate(INDICADORES_PROGRESO[row_idx : row_idx + 3]):
        meta = dim_ind.loc[ind_id]
        meta_ui = get_meta_ui(ind_id, lang)
        df = cached_serie_agregada(
            indicador_id=ind_id,
            regiones=filtros["regiones"],
            grupos_ingreso=filtros["grupos_ingreso"],
            iso3_list=filtros["paises"],
            incluir_imputados=filtros["incluir_imputados"],
            tipo_medicion_gini=filtros["tipo_medicion_gini"],
        )
        df = df[df["anio"].between(filtros["anio_inicio"], filtros["anio_fin"])].dropna(
            subset=["valor_ponderado"]
        )

        with cols[col_idx]:
            st.markdown(f"**{meta_ui['pregunta']}**")
            st.caption(f"{meta_ui['subtitulo']} ({meta_ui['unidad_corta']}) · {meta_ui['fuente']}")

            if df.empty:
                st.warning(t("p2_no_data", lang))
                continue

            color_linea = (
                paleta["serie_primaria"]
                if int(meta["polaridad"]) == 1
                else paleta["paleta_categorica"][2]
            )
            fig = go.Figure()
            fig.add_trace(
                go.Scatter(
                    x=df["anio"],
                    y=df["valor_ponderado"],
                    mode="lines+markers",
                    marker=dict(size=4),
                    line=dict(width=2.5, color=color_linea),
                    customdata=df[["cobertura_poblacional_pct", "paises_con_dato"]],
                    hovertemplate=(
                        f"{t('axis_year', lang)}: %{{x}}<br>"
                        f"{t('hover_weighted', lang)}: %{{y:,.2f}} ({meta_ui['unidad_corta']})<br>"
                        f"{t('hover_cov', lang)}: %{{customdata[0]:.1f}}%<br>"
                        f"{t('hover_countries', lang)}: %{{customdata[1]}}<extra></extra>"
                    ),
                )
            )
            fig.update_layout(
                margin=dict(l=10, r=10, t=10, b=20),
                xaxis_title="",
                yaxis_title="",
                showlegend=False,
            )
            aplicar_estilo_plotly(fig, dark_mode=dark_mode, height=260)
            st.plotly_chart(fig, use_container_width=True)

st.divider()

# 2. Bubble Chart estilo Gapminder (5 indicadores de progreso humano)
st.subheader(t("p2_sec2_header", lang))
st.caption(t("p2_sec2_caption", lang))

col_y, _ = st.columns([1.4, 2])
with col_y:
    y_ind_id = st.selectbox(
        t("p2_radio_y", lang),
        options=INDICADORES_GAPMINDER,
        format_func=lambda k: (
            f"{get_meta_ui(k, lang)['subtitulo']} ({get_meta_ui(k, lang)['unidad_corta']})"
        ),
        key="p2_gap_y_ind",
    )

meta_y = get_meta_ui(y_ind_id, lang)
eje_y_label = f"{meta_y['subtitulo']} ({meta_y['unidad_corta']})"

df_gap = load_gapminder_data(
    y_ind=y_ind_id,
    anio_inicio=filtros["anio_inicio"],
    anio_fin=filtros["anio_fin"],
    regiones=filtros["regiones"],
    grupos_ingreso=filtros["grupos_ingreso"],
    iso3_list=filtros["paises"],
)

if df_gap.empty:
    st.warning(t("p2_gap_empty", lang))
else:
    df_gap = df_gap.copy()
    df_gap["pais_ui"] = [
        traducir_pais(iso, nom, lang) for iso, nom in zip(df_gap["iso3"], df_gap["nombre_pais"])
    ]
    df_gap["region_ui"] = df_gap["region"].map(lambda r: traducir_region(r, lang))

    x_min, x_max = df_gap["pib_pc_ppa"].min() * 0.85, df_gap["pib_pc_ppa"].max() * 1.15
    raw_y_min, raw_y_max = float(df_gap["valor_y"].min()), float(df_gap["valor_y"].max())
    y_pad = max((raw_y_max - raw_y_min) * 0.06, 1.0)
    y_min, y_max = raw_y_min - y_pad, raw_y_max + y_pad

    fig_gap = px.scatter(
        df_gap,
        x="pib_pc_ppa",
        y="valor_y",
        animation_frame="anio",
        animation_group="iso3",
        size="poblacion_total",
        color="region_ui",
        color_discrete_sequence=paleta["paleta_categorica"],
        hover_name="pais_ui",
        log_x=True,
        size_max=55,
        range_x=[x_min, x_max],
        range_y=[y_min, y_max],
        labels={
            "pib_pc_ppa": t("p2_gap_x", lang),
            "valor_y": eje_y_label,
            "region_ui": t("p2_gap_region", lang),
            "poblacion_total": t("p2_gap_pop", lang),
            "anio": t("axis_year", lang),
        },
    )
    fig_gap.update_layout(
        margin=dict(l=10, r=10, t=20, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
    )
    aplicar_estilo_plotly(fig_gap, dark_mode=dark_mode, height=540)
    st.plotly_chart(fig_gap, use_container_width=True)