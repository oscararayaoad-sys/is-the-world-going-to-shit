"""Internacionalización bilingüe (ES / EN) para todo el dashboard."""

from __future__ import annotations

from src.app.i18n_es import (
    GINI_TIPO_ES,
    INGRESO_ES,
    PAIS_ES,
    REGION_ES,
)

# ==============================================================================
# 1. GLOSARIO BILINGÜE DE LOS 10 INDICADORES
# ==============================================================================
INDICADOR_UI: dict[str, dict[str, dict[str, str]]] = {
    "es": {
        "esperanza_vida": {
            "pregunta": "¿Vivimos más años?",
            "subtitulo": "Esperanza de vida",
            "unidad_corta": "años",
            "fuente": "OMS / ONU",
            "tooltip": (
                "Años promedio que se espera que viva una persona al nacer, ponderado por población. "
                "Los datos llegan hasta 2024 e incluyen estimaciones demográficas en países sin registro civil completo."
            ),
        },
        "mort_infantil_u5": {
            "pregunta": "¿Sobreviven más niños?",
            "subtitulo": "Mortalidad infantil (<5 años)",
            "unidad_corta": "por 1.000 nac. vivos",
            "fuente": "UNICEF / UN IGME",
            "tooltip": (
                "Fallecimientos de menores de 5 años por cada 1.000 nacidos vivos (mientras más bajo, mejor). "
                "Promedio ponderado por población con datos oficiales hasta 2024."
            ),
        },
        "stunting_u5": {
            "pregunta": "¿Crecen mejor nutridos los niños?",
            "subtitulo": "Desnutrición crónica infantil",
            "unidad_corta": "% menores de 5 años",
            "fuente": "UNICEF / OMS",
            "tooltip": (
                "Porcentaje de niños menores de 5 años con baja estatura para su edad. "
                "Depende de encuestas poco frecuentes: muy pocos países tienen mediciones publicadas en 2024."
            ),
        },
        "acceso_electricidad": {
            "pregunta": "¿Más gente tiene luz en casa?",
            "subtitulo": "Acceso a electricidad",
            "unidad_corta": "% de la población",
            "fuente": "Banco Mundial",
            "tooltip": (
                "Porcentaje de personas con acceso a energía eléctrica, ponderado por población. "
                "En los años 90 faltaban registros en varios países (62% de cobertura en 1995), pero desde 2010 cubre casi todo el mundo."
            ),
        },
        "pib_pc_ppa": {
            "pregunta": "¿Produce más riqueza cada persona?",
            "subtitulo": "Ingreso promedio (PIB per cápita)",
            "unidad_corta": "USD PPA 2021",
            "fuente": "Banco Mundial",
            "tooltip": (
                "Producción económica promedio por persona ajustada por costo de vida (dólares constantes PPA 2021). "
                "Mide el promedio total, pero no muestra cómo se reparte el ingreso dentro de cada país."
            ),
        },
        "pobreza_extrema_215": {
            "pregunta": "¿Hay menos personas en pobreza extrema?",
            "subtitulo": "Pobreza extrema",
            "unidad_corta": "% con menos de $2,15/día",
            "fuente": "Banco Mundial",
            "tooltip": (
                "Porcentaje de personas que viven con menos de $2,15 diarios ajustados por costo de vida (PPA 2021). "
                "Se basa en encuestas de hogares no anuales, por lo que 2024–2025 tiene baja cobertura."
            ),
        },
        "indice_gini": {
            "pregunta": "¿Somos más o menos desiguales?",
            "subtitulo": "Desigualdad de ingresos (Gini)",
            "unidad_corta": "índice 0–100",
            "fuente": "Banco Mundial (PIP)",
            "tooltip": (
                "Mide la desigualdad de 0 (igualdad total) a 100 (desigualdad máxima). "
                "Las encuestas de ingresos suelen dar valores más altos que las de consumo; puedes filtrarlas o desactivar el relleno de vacíos en el menú lateral."
            ),
        },
        "homicidios_100k": {
            "pregunta": "¿Es el mundo menos violento?",
            "subtitulo": "Tasa de homicidios",
            "unidad_corta": "por 100.000 hab.",
            "fuente": "UNODC / Banco Mundial",
            "tooltip": (
                "Homicidios intencionales por cada 100.000 habitantes (excluye muertes en guerras o conflictos armados). "
                "Se evalúa con la mediana para evitar que pocos países con violencia extrema distorsionen el panorama global."
            ),
        },
        "co2_ppm": {
            "pregunta": "¿Cuánto CO₂ acumulamos en el aire?",
            "subtitulo": "Concentración de CO₂",
            "unidad_corta": "ppm",
            "fuente": "NOAA Mauna Loa",
            "tooltip": (
                "Concentración promedio anual de dióxido de carbono en la atmósfera (partes por millón). "
                "Es una medición planetaria: no cambia al filtrar por región o nivel de ingreso."
            ),
        },
        "anomalia_temp_c": {
            "pregunta": "¿Cuánto se calentó el planeta?",
            "subtitulo": "Temperatura global",
            "unidad_corta": "°C vs. 1951–1980",
            "fuente": "NASA GISS",
            "tooltip": (
                "Diferencia de temperatura promedio global anual respecto al promedio de 1951–1980 (no frente a la era preindustrial). "
                "Es una medición planetaria y no cambia con filtros geográficos."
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
                "Average years a newborn is expected to live, weighted by population. "
                "Data runs through 2024 and includes demographic estimates where civil registration is incomplete."
            ),
        },
        "mort_infantil_u5": {
            "pregunta": "Are more children surviving?",
            "subtitulo": "Under-5 mortality",
            "unidad_corta": "per 1,000 live births",
            "fuente": "UNICEF / UN IGME",
            "tooltip": (
                "Deaths of children under age 5 per 1,000 live births (lower is better). "
                "Population-weighted average with official data through 2024."
            ),
        },
        "stunting_u5": {
            "pregunta": "Are children growing better nourished?",
            "subtitulo": "Child stunting",
            "unidad_corta": "% of children under 5",
            "fuente": "UNICEF / WHO",
            "tooltip": (
                "Share of children under age 5 with low height for their age. "
                "Relies on infrequent household surveys: very few countries have published measurements for 2024."
            ),
        },
        "acceso_electricidad": {
            "pregunta": "Do more people have electricity at home?",
            "subtitulo": "Access to electricity",
            "unidad_corta": "% of population",
            "fuente": "World Bank",
            "tooltip": (
                "Share of people with access to electricity, weighted by population. "
                "Records were partial in the 1990s (62% coverage in 1995), reaching near-universal coverage since 2010."
            ),
        },
        "pib_pc_ppa": {
            "pregunta": "Does each person produce more wealth?",
            "subtitulo": "Average income (GDP per capita)",
            "unidad_corta": "2021 PPP USD",
            "fuente": "World Bank",
            "tooltip": (
                "Average economic output per person adjusted for cost of living (constant 2021 PPP dollars). "
                "Measures the overall average, not how income is distributed within each country."
            ),
        },
        "pobreza_extrema_215": {
            "pregunta": "Are fewer people living in extreme poverty?",
            "subtitulo": "Extreme poverty",
            "unidad_corta": "% under $2.15/day",
            "fuente": "World Bank",
            "tooltip": (
                "Share of people living on less than $2.15 a day adjusted for cost of living (2021 PPP). "
                "Based on non-annual household surveys, so 2024–2025 has low reporting coverage."
            ),
        },
        "indice_gini": {
            "pregunta": "Are we more or less unequal?",
            "subtitulo": "Income inequality (Gini)",
            "unidad_corta": "0–100 index",
            "fuente": "World Bank (PIP)",
            "tooltip": (
                "Measures inequality from 0 (perfect equality) to 100 (maximum inequality). "
                "Income surveys tend to report higher values than consumption surveys; you can filter them or disable gap-filling in the sidebar."
            ),
        },
        "homicidios_100k": {
            "pregunta": "Is the world less violent?",
            "subtitulo": "Homicide rate",
            "unidad_corta": "per 100,000 people",
            "fuente": "UNODC / World Bank",
            "tooltip": (
                "Intentional homicides per 100,000 people (excludes deaths from wars or armed conflicts). "
                "Evaluated using the median so extreme outliers do not distort the global picture."
            ),
        },
        "co2_ppm": {
            "pregunta": "How much CO₂ is building up in the air?",
            "subtitulo": "CO₂ concentration",
            "unidad_corta": "ppm",
            "fuente": "NOAA Mauna Loa",
            "tooltip": (
                "Annual mean atmospheric carbon dioxide concentration (parts per million). "
                "Planetary measurement: unaffected by regional or income filters."
            ),
        },
        "anomalia_temp_c": {
            "pregunta": "How much has the planet warmed?",
            "subtitulo": "Global temperature",
            "unidad_corta": "°C vs. 1951–1980",
            "fuente": "NASA GISS",
            "tooltip": (
                "Annual global temperature difference compared to the 1951–1980 average (not pre-industrial levels). "
                "Planetary measurement: unaffected by geographic filters."
            ),
        },
    },
}

