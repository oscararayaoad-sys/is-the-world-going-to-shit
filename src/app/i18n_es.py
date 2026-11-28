"""Glosario en español, traducciones de metadatos y paleta accesible (Okabe-Ito)."""

from __future__ import annotations

# ==============================================================================
# 1. PALETA ACCESIBLE (OKABE-ITO) Y ESTILO VISUAL
# ==============================================================================
COLORES_ACCESIBLES = {
    "mejora": "#0072B2",          # Azul fuerte (apto para daltonismo)
    "retroceso": "#D55E00",       # Naranja bermellón (apto para daltonismo)
    "neutro": "#555555",
    "serie_primaria": "#0072B2",
    "serie_secundaria": "#E69F00",  # Ámbar
    "serie_terciaria": "#CC79A7",   # Magenta suave
    "observado": "#0072B2",
    "imputado": "#E69F00",
    "escala_cobertura": "YlGnBu",   # Perceptualmente uniforme (reemplaza RdYlGn)
    "escala_clima": "YlOrRd",
    "paleta_categorica": [
        "#0072B2",  # Azul
        "#E69F00",  # Ámbar
        "#009E73",  # Verde azulado
        "#D55E00",  # Bermellón
        "#CC79A7",  # Magenta
        "#56B4E9",  # Celeste
        "#7F7F7F",  # Gris medio
    ],
}

# ==============================================================================
# 2. GLOSARIO MAESTRO DE INDICADORES (PREGUNTA + SUBTÍTULO + TOOLTIP CLARO)
# ==============================================================================
INDICADOR_UI: dict[str, dict[str, str]] = {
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
}

# ==============================================================================
# 3. TRADUCCIONES DE REGIONES, GRUPOS DE INGRESO Y GINI
# ==============================================================================
REGION_ES: dict[str, str] = {
    "East Asia & Pacific": "Asia Oriental y el Pacífico",
    "Europe & Central Asia": "Europa y Asia Central",
    "Latin America & Caribbean": "América Latina y el Caribe",
    "Middle East & North Africa": "Medio Oriente y Norte de África",
    "Middle East, North Africa, Afghanistan & Pakistan": "Medio Oriente, Norte de África, Afganistán y Pakistán",
    "North America": "América del Norte",
    "South Asia": "Asia Meridional",
    "Sub-Saharan Africa": "África Subsahariana",
}

INGRESO_ES: dict[str, str] = {
    "High income": "Ingreso alto",
    "Upper middle income": "Ingreso mediano alto",
    "Lower middle income": "Ingreso mediano bajo",
    "Low income": "Ingreso bajo",
    "No clasificado": "No clasificado",
}

GINI_TIPO_ES: dict[str, str] = {
    "income": "Por ingresos",
    "consumption": "Por consumo",
}

