from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_RAW = BASE_DIR / "data" / "01_raw"
DATA_STAGING = BASE_DIR / "data" / "02_staging"
DATA_MODEL = BASE_DIR / "data" / "03_model"

ANIO_INICIO = 1995
ANIO_FIN = 2025
ANIO_BASE_INDICE = 1995
MAX_GAP_INTERPOLACION_GINI = 3

DIM_INDICADOR_SEED = [
    {
        "indicador_id": "mort_infantil_u5",
        "nombre_indicador": "Mortalidad infantil (<5 años)",
        "dimension": "Salud",
        "polaridad": -1,
        "unidad": "por 1,000 nacidos vivos",
        "granularidad": "PAIS_ANIO",
        "fuente_principal": "UNICEF / UN IGME",
        "anio_base_ppa": None,
    },
    {
        "indicador_id": "esperanza_vida",
        "nombre_indicador": "Esperanza de vida al nacer",
        "dimension": "Salud",
        "polaridad": 1,
        "unidad": "años",
        "granularidad": "PAIS_ANIO",
        "fuente_principal": "OMS / ONU",
        "anio_base_ppa": None,
    },
    {
        "indicador_id": "stunting_u5",
        "nombre_indicador": "Retraso en crecimiento (Stunting)",
        "dimension": "Nutrición",
        "polaridad": -1,
        "unidad": "% menores de 5 años",
        "granularidad": "PAIS_ANIO",
        "fuente_principal": "UNICEF / OMS",
        "anio_base_ppa": None,
    },
    {
        "indicador_id": "acceso_electricidad",
        "nombre_indicador": "Acceso a electricidad",
        "dimension": "Infraestructura",
        "polaridad": 1,
        "unidad": "% población",
        "granularidad": "PAIS_ANIO",
        "fuente_principal": "Banco Mundial",
        "anio_base_ppa": None,
    },
    {
        "indicador_id": "pib_pc_ppa",
        "nombre_indicador": "PIB per cápita (PPA constante)",
        "dimension": "Economía",
        "polaridad": 1,
        "unidad": "USD internacionales constantes",
        "granularidad": "PAIS_ANIO",
        "fuente_principal": "Banco Mundial",
        "anio_base_ppa": 2021,  # Pendiente de auditoría en 01_raw
    },
    {
        "indicador_id": "pobreza_extrema_215",
        "nombre_indicador": "Tasa de pobreza extrema ($2.15 PPA)",
        "dimension": "Economía",
        "polaridad": -1,
        "unidad": "% población",
        "granularidad": "PAIS_ANIO",
        "fuente_principal": "Banco Mundial",
        "anio_base_ppa": 2021,  # Debe coincidir con pib_pc_ppa
    },
    {
        "indicador_id": "indice_gini",
        "nombre_indicador": "Índice de Gini",
        "dimension": "Desigualdad",
        "polaridad": -1,
        "unidad": "índice (0-100)",
        "granularidad": "PAIS_ANIO",
        "fuente_principal": "Banco Mundial (PIP)",
        "anio_base_ppa": None,
    },
    {
        "indicador_id": "homicidios_100k",
        "nombre_indicador": "Homicidios intencionales",
        "dimension": "Seguridad",
        "polaridad": -1,
        "unidad": "por 100,000 hab.",
        "granularidad": "PAIS_ANIO",
        "fuente_principal": "UNODC / Banco Mundial",
        "anio_base_ppa": None,
    },
    {
        "indicador_id": "co2_ppm",
        "nombre_indicador": "Concentración de CO2",
        "dimension": "Clima",
        "polaridad": -1,
        "unidad": "ppm",
        "granularidad": "GLOBAL_ANIO",
        "fuente_principal": "NOAA / OWID",
        "anio_base_ppa": None,
    },
    {
        "indicador_id": "anomalia_temp_c",
        "nombre_indicador": "Anomalía de temperatura global",
        "dimension": "Clima",
        "polaridad": -1,
        "unidad": "°C",
        "granularidad": "GLOBAL_ANIO",
        "fuente_principal": "NASA GISS / OWID",
        "anio_base_ppa": None,
    },
]