# ==============================================================================
# 2. TEXTOS DE INTERFAZ (SIDEBAR + 4 PÁGINAS)
# ==============================================================================
UI_TEXTS: dict[str, dict[str, str]] = {
    "es": {
        # Navegación lateral
        "nav_home": "Resumen Global",
        "nav_p2": "Progreso Humano",
        "nav_p3": "Tensión y Clima",
        "nav_p4": "Explorador y Cobertura",
        # Sidebar — Accesibilidad
        "sb_access_header": "Accesibilidad y vista",
        "sb_lang_label": "Idioma / Language",
        "sb_colorblind": "Modo daltónico (Okabe-Ito)",
        "sb_colorblind_help": "Cambia verde/rojo por azul/naranja y agrega trazos y formas distintas en los gráficos.",
        "sb_dark_mode": "Modo oscuro",
        "sb_dark_mode_help": "Reduce el brillo de pantalla aplicando fondo oscuro en la interfaz y los gráficos.",
        # Sidebar — Filtros
        "sb_title": "¿Qué datos quieres explorar?",
        "sb_caption": "Ajusta el período, las regiones o el nivel de ingreso.",
        "sb_period": "Período de análisis",
        "sb_period_help": "Define el rango de años. El primer año seleccionado actúa como base (100) en los gráficos comparativos.",
        "sb_regions": "Regiones del mundo",
        "sb_regions_ph": "Todas las regiones",
        "sb_regions_help": "Filtra indicadores por país. El CO₂ y la temperatura son mediciones planetarias y no cambian con este filtro.",
        "sb_income": "Nivel de ingreso del país",
        "sb_income_ph": "Todos los niveles",
        "sb_income_help": "Clasificación del Banco Mundial según ingreso nacional bruto por habitante.",
        "sb_gini_header": "Opciones para desigualdad (Gini)",
        "sb_gini_imp": "Rellenar vacíos entre encuestas (máx. 3 años)",
        "sb_gini_imp_help": "Actívalo para estimar años sin encuesta usando los datos inmediatamente anteriores y posteriores (máximo 3 años de brecha).",
        "sb_gini_type": "¿Cómo se mide la desigualdad?",
        "sb_gini_type_help": "Las encuestas de ingresos suelen dar valores más altos que las de consumo. Filtra aquí si quieres ver solo un tipo.",
        "sb_gini_all": "Todas",
        "sb_gini_inc": "Por ingresos",
        "sb_gini_con": "Por consumo",
        "sb_footer": "Precios comparables en **USD PPA 2021** · Clima medido a escala global.",
        # Home
        "home_title": "¿El mundo está mejor o peor que hace 30 años?",
        "home_caption": (
            "Período activo: **{ini}–{fin}** · Datos por país ponderados por población "
            "(cada persona pesa igual) · Homicidios evaluados con mediana · Precios comparables en **USD PPA 2021**."
        ),
        "home_kpi_header": "¿Cómo cambió el mundo en los últimos 30 años?",
        "home_kpi_caption": (
            "Cada tarjeta compara el dato más reciente frente a {ini}. "
            "Pasa el cursor sobre el ícono **?** para ver qué mide cada indicador y sus limitaciones."
        ),
        "delta_mejora": "{val:+.1f}% mejora",
        "sin_datos": "Sin datos",
        "badge_global": "Dato planetario",
        "badge_low_cov": "Muestra pequeña ({cov:.0f}% pob.)",
        "geo_filter_info": (
            "**Filtros de región o ingreso activos:** El CO₂ y la temperatura se miden a escala "
            "planetaria, por lo que sus valores no cambian al filtrar por zona geográfica."
        ),
        "home_bar_header": "¿Qué mejoró y qué empeoró desde {ini}?",
        "home_bar_caption": "Barras hacia la derecha (**+**): el indicador mejoró. Barras hacia la izquierda (**−**): empeoró.",
        "lbl_mejora": "Mejora",
        "lbl_retroceso": "Retroceso",
        "home_bar_x": "Cambio acumulado (%)",
        "home_bar_hover": "Cambio en dirección de mejora",
        "home_idx_header": "¿Cómo evolucionaron todos los indicadores juntos?",
        "home_idx_caption": (
            "Índice comparado (**{ini} = 100**). Todos parten en 100: "
            "**subir siempre indica mejora y bajar indica retroceso**."
        ),
        "home_idx_multi": "Elige qué indicadores comparar",
        "home_idx_ph": "Selecciona uno o más indicadores",
        "home_idx_empty": "Selecciona al menos un indicador arriba para ver su evolución comparada.",
        "axis_year": "Año",
        "axis_base100": "Índice de progreso (>100 = mejora, <100 = retroceso)",
        "annot_start": "Inicio ({ini} = 100)",
        "hover_idx": "Índice comparado",
        "hover_cov": "Población con dato",
        "hover_countries": "Países con dato",
        "hover_weighted": "Promedio ponderado",
        # Página 2 — Progreso Humano
        "p2_title": "¿Vivimos mejor que hace 30 años?",
        "p2_caption": (
            "Período activo: **{ini}–{fin}** · Evolución de salud, nutrición, electricidad e ingresos. "
            "Valores ponderados por población y precios comparables en **USD PPA 2021**."
        ),
        "p2_sec1_header": "¿Cómo cambió cada indicador año a año?",
        "p2_sec1_caption": "Promedio ponderado por población (cada habitante pesa igual, sin importar el tamaño del país).",
        "p2_no_data": "Sin datos para los filtros activos.",
        "p2_sec2_header": "¿Los países con mayores ingresos también son más saludables?",
        "p2_sec2_caption": (
            "Ingreso promedio por persona (escala logarítmica) frente a salud en el tiempo. "
            "El tamaño de cada burbuja representa la población del país."
        ),
        "p2_radio_y": "¿Qué indicador de salud quieres comparar contra el ingreso?",
        "p2_opt_le": "Esperanza de vida (años)",
        "p2_opt_mort": "Mortalidad infantil (<5 años)",
        "p2_gap_empty": "No hay datos suficientes para construir el gráfico con los filtros seleccionados.",
        "p2_gap_x": "Ingreso promedio · PIB per cápita (USD PPA 2021, escala log)",
        "p2_gap_region": "Región",
        "p2_gap_pop": "Población",
        # Página 3 — Tensión y Clima
        "p3_title": "¿En qué frentes estamos retrocediendo o estancados?",
        "p3_caption": (
            "Período activo: **{ini}–{fin}** · Evolución del clima global, la violencia homicida y la desigualdad de ingresos."
        ),
        "p3_sec1_header": "¿Qué tan rápido está cambiando el clima?",
        "p3_sec1_caption": "Mediciones a escala planetaria (independientes de los filtros de región o ingreso).",
        "p3_co2_q": "¿Cuánto CO₂ acumulamos en el aire?",
        "p3_co2_sub": "Concentración media anual de CO₂ (ppm) · Mientras más bajo, mejor · NOAA Mauna Loa",
        "p3_co2_y": "Partes por millón (ppm)",
        "p3_temp_q": "¿Cuánto se calentó el planeta?",
        "p3_temp_sub": "Anomalía de temperatura global (°C respecto al promedio 1951–1980) · Mientras más bajo, mejor · NASA GISS",
        "p3_temp_y": "°C sobre el promedio 1951–1980",
        "p3_temp_hover": "Anomalía térmica",
        "p3_sec2_header": "¿Es el mundo menos violento?",
        "p3_sec2_caption": (
            "Tasa de homicidios intencionales por 100.000 hab. (excluye muertes en guerras o conflictos armados). "
            "Se compara **promedio ponderado por población** frente a **mediana** para evitar distorsiones por casos extremos · UNODC / Banco Mundial."
        ),
        "p3_hom_empty": "Sin datos de homicidios para los filtros seleccionados.",
        "p3_hom_w": "Promedio ponderado por población",
        "p3_hom_m": "Mediana (evita distorsión por casos extremos)",
        "p3_hom_y": "Homicidios por 100.000 hab.",
        "p3_hom_unit": "por 100.000 hab.",
        "p3_sec3_header": "¿Somos más o menos desiguales?",
        "p3_sec3_caption": (
            "Índice de Gini (0 = igualdad total, 100 = desigualdad máxima). "
            "Separado entre encuestas de **ingresos** y de **consumo** para no mezclar metodologías · Banco Mundial (PIP)."
        ),
        "p3_gini_q1": "¿Cambia la tendencia según cómo se mida?",
        "p3_gini_sub1": "Índice de Gini promedio ponderado por población: encuestas de ingresos vs. consumo.",
        "p3_gini_inc_lbl": "Medido por ingresos",
        "p3_gini_con_lbl": "Medido por consumo",
        "p3_gini_y": "Índice de Gini (0–100)",
        "p3_gini_q2": "¿Cuántos países tienen medición real cada año?",
        "p3_gini_sub2": "Países con encuesta oficial frente a valores rellenados entre encuestas (máx. 3 años).",
        "p3_gini_obs": "Dato de encuesta real",
        "p3_gini_imp": "Rellenado entre encuestas (≤ 3 años)",
        "p3_gini_y2": "Cantidad de países",
        "p3_countries_word": "países",
        # Página 4 — Explorador y Cobertura
        "p4_title": "¿Cómo le fue a cada país y qué tan completos son los datos?",
        "p4_caption": (
            "Período activo: **{ini}–{fin}** · Compara hasta 5 países entre sí y audita qué porcentaje "
            "de la población tiene mediciones reales cada año."
        ),
        "p4_sec1_header": "¿Cómo se comparan distintos países entre sí?",
        "p4_sec1_caption": "Evolución individual por país en valores reales y en índice comparado desde el año inicial.",
        "p4_sel_ind": "¿Qué indicador quieres comparar?",
        "p4_sel_countries": "Elige hasta 5 países",
        "p4_sel_countries_ph": "Selecciona uno o más países",
        "p4_empty_countries": "Selecciona al menos un país para visualizar la comparación.",
        "p4_empty_data": "No hay observaciones disponibles para los países y filtros seleccionados.",
        "p4_tab_real": "Valores reales",
        "p4_tab_idx": "Evolución comparada ({ini} = 100)",
        "p4_hover_val": "Valor",
        "p4_hover_imp": "Dato rellenado",
        "p4_hover_gini": "Tipo de encuesta",
        "p4_yes": "Sí",
        "p4_no": "No",
        "p4_expander": "¿Quieres revisar los datos exactos? (Tabla descargable en CSV)",
        "p4_download": "Descargar datos en CSV",
        "p4_sec2_header": "¿Qué tan completos son los datos año a año?",
        "p4_sec2_caption": (
            "Porcentaje de la población con dato disponible por indicador y año. "
            "Permite detectar rezagos de publicación en encuestas recientes (como desnutrición crónica, pobreza extrema y desigualdad)."
        ),
        "p4_heat_ind": "Indicador",
        "p4_heat_color": "Población con dato (%)",
        # Columnas tabla Pág. 4
        "col_anio": "Año",
        "col_iso3": "Código",
        "col_pais": "País",
        "col_region": "Región",
        "col_valor": "Valor",
        "col_unidad": "Unidad",
        "col_ppa": "Año base PPA",
        "col_imp": "Dato rellenado",
        "col_metodo": "Método",
        "col_gini": "Tipo de encuesta",
        "col_pob": "Población",
    },
    "en": {
        # Sidebar navigation
        "nav_home": "Global Overview",
        "nav_p2": "Human Progress",
        "nav_p3": "Tension & Climate",
        "nav_p4": "Explorer & Coverage",
        # Sidebar — Accessibility
        "sb_access_header": "Accessibility & display",
        "sb_lang_label": "Idioma / Language",
        "sb_colorblind": "Colorblind-safe palette (Okabe-Ito)",
        "sb_colorblind_help": "Switches green/red to blue/orange and adds distinct line patterns and marker shapes.",
        "sb_dark_mode": "Dark mode",
        "sb_dark_mode_help": "Reduces screen glare with dark backgrounds across the interface and charts.",
        # Sidebar — Filters
        "sb_title": "What data do you want to explore?",
        "sb_caption": "Adjust the time period, regions, or income level.",
        "sb_period": "Time period",
        "sb_period_help": "Sets the year range. The first selected year serves as the baseline (100) in comparative charts.",
        "sb_regions": "World regions",
        "sb_regions_ph": "All regions",
        "sb_regions_help": "Filters country-level indicators. CO₂ and temperature are planetary measurements and do not change with this filter.",
        "sb_income": "Country income level",
        "sb_income_ph": "All income levels",
        "sb_income_help": "World Bank classification based on gross national income per capita.",
        "sb_gini_header": "Inequality options (Gini)",
        "sb_gini_imp": "Fill gaps between surveys (max. 3 years)",
        "sb_gini_imp_help": "Enable to estimate missing survey years using adjacent observations (maximum 3-year gap).",
        "sb_gini_type": "How is inequality measured?",
        "sb_gini_type_help": "Income surveys typically yield higher values than consumption surveys. Filter here to isolate one type.",
        "sb_gini_all": "All",
        "sb_gini_inc": "By income",
        "sb_gini_con": "By consumption",
        "sb_footer": "Comparable prices in **2021 PPP USD** · Climate measured on a global scale.",
        # Home
        "home_title": "Is the world better or worse than 30 years ago?",
        "home_caption": (
            "Active period: **{ini}–{fin}** · Country data weighted by population "
            "(every person counts equally) · Homicides evaluated with median · Comparable prices in **2021 PPP USD**."
        ),
        "home_kpi_header": "How has the world changed over the last 30 years?",
        "home_kpi_caption": (
            "Each card compares the latest available data against {ini}. "
            "Hover over the **?** icon to see what each indicator measures and its caveats."
        ),
        "delta_mejora": "{val:+.1f}% improvement",
        "sin_datos": "No data",
        "badge_global": "Planetary data",
        "badge_low_cov": "Small sample ({cov:.0f}% pop.)",
        "geo_filter_info": (
            "**Region or income filters active:** CO₂ and temperature are measured at the planetary "
            "scale, so their values do not change when filtering by geography."
        ),
        "home_bar_header": "What improved and what worsened since {ini}?",
        "home_bar_caption": "Bars to the right (**+**): indicator improved. Bars to the left (**−**): worsened.",
        "lbl_mejora": "Improvement",
        "lbl_retroceso": "Decline",
        "home_bar_x": "Cumulative change (%)",
        "home_bar_hover": "Change in direction of improvement",
        "home_idx_header": "How did all indicators evolve together?",
        "home_idx_caption": (
            "Comparative index (**{ini} = 100**). All start at 100: "
            "**going up always means improvement and going down means decline**."
        ),
        "home_idx_multi": "Choose indicators to compare",
        "home_idx_ph": "Select one or more indicators",
        "home_idx_empty": "Select at least one indicator above to view its comparative trajectory.",
        "axis_year": "Year",
        "axis_base100": "Progress index (>100 = improvement, <100 = decline)",
        "annot_start": "Baseline ({ini} = 100)",
        "hover_idx": "Comparative index",
        "hover_cov": "Population with data",
        "hover_countries": "Countries with data",
        "hover_weighted": "Weighted average",
        # Page 2 — Human Progress
        "p2_title": "Are we living better than 30 years ago?",
        "p2_caption": (
            "Active period: **{ini}–{fin}** · Trends in health, nutrition, electricity, and income. "
            "Population-weighted values and comparable prices in **2021 PPP USD**."
        ),
        "p2_sec1_header": "How did each indicator change year by year?",
        "p2_sec1_caption": "Population-weighted average (every resident counts equally regardless of country size).",
        "p2_no_data": "No data for the active filters.",
        "p2_sec2_header": "Are higher-income countries also healthier?",
        "p2_sec2_caption": (
            "Average income per person (log scale) vs. health over time. "
            "Bubble size represents country population."
        ),
        "p2_radio_y": "Which health indicator do you want to compare against income?",
        "p2_opt_le": "Life expectancy (years)",
        "p2_opt_mort": "Under-5 mortality (per 1,000 live births)",
        "p2_gap_empty": "Not enough data to build the chart with the selected filters.",
        "p2_gap_x": "Average income · GDP per capita (2021 PPP USD, log scale)",
        "p2_gap_region": "Region",
        "p2_gap_pop": "Population",
        # Page 3 — Tension & Climate
        "p3_title": "Where are we falling behind or stalling?",
        "p3_caption": (
            "Active period: **{ini}–{fin}** · Trends in global climate, homicidal violence, and income inequality."
        ),
        "p3_sec1_header": "How fast is the climate changing?",
        "p3_sec1_caption": "Planetary-scale measurements (independent of region or income filters).",
        "p3_co2_q": "How much CO₂ is building up in the air?",
        "p3_co2_sub": "Annual mean atmospheric CO₂ (ppm) · Lower is better · NOAA Mauna Loa",
        "p3_co2_y": "Parts per million (ppm)",
        "p3_temp_q": "How much has the planet warmed?",
        "p3_temp_sub": "Global temperature anomaly (°C vs. 1951–1980 average) · Lower is better · NASA GISS",
        "p3_temp_y": "°C above 1951–1980 average",
        "p3_temp_hover": "Temperature anomaly",
        "p3_sec2_header": "Is the world less violent?",
        "p3_sec2_caption": (
            "Intentional homicide rate per 100,000 people (excludes deaths from wars or armed conflicts). "
            "Compares **population-weighted average** against **median** to control for extreme outliers · UNODC / World Bank."
        ),
        "p3_hom_empty": "No homicide data for the selected filters.",
        "p3_hom_w": "Population-weighted average",
        "p3_hom_m": "Median (robust to extreme outliers)",
        "p3_hom_y": "Homicides per 100,000 people",
        "p3_hom_unit": "per 100,000 people",
        "p3_sec3_header": "Are we more or less unequal?",
        "p3_sec3_caption": (
            "Gini index (0 = perfect equality, 100 = maximum inequality). "
            "Separated between **income** and **consumption** surveys to avoid mixing methodologies · World Bank (PIP)."
        ),
        "p3_gini_q1": "Does the trend change depending on how it is measured?",
        "p3_gini_sub1": "Population-weighted Gini index: income surveys vs. consumption surveys.",
        "p3_gini_inc_lbl": "Measured by income",
        "p3_gini_con_lbl": "Measured by consumption",
        "p3_gini_y": "Gini index (0–100)",
        "p3_gini_q2": "How many countries have real measurements each year?",
        "p3_gini_sub2": "Countries with official surveys vs. gap-filled values between surveys (max. 3 years).",
        "p3_gini_obs": "Official survey data",
        "p3_gini_imp": "Gap-filled between surveys (≤ 3 years)",
        "p3_gini_y2": "Number of countries",
        "p3_countries_word": "countries",
        # Page 4 — Explorer & Coverage
        "p4_title": "How did each country perform and how complete is the data?",
        "p4_caption": (
            "Active period: **{ini}–{fin}** · Compare up to 5 countries side by side and audit what share "
            "of the population has real measurements each year."
        ),
        "p4_sec1_header": "How do different countries compare?",
        "p4_sec1_caption": "Country trajectories in real values and comparative index from the starting year.",
        "p4_sel_ind": "Which indicator do you want to compare?",
        "p4_sel_countries": "Choose up to 5 countries",
        "p4_sel_countries_ph": "Select one or more countries",
        "p4_empty_countries": "Select at least one country to display the comparison.",
        "p4_empty_data": "No observations available for the selected countries and filters.",
        "p4_tab_real": "Actual values",
        "p4_tab_idx": "Comparative trend ({ini} = 100)",
        "p4_hover_val": "Value",
        "p4_hover_imp": "Gap-filled",
        "p4_hover_gini": "Survey type",
        "p4_yes": "Yes",
        "p4_no": "No",
        "p4_expander": "Want to inspect the exact numbers? (Downloadable CSV table)",
        "p4_download": "Download data as CSV",
        "p4_sec2_header": "How complete is the data year by year?",
        "p4_sec2_caption": (
            "Share of population with available data by indicator and year. "
            "Helps spot reporting lags in recent surveys (such as child stunting, extreme poverty, and inequality)."
        ),
        "p4_heat_ind": "Indicator",
        "p4_heat_color": "Population with data (%)",
        # Page 4 Table columns
        "col_anio": "Year",
        "col_iso3": "Code",
        "col_pais": "Country",
        "col_region": "Region",
        "col_valor": "Value",
        "col_unidad": "Unit",
        "col_ppa": "PPP base year",
        "col_imp": "Gap-filled",
        "col_metodo": "Method",
        "col_gini": "Survey type",
        "col_pob": "Population",
    },
}

