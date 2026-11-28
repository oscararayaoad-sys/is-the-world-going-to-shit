import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.app.components import (
    TOOLTIP_NOTAS_METODOLOGICAS,
    cached_dim_indicador,
    cached_indice_base_100,
    cached_resumen_30_anos,
    format_valor,
    render_sidebar,
)
from src.app.i18n_es import (
    COLORES_ACCESIBLES,
    aplicar_estilo_plotly,
    get_meta_ui,
)

st.set_page_config(
    page_title="¿El mundo está mejor o peor? (1995–2025)",
    page_icon="🌍",
    layout="wide",
)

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

filtros = render_sidebar()
dim_ind = cached_dim_indicador().set_index("indicador_id")
tiene_filtro_geo = bool(filtros["regiones"] or filtros["grupos_ingreso"])

st.title("¿El mundo está mejor o peor que hace 30 años?")
st.caption(
    f"Período activo: **{filtros['anio_inicio']}–{filtros['anio_fin']}** · "
    "Datos por país ponderados por población (cada persona pesa igual) · "
    "Homicidios evaluados con mediana · Precios comparables en **USD PPA 2021**."
)

# 1. Calcular resumen de los 10 indicadores en orden narrativo
resumen_rows = []
for ind_id in ORDEN_KPIS:
    if ind_id not in dim_ind.index:
        continue
    row = dim_ind.loc[ind_id]
    meta_ui = get_meta_ui(ind_id)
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
    )
    res.update({
        "pregunta": meta_ui["pregunta"],
        "subtitulo": meta_ui["subtitulo"],
        "dimension": row["dimension"],
        "polaridad": int(row["polaridad"]),
        "unidad": row["unidad"],
        "granularidad": row["granularidad"],
        "anio_base_ppa": row["anio_base_ppa"],
    })
    resumen_rows.append(res)

df_resumen = pd.DataFrame(resumen_rows)

# 2. Grid de KPI Cards (2 filas x 5 columnas)
st.subheader("¿Cómo cambió el mundo en los últimos 30 años?")
st.caption(
    f"Cada tarjeta compara el dato más reciente frente a {filtros['anio_inicio']}. "
    "Pasa el cursor sobre el ícono **?** para ver qué mide cada indicador y sus limitaciones."
)

for row_start in range(0, len(df_resumen), 5):
    cols = st.columns(5)
    chunk = df_resumen.iloc[row_start : row_start + 5]
    for col, (_, r) in zip(cols, chunk.iterrows()):
        with col:
            with st.container(border=True):
                st.markdown(f"**{r['pregunta']}**")
                delta = r["delta_pct_mejora"]
                delta_str = f"{delta:+.1f}% mejora" if pd.notna(delta) else "Sin datos"
                val_str = format_valor(r["valor_fin"], r["unidad"])

                st.metric(
                    label=r["subtitulo"],
                    value=val_str,
                    delta=delta_str,
                    delta_color="normal",
                    help=TOOLTIP_NOTAS_METODOLOGICAS.get(r["indicador_id"]),
                )

                badges = []
                if pd.notna(r["anio_ini_efectivo"]) and pd.notna(r["anio_fin_efectivo"]):
                    badges.append(f"{int(r['anio_ini_efectivo'])}→{int(r['anio_fin_efectivo'])}")
                if r["granularidad"] == "GLOBAL_ANIO":
                    badges.append("🌐 Dato planetario")
                elif pd.notna(r["cobertura_fin_pct"]):
                    cov = float(r["cobertura_fin_pct"])
                    if cov < 50.0:
                        badges.append(f"⚠️ Muestra pequeña ({cov:.0f}% pob.)")
                    else:
                        badges.append(f"Cobertura: {cov:.0f}% pob.")
                if r["indicador_id"] == "homicidios_100k":
                    badges.append("Mediana")

                st.caption(" · ".join(badges))

if tiene_filtro_geo:
    st.info(
        "🌐 **Filtros de región o ingreso activos:** El CO₂ y la temperatura se miden a escala "
        "planetaria, por lo que sus valores no cambian al filtrar por zona geográfica."
    )

st.divider()

# 3. Gráficos principales en 2 columnas
col_izq, col_der = st.columns([1, 1.35])

