import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.app.components import (
    TOOLTIP_NOTAS_METODOLOGICAS,
    cached_dim_indicador,
    cached_indice_base_100,
    cached_resumen_30_anos,
    format_valor,
    render_sidebar,
)

st.set_page_config(
    page_title="¿El mundo está mejor o peor? (1995–2025)",
    page_icon="🌍",
    layout="wide",
)

filtros = render_sidebar()
dim_ind = cached_dim_indicador()
tiene_filtro_geo = bool(filtros["regiones"] or filtros["grupos_ingreso"])

st.title("¿El mundo está mejor o peor que hace 30 años?")
st.caption(
    f"Ventana activa: **{filtros['anio_inicio']}–{filtros['anio_fin']}** · "
    "Agregaciones ponderadas por población (UN WPP) · Homicidios evaluados con mediana · "
    "Base PPA constante: **2021**."
)

# 1. Calcular resumen de los 10 indicadores
resumen_rows = []
for _, row in dim_ind.iterrows():
    ind_id = row["indicador_id"]
    usar_mediana = ind_id == "homicidios_100k"
    res = cached_resumen_30_anos(
        indicador_id=ind_id,
        anio_inicio=filtros["anio_inicio"],
        anio_fin=filtros["anio_fin"],
        usar_mediana=usar_mediana,
        regiones=filtros["regiones"],
        grupos_ingreso=filtros["grupos_ingreso"],
        incluir_imputados=filtros["incluir_imputados"],
        tipo_medicion_gini=filtros["tipo_medicion_gini"],
    )
    res.update({
        "nombre_indicador": row["nombre_indicador"],
        "dimension": row["dimension"],
        "polaridad": int(row["polaridad"]),
        "unidad": row["unidad"],
        "granularidad": row["granularidad"],
        "anio_base_ppa": row["anio_base_ppa"],
    })
    resumen_rows.append(res)

df_resumen = pd.DataFrame(resumen_rows)

# 2. Grid de KPI Cards (2 filas x 5 columnas)
st.subheader("Balance Ejecutivo (10 Indicadores)")
cols = st.columns(5)
for idx, r in df_resumen.iterrows():
    with cols[idx % 5]:
        delta = r["delta_pct_mejora"]
        delta_str = f"{delta:+.1f}% mejora" if pd.notna(delta) else "Sin datos"
        val_str = format_valor(r["valor_fin"], r["unidad"])

        st.metric(
            label=r["nombre_indicador"],
            value=val_str,
            delta=delta_str,
            delta_color="normal",
            help=TOOLTIP_NOTAS_METODOLOGICAS.get(r["indicador_id"]),
        )

        # Metadatos compactos de cobertura y granularidad
        badges = []
        if pd.notna(r["anio_ini_efectivo"]) and pd.notna(r["anio_fin_efectivo"]):
            badges.append(f"{int(r['anio_ini_efectivo'])}→{int(r['anio_fin_efectivo'])}")
        if r["granularidad"] == "GLOBAL_ANIO":
            badges.append("🌐 Serie Global")
        elif pd.notna(r["cobertura_fin_pct"]):
            cov = float(r["cobertura_fin_pct"])
            icon = "⚠️" if cov < 50.0 else "✅"
            badges.append(f"{icon} Cob: {cov:.1f}%")
        if r["indicador_id"] == "homicidios_100k":
            badges.append("Mediana")

        st.caption(" · ".join(badges))

if tiene_filtro_geo:
    st.info(
        "Tienes filtros geográficos/de ingreso activos. Los indicadores climáticos "
        "(`CO2` y `Anomalía de temperatura`) permanecen a escala **Global** por separación de granularidad."
    )

st.divider()

# 3. Gráficos principales en 2 columnas
col_izq, col_der = st.columns([1, 1.35])

with col_izq:
    st.subheader("Variación Ajustada por Polaridad (%)")
    df_bar = df_resumen.dropna(subset=["delta_pct_mejora"]).sort_values("delta_pct_mejora")
    df_bar["sentido"] = df_bar["delta_pct_mejora"].apply(lambda x: "Progreso" if x >= 0 else "Retroceso")

    fig_bar = px.bar(
        df_bar,
        x="delta_pct_mejora",
        y="nombre_indicador",
        orientation="h",
        color="sentido",
        color_discrete_map={"Progreso": "#2E7D32", "Retroceso": "#C62828"},
        text=df_bar["delta_pct_mejora"].map(lambda x: f"{x:+.1f}%"),
        labels={"delta_pct_mejora": "Δ% ajustado por polaridad", "nombre_indicador": ""},
    )
    fig_bar.add_vline(x=0, line_width=1, line_color="#555555")
    fig_bar.update_layout(
        height=460,
        margin=dict(l=10, r=20, t=20, b=20),
        legend_title_text="",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    st.plotly_chart(fig_bar, use_container_width=True)

with col_der:
    st.subheader(f"Evolución Comparada — Índice Base 100 ({filtros['anio_inicio']} = 100)")
    st.caption("Subir sobre 100 siempre indica **mejora**; bajar de 100 indica **retroceso**.")

    default_inds = [
        "esperanza_vida",
        "mort_infantil_u5",
        "pib_pc_ppa",
        "acceso_electricidad",
        "co2_ppm",
        "anomalia_temp_c",
    ]
    opciones_map = dict(zip(dim_ind["nombre_indicador"], dim_ind["indicador_id"]))
    default_nombres = [k for k, v in opciones_map.items() if v in default_inds]

    seleccion = st.multiselect(
        "Indicadores en gráfico Base 100",
        options=list(opciones_map.keys()),
        default=default_nombres,
    )

    fig_idx = go.Figure()
    for nombre in seleccion:
        ind_id = opciones_map[nombre]
        serie = cached_indice_base_100(
            indicador_id=ind_id,
            anio_base=filtros["anio_inicio"],
            usar_mediana=(ind_id == "homicidios_100k"),
            regiones=filtros["regiones"],
            grupos_ingreso=filtros["grupos_ingreso"],
            incluir_imputados=filtros["incluir_imputados"],
            tipo_medicion_gini=filtros["tipo_medicion_gini"],
        )
        serie = serie[serie["anio"].between(filtros["anio_inicio"], filtros["anio_fin"])]
        fig_idx.add_trace(
            go.Scatter(
                x=serie["anio"],
                y=serie["indice_base_100"],
                mode="lines",
                name=nombre,
                customdata=serie[["cobertura_poblacional_pct"]],
                hovertemplate=(
                    f"<b>{nombre}</b><br>"
                    "Año: %{x}<br>"
                    "Índice Base 100: %{y:.1f}<br>"
                    "Cobertura pob.: %{customdata[0]:.1f}%<extra></extra>"
                ),
            )
        )

    fig_idx.add_hline(y=100, line_dash="dash", line_color="#666666", annotation_text="Base 100")
    fig_idx.update_layout(
        height=420,
        margin=dict(l=10, r=10, t=20, b=20),
        xaxis_title="Año",
        yaxis_title="Índice Base 100 (ajustado por polaridad)",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="top", y=-0.18, xanchor="center", x=0.5),
    )
    st.plotly_chart(fig_idx, use_container_width=True)