_GINI_TIPO_EN = {
    "income": "By income",
    "consumption": "By consumption",
}


# ==============================================================================
# 3. FUNCIONES AUXILIARES BILINGÜES
# ==============================================================================
def t(key: str, lang: str = "es", **kwargs) -> str:
    """Devuelve el texto traducido para la clave dada y aplica formato si hay kwargs."""
    catalog = UI_TEXTS.get(lang, UI_TEXTS["es"])
    text = catalog.get(key, UI_TEXTS["es"].get(key, key))
    return text.format(**kwargs) if kwargs else text


def get_meta_ui(indicador_id: str, lang: str = "es") -> dict[str, str]:
    catalog = INDICADOR_UI.get(lang, INDICADOR_UI["es"])
    return catalog.get(
        indicador_id,
        {
            "pregunta": indicador_id,
            "subtitulo": indicador_id,
            "unidad_corta": "",
            "fuente": "",
            "tooltip": "",
        },
    )


def traducir_region(region: str | None, lang: str = "es") -> str:
    if not region:
        return "Sin región" if lang == "es" else "No region"
    return REGION_ES.get(region, region) if lang == "es" else region


def traducir_ingreso(grupo: str | None, lang: str = "es") -> str:
    if not grupo:
        return "No clasificado" if lang == "es" else "Not classified"
    if lang == "es":
        return INGRESO_ES.get(grupo, grupo)
    return "Not classified" if grupo == "No clasificado" else grupo


def traducir_pais(iso3: str | None, fallback: str = "", lang: str = "es") -> str:
    if lang == "en":
        return fallback or (iso3 or "")
    if not iso3:
        return fallback
    return PAIS_ES.get(iso3, fallback or iso3)


def traducir_gini_tipo(valor: str | None, lang: str = "es") -> str:
    if not valor or str(valor).lower() in {"none", "nan"}:
        return "No aplica" if lang == "es" else "Not applicable"
    key = str(valor).lower()
    if lang == "es":
        return GINI_TIPO_ES.get(key, str(valor))
    return _GINI_TIPO_EN.get(key, str(valor))