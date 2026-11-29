import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import plotly.graph_objects as go
import streamlit as st

from src.app.components import cached_serie_agregada
from src.app.i18n import t
from src.app.theme import aplicar_estilo_plotly

filtros = st.session_state["filtros"]
lang = filtros["lang"]
dark_mode = filtros["dark_mode"]
paleta = filtros["palette"]
tiene_filtro_geo = bool(
    filtros["regiones"] or filtros["grupos_ingreso"] or filtros["paises"]
)

st.title(t("p3_title", lang))
st.caption(t("p3_caption", lang, ini=filtros["anio_inicio"], fin=filtros["anio_fin"]))

# ==============================================================================
# 1. SECCIÓN CLIMA GLOBAL (ESCALA PLANETARIA)
# ==============================================================================
st.subheader(t("p3_sec1_header", lang))
st.caption(t("p3_sec1_caption", lang))

if tiene_filtro_geo:
    st.info(t("geo_filter_info", lang))

df_co2 = cached_serie_agregada(
    indicador_id="co2_ppm",
    regiones=None,
    grupos_ingreso=None,
    iso3_list=None,
    incluir_imputados=True,
    tipo_medicion_gini=None,
)
df_co2 = df_co2[df_co2["anio"].between(filtros["anio_inicio"], filtros["anio_fin"])].dropna(
    subset=["valor_ponderado"]
)

df_temp = cached_serie_agregada(
    indicador_id="anomalia_temp_c",
    regiones=None,
    grupos_ingreso=None,
    iso3_list=None,
    incluir_imputados=True,
    tipo_medicion_gini=None,
)
df_temp = df_temp[df_temp["anio"].between(filtros["anio_inicio"], filtros["anio_fin"])].dropna(
    subset=["valor_ponderado"]
)

col_c1, col_c2 = st.columns(2)

with col_c1:
    st.markdown(f"**{t('p3_co2_q', lang)}**")
    st.caption(t("p3_co2_sub", lang))
    fig_co2 = go.Figure()
    fig_co2.add_trace(
        go.Scatter(
            x=df_co2["anio"],
            y=df_co2["valor_ponderado"],
            mode="lines+markers",
            line=dict(color=paleta["retroceso"], width=2.5),
            marker=dict(size=5),
            hovertemplate=f"{t('axis_year', lang)}: %{{x}}<br>CO₂: %{{y:.2f}} ppm<extra></extra>",
        )
    )
    fig_co2.update_layout(
        margin=dict(l=10, r=10, t=10, b=20),
        xaxis_title=t("axis_year", lang),
        yaxis_title=t("p3_co2_y", lang),
    )
    aplicar_estilo_plotly(fig_co2, dark_mode=dark_mode, height=320)
    st.plotly_chart(fig_co2, use_container_width=True)

with col_c2:
    st.markdown(f"**{t('p3_temp_q', lang)}**")
    st.caption(t("p3_temp_sub", lang))
    fig_temp = go.Figure()
    fig_temp.add_trace(
        go.Bar(
            x=df_temp["anio"],
            y=df_temp["valor_ponderado"],
            marker=dict(
                color=df_temp["valor_ponderado"],
                colorscale=paleta["escala_clima"],
                showscale=False,
            ),
            hovertemplate=(
                f"{t('axis_year', lang)}: %{{x}}<br>"
                f"{t('p3_temp_hover', lang)}: %{{y:+.2f}} °C<extra></extra>"
            ),
        )
    )
    fig_temp.add_hline(y=0, line_width=1.2, line_color=paleta["neutro"])
    fig_temp.update_layout(
        margin=dict(l=10, r=10, t=10, b=20),
        xaxis_title=t("axis_year", lang),
        yaxis_title=t("p3_temp_y", lang),
    )
    aplicar_estilo_plotly(fig_temp, dark_mode=dark_mode, height=320)
    st.plotly_chart(fig_temp, use_container_width=True)

st.divider()

