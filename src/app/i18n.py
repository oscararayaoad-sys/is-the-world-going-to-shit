from __future__ import annotations

import pandas as pd

# ==============================================================================
# 1. METADATOS DE LOS 10 INDICADORES (ES / EN)
# ==============================================================================
INDICADOR_UI: dict[str, dict[str, dict[str, str]]] = {
    "es": {
        "esperanza_vida": {
            "pregunta": "¿Vivimos más años?",
            "subtitulo": "Esperanza de vida",
            "unidad_corta": "años",
            "fuente": "OMS / ONU",
            "tooltip": (
                "Años promedio que se espera viva un recién nacido. "
                "Agregación global ponderada por población (UN WPP). Mayor es mejor (+)."
            ),
        },
        "mort_infantil_u5": {
            "pregunta": "¿Sobreviven más niños?",
            "subtitulo": "Mortalidad infantil (<5 años)",
            "unidad_corta": "por 1.000 nac.",
            "fuente": "UNICEF / UN IGME",
            "tooltip": (
                "Defunciones de menores de 5 años por cada 1.000 nacidos vivos. "
                "Promedio ponderado por población. Menor es mejor (-)."
            ),
        },
        "stunting_u5": {
            "pregunta": "¿Crece mejor la infancia?",
            "subtitulo": "Retraso en crecimiento (<5 años)",
            "unidad_corta": "% menores 5",
            "fuente": "UNICEF / OMS",
            "tooltip": (
                "Porcentaje de niños menores de 5 años con baja talla para su edad (stunting). "
                "Cobertura basada en encuestas nacionales periódicas. Menor es mejor (-)."
            ),
        },
        "acceso_electricidad": {
            "pregunta": "¿Hay más acceso a energía?",
            "subtitulo": "Acceso a electricidad",
            "unidad_corta": "% población",
            "fuente": "Banco Mundial",
            "tooltip": (
                "Porcentaje de la población con acceso a electricidad. "
                "Agregado mediante promedio ponderado por población. Mayor es mejor (+)."
            ),
        },
        "pib_pc_ppa": {
            "pregunta": "¿Crece el ingreso por persona?",
            "subtitulo": "PIB per cápita (PPA)",
            "unidad_corta": "USD PPA 2021",
            "fuente": "Banco Mundial",
            "tooltip": (
                "Producto Interno Bruto per cápita en dólares internacionales constantes (PPA 2021), "
                "ajustado por inflación y costo de vida. Mayor es mejor (+)."
            ),
        },
        "pobreza_extrema_215": {
            "pregunta": "¿Disminuye la pobreza extrema?",
            "subtitulo": "Pobreza extrema ($2.15 PPA)",
            "unidad_corta": "% población",
            "fuente": "Banco Mundial (PIP)",
            "tooltip": (
                "Porcentaje de población viviendo con menos de $2.15 diarios en dólares PPA constantes. "
                "Menor es mejor (-)."
            ),
        },
        "indice_gini": {
            "pregunta": "¿Cambia la desigualdad interna?",
            "subtitulo": "Índice de Gini",
            "unidad_corta": "0–100",
            "fuente": "Banco Mundial (PIP)",
            "tooltip": (
                "Desigualdad de ingreso o consumo (0 = igualdad perfecta, 100 = máxima desigualdad). "
                "Serie dispersa con imputación acotada a máximo 3 años y filtro por tipo de medición. "
                "Menor es mejor (-)."
            ),
        },
        "homicidios_100k": {
            "pregunta": "¿Es el mundo más seguro?",
            "subtitulo": "Homicidios intencionales",
            "unidad_corta": "por 100k hab.",
            "fuente": "UNODC / Banco Mundial",
            "tooltip": (
                "Tasa de homicidios intencionales por 100.000 habitantes (excluye bajas de guerra). "
                "Por asimetría extrema se reporta junto a la mediana global. Menor es mejor (-)."
            ),
        },
        "co2_ppm": {
            "pregunta": "¿Cuánto CO₂ acumulamos?",
            "subtitulo": "Concentración de CO₂",
            "unidad_corta": "ppm",
            "fuente": "NOAA / OWID",
            "tooltip": (
                "Concentración atmosférica promedio global de dióxido de carbono (partes por millón). "
                "Medición a escala planetaria, independiente de filtros geográficos. Menor es mejor (-)."
            ),
        },
        "anomalia_temp_c": {
            "pregunta": "¿Cuánto se calienta el planeta?",
            "subtitulo": "Anomalía de temperatura",
            "unidad_corta": "°C vs base",
            "fuente": "NASA GISS / OWID",
            "tooltip": (
                "Desviación de la temperatura superficial global respecto al promedio histórico de referencia. "
                "Medición a escala planetaria. Menor es mejor (-)."
            ),
        },
    },
    "en": {
        "esperanza_vida": {
            "pregunta": "Are we living longer?",
            "subtitulo": "Life expectancy",
            "unidad_corta": "years",
            "fuente": "WHO / UN",
            "tooltip": (
                "Average number of years a newborn is expected to live. "
                "Population-weighted global aggregation (UN WPP). Higher is better (+)."
            ),
        },
        "mort_infantil_u5": {
            "pregunta": "Are more children surviving?",
            "subtitulo": "Under-5 mortality",
            "unidad_corta": "per 1,000 births",
            "fuente": "UNICEF / UN IGME",
            "tooltip": (
                "Deaths of children under age 5 per 1,000 live births. "
                "Population-weighted average. Lower is better (-)."
            ),
        },
        "stunting_u5": {
            "pregunta": "Are children growing healthier?",
            "subtitulo": "Child stunting (<5 yrs)",
            "unidad_corta": "% under 5",
            "fuente": "UNICEF / WHO",
            "tooltip": (
                "Share of children under 5 with low height-for-age (stunting). "
                "Coverage depends on periodic national surveys. Lower is better (-)."
            ),
        },
        "acceso_electricidad": {
            "pregunta": "Is energy access expanding?",
            "subtitulo": "Electricity access",
            "unidad_corta": "% population",
            "fuente": "World Bank",
            "tooltip": (
                "Percentage of population with access to electricity. "
                "Population-weighted aggregation. Higher is better (+)."
            ),
        },
        "pib_pc_ppa": {
            "pregunta": "Is income per person rising?",
            "subtitulo": "GDP per capita (PPP)",
            "unidad_corta": "2021 PPP USD",
            "fuente": "World Bank",
            "tooltip": (
                "Gross Domestic Product per capita in constant 2021 international dollars (PPP), "
                "adjusted for inflation and cost of living. Higher is better (+)."
            ),
        },
        "pobreza_extrema_215": {
            "pregunta": "Is extreme poverty falling?",
            "subtitulo": "Extreme poverty ($2.15 PPP)",
            "unidad_corta": "% population",
            "fuente": "World Bank (PIP)",
            "tooltip": (
                "Share of population living on less than $2.15 per day in constant PPP dollars. "
                "Lower is better (-)."
            ),
        },
        "indice_gini": {
            "pregunta": "Is within-country inequality shifting?",
            "subtitulo": "Gini index",
            "unidad_corta": "0–100",
            "fuente": "World Bank (PIP)",
            "tooltip": (
                "Income or consumption inequality (0 = perfect equality, 100 = maximum inequality). "
                "Sparse series with capped 3-year imputation and measurement-type filter. Lower is better (-)."
            ),
        },
        "homicidios_100k": {
            "pregunta": "Is the world getting safer?",
            "subtitulo": "Intentional homicides",
            "unidad_corta": "per 100k pop.",
            "fuente": "UNODC / World Bank",
            "tooltip": (
                "Intentional homicide rate per 100,000 people (excludes armed conflict casualties). "
                "Reported alongside the global median due to extreme skewness. Lower is better (-)."
            ),
        },
        "co2_ppm": {
            "pregunta": "How much CO₂ is accumulating?",
            "subtitulo": "Atmospheric CO₂",
            "unidad_corta": "ppm",
            "fuente": "NOAA / OWID",
            "tooltip": (
                "Global average atmospheric carbon dioxide concentration (parts per million). "
                "Measured at the planetary scale, unaffected by geographic filters. Lower is better (-)."
            ),
        },
        "anomalia_temp_c": {
            "pregunta": "How fast is the planet warming?",
            "subtitulo": "Temperature anomaly",
            "unidad_corta": "°C vs baseline",
            "fuente": "NASA GISS / OWID",
            "tooltip": (
                "Global surface temperature deviation relative to historical baseline average. "
                "Measured at the planetary scale. Lower is better (-)."
            ),
        },
    },
}

