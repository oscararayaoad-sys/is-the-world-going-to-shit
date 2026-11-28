import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.app.components import (
    cached_dim_indicador,
    cached_serie_agregada,
    render_sidebar,
)
from src.metrics.data_loader import get_connection

st.set_page_config(
    page_title="Progreso Humano (1995–2025)",
    page_icon="📈",
    layout="wide",
)

INDICADORES_PROGRESO = [
    "esperanza_vida",
    "mort_infantil_u5",
    "stunting_u5",
    "acceso_electricidad",
    "pib_pc_ppa",
    "pobreza_extrema_215",
]


@st.cache_data(show_spinner=False)
def load_gapminder_data(
    y_ind: str,
    anio_inicio: int,
    anio_fin: int,
    regiones: tuple[str, ...] | None,
    grupos_ingreso: tuple[str, ...] | None,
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


filtros = render_sidebar()
dim_ind = cached_dim_indicador().set_index("indicador_id")

st.title("Eje de Progreso Humano")
st.caption(
    f"Ventana activa: **{filtros['anio_inicio']}–{filtros['anio_fin']}** · "
    "Series agregadas mediante **promedio ponderado por población** · "
    "Indicadores monetarios homologados en **PPA constante 2021**."
)

# 1. Panel 2x3 de tendencias ponderadas
st.subheader("Tendencias Ponderadas por Población")
for row_idx in range(0, len(INDICADORES_PROGRESO), 3):
    cols = st.columns(3)
    for col_idx, ind_id in enumerate(INDICADORES_PROGRESO[row_idx : row_idx + 3]):
        meta = dim_ind.loc[ind_id]
        df = cached_serie_agregada(
            indicador_id=ind_id,
            regiones=filtros["regiones"],
            grupos_ingreso=filtros["grupos_ingreso"],
            iso3_list=None,
            incluir_imputados=filtros["incluir_imputados"],
            tipo_medicion_gini=filtros["tipo_medicion_gini"],
        )
        df = df[df["anio"].between(filtros["anio_inicio"], filtros["anio_fin"])].dropna(
            subset=["valor_ponderado"]
        )

        with cols[col_idx]:
            ppa_tag = f" · PPA {int(meta['anio_base_ppa'])}" if pd.notna(meta["anio_base_ppa"]) else ""
            st.markdown(f"**{meta['nombre_indicador']}**")
            st.caption(f"{meta['unidad']}{ppa_tag} · Fuente: {meta['fuente_principal']}")

            if df.empty:
                st.warning("Sin datos para los filtros activos.")
                continue

            fig = go.Figure()
            fig.add_trace(
                go.Scatter(
                    x=df["anio"],
                    y=df["valor_ponderado"],
                    mode="lines+markers",
                    marker=dict(size=4),
                    line=dict(width=2.5, color="#1B5E20" if int(meta["polaridad"]) == 1 else "#0D47A1"),
                    customdata=df[["cobertura_poblacional_pct", "paises_con_dato"]],
                    hovertemplate=(
                        "Año: %{x}<br>"
                        f"Valor ponderado: %{{y:,.2f}} ({meta['unidad']})<br>"
                        "Cobertura pob.: %{customdata[0]:.1f}%<br>"
                        "Países con dato: %{customdata[1]}<extra></extra>"
                    ),
                )
            )
            fig.update_layout(
                height=260,
                margin=dict(l=10, r=10, t=10, b=20),
                xaxis_title="",
                yaxis_title="",
                showlegend=False,
            )
            st.plotly_chart(fig, use_container_width=True)

st.divider()

# 2. Bubble Chart estilo Gapminder
st.subheader("Relación Ingreso vs. Salud por País (Estilo Gapminder)")
eje_y_label = st.radio(
    "Variable del eje Y",
    options=["Esperanza de vida al nacer (años)", "Mortalidad infantil <5 años (por 1,000 nac. vivos)"],
    horizontal=True,
)
y_ind_id = "esperanza_vida" if "Esperanza" in eje_y_label else "mort_infantil_u5"

df_gap = load_gapminder_data(
    y_ind=y_ind_id,
    anio_inicio=filtros["anio_inicio"],
    anio_fin=filtros["anio_fin"],
    regiones=filtros["regiones"],
    grupos_ingreso=filtros["grupos_ingreso"],
)

if df_gap.empty:
    st.warning("No hay datos suficientes para construir el Bubble Chart con los filtros seleccionados.")
else:
    x_min, x_max = df_gap["pib_pc_ppa"].min() * 0.85, df_gap["pib_pc_ppa"].max() * 1.15
    y_min, y_max = df_gap["valor_y"].min() * 0.92, df_gap["valor_y"].max() * 1.05

    fig_gap = px.scatter(
        df_gap,
        x="pib_pc_ppa",
        y="valor_y",
        animation_frame="anio",
        animation_group="iso3",
        size="poblacion_total",
        color="region",
        hover_name="nombre_pais",
        log_x=True,
        size_max=55,
        range_x=[x_min, x_max],
        range_y=[y_min, y_max],
        labels={
            "pib_pc_ppa": "PIB per cápita (USD PPA constante 2021, escala log)",
            "valor_y": eje_y_label,
            "region": "Región",
            "poblacion_total": "Población",
        },
    )
    fig_gap.update_layout(
        height=540,
        margin=dict(l=10, r=10, t=20, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
    )
    st.plotly_chart(fig_gap, use_container_width=True)