# ==============================================================================
# 4. TRADUCCIÓN DE PAÍSES (ISO-3 -> ESPAÑOL)
# ==============================================================================
PAIS_ES: dict[str, str] = {
    "ABW": "Aruba", "AFG": "Afganistán", "AGO": "Angola", "ALB": "Albania",
    "AND": "Andorra", "ARE": "Emiratos Árabes Unidos", "ARG": "Argentina",
    "ARM": "Armenia", "ASM": "Samoa Americana", "ATG": "Antigua y Barbuda",
    "AUS": "Australia", "AUT": "Austria", "AZE": "Azerbaiyán", "BDI": "Burundi",
    "BEL": "Bélgica", "BEN": "Benín", "BFA": "Burkina Faso", "BGD": "Bangladés",
    "BGR": "Bulgaria", "BHR": "Baréin", "BHS": "Bahamas",
    "BIH": "Bosnia y Herzegovina", "BLR": "Bielorrusia", "BLZ": "Belice",
    "BMU": "Bermudas", "BOL": "Bolivia", "BRA": "Brasil", "BRB": "Barbados",
    "BRN": "Brunéi", "BTN": "Bután", "BWA": "Botsuana",
    "CAF": "República Centroafricana", "CAN": "Canadá", "CHE": "Suiza",
    "CHI": "Islas del Canal", "CHL": "Chile", "CHN": "China",
    "CIV": "Costa de Marfil", "CMR": "Camerún",
    "COD": "República Democrática del Congo", "COG": "República del Congo",
    "COL": "Colombia", "COM": "Comoras", "CPV": "Cabo Verde",
    "CRI": "Costa Rica", "CUB": "Cuba", "CUW": "Curazao",
    "CYM": "Islas Caimán", "CYP": "Chipre", "CZE": "República Checa",
    "DEU": "Alemania", "DJI": "Yibuti", "DMA": "Dominica", "DNK": "Dinamarca",
    "DOM": "República Dominicana", "DZA": "Argelia", "ECU": "Ecuador",
    "EGY": "Egipto", "ERI": "Eritrea", "ESP": "España", "EST": "Estonia",
    "ETH": "Etiopía", "FIN": "Finlandia", "FJI": "Fiyi", "FRA": "Francia",
    "FRO": "Islas Feroe", "FSM": "Micronesia", "GAB": "Gabón",
    "GBR": "Reino Unido", "GEO": "Georgia", "GHA": "Ghana", "GIB": "Gibraltar",
    "GIN": "Guinea", "GMB": "Gambia", "GNB": "Guinea-Bisáu",
    "GNQ": "Guinea Ecuatorial", "GRC": "Grecia", "GRD": "Granada",
    "GRL": "Groenlandia", "GTM": "Guatemala", "GUM": "Guam", "GUY": "Guyana",
    "HKG": "Hong Kong", "HND": "Honduras", "HRV": "Croacia", "HTI": "Haití",
    "HUN": "Hungría", "IDN": "Indonesia", "IMN": "Isla de Man", "IND": "India",
    "IRL": "Irlanda", "IRN": "Irán", "IRQ": "Irak", "ISL": "Islandia",
    "ISR": "Israel", "ITA": "Italia", "JAM": "Jamaica", "JOR": "Jordania",
    "JPN": "Japón", "KAZ": "Kazajistán", "KEN": "Kenia", "KGZ": "Kirguistán",
    "KHM": "Camboya", "KIR": "Kiribati", "KNA": "San Cristóbal y Nieves",
    "KOR": "Corea del Sur", "KWT": "Kuwait", "LAO": "Laos", "LBN": "Líbano",
    "LBR": "Liberia", "LBY": "Libia", "LCA": "Santa Lucía",
    "LIE": "Liechtenstein", "LKA": "Sri Lanka", "LSO": "Lesoto",
    "LTU": "Lituania", "LUX": "Luxemburgo", "LVA": "Letonia", "MAC": "Macao",
    "MAF": "San Martín (parte francesa)", "MAR": "Marruecos", "MCO": "Mónaco",
    "MDA": "Moldavia", "MDG": "Madagascar", "MDV": "Maldivas", "MEX": "México",
    "MHL": "Islas Marshall", "MKD": "Macedonia del Norte", "MLI": "Malí",
    "MLT": "Malta", "MMR": "Birmania (Myanmar)", "MNE": "Montenegro",
    "MNG": "Mongolia", "MNP": "Islas Marianas del Norte", "MOZ": "Mozambique",
    "MRT": "Mauritania", "MUS": "Mauricio", "MWI": "Malaui", "MYS": "Malasia",
    "NAM": "Namibia", "NCL": "Nueva Caledonia", "NER": "Níger",
    "NGA": "Nigeria", "NIC": "Nicaragua", "NLD": "Países Bajos",
    "NOR": "Noruega", "NPL": "Nepal", "NRU": "Nauru", "NZL": "Nueva Zelanda",
    "OMN": "Omán", "PAK": "Pakistán", "PAN": "Panamá", "PER": "Perú",
    "PHL": "Filipinas", "PLW": "Palaos", "PNG": "Papúa Nueva Guinea",
    "POL": "Polonia", "PRI": "Puerto Rico", "PRK": "Corea del Norte",
    "PRT": "Portugal", "PRY": "Paraguay", "PSE": "Palestina",
    "PYF": "Polinesia Francesa", "QAT": "Catar", "ROU": "Rumania",
    "RUS": "Rusia", "RWA": "Ruanda", "SAU": "Arabia Saudita", "SDN": "Sudán",
    "SEN": "Senegal", "SGP": "Singapur", "SLB": "Islas Salomón",
    "SLE": "Sierra Leona", "SLV": "El Salvador", "SMR": "San Marino",
    "SOM": "Somalia", "SRB": "Serbia", "SSD": "Sudán del Sur",
    "STP": "Santo Tomé y Príncipe", "SUR": "Surinam", "SVK": "Eslovaquia",
    "SVN": "Eslovenia", "SWE": "Suecia", "SWZ": "Esuatini",
    "SXM": "Sint Maarten", "SYC": "Seychelles", "SYR": "Siria",
    "TCA": "Islas Turcas y Caicos", "TCD": "Chad", "TGO": "Togo",
    "THA": "Tailandia", "TJK": "Tayikistán", "TKM": "Turkmenistán",
    "TLS": "Timor Oriental", "TON": "Tonga", "TTO": "Trinidad y Tobago",
    "TUN": "Túnez", "TUR": "Turquía", "TUV": "Tuvalu", "TZA": "Tanzania",
    "UGA": "Uganda", "UKR": "Ucrania", "URY": "Uruguay",
    "USA": "Estados Unidos", "UZB": "Uzbekistán",
    "VCT": "San Vicente y las Granadinas", "VEN": "Venezuela",
    "VGB": "Islas Vírgenes Británicas", "VIR": "Islas Vírgenes de EE. UU.",
    "VNM": "Vietnam", "VUT": "Vanuatu", "WSM": "Samoa", "XKX": "Kosovo",
    "YEM": "Yemen", "ZAF": "Sudáfrica", "ZMB": "Zambia", "ZWE": "Zimbabue",
}


# ==============================================================================
# 5. FUNCIONES AUXILIARES DE TRADUCCIÓN Y ESTILO
# ==============================================================================
def traducir_region(region: str | None) -> str:
    if not region:
        return "Sin región"
    return REGION_ES.get(region, region)


def traducir_ingreso(grupo: str | None) -> str:
    if not grupo:
        return "No clasificado"
    return INGRESO_ES.get(grupo, grupo)


def traducir_pais(iso3: str | None, fallback: str = "") -> str:
    if not iso3:
        return fallback
    return PAIS_ES.get(iso3, fallback or iso3)


def traducir_gini_tipo(valor: str | None) -> str:
    if not valor or str(valor).lower() in {"none", "nan"}:
        return "No aplica"
    return GINI_TIPO_ES.get(str(valor).lower(), str(valor))


def get_meta_ui(indicador_id: str) -> dict[str, str]:
    return INDICADOR_UI.get(
        indicador_id,
        {
            "pregunta": indicador_id,
            "subtitulo": indicador_id,
            "unidad_corta": "",
            "fuente": "",
            "tooltip": "",
        },
    )


def aplicar_estilo_plotly(fig, height: int | None = None):
    """Aplica tipografía legible y márgenes consistentes a cualquier figura Plotly."""
    layout_kwargs = dict(
        font=dict(size=13),
        hoverlabel=dict(font_size=13),
    )
    if height is not None:
        layout_kwargs["height"] = height
    fig.update_layout(**layout_kwargs)
    return fig