# ==============================================================================
# 2. TEXTOS DE INTERFAZ (ES / EN)
# ==============================================================================
UI_TEXTS: dict[str, dict[str, str]] = {
    "es": {
        # Navegación lateral
        "nav_home": "Resumen Global",
        "nav_p2": "Progreso Humano",
        "nav_p3": "Tensión y Clima",
        "nav_p4": "Explorador y Cobertura",
        # Sidebar: Accesibilidad y vista
        "sb_access_header": "Accesibilidad y vista",
        "sb_colorblind": "Modo daltónico (Okabe-Ito)",
        "sb_colorblind_help": "Reemplaza colores estándar por la paleta Okabe-Ito y añade trazos/marcadores diferenciados.",
        "sb_dark_mode": "Modo oscuro",
        "sb_dark_mode_help": "Alterna entre fondo oscuro y claro en la interfaz y en todos los gráficos.",
        # Sidebar: Filtros globales
        "sb_title": "Filtros globales",
        "sb_caption": "Se aplican de forma sincronizada a todas las páginas.",
        "sb_period": "Ventana temporal",
        "sb_period_help": "Define el rango de años para los gráficos y el año base del Índice Base 100.",
        "sb_regions": "Regiones del mundo",
        "sb_regions_ph": "Todas las regiones",
        "sb_regions_help": "Filtra los indicadores de nivel país. Las métricas climáticas globales no cambian.",
        "sb_income": "Grupos de ingreso (Banco Mundial)",
        "sb_income_ph": "Todos los niveles de ingreso",
        "sb_income_help": "Segmenta los países según la clasificación oficial de ingresos del Banco Mundial.",
        "sb_gini_header": "Opciones metodológicas (Gini)",
        "sb_gini_imp": "Incluir imputación acotada (≤3 años)",
        "sb_gini_imp_help": "Interpola brechas cortas de hasta 3 años en encuestas de desigualdad para mejorar la cobertura.",
        "sb_gini_type": "Tipo de medición Gini",
        "sb_gini_all": "Todos",
        "sb_gini_inc": "Ingreso",
        "sb_gini_con": "Consumo",
        "sb_gini_type_help": "Permite separar encuestas basadas en ingreso de encuestas basadas en consumo.",
        "sb_footer": "Fuentes: Banco Mundial, OMS, UNICEF, UNODC, NOAA, NASA GISS y ONU (WPP).",
        # Ejes y etiquetas comunes
        "axis_year": "Año",
        "axis_base100": "Índice Base 100 (mayor = mejor)",
        "hover_idx": "Índice Base 100",
        "hover_cov": "Cobertura",
        "hover_weighted": "Promedio ponderado",
        "hover_countries": "Países con dato",
        "annot_start": "Inicio ({ini} = 100)",
        "delta_mejora": "{val:+.1f}% mejora",
        "sin_datos": "Sin datos",
        "badge_global": "Dato planetario",
        "badge_low_cov": "Muestra pequeña ({cov:.0f}% pob.)",
        "badge_cov": "Cobertura: {cov:.0f}% pob.",
        "badge_median": "Mediana",
        "geo_filter_info": (
            "**Filtros de región o ingreso activos:** El CO₂ y la temperatura se miden a escala "
            "planetaria, por lo que sus valores no cambian al filtrar por zona geográfica."
        ),
        # Página 1: Resumen Global
        "home_title": "¿El mundo está mejor o peor que hace 30 años?",
        "home_caption": (
            "Balance empírico ({ini}–{fin}) basado en 10 indicadores de progreso humano, tensión sistémica y clima. "
            "Agregaciones ponderadas por población anual."
        ),
        "home_kpi_header": "Tablero de balance global",
        "home_kpi_caption": (
            "Cada tarjeta muestra el último valor disponible en la ventana y su variación porcentual "
            "ajustada por polaridad desde {ini} (positivo = mejora)."
        ),
        "home_bar_header": "Balance neto de progreso desde {ini}",
        "home_bar_caption": "Variación ajustada por polaridad: hacia la derecha indica mejora; hacia la izquierda, retroceso.",
        "lbl_mejora": "Mejora",
        "lbl_retroceso": "Retroceso",
        "home_bar_x": "Cambio ajustado por polaridad (%)",
        "home_bar_hover": "Cambio ajustado",
        "home_idx_header": "Trayectorias comparadas (Índice Base 100)",
        "home_idx_caption": (
            "Normalizado a {ini} = 100 y ajustado por polaridad: subir sobre 100 siempre representa mejora, "
            "independiente de la unidad original."
        ),
        "home_idx_multi": "Indicadores a comparar:",
        "home_idx_ph": "Selecciona uno o más indicadores",
        "home_idx_empty": "Selecciona al menos un indicador para mostrar las trayectorias.",
        # Página 2: Progreso Humano
        "p2_title": "Progreso Humano: Salud, Nutrición, Energía e Ingreso",
        "p2_caption": "Evolución ponderada por población ({ini}–{fin}) y relación entre ingreso y bienestar por país.",
        "p2_sec1_header": "Tendencias ponderadas de bienestar (panel 2×3)",
        "p2_sec1_caption": "Cada serie refleja el promedio ponderado por población de los países con dato en cada año.",
        "p2_no_data": "Sin datos disponibles para los filtros seleccionados.",
        "p2_sec2_header": "¿Los países con mayores ingresos también muestran mayor progreso humano?",
        "p2_sec2_caption": (
            "Ingreso promedio por persona (escala logarítmica) frente a cada indicador de bienestar en el tiempo. "
            "El tamaño de cada burbuja representa la población del país."
        ),
        "p2_radio_y": "Indicador del eje vertical (contra PIB per cápita):",
        "p2_opt_le": "Esperanza de vida (años)",
        "p2_opt_mort": "Mortalidad infantil (<5 años)",
        "p2_gap_empty": "No hay países con datos simultáneos de PIB per cápita y el indicador elegido para estos filtros.",
        "p2_gap_x": "PIB per cápita (USD PPA 2021, escala log)",
        "p2_gap_region": "Región",
        "p2_gap_pop": "Población",
        # Página 3: Tensión y Clima
        "p3_title": "Tensión Sistémica y Clima",
        "p3_caption": "Trayectoria climática planetaria, asimetría en homicidios y auditoría de desigualdad ({ini}–{fin}).",
        "p3_sec1_header": "1. Clima global (escala planetaria)",
        "p3_sec1_caption": "Modelado en tabla de hechos global independiente para evitar duplicaciones con métricas por país.",
        "p3_co2_q": "¿Cómo ha evolucionado el CO₂ atmosférico?",
        "p3_co2_sub": "Concentración promedio global (ppm) · NOAA / OWID",
        "p3_co2_y": "CO₂ (ppm)",
        "p3_temp_q": "¿Cuánto se desvía la temperatura global?",
        "p3_temp_sub": "Anomalía superficial (°C respecto al periodo base) · NASA GISS / OWID",
        "p3_temp_hover": "Anomalía",
        "p3_temp_y": "Anomalía (°C)",
        "p3_sec2_header": "2. Seguridad: Homicidios intencionales (promedio ponderado vs. mediana)",
        "p3_sec2_caption": (
            "Debido a valores atípicos extremos en algunos países, se contrasta el promedio ponderado "
            "con la mediana global."
        ),
        "p3_hom_empty": "Sin datos de homicidios para los filtros seleccionados.",
        "p3_hom_w": "Promedio ponderado",
        "p3_hom_m": "Mediana entre países",
        "p3_hom_unit": "por 100k hab.",
        "p3_countries_word": "países",
        "p3_hom_y": "Tasa por 100.000 habitantes",
        "p3_sec3_header": "3. Desigualdad interna: Índice de Gini (ingreso vs. consumo y auditoría)",
        "p3_sec3_caption": (
            "Las encuestas de ingreso suelen arrojar un Gini mayor que las de consumo. "
            "A la derecha se audita cuántos países cuentan con dato observado frente a imputación acotada (≤3 años)."
        ),
        "p3_gini_q1": "Gini ponderado según tipo de encuesta",
        "p3_gini_sub1": "Separación metodológica entre mediciones de ingreso y consumo · Banco Mundial (PIP)",
        "p3_gini_inc_lbl": "Encuestas de ingreso",
        "p3_gini_con_lbl": "Encuestas de consumo",
        "p3_gini_y": "Índice de Gini (0–100)",
        "p3_gini_q2": "Auditoría de cobertura: observados vs. imputados",
        "p3_gini_sub2": "Número de países incluidos por año según el filtro activo de imputación",
        "p3_gini_obs": "Observados",
        "p3_gini_imp": "Imputados (≤3 años)",
        "p3_gini_y2": "Número de países",
        # Página 4: Explorador y Cobertura
        "p4_title": "Explorador por País y Auditoría de Cobertura",
        "p4_caption": "Comparación directa entre países, descarga de datos auditables y mapa de cobertura ({ini}–{fin}).",
        "p4_sec1_header": "1. Comparador multi-país (hasta 5 países)",
        "p4_sec1_caption": "Contrasta valores reales o trayectorias normalizadas (Índice Base 100) entre países específicos.",
        "p4_sel_ind": "Indicador a analizar:",
        "p4_sel_countries": "Países a comparar (máximo 5):",
        "p4_sel_countries_ph": "Selecciona hasta 5 países",
        "p4_empty_countries": "Selecciona al menos un país para visualizar su evolución.",
        "p4_empty_data": "No existen registros para esa combinación de países, indicador y filtros.",
        "p4_yes": "Sí",
        "p4_no": "No",
        "p4_tab_real": "Valores reales",
        "p4_tab_idx": "Índice Base 100 ({ini} = 100)",
        "p4_hover_val": "Valor",
        "p4_hover_imp": "Imputado",
        "p4_hover_gini": "Tipo Gini",
        "p4_expander": "Ver tabla auditable y descargar CSV",
        "col_anio": "Año",
        "col_iso3": "ISO3",
        "col_pais": "País",
        "col_region": "Región",
        "col_valor": "Valor",
        "col_unidad": "Unidad",
        "col_ppa": "Año base PPA",
        "col_imp": "Imputado",
        "col_metodo": "Método imputación",
        "col_gini": "Tipo Gini",
        "col_pob": "Población",
        "p4_download": "Descargar datos filtrados (CSV)",
        "p4_sec2_header": "2. Mapa de calor de cobertura poblacional (Indicador × Año)",
        "p4_sec2_caption": (
            "Porcentaje de la población del universo filtrado que cuenta con dato válido en cada año. "
            "Permite auditar brechas históricas de medición."
        ),
        "p4_heat_ind": "Indicador",
        "p4_heat_color": "Cobertura (% pob.)",
    },
    "en": {
        # Sidebar navigation
        "nav_home": "Global Overview",
        "nav_p2": "Human Progress",
        "nav_p3": "Tension & Climate",
        "nav_p4": "Explorer & Coverage",
        # Sidebar: Accessibility & display
        "sb_access_header": "Accessibility & display",
        "sb_colorblind": "Colorblind mode (Okabe-Ito)",
        "sb_colorblind_help": "Switches to the Okabe-Ito colorblind-safe palette and adds distinct line styles/markers.",
        "sb_dark_mode": "Dark mode",
        "sb_dark_mode_help": "Toggles between dark and light backgrounds across the interface and all charts.",
        # Sidebar: Global filters
        "sb_title": "Global filters",
        "sb_caption": "Applied synchronously across all pages.",
        "sb_period": "Time window",
        "sb_period_help": "Sets the year range for charts and the base year for Base 100 indexing.",
        "sb_regions": "World regions",
        "sb_regions_ph": "All regions",
        "sb_regions_help": "Filters country-level indicators. Planetary climate metrics remain unchanged.",
        "sb_income": "Income groups (World Bank)",
        "sb_income_ph": "All income levels",
        "sb_income_help": "Segments countries by official World Bank income classification.",
        "sb_gini_header": "Methodological options (Gini)",
        "sb_gini_imp": "Include capped imputation (≤3 yrs)",
        "sb_gini_imp_help": "Interpolates short gaps up to 3 years in inequality surveys to improve coverage.",
        "sb_gini_type": "Gini measurement type",
        "sb_gini_all": "All",
        "sb_gini_inc": "Income",
        "sb_gini_con": "Consumption",
        "sb_gini_type_help": "Separates income-based household surveys from consumption-based surveys.",
        "sb_footer": "Sources: World Bank, WHO, UNICEF, UNODC, NOAA, NASA GISS & UN (WPP).",
        # Common axes & labels
        "axis_year": "Year",
        "axis_base100": "Base 100 Index (higher = better)",
        "hover_idx": "Base 100 Index",
        "hover_cov": "Coverage",
        "hover_weighted": "Population-weighted avg",
        "hover_countries": "Countries with data",
        "annot_start": "Baseline ({ini} = 100)",
        "delta_mejora": "{val:+.1f}% improvement",
        "sin_datos": "No data",
        "badge_global": "Planetary data",
        "badge_low_cov": "Small sample ({cov:.0f}% pop.)",
        "badge_cov": "Coverage: {cov:.0f}% pop.",
        "badge_median": "Median",
        "geo_filter_info": (
            "**Region or income filters active:** CO₂ and temperature are measured at the planetary "
            "scale, so their values do not change when filtering by geography."
        ),
        # Page 1: Global Overview
        "home_title": "Is the world better or worse than 30 years ago?",
        "home_caption": (
            "Empirical balance ({ini}–{fin}) across 10 indicators of human progress, systemic tension, and climate. "
            "Aggregations weighted by annual population."
        ),
        "home_kpi_header": "Global balance scorecard",
        "home_kpi_caption": (
            "Each card shows the latest available value in the window and its polarity-adjusted percentage "
            "change since {ini} (positive = improvement)."
        ),
        "home_bar_header": "Net progress balance since {ini}",
        "home_bar_caption": "Polarity-adjusted change: right indicates improvement; left indicates deterioration.",
        "lbl_mejora": "Improvement",
        "lbl_retroceso": "Deterioration",
        "home_bar_x": "Polarity-adjusted change (%)",
        "home_bar_hover": "Adjusted change",
        "home_idx_header": "Comparative trajectories (Base 100 Index)",
        "home_idx_caption": (
            "Normalized to {ini} = 100 and polarity-adjusted: rising above 100 always represents improvement, "
            "regardless of original units."
        ),
        "home_idx_multi": "Indicators to compare:",
        "home_idx_ph": "Select one or more indicators",
        "home_idx_empty": "Select at least one indicator to plot trajectories.",
        # Page 2: Human Progress
        "p2_title": "Human Progress: Health, Nutrition, Energy & Income",
        "p2_caption": "Population-weighted trends ({ini}–{fin}) and country-level relationship between income and well-being.",
        "p2_sec1_header": "Population-weighted well-being trends (2×3 panel)",
        "p2_sec1_caption": "Each series reflects the population-weighted average of countries reporting data each year.",
        "p2_no_data": "No data available for the selected filters.",
        "p2_sec2_header": "Do higher-income countries also achieve greater human progress?",
        "p2_sec2_caption": (
            "Average income per person (log scale) versus each well-being indicator over time. "
            "Bubble size represents country population."
        ),
        "p2_radio_y": "Vertical axis indicator (vs. GDP per capita):",
        "p2_opt_le": "Life expectancy (years)",
        "p2_opt_mort": "Under-5 mortality (per 1,000 births)",
        "p2_gap_empty": "No countries have simultaneous GDP per capita and selected indicator data for these filters.",
        "p2_gap_x": "GDP per capita (2021 PPP USD, log scale)",
        "p2_gap_region": "Region",
        "p2_gap_pop": "Population",
        # Page 3: Tension & Climate
        "p3_title": "Systemic Tension & Climate",
        "p3_caption": "Planetary climate trajectory, homicide skewness, and inequality data audit ({ini}–{fin}).",
        "p3_sec1_header": "1. Global climate (planetary scale)",
        "p3_sec1_caption": "Modeled in a separate global fact table to prevent duplication across country-level joins.",
        "p3_co2_q": "How has atmospheric CO₂ evolved?",
        "p3_co2_sub": "Global average concentration (ppm) · NOAA / OWID",
        "p3_co2_y": "CO₂ (ppm)",
        "p3_temp_q": "How far is global temperature deviating?",
        "p3_temp_sub": "Surface anomaly (°C relative to baseline) · NASA GISS / OWID",
        "p3_temp_hover": "Anomaly",
        "p3_temp_y": "Anomaly (°C)",
        "p3_sec2_header": "2. Security: Intentional homicides (weighted average vs. median)",
        "p3_sec2_caption": (
            "Due to extreme outliers in a subset of countries, the population-weighted average "
            "is contrasted with the global median."
        ),
        "p3_hom_empty": "No homicide data available for the selected filters.",
        "p3_hom_w": "Weighted average",
        "p3_hom_m": "Country median",
        "p3_hom_unit": "per 100k pop.",
        "p3_countries_word": "countries",
        "p3_hom_y": "Rate per 100,000 people",
        "p3_sec3_header": "3. Within-country inequality: Gini index (income vs. consumption & audit)",
        "p3_sec3_caption": (
            "Income surveys typically yield higher Gini scores than consumption surveys. "
            "The right chart audits observed countries versus capped imputation (≤3 years)."
        ),
        "p3_gini_q1": "Population-weighted Gini by survey type",
        "p3_gini_sub1": "Methodological split between income and consumption surveys · World Bank (PIP)",
        "p3_gini_inc_lbl": "Income surveys",
        "p3_gini_con_lbl": "Consumption surveys",
        "p3_gini_y": "Gini index (0–100)",
        "p3_gini_q2": "Coverage audit: observed vs. imputed",
        "p3_gini_sub2": "Number of countries included per year under the active imputation filter",
        "p3_gini_obs": "Observed",
        "p3_gini_imp": "Imputed (≤3 yrs)",
        "p3_gini_y2": "Number of countries",
        # Page 4: Explorer & Coverage
        "p4_title": "Country Explorer & Coverage Audit",
        "p4_caption": "Direct country comparison, auditable data export, and coverage heatmap ({ini}–{fin}).",
        "p4_sec1_header": "1. Multi-country comparator (up to 5 countries)",
        "p4_sec1_caption": "Compare raw values or normalized trajectories (Base 100 Index) across selected countries.",
        "p4_sel_ind": "Indicator to analyze:",
        "p4_sel_countries": "Countries to compare (max 5):",
        "p4_sel_countries_ph": "Select up to 5 countries",
        "p4_empty_countries": "Select at least one country to display its trajectory.",
        "p4_empty_data": "No records exist for this combination of countries, indicator, and filters.",
        "p4_yes": "Yes",
        "p4_no": "No",
        "p4_tab_real": "Actual values",
        "p4_tab_idx": "Base 100 Index ({ini} = 100)",
        "p4_hover_val": "Value",
        "p4_hover_imp": "Imputed",
        "p4_hover_gini": "Gini type",
        "p4_expander": "View auditable table & download CSV",
        "col_anio": "Year",
        "col_iso3": "ISO3",
        "col_pais": "Country",
        "col_region": "Region",
        "col_valor": "Value",
        "col_unidad": "Unit",
        "col_ppa": "PPP base year",
        "col_imp": "Imputed",
        "col_metodo": "Imputation method",
        "col_gini": "Gini type",
        "col_pob": "Population",
        "p4_download": "Download filtered data (CSV)",
        "p4_sec2_header": "2. Population coverage heatmap (Indicator × Year)",
        "p4_sec2_caption": (
            "Percentage of the filtered population universe with valid data in each year. "
            "Highlights historical reporting gaps."
        ),
        "p4_heat_ind": "Indicator",
        "p4_heat_color": "Coverage (% pop.)",
    },
}

