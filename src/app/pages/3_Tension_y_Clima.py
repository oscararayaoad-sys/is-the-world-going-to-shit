import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.app.components import cached_serie_agregada, render_sidebar
from src.app.i18n_es import COLORES_ACCESIBLES, aplicar_estilo_plotly

st.set_page_config(
    page_title="Tensión y Clima (1995–2025)",
    page_icon="🌡️",
    layout="wide",
)

filtros = render_sidebar()
tiene_filtro_geo = bool(filtros["regiones"] or filtros["grupos_ingreso"])

st.title("¿En qué frentes estamos retrocediendo o estancados?")
st.caption(
    f"Período activo: **{filtros['anio_inicio']}–{filtros['anio_fin']}** · "
    "Evolución del clima global, la violencia homicida y la desigualdad de ingresos."
)

# ==============================================================================
# 1. SECCIÓN CLIMA GLOBAL (ESCALA PLANETARIA)
# ==============================================================================
st.subheader("¿Qué tan rápido está cambiando el clima?")
st.caption("Mediciones a escala planetaria (independientes de los filtros de región o ingreso).")

if tiene_filtro_geo:
    st.info(
        "🌐 **Dato planetario:** El CO₂ y la temperatura se miden a nivel global, "
        "por lo que los filtros de región o ingreso no modifican estos gráficos."
    )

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
    st.markdown("**¿Cuánto CO₂ acumulamos en el aire?**")
    st.caption("Concentración media anual de CO₂ (ppm) · Mientras más bajo, mejor · NOAA Mauna Loa")
    fig_co2 = go.Figure()
    fig_co2.add_trace(
        go.Scatter(
            x=df_co2["anio"],
            y=df_co2["valor_ponderado"],
            mode="lines+markers",
            line=dict(color=COLORES_ACCESIBLES["retroceso"], width=2.5),
            marker=dict(size=5),
            hovertemplate="Año: %{x}<br>CO₂: %{y:.2f} ppm<extra></extra>",
        )
    )
    fig_co2.update_layout(
        margin=dict(l=10, r=10, t=10, b=20),
        xaxis_title="Año",
        yaxis_title="Partes por millón (ppm)",
    )
    aplicar_estilo_plotly(fig_co2, height=320)
    st.plotly_chart(fig_co2, use_container_width=True)

with col_c2:
    st.markdown("**¿Cuánto se calentó el planeta?**")
    st.caption("Anomalía de temperatura global (°C respecto al promedio 1951–1980) · Mientras más bajo, mejor · NASA GISS")
    fig_temp = go.Figure()
    fig_temp.add_trace(
        go.Bar(
            x=df_temp["anio"],
            y=df_temp["valor_ponderado"],
            marker=dict(
                color=df_temp["valor_ponderado"],
                colorscale=COLORES_ACCESIBLES["escala_clima"],
                showscale=False,
            ),
            hovertemplate="Año: %{x}<br>Anomalía térmica: %{y:+.2f} °C<extra></extra>",
        )
    )
    fig_temp.add_hline(y=0, line_width=1.2, line_color=COLORES_ACCESIBLES["neutro"])
    fig_temp.update_layout(
        margin=dict(l=10, r=10, t=10, b=20),
        xaxis_title="Año",
        yaxis_title="°C sobre el promedio 1951–1980",
    )
    aplicar_estilo_plotly(fig_temp, height=320)
    st.plotly_chart(fig_temp, use_container_width=True)

st.divider()

# ==============================================================================
# 2. SECCIÓN SEGURIDAD: HOMICIDIOS (PROMEDIO PONDERADO VS MEDIANA)
# ==============================================================================
st.subheader("¿Es el mundo menos violento?")
st.caption(
    "Tasa de homicidios intencionales por 100.000 hab. (excluye muertes en guerras o conflictos armados). "
    "Se compara **promedio ponderado por población** frente a **mediana** para evitar distorsiones por casos extremos · UNODC / Banco Mundial."
)

df_hom = cached_serie_agregada(
    indicador_id="homicidios_100k",
    regiones=filtros["regiones"],
    grupos_ingreso=filtros["grupos_ingreso"],
    iso3_list=None,
    incluir_imputados=True,
    tipo_medicion_gini=None,
)
df_hom = df_hom[df_hom["anio"].between(filtros["anio_inicio"], filtros["anio_fin"])].dropna(
    subset=["valor_ponderado"]
)

if df_hom.empty:
    st.warning("Sin datos de homicidios para los filtros seleccionados.")
