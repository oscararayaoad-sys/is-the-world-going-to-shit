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
)
from src.app.i18n import (
    get_meta_ui,
    t,
    traducir_gini_tipo,
    traducir_pais,
    traducir_region,
)
from src.app.theme import aplicar_estilo_plotly
from src.metrics.data_loader import get_connection
from src.metrics.indexing import calcular_indice_base_100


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


@st.cache_data(show_spinner=False)
def load_world_map_data(
    indicador_id: str,
    anio_inicio: int,
    anio_fin: int,
    regiones: tuple[str, ...] | None,
    grupos_ingreso: tuple[str, ...] | None,
    incluir_imputados: bool,
    tipo_medicion_gini: str | None,
    iso3_list: tuple[str, ...] | None = None,
) -> pd.DataFrame:
    where = [
        "f.indicador_id = ?",
        "f.anio BETWEEN ? AND ?",
        "f.valor IS NOT NULL",
    ]
    params: list = [indicador_id, anio_inicio, anio_fin]

    if regiones:
        ph = ", ".join(["?"] * len(regiones))
        where.append(f"p.region IN ({ph})")
        params.extend(regiones)

    if grupos_ingreso:
        ph = ", ".join(["?"] * len(grupos_ingreso))
        where.append(f"p.grupo_ingreso IN ({ph})")
        params.extend(grupos_ingreso)

    if iso3_list:
        ph = ", ".join(["?"] * len(iso3_list))
        where.append(f"p.iso3 IN ({ph})")
        params.extend(iso3_list)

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
        i.polaridad,
        f.valor
    FROM fact_indicadores_pais f
    INNER JOIN dim_pais p ON f.iso3 = p.iso3
    INNER JOIN dim_indicador i ON f.indicador_id = i.indicador_id
    WHERE {where_clause}
    ORDER BY f.anio, f.iso3
    """
    with get_connection() as con:
        return con.execute(query, params).df()


filtros = st.session_state["filtros"]
lang = filtros["lang"]
dark_mode = filtros["dark_mode"]
colorblind_mode = filtros["colorblind_mode"]
paleta = filtros["palette"]

dim_ind = cached_dim_indicador()
dim_pais = cached_dim_pais().copy()

ind_pais_df = dim_ind[dim_ind["granularidad"] == "PAIS_ANIO"].copy()
ind_ids = ind_pais_df["indicador_id"].tolist()

dim_pais["pais_ui"] = [
    traducir_pais(iso, nom, lang) for iso, nom in zip(dim_pais["iso3"], dim_pais["nombre_pais"])
]
dim_pais_sorted = dim_pais.sort_values("pais_ui")
iso3_to_name = dict(zip(dim_pais_sorted["iso3"], dim_pais_sorted["pais_ui"]))
iso3_options = dim_pais_sorted["iso3"].tolist()

st.title(t("p4_title", lang))
st.caption(t("p4_caption", lang, ini=filtros["anio_inicio"], fin=filtros["anio_fin"]))

# ==============================================================================
# 1. COMPARADOR MULTI-PAÍS (1 A 5 PAÍSES)
# ==============================================================================
st.subheader(t("p4_sec1_header", lang))
st.caption(t("p4_sec1_caption", lang))

col_sel1, col_sel2 = st.columns([1.2, 1.8])
with col_sel1:
    ind_id = st.selectbox(
        t("p4_sel_ind", lang),
        options=ind_ids,
        format_func=lambda i: get_meta_ui(i, lang)["subtitulo"],
        key="p4_ind_id",
    )
    meta_ui = get_meta_ui(ind_id, lang)

with col_sel2:
    default_iso3 = [c for c in ["CHL", "USA", "CHN", "IND"] if c in iso3_to_name]
    iso3_sel = st.multiselect(
        t("p4_sel_countries", lang),
        options=iso3_options,
        default=default_iso3,
        format_func=lambda iso: iso3_to_name[iso],
        max_selections=5,
        placeholder=t("p4_sel_countries_ph", lang),
        key="p4_countries_iso3",
    )

if not iso3_sel:
    st.info(t("p4_empty_countries", lang))
else:
    df_paises = load_country_series(
        indicador_id=ind_id,
        iso3_list=tuple(iso3_sel),
        anio_inicio=filtros["anio_inicio"],
        anio_fin=filtros["anio_fin"],
        incluir_imputados=filtros["incluir_imputados"],
        tipo_medicion_gini=filtros["tipo_medicion_gini"],
    )

    if df_paises.empty:
        st.warning(t("p4_empty_data", lang))
    else:
        df_paises = df_paises.copy()
        df_paises["pais_ui"] = [
            traducir_pais(iso, nom, lang)
            for iso, nom in zip(df_paises["iso3"], df_paises["nombre_pais"])
        ]
        df_paises["region_ui"] = df_paises["region"].map(lambda r: traducir_region(r, lang))
        df_paises["imputado_ui"] = (
            df_paises["es_imputado"]
            .map({True: t("p4_yes", lang), False: t("p4_no", lang)})
            .fillna(t("p4_no", lang))
        )
        df_paises["gini_tipo_ui"] = df_paises["tipo_medicion_gini"].map(
            lambda v: traducir_gini_tipo(v, lang)
        )

        tab_abs, tab_idx = st.tabs(
            [t("p4_tab_real", lang), t("p4_tab_idx", lang, ini=filtros["anio_inicio"])]
        )

        paleta_cat = paleta["paleta_categorica"]
        trazos = ["solid", "dash", "dot", "dashdot", "longdash"]
        marcadores = ["circle", "square", "diamond", "triangle-up", "cross"]

        with tab_abs:
            fig_abs = go.Figure()
            for idx_p, (pais, grp) in enumerate(df_paises.groupby("pais_ui")):
                if ind_id == "indice_gini":
                    hover_tpl = (
                        f"<b>{pais}</b><br>"
                        f"{t('axis_year', lang)}: %{{x}}<br>"
                        f"{t('p4_hover_val', lang)}: %{{y:,.2f}} ({meta_ui['unidad_corta']})<br>"
                        f"{t('p4_hover_imp', lang)}: %{{customdata[0]}}<br>"
                        f"{t('p4_hover_gini', lang)}: %{{customdata[1]}}<extra></extra>"
                    )
                else:
                    hover_tpl = (
                        f"<b>{pais}</b><br>"
                        f"{t('axis_year', lang)}: %{{x}}<br>"
                        f"{t('p4_hover_val', lang)}: %{{y:,.2f}} ({meta_ui['unidad_corta']})<extra></extra>"
                    )

                dash_style = trazos[idx_p % len(trazos)] if colorblind_mode else "solid"
                fig_abs.add_trace(
                    go.Scatter(
                        x=grp["anio"],
                        y=grp["valor"],
                        mode="lines+markers",
                        name=pais,
                        line=dict(
                            color=paleta_cat[idx_p % len(paleta_cat)],
                            width=2.5,
                            dash=dash_style,
                        ),
                        marker=dict(symbol=marcadores[idx_p % len(marcadores)], size=6),
                        customdata=grp[["imputado_ui", "gini_tipo_ui"]],
                        hovertemplate=hover_tpl,
                    )
                )
            fig_abs.update_layout(
                margin=dict(l=10, r=10, t=20, b=20),
                xaxis_title=t("axis_year", lang),
                yaxis_title=f"{meta_ui['subtitulo']} ({meta_ui['unidad_corta']})",
                hovermode="x unified",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            )
            aplicar_estilo_plotly(fig_abs, dark_mode=dark_mode, height=380)
            st.plotly_chart(fig_abs, use_container_width=True)

        with tab_idx:
            fig_idx = go.Figure()
            for idx_p, (pais, grp) in enumerate(df_paises.groupby("pais_ui")):
                tmp = grp[["anio", "valor", "polaridad"]].rename(columns={"valor": "valor_ponderado"})
                tmp["valor_mediana"] = tmp["valor_ponderado"]
                idx_df = calcular_indice_base_100(tmp, anio_base=filtros["anio_inicio"])

                dash_style = trazos[idx_p % len(trazos)] if colorblind_mode else "solid"
                fig_idx.add_trace(
                    go.Scatter(
                        x=idx_df["anio"],
                        y=idx_df["indice_base_100"],
                        mode="lines+markers",
                        name=pais,
                        line=dict(
                            color=paleta_cat[idx_p % len(paleta_cat)],
                            width=2.5,
                            dash=dash_style,
                        ),
                        marker=dict(symbol=marcadores[idx_p % len(marcadores)], size=6),
                        hovertemplate=(
                            f"<b>{pais}</b><br>"
                            f"{t('axis_year', lang)}: %{{x}}<br>"
                            f"{t('hover_idx', lang)}: %{{y:.1f}}<extra></extra>"
                        ),
                    )
                )
            fig_idx.add_hline(
                y=100,
                line_dash="dash",
                line_width=1.5,
                line_color=paleta["neutro"],
                annotation_text=t("annot_start", lang, ini=filtros["anio_inicio"]),
            )
            fig_idx.update_layout(
                margin=dict(l=10, r=10, t=20, b=20),
                xaxis_title=t("axis_year", lang),
                yaxis_title=t("axis_base100", lang),
                hovermode="x unified",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            )
            aplicar_estilo_plotly(fig_idx, dark_mode=dark_mode, height=380)
            st.plotly_chart(fig_idx, use_container_width=True)

        # Tabla Auditable + Descarga CSV
        with st.expander(t("p4_expander", lang), expanded=False):
            df_tabla = df_paises[[
                "anio", "iso3", "pais_ui", "region_ui",
                "valor", "unidad", "anio_base_ppa", "imputado_ui",
                "metodo_imputacion", "gini_tipo_ui", "poblacion_total",
            ]].rename(columns={
                "anio": t("col_anio", lang),
                "iso3": t("col_iso3", lang),
                "pais_ui": t("col_pais", lang),
                "region_ui": t("col_region", lang),
                "valor": t("col_valor", lang),
                "unidad": t("col_unidad", lang),
                "anio_base_ppa": t("col_ppa", lang),
                "imputado_ui": t("col_imp", lang),
                "metodo_imputacion": t("col_metodo", lang),
                "gini_tipo_ui": t("col_gini", lang),
                "poblacion_total": t("col_pob", lang),
            })
            st.dataframe(df_tabla, use_container_width=True, hide_index=True)
            csv_bytes = df_tabla.to_csv(index=False).encode("utf-8")
            st.download_button(
                label=t("p4_download", lang),
                data=csv_bytes,
                file_name=f"data_{ind_id}_{filtros['anio_inicio']}_{filtros['anio_fin']}.csv",
                mime="text/csv",
            )

st.divider()

# ==============================================================================
# 2. MAPA MUNDIAL ANIMADO (EVOLUCIÓN GEOGRÁFICA EN EL TIEMPO)
# ==============================================================================
map_header = (
    f"2. Mapa mundial animado: {meta_ui['subtitulo']}"
    if lang == "es"
    else f"2. Animated world map: {meta_ui['subtitulo']}"
)
map_caption = (
    "Evolución geográfica del indicador seleccionado. Los países en gris no reportan dato en ese año."
    if lang == "es"
    else "Geographic evolution of the selected indicator. Countries in gray have no reported data for that year."
)
st.subheader(map_header)
st.caption(map_caption)

df_map = load_world_map_data(
    indicador_id=ind_id,
    anio_inicio=filtros["anio_inicio"],
    anio_fin=filtros["anio_fin"],
    regiones=filtros["regiones"],
    grupos_ingreso=filtros["grupos_ingreso"],
    incluir_imputados=filtros["incluir_imputados"],
    tipo_medicion_gini=filtros["tipo_medicion_gini"],
    iso3_list=filtros["paises"],
)

if df_map.empty:
    st.warning(t("p4_empty_data", lang))
else:
    df_map = df_map.copy()
    df_map["pais_ui"] = [
        traducir_pais(iso, nom, lang) for iso, nom in zip(df_map["iso3"], df_map["nombre_pais"])
    ]
    polaridad = int(df_map["polaridad"].iloc[0])
    escala_mapa = "YlGnBu" if polaridad == 1 else "YlOrRd"

    v_min = float(df_map["valor"].quantile(0.02))
    v_max = float(df_map["valor"].quantile(0.98))
    if v_min >= v_max:
        v_min, v_max = float(df_map["valor"].min()), float(df_map["valor"].max())

    fig_map = px.choropleth(
        df_map,
        locations="iso3",
        color="valor",
        hover_name="pais_ui",
        animation_frame="anio",
        color_continuous_scale=escala_mapa,
        range_color=[v_min, v_max],
        projection="natural earth",
        labels={
            "valor": f"{meta_ui['subtitulo']} ({meta_ui['unidad_corta']})",
            "anio": t("axis_year", lang),
        },
    )
    fig_map.update_geos(
        bgcolor="rgba(0,0,0,0)",
        showframe=False,
        showcoastlines=True,
        coastlinecolor="#30363D" if dark_mode else "#CBD5E1",
        showland=True,
        landcolor="#1E2430" if dark_mode else "#E5E7EB",
        showcountries=True,
        countrycolor="#30363D" if dark_mode else "#CBD5E1",
    )
    fig_map.update_layout(
        margin=dict(l=0, r=0, t=10, b=0),
        coloraxis_colorbar=dict(title=meta_ui["unidad_corta"]),
    )
    aplicar_estilo_plotly(fig_map, dark_mode=dark_mode, height=520)
    st.plotly_chart(fig_map, use_container_width=True)

st.divider()

# ==============================================================================
# 3. HEATMAP DE COBERTURA POBLACIONAL (INDICADOR x AÑO)
# ==============================================================================
heat_header = (
    "3. Mapa de calor de cobertura poblacional (Indicador × Año)"
    if lang == "es"
    else "3. Population coverage heatmap (Indicator × Year)"
)
st.subheader(heat_header)
st.caption(t("p4_sec2_caption", lang))

cov_frames = []
for _, row in ind_pais_df.iterrows():
    s = cached_serie_agregada(
        indicador_id=row["indicador_id"],
        regiones=filtros["regiones"],
        grupos_ingreso=filtros["grupos_ingreso"],
        iso3_list=filtros["paises"],
        incluir_imputados=filtros["incluir_imputados"],
        tipo_medicion_gini=filtros["tipo_medicion_gini"],
    )
    s = s[s["anio"].between(filtros["anio_inicio"], filtros["anio_fin"])].copy()
    s["indicador_ui"] = get_meta_ui(row["indicador_id"], lang)["subtitulo"]
    cov_frames.append(s[["indicador_ui", "anio", "cobertura_poblacional_pct"]])

df_cov = pd.concat(cov_frames, ignore_index=True)
pivot_cov = df_cov.pivot(
    index="indicador_ui", columns="anio", values="cobertura_poblacional_pct"
).fillna(0.0)

fig_heat = px.imshow(
    pivot_cov,
    aspect="auto",
    color_continuous_scale=paleta["escala_cobertura"],
    zmin=0,
    zmax=100,
    labels=dict(
        x=t("axis_year", lang),
        y=t("p4_heat_ind", lang),
        color=t("p4_heat_color", lang),
    ),
)
fig_heat.update_layout(
    margin=dict(l=10, r=10, t=20, b=20),
)
aplicar_estilo_plotly(fig_heat, dark_mode=dark_mode, height=380)
st.plotly_chart(fig_heat, use_container_width=True)