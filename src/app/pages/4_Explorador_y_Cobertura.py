import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.app.components import (
    cached_dim_indicador,
    cached_dim_pais,
    cached_serie_agregada,
    render_sidebar,
)
from src.metrics.data_loader import get_connection
from src.metrics.indexing import calcular_indice_base_100

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

st.set_page_config(
    page_title="Explorador por País y Cobertura (1995–2025)",
    page_icon="🔍",
    layout="wide",
)


@st.cache_data(show_spinner=False)
def load_country_series(
    indicador_id: str,
    iso3_list: tuple[str, ...],
    anio_inicio: int,
    anio_fin: int,
    incluir_imputados: bool,
    tipo_medicion_gini: str | None,
) -> pd.DataFrame:
    ph = ", ".join(["?"] * len(iso3_list))
    where = [
        "f.indicador_id = ?",
        f"f.iso3 IN ({ph})",
        "f.anio BETWEEN ? AND ?",
    ]
    params: list = [indicador_id, *iso3_list, anio_inicio, anio_fin]

    if not incluir_imputados:
        where.append("f.es_imputado = FALSE")
    if tipo_medicion_gini and indicador_id == "indice_gini":
        where.append("f.tipo_medicion_gini = ?")
        params.append(tipo_medicion_gini)

    where_clause = " AND ".join(where)
    query = f"""
    SELECT
        f.anio,
        f.iso3,
        p.nombre_pais,
        p.region,
        p.grupo_ingreso,
        f.indicador_id,
        i.nombre_indicador,
        i.unidad,
        i.polaridad,
        i.anio_base_ppa,
        f.valor,
        f.es_imputado,
        f.metodo_imputacion,
        f.tipo_medicion_gini,
        pop.poblacion_total
    FROM fact_indicadores_pais f
    INNER JOIN dim_pais p ON f.iso3 = p.iso3
    INNER JOIN dim_indicador i ON f.indicador_id = i.indicador_id
    LEFT JOIN fact_poblacion pop ON f.iso3 = pop.iso3 AND f.anio = pop.anio
    WHERE {where_clause}
    ORDER BY p.nombre_pais, f.anio
    """
    with get_connection() as con:
        return con.execute(query, params).df()


filtros = render_sidebar()
dim_ind = cached_dim_indicador()
dim_pais = cached_dim_pais()

ind_pais_df = dim_ind[dim_ind["granularidad"] == "PAIS_ANIO"].copy()
ind_map = dict(zip(ind_pais_df["nombre_indicador"], ind_pais_df["indicador_id"]))

st.title("Explorador por País y Cobertura de Datos")
st.caption(
    f"Ventana activa: **{filtros['anio_inicio']}–{filtros['anio_fin']}** · "
    "Comparación directa entre países (`PAIS_ANIO`) y auditoría de cobertura poblacional y trazabilidad."
)

# ==============================================================================
# 1. COMPARADOR MULTI-PAÍS (1 A 5 PAÍSES)
# ==============================================================================
st.subheader("1. Comparador Multi-País (1 a 5 países)")

col_sel1, col_sel2 = st.columns([1.2, 1.8])
with col_sel1:
    ind_nombre = st.selectbox("Indicador (`PAIS_ANIO`)", options=list(ind_map.keys()))
    ind_id = ind_map[ind_nombre]
    meta_ind = ind_pais_df[ind_pais_df["indicador_id"] == ind_id].iloc[0]

with col_sel2:
    paises_map = dict(zip(dim_pais["nombre_pais"], dim_pais["iso3"]))
    default_paises = [p for p in ["Chile", "United States", "China", "India", "Brazil"] if p in paises_map]
    paises_sel = st.multiselect(
        "Selecciona hasta 5 países",
        options=list(paises_map.keys()),
        default=default_paises[:4],
        max_selections=5,
    )

if not paises_sel:
    st.info("Selecciona al menos un país para visualizar la comparación.")
