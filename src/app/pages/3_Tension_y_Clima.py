import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.app.components import cached_serie_agregada, render_sidebar

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

st.set_page_config(
    page_title="Tensión Sistémica y Clima (1995–2025)",
    page_icon="🌡️",
    layout="wide",
)

filtros = render_sidebar()
tiene_filtro_geo = bool(filtros["regiones"] or filtros["grupos_ingreso"])

st.title("Eje de Tensión Sistémica y Clima")
st.caption(
    f"Ventana activa: **{filtros['anio_inicio']}–{filtros['anio_fin']}** · "
    "Separación estricta de granularidad climática (`GLOBAL_ANIO`), "
    "mediana obligatoria en homicidios y control de sesgo `income`/`consumption` en Gini."
)

# ==============================================================================
# 1. SECCIÓN CLIMA GLOBAL (GLOBAL_ANIO)
# ==============================================================================
st.subheader("1. Clima Global — Granularidad `GLOBAL_ANIO`")
if tiene_filtro_geo:
    st.info("🌐 **Serie Global (sin filtro regional/ingreso):** Los indicadores climáticos no se filtran por país o región.")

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
    st.markdown("**Concentración atmosférica de CO₂ (ppm)**")
    st.caption("NOAA Mauna Loa Annual Mean · Polaridad: Menor es mejor (-)")
    fig_co2 = go.Figure()
    fig_co2.add_trace(
        go.Scatter(
            x=df_co2["anio"],
            y=df_co2["valor_ponderado"],
            mode="lines+markers",
            line=dict(color="#B71C1C", width=2.5),
            marker=dict(size=5),
            hovertemplate="Año: %{x}<br>CO₂: %{y:.2f} ppm<extra></extra>",
        )
    )
    fig_co2.update_layout(
        height=320,
        margin=dict(l=10, r=10, t=10, b=20),
        xaxis_title="Año",
        yaxis_title="ppm",
    )
    st.plotly_chart(fig_co2, use_container_width=True)

with col_c2:
    st.markdown("**Anomalía de temperatura global (°C)**")
    st.caption("NASA GISS (base 1951–1980, columna J-D) · Polaridad: Menor es mejor (-)")
    fig_temp = go.Figure()
    fig_temp.add_trace(
        go.Bar(
            x=df_temp["anio"],
            y=df_temp["valor_ponderado"],
            marker=dict(
                color=df_temp["valor_ponderado"],
                colorscale="YlOrRd",
                showscale=False,
            ),
            hovertemplate="Año: %{x}<br>Anomalía: %{y:+.2f} °C<extra></extra>",
        )
    )
    fig_temp.add_hline(y=0, line_width=1, line_color="#444444")
    fig_temp.update_layout(
        height=320,
        margin=dict(l=10, r=10, t=10, b=20),
        xaxis_title="Año",
        yaxis_title="°C sobre base 1951–1980",
    )
    st.plotly_chart(fig_temp, use_container_width=True)

st.divider()

# ==============================================================================
# 2. SECCIÓN SEGURIDAD: HOMICIDIOS (PROMEDIO PONDERADO VS MEDIANA)
# ==============================================================================
st.subheader("2. Seguridad — Homicidios Intencionales (por 100k hab.)")
st.caption(
    "UNODC / Banco Mundial · Excluye muertes por conflictos armados/guerras. "
    "Se compara **Promedio ponderado por población** contra **Mediana** para controlar valores atípicos."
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
            line=dict(color="#E65100", width=2.5),
            customdata=df_hom[["cobertura_poblacional_pct", "paises_con_dato"]],
            hovertemplate=(
                "Año: %{x}<br>Promedio ponderado: %{y:.2f} / 100k<br>"
                "Cobertura pob.: %{customdata[0]:.1f}% (%{customdata[1]} países)<extra></extra>"
            ),
        )
    )
    fig_hom.add_trace(
        go.Scatter(
            x=df_hom["anio"],
            y=df_hom["valor_mediana"],
            mode="lines+markers",
            name="Mediana (robusta a outliers)",
            line=dict(color="#1565C0", width=2.5, dash="dash"),
            hovertemplate="Año: %{x}<br>Mediana: %{y:.2f} / 100k<extra></extra>",
        )
    )
    fig_hom.update_layout(
        height=350,
        margin=dict(l=10, r=10, t=10, b=20),
        xaxis_title="Año",
        yaxis_title="Homicidios por 100,000 hab.",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    st.plotly_chart(fig_hom, use_container_width=True)

st.divider()

# ==============================================================================
# 3. SECCIÓN DESIGUALDAD: GINI (INCOME VS CONSUMPTION + IMPUTADOS)
# ==============================================================================
st.subheader("3. Desigualdad — Índice de Gini (Escala 0–100)")
st.caption(
    "World Bank PIP · Las encuestas de **ingreso (`income`)** suelen registrar valores más altos que las de "
    "**consumo (`consumption`)**. Nunca deben mezclarse sin visibilidad."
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
    st.markdown("**Tendencia separada por `welfare_type`**")
    fig_gini = go.Figure()
    if not df_gini_inc.empty:
        fig_gini.add_trace(
            go.Scatter(
                x=df_gini_inc["anio"],
                y=df_gini_inc["valor_ponderado"],
                mode="lines+markers",
                name="Ingreso (income)",
                line=dict(color="#6A1B9A", width=2.5),
                customdata=df_gini_inc[["cobertura_poblacional_pct", "paises_con_dato"]],
                hovertemplate=(
                    "Año: %{x}<br>Gini (income): %{y:.2f}<br>"
                    "Cobertura pob.: %{customdata[0]:.1f}% (%{customdata[1]} países)<extra></extra>"
                ),
            )
        )
    if not df_gini_con.empty:
        fig_gini.add_trace(
            go.Scatter(
                x=df_gini_con["anio"],
                y=df_gini_con["valor_ponderado"],
                mode="lines+markers",
                name="Consumo (consumption)",
                line=dict(color="#00838F", width=2.5),
                customdata=df_gini_con[["cobertura_poblacional_pct", "paises_con_dato"]],
                hovertemplate=(
                    "Año: %{x}<br>Gini (consumption): %{y:.2f}<br>"
                    "Cobertura pob.: %{customdata[0]:.1f}% (%{customdata[1]} países)<extra></extra>"
                ),
            )
        )
    fig_gini.update_layout(
        height=340,
        margin=dict(l=10, r=10, t=10, b=20),
        xaxis_title="Año",
        yaxis_title="Índice de Gini (0–100)",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    st.plotly_chart(fig_gini, use_container_width=True)

with col_g2:
    st.markdown("**Auditoría de países observados vs. imputados**")
    df_audit_g = df_gini_all.copy()
    df_audit_g["paises_observados"] = df_audit_g["paises_con_dato"] - df_audit_g["paises_imputados"]

    fig_imp = go.Figure()
    fig_imp.add_trace(
        go.Bar(
            x=df_audit_g["anio"],
            y=df_audit_g["paises_observados"],
            name="Observados",
            marker_color="#2E7D32",
        )
    )
    fig_imp.add_trace(
        go.Bar(
            x=df_audit_g["anio"],
            y=df_audit_g["paises_imputados"],
            name="Imputados (≤ 3 años)",
            marker_color="#F9A825",
        )
    )
    fig_imp.update_layout(
        barmode="stack",
        height=340,
        margin=dict(l=10, r=10, t=10, b=20),
        xaxis_title="Año",
        yaxis_title="Cantidad de países",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    st.plotly_chart(fig_imp, use_container_width=True)