# ==============================================================================
# 3. TRADUCCIÓN DE REGIONES, INGRESOS, GINI Y PAÍSES
# ==============================================================================
REGION_MAP_ES: dict[str, str] = {
    "East Asia & Pacific": "Asia Oriental y el Pacífico",
    "Europe & Central Asia": "Europa y Asia Central",
    "Latin America & Caribbean": "América Latina y el Caribe",
    "Middle East & North Africa": "Medio Oriente y Norte de África",
    "North America": "América del Norte",
    "South Asia": "Asia Meridional",
    "Sub-Saharan Africa": "África Subsahariana",
    "No clasificado": "No clasificado",
}

REGION_MAP_EN: dict[str, str] = {
    "No clasificado": "Unclassified",
}

INGRESO_MAP_ES: dict[str, str] = {
    "High income": "Ingreso alto",
    "Upper middle income": "Ingreso medio alto",
    "Lower middle income": "Ingreso medio bajo",
    "Low income": "Ingreso bajo",
    "No clasificado": "No clasificado",
}

INGRESO_MAP_EN: dict[str, str] = {
    "No clasificado": "Unclassified",
}

PAIS_MAP_ES: dict[str, str] = {
    "AFG": "Afganistán",
    "DEU": "Alemania",
    "SAU": "Arabia Saudita",
    "DZA": "Argelia",
    "ARG": "Argentina",
    "AUS": "Australia",
    "AUT": "Austria",
    "BEL": "Bélgica",
    "BOL": "Bolivia",
    "BRA": "Brasil",
    "CAN": "Canadá",
    "CHL": "Chile",
    "CHN": "China",
    "COL": "Colombia",
    "KOR": "Corea del Sur",
    "CRI": "Costa Rica",
    "CUB": "Cuba",
    "DNK": "Dinamarca",
    "ECU": "Ecuador",
    "EGY": "Egipto",
    "SLV": "El Salvador",
    "ARE": "Emiratos Árabes Unidos",
    "ESP": "España",
    "USA": "Estados Unidos",
    "ETH": "Etiopía",
    "PHL": "Filipinas",
    "FIN": "Finlandia",
    "FRA": "Francia",
    "GRC": "Grecia",
    "GTM": "Guatemala",
    "HTI": "Haití",
    "HND": "Honduras",
    "HUN": "Hungría",
    "IND": "India",
    "IDN": "Indonesia",
    "IRQ": "Irak",
    "IRN": "Irán",
    "IRL": "Irlanda",
    "ISL": "Islandia",
    "ISR": "Israel",
    "ITA": "Italia",
    "JPN": "Japón",
    "KEN": "Kenia",
    "MAR": "Marruecos",
    "MEX": "México",
    "NIC": "Nicaragua",
    "NGA": "Nigeria",
    "NOR": "Noruega",
    "NZL": "Nueva Zelanda",
    "NLD": "Países Bajos",
    "PAK": "Pakistán",
    "PAN": "Panamá",
    "PRY": "Paraguay",
    "PER": "Perú",
    "POL": "Polonia",
    "PRT": "Portugal",
    "GBR": "Reino Unido",
    "CZE": "República Checa",
    "DOM": "República Dominicana",
    "ROU": "Rumania",
    "RUS": "Rusia",
    "SGP": "Singapur",
    "ZAF": "Sudáfrica",
    "SWE": "Suecia",
    "CHE": "Suiza",
    "THA": "Tailandia",
    "TUR": "Turquía",
    "UKR": "Ucrania",
    "URY": "Uruguay",
    "VEN": "Venezuela",
    "VNM": "Vietnam",
}


