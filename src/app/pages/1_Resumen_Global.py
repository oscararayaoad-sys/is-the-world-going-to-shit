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
    cached_indice_base_100,
    cached_resumen_30_anos,
    format_valor,
)
from src.app.i18n import get_meta_ui, t
from src.app.theme import aplicar_estilo_plotly

ORDEN_KPIS = [
    "esperanza_vida",
    "mort_infantil_u5",
    "stunting_u5",
    "acceso_electricidad",
    "pib_pc_ppa",
    "pobreza_extrema_215",
    "indice_gini",
    "homicidios_100k",
    "co2_ppm",
    "anomalia_temp_c",
]

filtros = st.session_state["filtros"]
lang = filtros["lang"]
dark_mode = filtros["dark_mode"]
colorblind_mode = filtros["colorblind_mode"]
paleta = filtros["palette"]

dim_ind = cached_dim_indicador().set_index("indicador_id")
tiene_filtro_geo = bool(
    filtros["regiones"] or filtros["grupos_ingreso"] or filtros["paises"]
)

st.title(t("home_title", lang))
st.caption(t("home_caption", lang, ini=filtros["anio_inicio"], fin=filtros["anio_fin"]))

# 1. Calcular resumen de los 10 indicadores en orden narrativo
resumen_rows = []
for ind_id in ORDEN_KPIS:
    if ind_id not in dim_ind.index:
        continue
    row = dim_ind.loc[ind_id]
    meta_ui = get_meta_ui(ind_id, lang)
    es_global = row["granularidad"] == "GLOBAL_ANIO"
    usar_mediana = ind_id == "homicidios_100k"

    res = cached_resumen_30_anos(
        indicador_id=ind_id,
        anio_inicio=filtros["anio_inicio"],
        anio_fin=filtros["anio_fin"],
        usar_mediana=usar_mediana,
        regiones=None if es_global else filtros["regiones"],
        grupos_ingreso=None if es_global else filtros["grupos_ingreso"],
        incluir_imputados=filtros["incluir_imputados"],
        tipo_medicion_gini=filtros["tipo_medicion_gini"] if ind_id == "indice_gini" else None,
        iso3_list=None if es_global else filtros["paises"],
    )
    res.update({
        "pregunta": meta_ui["pregunta"],
        "subtitulo": meta_ui["subtitulo"],
        "tooltip": meta_ui["tooltip"],
        "dimension": row["dimension"],
        "polaridad": int(row["polaridad"]),
        "unidad": row["unidad"],
        "granularidad": row["granularidad"],
        "anio_base_ppa": row["anio_base_ppa"],
    })
    resumen_rows.append(res)

df_resumen = pd.DataFrame(resumen_rows)

# 2. Grid de KPI Cards (2 filas x 5 columnas)
st.subheader(t("home_kpi_header", lang))
st.caption(t("home_kpi_caption", lang, ini=filtros["anio_inicio"]))

for row_start in range(0, len(df_resumen), 5):
    cols = st.columns(5)
    chunk = df_resumen.iloc[row_start : row_start + 5]
    for col, (_, r) in zip(cols, chunk.iterrows()):
        with col:
            with st.container(border=True):
                st.markdown(f"**{r['pregunta']}**")
                delta = r["delta_pct_mejora"]
                delta_str = (
                    t("delta_mejora", lang, val=delta)
                    if pd.notna(delta)
                    else t("sin_datos", lang)
                )
                val_str = format_valor(r["valor_fin"], r["unidad"], lang)

                st.metric(
                    label=r["subtitulo"],
                    value=val_str,
                    delta=delta_str,
                    delta_color="normal",
                    help=r["tooltip"],
                )

                badges = []
                if pd.notna(r["anio_ini_efectivo"]) and pd.notna(r["anio_fin_efectivo"]):
                    badges.append(f"{int(r['anio_ini_efectivo'])}→{int(r['anio_fin_efectivo'])}")
                if r["granularidad"] == "GLOBAL_ANIO":
                    badges.append(t("badge_global", lang))
                elif pd.notna(r["cobertura_fin_pct"]):
                    cov = float(r["cobertura_fin_pct"])
                    if cov < 50.0:
                        badges.append(t("badge_low_cov", lang, cov=cov))
                    else:
                        badges.append(t("badge_cov", lang, cov=cov))
                if r["indicador_id"] == "homicidios_100k":
                    badges.append(t("badge_median", lang))

                st.caption(" · ".join(badges))

if tiene_filtro_geo:
    st.info(t("geo_filter_info", lang))

st.divider()

# 3. Gráficos principales en 2 columnas
col_izq, col_der = st.columns([1, 1.35])