else:
    iso3_tuple = tuple(paises_map[p] for p in paises_sel)
    df_paises = load_country_series(
        indicador_id=ind_id,
        iso3_list=iso3_tuple,
        anio_inicio=filtros["anio_inicio"],
        anio_fin=filtros["anio_fin"],
        incluir_imputados=filtros["incluir_imputados"],
        tipo_medicion_gini=filtros["tipo_medicion_gini"],
    )

    if df_paises.empty:
        st.warning("No hay observaciones disponibles para los países y filtros seleccionados.")
    else:
        tab_abs, tab_idx = st.tabs(["Valores Absolutos", f"Índice Base 100 ({filtros['anio_inicio']} = 100)"])

        with tab_abs:
            fig_abs = go.Figure()
            for pais, grp in df_paises.groupby("nombre_pais"):
                fig_abs.add_trace(
                    go.Scatter(
                        x=grp["anio"],
                        y=grp["valor"],
                        mode="lines+markers",
                        name=pais,
                        customdata=grp[["es_imputado", "tipo_medicion_gini"]],
                        hovertemplate=(
                            f"<b>{pais}</b><br>"
                            "Año: %{x}<br>"
                            f"Valor: %{{y:,.2f}} ({meta_ind['unidad']})<br>"
                            "Imputado: %{customdata[0]}<br>"
                            "Tipo Gini: %{customdata[1]}<extra></extra>"
                        ),
                    )
                )
            fig_abs.update_layout(
                height=380,
                margin=dict(l=10, r=10, t=20, b=20),
                xaxis_title="Año",
                yaxis_title=meta_ind["unidad"],
                hovermode="x unified",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            )
            st.plotly_chart(fig_abs, use_container_width=True)

        with tab_idx:
            fig_idx = go.Figure()
            for pais, grp in df_paises.groupby("nombre_pais"):
                tmp = grp[["anio", "valor", "polaridad"]].rename(columns={"valor": "valor_ponderado"})
                tmp["valor_mediana"] = tmp["valor_ponderado"]
                idx_df = calcular_indice_base_100(tmp, anio_base=filtros["anio_inicio"])
                fig_idx.add_trace(
                    go.Scatter(
                        x=idx_df["anio"],
                        y=idx_df["indice_base_100"],
                        mode="lines+markers",
                        name=pais,
                        hovertemplate=f"<b>{pais}</b><br>Año: %{{x}}<br>Base 100: %{{y:.1f}}<extra></extra>",
                    )
                )
            fig_idx.add_hline(y=100, line_dash="dash", line_color="#666666")
            fig_idx.update_layout(
                height=380,
                margin=dict(l=10, r=10, t=20, b=20),
                xaxis_title="Año",
                yaxis_title="Índice Base 100 (ajustado por polaridad)",
                hovermode="x unified",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            )
            st.plotly_chart(fig_idx, use_container_width=True)

        # Tabla Auditable + Descarga CSV
        with st.expander("Tabla Auditable de Registros Seleccionados (descargable en CSV)", expanded=False):
            cols_tabla = [
                "anio", "iso3", "nombre_pais", "region", "indicador_id",
                "valor", "unidad", "anio_base_ppa", "es_imputado",
                "metodo_imputacion", "tipo_medicion_gini", "poblacion_total",
            ]
            st.dataframe(df_paises[cols_tabla], use_container_width=True, hide_index=True)
            csv_bytes = df_paises[cols_tabla].to_csv(index=False).encode("utf-8")
            st.download_button(
                label="Descargar CSV auditable",
                data=csv_bytes,
                file_name=f"auditoria_{ind_id}_{filtros['anio_inicio']}_{filtros['anio_fin']}.csv",
                mime="text/csv",
            )

st.divider()

# ==============================================================================
# 2. HEATMAP DE COBERTURA POBLACIONAL (INDICADOR x AÑO)
# ==============================================================================
st.subheader("2. Auditoría de Cobertura Poblacional (% de población con dato)")
st.caption(
    "Muestra el porcentaje de población del universo filtrado que cuenta con observación en cada año. "
    "Permite detectar *reporting lag* y series dispersas (`stunting_u5`, `pobreza_extrema_215`, `indice_gini`)."
)

cov_frames = []
for _, row in ind_pais_df.iterrows():
    s = cached_serie_agregada(
        indicador_id=row["indicador_id"],
        regiones=filtros["regiones"],
        grupos_ingreso=filtros["grupos_ingreso"],
        iso3_list=None,
        incluir_imputados=filtros["incluir_imputados"],
        tipo_medicion_gini=filtros["tipo_medicion_gini"],
    )
    s = s[s["anio"].between(filtros["anio_inicio"], filtros["anio_fin"])].copy()
    s["nombre_indicador"] = row["nombre_indicador"]
    cov_frames.append(s[["nombre_indicador", "anio", "cobertura_poblacional_pct"]])

df_cov = pd.concat(cov_frames, ignore_index=True)
pivot_cov = df_cov.pivot(index="nombre_indicador", columns="anio", values="cobertura_poblacional_pct").fillna(0.0)

fig_heat = px.imshow(
    pivot_cov,
    aspect="auto",
    color_continuous_scale="RdYlGn",
    zmin=0,
    zmax=100,
    labels=dict(x="Año", y="Indicador", color="Cobertura (%)"),
)
fig_heat.update_layout(
    height=380,
    margin=dict(l=10, r=10, t=20, b=20),
)
st.plotly_chart(fig_heat, use_container_width=True)