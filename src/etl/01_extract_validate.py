import re
from pathlib import Path

import pandas as pd

from src.config import ANIO_FIN, ANIO_INICIO, DATA_RAW, DATA_STAGING

# Manifiesto oficial de los 11 CSV esperados en data/01_raw/
RAW_MANIFEST = [
    {
        "id": "poblacion_total",
        "rel_path": "demografia/un_wpp_poblacion_anual.csv",
        "granularidad": "PAIS_ANIO",
    },
    {
        "id": "mort_infantil_u5",
        "rel_path": "salud_nutricion/unicef_mortalidad_infantil.csv",
        "granularidad": "PAIS_ANIO",
    },
    {
        "id": "esperanza_vida",
        "rel_path": "salud_nutricion/oms_esperanza_vida.csv",
        "granularidad": "PAIS_ANIO",
    },
    {
        "id": "stunting_u5",
        "rel_path": "salud_nutricion/unicef_oms_stunting.csv",
        "granularidad": "PAIS_ANIO",
    },
    {
        "id": "acceso_electricidad",
        "rel_path": "infraestructura_seguridad/wb_acceso_electricidad.csv",
        "granularidad": "PAIS_ANIO",
    },
    {
        "id": "homicidios_100k",
        "rel_path": "infraestructura_seguridad/unodc_homicidios_100k.csv",
        "granularidad": "PAIS_ANIO",
    },
    {
        "id": "pib_pc_ppa",
        "rel_path": "economia_desigualdad/wb_pib_per_capita_ppa.csv",
        "granularidad": "PAIS_ANIO",
        "check_ppa": True,
    },
    {
        "id": "pobreza_extrema_215",
        "rel_path": "economia_desigualdad/wb_pobreza_extrema_215.csv",
        "granularidad": "PAIS_ANIO",
        "check_ppa": True,
    },
    {
        "id": "indice_gini",
        "rel_path": "economia_desigualdad/wb_pip_gini.csv",
        "granularidad": "PAIS_ANIO",
        "check_gini": True,
    },
    {
        "id": "co2_ppm",
        "rel_path": "clima_global/noaa_co2_ppm.csv",
        "granularidad": "GLOBAL_ANIO",
    },
    {
        "id": "anomalia_temp_c",
        "rel_path": "clima_global/nasa_giss_anomalia_temp.csv",
        "granularidad": "GLOBAL_ANIO",
    },
]

ISO_CANDIDATES = {"code", "iso3", "iso_code", "country code", "country_code", "iso3c"}
YEAR_CANDIDATES = {"year", "anio", "año", "time", "reporting_year"}
WELFARE_CANDIDATES = {"welfare_type", "welfare", "tipo_medicion", "income_or_consumption"}
PPA_PATTERN = re.compile(r"(2011|2017|2021)\s*(?:ppp|ppa|int|usd|international)", re.IGNORECASE)


def _leer_csv_inteligente(path: Path) -> tuple[pd.DataFrame, str]:
    """Detecta cabeceras WDI (4 filas de metadatos) o comentarios (#) en NOAA/NASA."""
    with path.open("r", encoding="utf-8-sig", errors="replace") as f:
        primeras_lineas = [f.readline() for _ in range(5)]

    primera = primeras_lineas[0].strip().lower() if primeras_lineas else ""
    if primera.startswith('"data source"') or primera.startswith("data source"):
        df = pd.read_csv(path, skiprows=4, encoding="utf-8-sig")
        return df, "WDI_ANCHO"

    if primera.startswith("#") or primera.startswith("land-ocean"):
        skip = 1 if primera.startswith("land-ocean") else 0
        df = pd.read_csv(path, comment="#", skiprows=skip, encoding="utf-8-sig")
        return df, "CLIMA_STD"

    df = pd.read_csv(path, encoding="utf-8-sig")
    return df, "ESTANDAR"


def _detectar_columna(cols: list[str], candidates: set[str]) -> str | None:
    for col in cols:
        if col.strip().lower() in candidates:
            return col
    return None


def _detectar_anio_base_ppa(df: pd.DataFrame) -> str:
    """Busca menciones al año base PPA (2011/2017/2021) en cabeceras o columna Indicator Name."""
    textos = list(df.columns)
    for col in df.columns:
        if "indicator" in col.lower() or "series" in col.lower():
            textos.extend(df[col].dropna().astype(str).unique()[:3])
    for txt in textos:
        match = PPA_PATTERN.search(str(txt))
        if match:
            return match.group(1)
    return "NO_DETECTADO"


