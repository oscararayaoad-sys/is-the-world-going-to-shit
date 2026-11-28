import re
from pathlib import Path

import numpy as np
import pandas as pd

from src.config import (
    ANIO_FIN,
    ANIO_INICIO,
    DATA_RAW,
    DATA_STAGING,
    MAX_GAP_INTERPOLACION_GINI,
)

WDI_INDICATORS = {
    "mort_infantil_u5": "salud_nutricion/unicef_mortalidad_infantil.csv",
    "esperanza_vida": "salud_nutricion/oms_esperanza_vida.csv",
    "stunting_u5": "salud_nutricion/unicef_oms_stunting.csv",
    "acceso_electricidad": "infraestructura_seguridad/wb_acceso_electricidad.csv",
    "homicidios_100k": "infraestructura_seguridad/unodc_homicidios_100k.csv",
    "pib_pc_ppa": "economia_desigualdad/wb_pib_per_capita_ppa.csv",
    "pobreza_extrema_215": "economia_desigualdad/wb_pobreza_extrema_215.csv",
}


def build_dim_pais() -> tuple[pd.DataFrame, set[str]]:
    path = DATA_RAW / "demografia" / "wb_metadata_pais.csv"
    df = pd.read_csv(path, encoding="utf-8-sig")
    df.columns = [c.strip() for c in df.columns]

    # Filtrar agregados regionales/de ingreso (tienen Region vacía en WDI)
    df = df[df["Region"].notna() & (df["Region"].astype(str).str.strip() != "")].copy()

    dim_pais = pd.DataFrame({
        "iso3": df["Country Code"].astype(str).str.strip(),
        "nombre_pais": df["TableName"].astype(str).str.strip(),
        "region": df["Region"].astype(str).str.strip(),
        "subregion": pd.NA,
        "grupo_ingreso": df["IncomeGroup"].fillna("No clasificado").astype(str).str.strip(),
    }).drop_duplicates(subset=["iso3"])

    valid_iso3 = set(dim_pais["iso3"])
    return dim_pais, valid_iso3


def _melt_wdi(path: Path, valid_iso3: set[str], value_name: str = "valor") -> pd.DataFrame:
    df = pd.read_csv(path, skiprows=4, encoding="utf-8-sig")
    year_cols = [
        c for c in df.columns
        if re.fullmatch(r"\d{4}", str(c).strip()) and ANIO_INICIO <= int(c) <= ANIO_FIN
    ]
    df = df[df["Country Code"].isin(valid_iso3)].copy()
    long_df = df.melt(
        id_vars=["Country Code"],
        value_vars=year_cols,
        var_name="anio",
        value_name=value_name,
    )
    long_df = long_df.rename(columns={"Country Code": "iso3"})
    long_df["anio"] = long_df["anio"].astype("int16")
    long_df[value_name] = pd.to_numeric(long_df[value_name], errors="coerce")
    return long_df.dropna(subset=[value_name])


def build_fact_poblacion(valid_iso3: set[str]) -> pd.DataFrame:
    path = DATA_RAW / "demografia" / "un_wpp_poblacion_anual.csv"
    return _melt_wdi(path, valid_iso3, value_name="poblacion_total")


def _interpolar_gini_acotado(df_gini: pd.DataFrame) -> pd.DataFrame:
    """Interpolación lineal acotada a MAX_GAP_INTERPOLACION_GINI años dentro del mismo tipo de medición."""
    resultados = []
    for (iso3, welfare), grp in df_gini.groupby(["iso3", "tipo_medicion_gini"], sort=False):
        grp = grp.sort_values("anio").drop_duplicates(subset=["anio"])
        anios_obs = grp["anio"].to_numpy()
        vals_obs = grp["valor"].to_numpy()

        # Mantener observaciones reales
        for a, v in zip(anios_obs, vals_obs):
            resultados.append({
                "iso3": iso3,
                "anio": int(a),
                "indicador_id": "indice_gini",
                "valor": float(v),
                "es_imputado": False,
                "metodo_imputacion": None,
                "tipo_medicion_gini": welfare,
            })

        # Interpolar solo brechas internas <= MAX_GAP_INTERPOLACION_GINI años faltantes
        for i in range(len(anios_obs) - 1):
            a1, a2 = int(anios_obs[i]), int(anios_obs[i + 1])
            gap = a2 - a1 - 1
            if 1 <= gap <= MAX_GAP_INTERPOLACION_GINI:
                v1, v2 = float(vals_obs[i]), float(vals_obs[i + 1])
                for step in range(1, gap + 1):
                    a_imp = a1 + step
                    v_imp = v1 + (v2 - v1) * (step / (a2 - a1))
                    resultados.append({
                        "iso3": iso3,
                        "anio": a_imp,
                        "indicador_id": "indice_gini",
                        "valor": round(v_imp, 4),
                        "es_imputado": True,
                        "metodo_imputacion": f"interpolacion_lineal_max{MAX_GAP_INTERPOLACION_GINI}",
                        "tipo_medicion_gini": welfare,
                    })

    return pd.DataFrame(resultados)