# ==============================================================================
# 2. SECCIÓN SEGURIDAD: HOMICIDIOS (PROMEDIO PONDERADO VS MEDIANA)
# ==============================================================================
st.subheader(t("p3_sec2_header", lang))
st.caption(t("p3_sec2_caption", lang))

df_hom = cached_serie_agregada(
    indicador_id="homicidios_100k",
    regiones=filtros["regiones"],
    grupos_ingreso=filtros["grupos_ingreso"],
    iso3_list=filtros["paises"],
    incluir_imputados=True,
    tipo_medicion_gini=None,
)
df_hom = df_hom[df_hom["anio"].between(filtros["anio_inicio"], filtros["anio_fin"])].dropna(
    subset=["valor_ponderado"]
)

if df_hom.empty:
    st.warning(t("p3_hom_empty", lang))
else:
    fig_hom = go.Figure()
    fig_hom.add_trace(
        go.Scatter(
            x=df_hom["anio"],
            y=df_hom["valor_ponderado"],
            mode="lines+markers",
            name=t("p3_hom_w", lang),
            line=dict(color=paleta["retroceso"], width=2.5, dash="solid"),
            marker=dict(symbol="circle", size=6),
            customdata=df_hom[["cobertura_poblacional_pct", "paises_con_dato"]],
            hovertemplate=(
                f"{t('axis_year', lang)}: %{{x}}<br>"
                f"{t('hover_weighted', lang)}: %{{y:.2f}} {t('p3_hom_unit', lang)}<br>"
                f"{t('hover_cov', lang)}: %{{customdata[0]:.1f}}% "
                f"(%{{customdata[1]}} {t('p3_countries_word', lang)})<extra></extra>"
            ),
        )
    )
    fig_hom.add_trace(
        go.Scatter(
            x=df_hom["anio"],
            y=df_hom["valor_mediana"],
            mode="lines+markers",
            name=t("p3_hom_m", lang),
            line=dict(color=paleta["serie_primaria"], width=2.5, dash="dash"),
            marker=dict(symbol="square", size=6),
            hovertemplate=(
                f"{t('axis_year', lang)}: %{{x}}<br>"
                f"{t('badge_median', lang)}: %{{y:.2f}} {t('p3_hom_unit', lang)}<extra></extra>"
            ),
        )
    )
    fig_hom.update_layout(
        margin=dict(l=10, r=10, t=10, b=20),
        xaxis_title=t("axis_year", lang),
        yaxis_title=t("p3_hom_y", lang),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    aplicar_estilo_plotly(fig_hom, dark_mode=dark_mode, height=350)
    st.plotly_chart(fig_hom, use_container_width=True)

st.divider()

# ==============================================================================
# 3. SECCIÓN DESIGUALDAD: GINI (INGRESOS VS CONSUMO + AUDITORÍA)
# ==============================================================================
st.subheader(t("p3_sec3_header", lang))
st.caption(t("p3_sec3_caption", lang))

df_gini_inc = cached_serie_agregada(
    indicador_id="indice_gini",
    regiones=filtros["regiones"],
    grupos_ingreso=filtros["grupos_ingreso"],
    iso3_list=filtros["paises"],
    incluir_imputados=filtros["incluir_imputados"],
    tipo_medicion_gini="income",
)
df_gini_inc = df_gini_inc[df_gini_inc["anio"].between(filtros["anio_inicio"], filtros["anio_fin"])].dropna(
    subset=["valor_ponderado"]
)

df_gini_con = cached_serie_agregada(
    indicador_id="indice_gini",
    regiones=filtros["regiones"],
    grupos_ingreso=filtros["grupos_ingreso"],
    iso3_list=filtros["paises"],
    incluir_imputados=filtros["incluir_imputados"],
    tipo_medicion_gini="consumption",
)
df_gini_con = df_gini_con[df_gini_con["anio"].between(filtros["anio_inicio"], filtros["anio_fin"])].dropna(
    subset=["valor_ponderado"]
)

df_gini_all = cached_serie_agregada(
    indicador_id="indice_gini",
    regiones=filtros["regiones"],
    grupos_ingreso=filtros["grupos_ingreso"],
    iso3_list=filtros["paises"],
    incluir_imputados=filtros["incluir_imputados"],
    tipo_medicion_gini=filtros["tipo_medicion_gini"],
)
df_gini_all = df_gini_all[df_gini_all["anio"].between(filtros["anio_inicio"], filtros["anio_fin"])]

col_g1, col_g2 = st.columns([1.4, 1])

with col_g1:
    st.markdown(f"**{t('p3_gini_q1', lang)}**")
    st.caption(t("p3_gini_sub1", lang))
    fig_gini = go.Figure()
    if not df_gini_inc.empty:
        fig_gini.add_trace(
            go.Scatter(
                x=df_gini_inc["anio"],
                y=df_gini_inc["valor_ponderado"],
                mode="lines+markers",
                name=t("p3_gini_inc_lbl", lang),
                line=dict(color=paleta["serie_terciaria"], width=2.5, dash="solid"),
                marker=dict(symbol="circle", size=6),
                customdata=df_gini_inc[["cobertura_poblacional_pct", "paises_con_dato"]],
                hovertemplate=(
                    f"{t('axis_year', lang)}: %{{x}}<br>"
                    f"Gini ({t('sb_gini_inc', lang).lower()}): %{{y:.2f}}<br>"
                    f"{t('hover_cov', lang)}: %{{customdata[0]:.1f}}% "
                    f"(%{{customdata[1]}} {t('p3_countries_word', lang)})<extra></extra>"
                ),
            )
        )
    if not df_gini_con.empty:
        fig_gini.add_trace(
            go.Scatter(
                x=df_gini_con["anio"],
                y=df_gini_con["valor_ponderado"],
                mode="lines+markers",
                name=t("p3_gini_con_lbl", lang),
                line=dict(color=paleta["paleta_categorica"][2], width=2.5, dash="dash"),
                marker=dict(symbol="square", size=6),
                customdata=df_gini_con[["cobertura_poblacional_pct", "paises_con_dato"]],
                hovertemplate=(
                    f"{t('axis_year', lang)}: %{{x}}<br>"
                    f"Gini ({t('sb_gini_con', lang).lower()}): %{{y:.2f}}<br>"
                    f"{t('hover_cov', lang)}: %{{customdata[0]:.1f}}% "
                    f"(%{{customdata[1]}} {t('p3_countries_word', lang)})<extra></extra>"
                ),
            )
        )
    fig_gini.update_layout(
        margin=dict(l=10, r=10, t=10, b=20),
        xaxis_title=t("axis_year", lang),
        yaxis_title=t("p3_gini_y", lang),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    aplicar_estilo_plotly(fig_gini, dark_mode=dark_mode, height=340)
    st.plotly_chart(fig_gini, use_container_width=True)

with col_g2:
    st.markdown(f"**{t('p3_gini_q2', lang)}**")
    st.caption(t("p3_gini_sub2", lang))
    df_audit_g = df_gini_all.copy()
    df_audit_g["paises_observados"] = df_audit_g["paises_con_dato"] - df_audit_g["paises_imputados"]

    fig_imp = go.Figure()
    fig_imp.add_trace(
        go.Bar(
            x=df_audit_g["anio"],
            y=df_audit_g["paises_observados"],
            name=t("p3_gini_obs", lang),
            marker_color=paleta["observado"],
        )
    )
    fig_imp.add_trace(
        go.Bar(
            x=df_audit_g["anio"],
            y=df_audit_g["paises_imputados"],
            name=t("p3_gini_imp", lang),
            marker_color=paleta["imputado"],
        )
    )
    fig_imp.update_layout(
        barmode="stack",
        margin=dict(l=10, r=10, t=10, b=20),
        xaxis_title=t("axis_year", lang),
        yaxis_title=t("p3_gini_y2", lang),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    aplicar_estilo_plotly(fig_imp, dark_mode=dark_mode, height=340)
    st.plotly_chart(fig_imp, use_container_width=True)