with col_izq:
    st.subheader(t("home_bar_header", lang, ini=filtros["anio_inicio"]))
    st.caption(t("home_bar_caption", lang))

    lbl_mejora = t("lbl_mejora", lang)
    lbl_retroceso = t("lbl_retroceso", lang)

    df_bar = df_resumen.dropna(subset=["delta_pct_mejora"]).sort_values("delta_pct_mejora").copy()
    df_bar["sentido"] = df_bar["delta_pct_mejora"].apply(
        lambda x: lbl_mejora if x >= 0 else lbl_retroceso
    )

    fig_bar = px.bar(
        df_bar,
        x="delta_pct_mejora",
        y="subtitulo",
        orientation="h",
        color="sentido",
        color_discrete_map={
            lbl_mejora: paleta["mejora"],
            lbl_retroceso: paleta["retroceso"],
        },
        text=df_bar["delta_pct_mejora"].map(lambda x: f"{x:+.1f}%"),
        labels={"delta_pct_mejora": t("home_bar_x", lang), "subtitulo": ""},
    )
    fig_bar.update_traces(
        textposition="outside",
        cliponaxis=False,
        hovertemplate=f"<b>%{{y}}</b><br>{t('home_bar_hover', lang)}: %{{x:+.1f}}%<extra></extra>",
    )
    fig_bar.add_vline(x=0, line_width=1.5, line_color=paleta["neutro"])
    fig_bar.update_layout(
        margin=dict(l=10, r=45, t=20, b=20),
        legend_title_text="",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    aplicar_estilo_plotly(fig_bar, dark_mode=dark_mode, height=460)
    st.plotly_chart(fig_bar, use_container_width=True)

with col_der:
    st.subheader(t("home_idx_header", lang))
    st.caption(t("home_idx_caption", lang, ini=filtros["anio_inicio"]))

    ind_ids_disp = [i for i in ORDEN_KPIS if i in dim_ind.index]
    default_inds = [
        i
        for i in [
            "esperanza_vida",
            "mort_infantil_u5",
            "pib_pc_ppa",
            "acceso_electricidad",
            "co2_ppm",
            "anomalia_temp_c",
        ]
        if i in ind_ids_disp
    ]

    seleccion_ids = st.multiselect(
        t("home_idx_multi", lang),
        options=ind_ids_disp,
        default=default_inds,
        format_func=lambda i: get_meta_ui(i, lang)["subtitulo"],
        placeholder=t("home_idx_ph", lang),
        key="home_idx_sel_ids",
    )

    if not seleccion_ids:
        st.info(t("home_idx_empty", lang))
    else:
        fig_idx = go.Figure()
        paleta_cat = paleta["paleta_categorica"]
        trazos = ["solid", "dash", "dot", "dashdot"]
        marcadores = ["circle", "square", "diamond", "triangle-up", "cross", "x"]

        for idx_i, ind_id in enumerate(seleccion_ids):
            nombre = get_meta_ui(ind_id, lang)["subtitulo"]
            es_global = dim_ind.loc[ind_id, "granularidad"] == "GLOBAL_ANIO"
            serie = cached_indice_base_100(
                indicador_id=ind_id,
                anio_base=filtros["anio_inicio"],
                usar_mediana=(ind_id == "homicidios_100k"),
                regiones=None if es_global else filtros["regiones"],
                grupos_ingreso=None if es_global else filtros["grupos_ingreso"],
                incluir_imputados=filtros["incluir_imputados"],
                tipo_medicion_gini=filtros["tipo_medicion_gini"] if ind_id == "indice_gini" else None,
                iso3_list=None if es_global else filtros["paises"],
            )
            serie = serie[serie["anio"].between(filtros["anio_inicio"], filtros["anio_fin"])].dropna(
                subset=["indice_base_100"]
            )
            if serie.empty:
                continue

            dash_style = trazos[idx_i % len(trazos)] if colorblind_mode else "solid"
            trace_mode = "lines+markers" if colorblind_mode else "lines"

            fig_idx.add_trace(
                go.Scatter(
                    x=serie["anio"],
                    y=serie["indice_base_100"],
                    mode=trace_mode,
                    name=nombre,
                    line=dict(
                        color=paleta_cat[idx_i % len(paleta_cat)],
                        width=2.5,
                        dash=dash_style,
                    ),
                    marker=dict(
                        symbol=marcadores[idx_i % len(marcadores)],
                        size=5,
                    ),
                    customdata=serie[["cobertura_poblacional_pct"]],
                    hovertemplate=(
                        f"<b>{nombre}</b><br>"
                        f"{t('axis_year', lang)}: %{{x}}<br>"
                        f"{t('hover_idx', lang)}: %{{y:.1f}}<br>"
                        f"{t('hover_cov', lang)}: %{{customdata[0]:.1f}}%<extra></extra>"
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
            legend=dict(orientation="h", yanchor="top", y=-0.18, xanchor="center", x=0.5),
        )
        aplicar_estilo_plotly(fig_idx, dark_mode=dark_mode, height=420)
        st.plotly_chart(fig_idx, use_container_width=True)