else:
    fig_hom = go.Figure()
    fig_hom.add_trace(
        go.Scatter(
            x=df_hom["anio"],
            y=df_hom["valor_ponderado"],
            mode="lines+markers",
            name="Promedio ponderado por población",
            line=dict(color=COLORES_ACCESIBLES["retroceso"], width=2.5, dash="solid"),
            marker=dict(symbol="circle", size=6),
            customdata=df_hom[["cobertura_poblacional_pct", "paises_con_dato"]],
            hovertemplate=(
                "Año: %{x}<br>Promedio ponderado: %{y:.2f} por 100.000 hab.<br>"
                "Población con dato: %{customdata[0]:.1f}% (%{customdata[1]} países)<extra></extra>"
            ),
        )
    )
    fig_hom.add_trace(
        go.Scatter(
            x=df_hom["anio"],
            y=df_hom["valor_mediana"],
            mode="lines+markers",
            name="Mediana (evita distorsión por casos extremos)",
            line=dict(color=COLORES_ACCESIBLES["serie_primaria"], width=2.5, dash="dash"),
            marker=dict(symbol="square", size=6),
            hovertemplate="Año: %{x}<br>Mediana: %{y:.2f} por 100.000 hab.<extra></extra>",
        )
    )
    fig_hom.update_layout(
        margin=dict(l=10, r=10, t=10, b=20),
        xaxis_title="Año",
        yaxis_title="Homicidios por 100.000 hab.",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    aplicar_estilo_plotly(fig_hom, height=350)
    st.plotly_chart(fig_hom, use_container_width=True)

st.divider()

# ==============================================================================
# 3. SECCIÓN DESIGUALDAD: GINI (INGRESOS VS CONSUMO + AUDITORÍA)
# ==============================================================================
st.subheader("¿Somos más o menos desiguales?")
st.caption(
    "Índice de Gini (0 = igualdad total, 100 = desigualdad máxima). "
    "Separado entre encuestas de **ingresos** y de **consumo** para no mezclar metodologías · Banco Mundial (PIP)."
)

df_gini_inc = cached_serie_agregada(
    indicador_id="indice_gini",
    regiones=filtros["regiones"],
    grupos_ingreso=filtros["grupos_ingreso"],
    iso3_list=None,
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
    iso3_list=None,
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
    iso3_list=None,
    incluir_imputados=filtros["incluir_imputados"],
    tipo_medicion_gini=filtros["tipo_medicion_gini"],
)
df_gini_all = df_gini_all[df_gini_all["anio"].between(filtros["anio_inicio"], filtros["anio_fin"])]

col_g1, col_g2 = st.columns([1.4, 1])

with col_g1:
    st.markdown("**¿Cambia la tendencia según cómo se mida?**")
    st.caption("Índice de Gini promedio ponderado por población: encuestas de ingresos vs. consumo.")
    fig_gini = go.Figure()
    if not df_gini_inc.empty:
        fig_gini.add_trace(
            go.Scatter(
                x=df_gini_inc["anio"],
                y=df_gini_inc["valor_ponderado"],
                mode="lines+markers",
                name="Medido por ingresos",
                line=dict(color=COLORES_ACCESIBLES["serie_terciaria"], width=2.5, dash="solid"),
                marker=dict(symbol="circle", size=6),
                customdata=df_gini_inc[["cobertura_poblacional_pct", "paises_con_dato"]],
                hovertemplate=(
                    "Año: %{x}<br>Gini (por ingresos): %{y:.2f}<br>"
                    "Población con dato: %{customdata[0]:.1f}% (%{customdata[1]} países)<extra></extra>"
                ),
            )
        )
    if not df_gini_con.empty:
        fig_gini.add_trace(
            go.Scatter(
                x=df_gini_con["anio"],
                y=df_gini_con["valor_ponderado"],
                mode="lines+markers",
                name="Medido por consumo",
                line=dict(color=COLORES_ACCESIBLES["paleta_categorica"][2], width=2.5, dash="dash"),
                marker=dict(symbol="square", size=6),
                customdata=df_gini_con[["cobertura_poblacional_pct", "paises_con_dato"]],
                hovertemplate=(
                    "Año: %{x}<br>Gini (por consumo): %{y:.2f}<br>"
                    "Población con dato: %{customdata[0]:.1f}% (%{customdata[1]} países)<extra></extra>"
                ),
            )
        )
    fig_gini.update_layout(
        margin=dict(l=10, r=10, t=10, b=20),
        xaxis_title="Año",
        yaxis_title="Índice de Gini (0–100)",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    aplicar_estilo_plotly(fig_gini, height=340)
    st.plotly_chart(fig_gini, use_container_width=True)

with col_g2:
    st.markdown("**¿Cuántos países tienen medición real cada año?**")
    st.caption("Países con encuesta oficial frente a valores rellenados entre encuestas (máx. 3 años).")
    df_audit_g = df_gini_all.copy()
    df_audit_g["paises_observados"] = df_audit_g["paises_con_dato"] - df_audit_g["paises_imputados"]

    fig_imp = go.Figure()
    fig_imp.add_trace(
        go.Bar(
            x=df_audit_g["anio"],
            y=df_audit_g["paises_observados"],
            name="Dato de encuesta real",
            marker_color=COLORES_ACCESIBLES["observado"],
        )
    )
    fig_imp.add_trace(
        go.Bar(
            x=df_audit_g["anio"],
            y=df_audit_g["paises_imputados"],
            name="Rellenado entre encuestas (≤ 3 años)",
            marker_color=COLORES_ACCESIBLES["imputado"],
        )
    )
    fig_imp.update_layout(
        barmode="stack",
        margin=dict(l=10, r=10, t=10, b=20),
        xaxis_title="Año",
        yaxis_title="Cantidad de países",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    aplicar_estilo_plotly(fig_imp, height=340)
    st.plotly_chart(fig_imp, use_container_width=True)