# ==============================================================================
# 4. FUNCIONES HELPER
# ==============================================================================
def t(key: str, lang: str = "es", **kwargs) -> str:
    """Devuelve el texto localizado para `key` en el idioma activo (`es` o `en`)."""
    dicc = UI_TEXTS.get(lang, UI_TEXTS["es"])
    texto = dicc.get(key, UI_TEXTS["es"].get(key, key))
    return texto.format(**kwargs) if kwargs else texto


def get_meta_ui(indicador_id: str, lang: str = "es") -> dict[str, str]:
    """Devuelve metadatos localizados de un indicador."""
    dicc = INDICADOR_UI.get(lang, INDICADOR_UI["es"])
    if indicador_id in dicc:
        return dicc[indicador_id]
    return {
        "pregunta": indicador_id,
        "subtitulo": indicador_id,
        "unidad_corta": "",
        "fuente": "",
        "tooltip": "",
    }


def traducir_region(region: str | None, lang: str = "es") -> str:
    if not region or pd.isna(region):
        return "No clasificado" if lang == "es" else "Unclassified"
    if lang == "es":
        return REGION_MAP_ES.get(region, region)
    return REGION_MAP_EN.get(region, region)


def traducir_ingreso(grupo_ingreso: str | None, lang: str = "es") -> str:
    if not grupo_ingreso or pd.isna(grupo_ingreso):
        return "No clasificado" if lang == "es" else "Unclassified"
    if lang == "es":
        return INGRESO_MAP_ES.get(grupo_ingreso, grupo_ingreso)
    return INGRESO_MAP_EN.get(grupo_ingreso, grupo_ingreso)


def traducir_pais(iso3: str | None, nombre_pais: str | None, lang: str = "es") -> str:
    nombre = nombre_pais or iso3 or ""
    if lang == "es" and iso3 in PAIS_MAP_ES:
        return PAIS_MAP_ES[iso3]
    return nombre


def traducir_gini_tipo(tipo: str | None, lang: str = "es") -> str:
    if tipo is None or pd.isna(tipo):
        return "N/A"
    valor = str(tipo).strip().lower()
    if valor == "income":
        return "Ingreso" if lang == "es" else "Income"
    if valor == "consumption":
        return "Consumo" if lang == "es" else "Consumption"
    return str(tipo)