with col_izq:
    st.subheader(f"¿Qué mejoró y qué empeoró desde {filtros['anio_inicio']}?")
    st.caption(
        "Barras hacia la derecha (**+**, azul): el indicador avanzó en la dirección deseable. "
        "Barras hacia la izquierda (**−**, naranja): empeoró."
    )

    df_bar = df_resumen.dropna(subset=["delta_pct_mejora"]).sort_values("delta_pct_mejora")
    df_bar["sentido"] = df_bar["delta_pct_mejora"].apply(lambda x: "Mejora" if x >= 0 else "Retroceso")

    fig_bar = px.bar(
        df_bar,
        x="delta_pct_mejora",
        y="subtitulo",
        orientation="h",
        color="sentido",
        color_discrete_map={
            "Mejora": COLORES_ACCESIBLES["mejora"],
            "Retroceso": COLORES_ACCESIBLES["retroceso"],
        },
        text=df_bar["delta_pct_mejora"].map(lambda x: f"{x:+.1f}%"),
        labels={"delta_pct_mejora": "Cambio acumulado (%)", "subtitulo": ""},
    )
    fig_bar.update_traces(
        textposition="outside",
        cliponaxis=False,
        hovertemplate="<b>%{y}</b><br>Cambio en dirección de mejora: %{x:+.1f}%<extra></extra>",
    )
    fig_bar.add_vline(x=0, line_width=1.5, line_color=COLORES_ACCESIBLES["neutro"])
    fig_bar.update_layout(
        margin=dict(l=10, r=45, t=20, b=20),
        legend_title_text="",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    aplicar_estilo_plotly(fig_bar, height=460)
    st.plotly_chart(fig_bar, use_container_width=True)

with col_der:
    st.subheader("¿Cómo evolucionaron todos los indicadores juntos?")
    st.caption(
        f"Índice comparado (**{filtros['anio_inicio']} = 100**). "
        "Todos parten en 100: **subir siempre indica mejora y bajar indica retroceso**."
    )

    default_inds = [
        "esperanza_vida",
        "mort_infantil_u5",
        "pib_pc_ppa",
        "acceso_electricidad",
        "co2_ppm",
        "anomalia_temp_c",
    ]
    opciones_map = {get_meta_ui(i)["subtitulo"]: i for i in ORDEN_KPIS if i in dim_ind.index}
    default_nombres = [k for k, v in opciones_map.items() if v in default_inds]

    seleccion = st.multiselect(
        "Elige qué indicadores comparar",
        options=list(opciones_map.keys()),
        default=default_nombres,
        placeholder="Selecciona uno o más indicadores",
    )

    if not seleccion:
        st.info("Selecciona al menos un indicador arriba para ver su evolución comparada.")
    else:
        fig_idx = go.Figure()
        paleta = COLORES_ACCESIBLES["paleta_categorica"]
        trazos = ["solid", "dash", "dot", "dashdot"]

        for idx_i, nombre in enumerate(seleccion):
            ind_id = opciones_map[nombre]
            es_global = dim_ind.loc[ind_id, "granularidad"] == "GLOBAL_ANIO"
            serie = cached_indice_base_100(
                indicador_id=ind_id,
                anio_base=filtros["anio_inicio"],
                usar_mediana=(ind_id == "homicidios_100k"),
                regiones=None if es_global else filtros["regiones"],
                grupos_ingreso=None if es_global else filtros["grupos_ingreso"],
                incluir_imputados=filtros["incluir_imputados"],
                tipo_medicion_gini=filtros["tipo_medicion_gini"] if ind_id == "indice_gini" else None,
            )
            serie = serie[serie["anio"].between(filtros["anio_inicio"], filtros["anio_fin"])].dropna(
                subset=["indice_base_100"]
            )
            if serie.empty:
                continue

            fig_idx.add_trace(
                go.Scatter(
                    x=serie["anio"],
                    y=serie["indice_base_100"],
                    mode="lines",
                    name=nombre,
                    line=dict(
                        color=paleta[idx_i % len(paleta)],
                        width=2.5,
                        dash=trazos[(idx_i // len(paleta)) % len(trazos)],
                    ),
                    customdata=serie[["cobertura_poblacional_pct"]],
                    hovertemplate=(
                        f"<b>{nombre}</b><br>"
                        "Año: %{x}<br>"
                        "Índice comparado: %{y:.1f}<br>"
                        "Población con dato: %{customdata[0]:.1f}%<extra></extra>"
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
            legend=dict(orientation="h", yanchor="top", y=-0.18, xanchor="center", x=0.5),
        )
        aplicar_estilo_plotly(fig_idx, height=420)
        st.plotly_chart(fig_idx, use_container_width=True)