def build_gini(valid_iso3: set[str]) -> pd.DataFrame:
    path = DATA_RAW / "economia_desigualdad" / "wb_pip_gini.csv"
    df = pd.read_csv(path, encoding="utf-8-sig")

    # Priorizar cobertura nacional si existe reporting_level
    if "reporting_level" in df.columns:
        df["_prio"] = df["reporting_level"].astype(str).str.lower().map({"national": 0}).fillna(1)
        df = df.sort_values(["country_code", "reporting_year", "_prio"])

    df = df[df["country_code"].isin(valid_iso3)].copy()
    df["anio"] = pd.to_numeric(df["reporting_year"], errors="coerce")
    df["valor"] = pd.to_numeric(df["gini"], errors="coerce")
    df = df[df["anio"].between(ANIO_INICIO, ANIO_FIN) & df["valor"].notna()].copy()

    # Normalizar a escala 0-100 si viene en 0-1
    if not df.empty and df["valor"].max() <= 1.0:
        df["valor"] = df["valor"] * 100.0

    df["tipo_medicion_gini"] = df["welfare_type"].astype(str).str.strip().str.lower()
    df = df.rename(columns={"country_code": "iso3"})
    df = df.drop_duplicates(subset=["iso3", "anio", "tipo_medicion_gini"], keep="first")

    return _interpolar_gini_acotado(df[["iso3", "anio", "valor", "tipo_medicion_gini"]])


def build_fact_indicadores_pais(valid_iso3: set[str]) -> pd.DataFrame:
    frames = []
    for ind_id, rel_path in WDI_INDICATORS.items():
        df_ind = _melt_wdi(DATA_RAW / rel_path, valid_iso3, value_name="valor")
        df_ind["indicador_id"] = ind_id
        df_ind["es_imputado"] = False
        df_ind["metodo_imputacion"] = None
        df_ind["tipo_medicion_gini"] = None
        frames.append(df_ind)

    frames.append(build_gini(valid_iso3))
    fact = pd.concat(frames, ignore_index=True)
    fact["anio"] = fact["anio"].astype("int16")
    return fact[[
        "iso3", "anio", "indicador_id", "valor",
        "es_imputado", "metodo_imputacion", "tipo_medicion_gini",
    ]]


def build_fact_clima_global() -> pd.DataFrame:
    # 1. NOAA CO2 (ppm)
    co2_path = DATA_RAW / "clima_global" / "noaa_co2_ppm.csv"
    co2 = pd.read_csv(co2_path, comment="#", encoding="utf-8-sig")
    co2["anio"] = pd.to_numeric(co2["year"], errors="coerce")
    co2["valor"] = pd.to_numeric(co2["mean"], errors="coerce")
    co2 = co2[co2["anio"].between(ANIO_INICIO, ANIO_FIN) & co2["valor"].notna()].copy()
    co2["indicador_id"] = "co2_ppm"

    # 2. NASA GISS Anomalía de Temperatura (°C, columna J-D)
    temp_path = DATA_RAW / "clima_global" / "nasa_giss_anomalia_temp.csv"
    temp = pd.read_csv(temp_path, skiprows=1, encoding="utf-8-sig")
    temp["anio"] = pd.to_numeric(temp["Year"], errors="coerce")
    temp["valor"] = pd.to_numeric(temp["J-D"], errors="coerce")
    temp = temp[temp["anio"].between(ANIO_INICIO, ANIO_FIN) & temp["valor"].notna()].copy()
    temp["indicador_id"] = "anomalia_temp_c"

    clima = pd.concat([
        co2[["anio", "indicador_id", "valor"]],
        temp[["anio", "indicador_id", "valor"]],
    ], ignore_index=True)
    clima["anio"] = clima["anio"].astype("int16")
    return clima


def run_transform() -> None:
    DATA_STAGING.mkdir(parents=True, exist_ok=True)

    dim_pais, valid_iso3 = build_dim_pais()
    fact_pob = build_fact_poblacion(valid_iso3)
    fact_ind = build_fact_indicadores_pais(valid_iso3)
    fact_clima = build_fact_clima_global()

    outputs = {
        "stg_dim_pais.parquet": dim_pais,
        "stg_fact_poblacion.parquet": fact_pob,
        "stg_fact_indicadores_pais.parquet": fact_ind,
        "stg_fact_clima_global.parquet": fact_clima,
    }

    print("=== TRANSFORMACIÓN A STAGING (data/02_staging/) ===")
    for filename, df in outputs.items():
        out_path = DATA_STAGING / filename
        df.to_parquet(out_path, index=False)
        print(f"[OK] {filename:<36} | filas: {len(df):>6}")

    gini_stats = fact_ind[fact_ind["indicador_id"] == "indice_gini"]["es_imputado"].value_counts().to_dict()
    print(f"\n[GINI] Observados vs. Imputados (<= {MAX_GAP_INTERPOLACION_GINI} años): {gini_stats}")


if __name__ == "__main__":
    run_transform()