def auditar_archivo(item: dict) -> dict:
    path = DATA_RAW / item["rel_path"]
    base_res = {
        "id": item["id"],
        "archivo": item["rel_path"],
        "estado": "FALTANTE",
        "formato": None,
        "filas": 0,
        "anio_min": None,
        "anio_max": None,
        "nulos_pct": None,
        "iso3_validos": None,
        "ppa_base": None,
        "gini_welfare_col": None,
        "observaciones": "Archivo no encontrado en data/01_raw/",
    }

    if not path.exists():
        return base_res

    try:
        df, formato = _leer_csv_inteligente(path)
    except Exception as exc:
        base_res["estado"] = "ERROR_LECTURA"
        base_res["observaciones"] = str(exc)
        return base_res

    cols = list(df.columns)
    obs = []

    # Detectar si es formato ancho (columnas de años tipo "1995", "1996", ...)
    year_cols = [c for c in cols if re.fullmatch(r"\d{4}", str(c).strip())]
    if len(year_cols) >= 5:
        formato = "ANCHO"
        years_int = [int(c) for c in year_cols]
        ventana_cols = [c for c in year_cols if ANIO_INICIO <= int(c) <= ANIO_FIN]
        anio_min = min(years_int)
        anio_max = max(years_int)
        sub = df[ventana_cols] if ventana_cols else df[year_cols]
        nulos_pct = round(float(sub.isna().mean().mean() * 100), 2)
    else:
        formato = "LARGO"
        year_col = _detectar_columna(cols, YEAR_CANDIDATES)
        if year_col:
            years = pd.to_numeric(df[year_col], errors="coerce").dropna()
            anio_min = int(years.min()) if not years.empty else None
            anio_max = int(years.max()) if not years.empty else None
            df_ventana = df[pd.to_numeric(df[year_col], errors="coerce").between(ANIO_INICIO, ANIO_FIN)]
            # Excluir columnas identificadoras para medir nulos de valores
            val_cols = [c for c in cols if c != year_col and c.strip().lower() not in ISO_CANDIDATES]
            nulos_pct = (
                round(float(df_ventana[val_cols].isna().mean().mean() * 100), 2)
                if not df_ventana.empty and val_cols
                else None
            )
        else:
            anio_min = anio_max = nulos_pct = None
            obs.append("No se detectó columna de año")

    # Validar ISO-3 en series país-año
    iso3_validos = None
    if item["granularidad"] == "PAIS_ANIO":
        iso_col = _detectar_columna(cols, ISO_CANDIDATES)
        if iso_col:
            codigos = df[iso_col].dropna().astype(str).str.strip()
            validos = codigos[codigos.str.fullmatch(r"[A-Z]{3}")]
            iso3_validos = int(validos.nunique())
            invalidos = int(codigos.nunique() - iso3_validos)
            if invalidos > 0:
                obs.append(f"{invalidos} códigos no ISO-3 (filtrar en staging)")
        else:
            obs.append("Sin columna ISO-3 estándar")

    # Validar año base PPA (PIB per cápita y Pobreza Extrema)
    ppa_base = None
    if item.get("check_ppa"):
        ppa_base = _detectar_anio_base_ppa(df)
        if ppa_base == "NO_DETECTADO":
            obs.append("Revisar manualmente año base PPA (2017 vs 2021)")

    # Validar columna ingreso/consumo en Gini
    gini_col = None
    if item.get("check_gini"):
        gini_col = _detectar_columna(cols, WELFARE_CANDIDATES)
        if gini_col:
            dist = df[gini_col].dropna().astype(str).value_counts().to_dict()
            obs.append(f"Gini welfare_type: {dist}")
        else:
            obs.append("CRÍTICO: falta columna ingreso vs. consumo en Gini")

    # Verificar cobertura 1995-2025
    if anio_min and anio_min > ANIO_INICIO:
        obs.append(f"Inicia después de {ANIO_INICIO} ({anio_min})")
    if anio_max and anio_max < ANIO_FIN:
        obs.append(f"Cierra antes de {ANIO_FIN} ({anio_max})")

    base_res.update(
        {
            "estado": "OK",
            "formato": formato,
            "filas": len(df),
            "anio_min": anio_min,
            "anio_max": anio_max,
            "nulos_pct": nulos_pct,
            "iso3_validos": iso3_validos,
            "ppa_base": ppa_base,
            "gini_welfare_col": gini_col,
            "observaciones": "; ".join(obs) if obs else "Listo para staging",
        }
    )
    return base_res


def run_audit() -> pd.DataFrame:
    DATA_STAGING.mkdir(parents=True, exist_ok=True)
    resultados = [auditar_archivo(item) for item in RAW_MANIFEST]
    report = pd.DataFrame(resultados)

    # Chequeo cruzado obligatorio de año base PPA
    ppa_rows = report[report["id"].isin(["pib_pc_ppa", "pobreza_extrema_215"])]
    ppa_vals = ppa_rows["ppa_base"].dropna().unique().tolist()
    print("\n=== AUDITORÍA DE FUENTES CRUDAS (data/01_raw/) ===")
    cols_vista = ["id", "estado", "formato", "filas", "anio_min", "anio_max", "nulos_pct", "iso3_validos", "ppa_base"]
    print(report[cols_vista].to_string(index=False))

    print("\n=== OBSERVACIONES Y ALERTAS METODOLÓGICAS ===")
    for _, row in report.iterrows():
        print(f"- {row['id']:<20}: {row['observaciones']}")

    if len(ppa_vals) > 1:
        print(f"\n[ALERTA CRÍTICA PPA] Años base distintos detectados: {ppa_vals}. Deben homologarse antes del ETL.")
    elif len(ppa_vals) == 1 and ppa_vals[0] != "NO_DETECTADO":
        print(f"\n[OK PPA] Año base PPA homologado detectado: {ppa_vals[0]}")

    out_path = DATA_STAGING / "audit_01_raw.csv"
    report.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"\nReporte exportado en: {out_path}")
    return report


if __name__ == "__main__":
    run_audit()