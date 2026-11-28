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
    cached_dim_pais,
    cached_serie_agregada,
    render_sidebar,
)
from src.app.i18n_es import (
    COLORES_ACCESIBLES,
    aplicar_estilo_plotly,
    get_meta_ui,
    traducir_gini_tipo,
    traducir_pais,
    traducir_region,
)
from src.metrics.data_loader import get_connection
from src.metrics.indexing import calcular_indice_base_100

st.set_page_config(
    page_title="Explorador y Cobertura (1995–2025)",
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
dim_pais = cached_dim_pais().copy()

ind_pais_df = dim_ind[dim_ind["granularidad"] == "PAIS_ANIO"].copy()
ind_pais_df["subtitulo_es"] = ind_pais_df["indicador_id"].map(lambda i: get_meta_ui(i)["subtitulo"])
ind_map = dict(zip(ind_pais_df["subtitulo_es"], ind_pais_df["indicador_id"]))

dim_pais["pais_es"] = [
    traducir_pais(iso, nom) for iso, nom in zip(dim_pais["iso3"], dim_pais["nombre_pais"])
]
dim_pais_sorted = dim_pais.sort_values("pais_es")
paises_map = dict(zip(dim_pais_sorted["pais_es"], dim_pais_sorted["iso3"]))

st.title("¿Cómo le fue a cada país y qué tan completos son los datos?")
st.caption(
    f"Período activo: **{filtros['anio_inicio']}–{filtros['anio_fin']}** · "
    "Compara hasta 5 países entre sí y audita qué porcentaje de la población tiene mediciones reales cada año."
)

# ==============================================================================
# 1. COMPARADOR MULTI-PAÍS (1 A 5 PAÍSES)
# ==============================================================================
st.subheader("¿Cómo se comparan distintos países entre sí?")
st.caption("Evolución individual por país en valores reales y en índice comparado desde el año inicial.")

col_sel1, col_sel2 = st.columns([1.2, 1.8])
with col_sel1:
    ind_nombre = st.selectbox("¿Qué indicador quieres comparar?", options=list(ind_map.keys()))
    ind_id = ind_map[ind_nombre]
    meta_ind = ind_pais_df[ind_pais_df["indicador_id"] == ind_id].iloc[0]
    meta_ui = get_meta_ui(ind_id)

with col_sel2:
    default_paises = [
        p for p in ["Chile", "Estados Unidos", "China", "India", "Brasil"] if p in paises_map
    ]
    paises_sel = st.multiselect(
        "Elige hasta 5 países",
        options=list(paises_map.keys()),
        default=default_paises[:4],
        max_selections=5,
        placeholder="Selecciona uno o más países",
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
        df_paises = df_paises.copy()
        df_paises["pais_es"] = [
            traducir_pais(iso, nom) for iso, nom in zip(df_paises["iso3"], df_paises["nombre_pais"])
        ]
        df_paises["region_es"] = df_paises["region"].map(traducir_region)
        df_paises["imputado_es"] = df_paises["es_imputado"].map({True: "Sí", False: "No"}).fillna("No")
        df_paises["gini_tipo_es"] = df_paises["tipo_medicion_gini"].map(traducir_gini_tipo)

        tab_abs, tab_idx = st.tabs(
            ["Valores reales", f"Evolución comparada ({filtros['anio_inicio']} = 100)"]
        )

        paleta = COLORES_ACCESIBLES["paleta_categorica"]
        marcadores = ["circle", "square", "diamond", "triangle-up", "cross"]

        with tab_abs:
            fig_abs = go.Figure()
            for idx_p, (pais, grp) in enumerate(df_paises.groupby("pais_es")):
                if ind_id == "indice_gini":
                    hover_tpl = (
                        f"<b>{pais}</b><br>"
                        "Año: %{x}<br>"
                        f"Valor: %{{y:,.2f}} ({meta_ui['unidad_corta']})<br>"
                        "Dato rellenado: %{customdata[0]}<br>"
                        "Tipo de encuesta: %{customdata[1]}<extra></extra>"
                    )
                else:
                    hover_tpl = (
                        f"<b>{pais}</b><br>"
                        "Año: %{x}<br>"
                        f"Valor: %{{y:,.2f}} ({meta_ui['unidad_corta']})<extra></extra>"
                    )

                fig_abs.add_trace(
                    go.Scatter(
                        x=grp["anio"],
                        y=grp["valor"],
                        mode="lines+markers",
                        name=pais,
                        line=dict(color=paleta[idx_p % len(paleta)], width=2.5),
                        marker=dict(symbol=marcadores[idx_p % len(marcadores)], size=6),
                        customdata=grp[["imputado_es", "gini_tipo_es"]],
                        hovertemplate=hover_tpl,
                    )
                )
            fig_abs.update_layout(
                margin=dict(l=10, r=10, t=20, b=20),
                xaxis_title="Año",
                yaxis_title=f"{meta_ui['subtitulo']} ({meta_ui['unidad_corta']})",
                hovermode="x unified",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            )
            aplicar_estilo_plotly(fig_abs, height=380)
            st.plotly_chart(fig_abs, use_container_width=True)

        with tab_idx:
            fig_idx = go.Figure()
            for idx_p, (pais, grp) in enumerate(df_paises.groupby("pais_es")):
                tmp = grp[["anio", "valor", "polaridad"]].rename(columns={"valor": "valor_ponderado"})
                tmp["valor_mediana"] = tmp["valor_ponderado"]
                idx_df = calcular_indice_base_100(tmp, anio_base=filtros["anio_inicio"])
                fig_idx.add_trace(
                    go.Scatter(
                        x=idx_df["anio"],
                        y=idx_df["indice_base_100"],
                        mode="lines+markers",
                        name=pais,
                        line=dict(color=paleta[idx_p % len(paleta)], width=2.5),
                        marker=dict(symbol=marcadores[idx_p % len(marcadores)], size=6),
                        hovertemplate=(
                            f"<b>{pais}</b><br>Año: %{{x}}<br>"
                            "Índice comparado: %{y:.1f}<extra></extra>"
                        ),
                    )
                )
            fig_idx.add_hline(
                y=100,
                line_dash="dash",
                line_width=1.5,
                line_color=COLORES_ACCESIBLES["neutro"],
                annotation_text=f"Inicio ({filtros['anio_inicio']} = 100)",
            )
            fig_idx.update_layout(
                margin=dict(l=10, r=10, t=20, b=20),
                xaxis_title="Año",
                yaxis_title="Índice de progreso (>100 = mejora, <100 = retroceso)",
                hovermode="x unified",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            )
            aplicar_estilo_plotly(fig_idx, height=380)
            st.plotly_chart(fig_idx, use_container_width=True)

        # Tabla Auditable + Descarga CSV
        with st.expander("¿Quieres revisar los datos exactos? (Tabla descargable en CSV)", expanded=False):
            df_tabla = df_paises[[
                "anio", "iso3", "pais_es", "region_es",
                "valor", "unidad", "anio_base_ppa", "imputado_es",
                "metodo_imputacion", "gini_tipo_es", "poblacion_total",
            ]].rename(columns={
                "anio": "Año",
                "iso3": "Código",
                "pais_es": "País",
                "region_es": "Región",
                "valor": "Valor",
                "unidad": "Unidad",
                "anio_base_ppa": "Año base PPA",
                "imputado_es": "Dato rellenado",
                "metodo_imputacion": "Método",
                "gini_tipo_es": "Tipo de encuesta",
                "poblacion_total": "Población",
            })
            st.dataframe(df_tabla, use_container_width=True, hide_index=True)
            csv_bytes = df_tabla.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="Descargar datos en CSV",
                data=csv_bytes,
                file_name=f"datos_{ind_id}_{filtros['anio_inicio']}_{filtros['anio_fin']}.csv",
                mime="text/csv",
            )

st.divider()

# ==============================================================================
# 2. HEATMAP DE COBERTURA POBLACIONAL (INDICADOR x AÑO)
# ==============================================================================
st.subheader("¿Qué tan completos son los datos año a año?")
st.caption(
    "Porcentaje de la población con dato disponible por indicador y año. "
    "Permite detectar rezagos de publicación en encuestas recientes (como desnutrición crónica, pobreza extrema y desigualdad)."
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
    s["indicador_es"] = row["subtitulo_es"]
    cov_frames.append(s[["indicador_es", "anio", "cobertura_poblacional_pct"]])

df_cov = pd.concat(cov_frames, ignore_index=True)
pivot_cov = df_cov.pivot(
    index="indicador_es", columns="anio", values="cobertura_poblacional_pct"
).fillna(0.0)

fig_heat = px.imshow(
    pivot_cov,
    aspect="auto",
    color_continuous_scale=COLORES_ACCESIBLES["escala_cobertura"],
    zmin=0,
    zmax=100,
    labels=dict(x="Año", y="Indicador", color="Población con dato (%)"),
)
fig_heat.update_layout(
    margin=dict(l=10, r=10, t=20, b=20),
)
aplicar_estilo_plotly(fig_heat, height=380)
st.plotly_chart(fig_heat, use_container_width=True)