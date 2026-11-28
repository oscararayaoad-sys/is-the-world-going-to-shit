import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from src.config import (
    ANIO_BASE_INDICE,
    ANIO_FIN,
    ANIO_INICIO,
    DATA_MODEL,
    DATA_STAGING,
    DIM_INDICADOR_SEED,
)

SCHEMAS = {
    "dim_tiempo": pa.schema([
        ("anio", pa.int16()),
        ("decada", pa.string()),
        ("quinquenio", pa.string()),
        ("es_anio_base", pa.bool_()),
        ("es_anio_cierre", pa.bool_()),
    ]),
    "dim_indicador": pa.schema([
        ("indicador_id", pa.string()),
        ("nombre_indicador", pa.string()),
        ("dimension", pa.string()),
        ("polaridad", pa.int8()),
        ("unidad", pa.string()),
        ("granularidad", pa.string()),
        ("fuente_principal", pa.string()),
        ("anio_base_ppa", pa.int16()),
    ]),
    "dim_pais": pa.schema([
        ("iso3", pa.string()),
        ("nombre_pais", pa.string()),
        ("region", pa.string()),
        ("subregion", pa.string()),
        ("grupo_ingreso", pa.string()),
    ]),
    "fact_indicadores_pais": pa.schema([
        ("iso3", pa.string()),
        ("anio", pa.int16()),
        ("indicador_id", pa.string()),
        ("valor", pa.float64()),
        ("es_imputado", pa.bool_()),
        ("metodo_imputacion", pa.string()),
        ("tipo_medicion_gini", pa.string()),
    ]),
    "fact_poblacion": pa.schema([
        ("iso3", pa.string()),
        ("anio", pa.int16()),
        ("poblacion_total", pa.float64()),
    ]),
    "fact_clima_global": pa.schema([
        ("anio", pa.int16()),
        ("indicador_id", pa.string()),
        ("valor", pa.float64()),
    ]),
}


def _asignar_quinquenio(anio: int) -> str:
    if anio >= 2020:
        return "2020-2025"
    inicio = ((anio - 1995) // 5) * 5 + 1995
    return f"{inicio}-{inicio + 4}"


def build_dim_tiempo() -> pa.Table:
    rows = [
        {
            "anio": anio,
            "decada": f"{(anio // 10) * 10}s",
            "quinquenio": _asignar_quinquenio(anio),
            "es_anio_base": anio == ANIO_BASE_INDICE,
            "es_anio_cierre": anio == ANIO_FIN,
        }
        for anio in range(ANIO_INICIO, ANIO_FIN + 1)
    ]
    return pa.Table.from_pylist(rows, schema=SCHEMAS["dim_tiempo"])


def build_dim_indicador() -> pa.Table:
    return pa.Table.from_pylist(DIM_INDICADOR_SEED, schema=SCHEMAS["dim_indicador"])


def _to_arrow(df: pd.DataFrame, schema_name: str) -> pa.Table:
    clean_df = df.where(pd.notna(df), None)
    return pa.Table.from_pandas(clean_df, schema=SCHEMAS[schema_name], preserve_index=False)


def build_star_schema() -> None:
    DATA_MODEL.mkdir(parents=True, exist_ok=True)

    # 1. Dimensiones determinísticas
    dim_tiempo_tbl = build_dim_tiempo()
    dim_indicador_tbl = build_dim_indicador()

    # 2. Tablas desde staging
    dim_pais_df = pd.read_parquet(DATA_STAGING / "stg_dim_pais.parquet")
    fact_pob_df = pd.read_parquet(DATA_STAGING / "stg_fact_poblacion.parquet")
    fact_ind_df = pd.read_parquet(DATA_STAGING / "stg_fact_indicadores_pais.parquet")
    fact_clima_df = pd.read_parquet(DATA_STAGING / "stg_fact_clima_global.parquet")

    # 3. Resolver colisiones de PK en Gini (si un país-año reporta income y consumption simultáneamente)
    pk_cols = ["iso3", "anio", "indicador_id"]
    dup_count = int(fact_ind_df.duplicated(subset=pk_cols).sum())
    if dup_count > 0:
        # Prioriza dato observado (es_imputado=False) y orden alfabético determinístico de tipo_medicion_gini
        fact_ind_df = (
            fact_ind_df.sort_values(by=["iso3", "anio", "indicador_id", "es_imputado", "tipo_medicion_gini"])
            .drop_duplicates(subset=pk_cols, keep="first")
            .reset_index(drop=True)
        )
        print(f"[AVISO PK] {dup_count} colisiones (iso3, anio, indicador_id) resueltas priorizando dato observado.")

    # 4. Validaciones estrictas de integridad referencial
    valid_iso3 = set(dim_pais_df["iso3"])
    valid_anios = set(range(ANIO_INICIO, ANIO_FIN + 1))
    valid_ind_pais = {r["indicador_id"] for r in DIM_INDICADOR_SEED if r["granularidad"] == "PAIS_ANIO"}
    valid_ind_global = {r["indicador_id"] for r in DIM_INDICADOR_SEED if r["granularidad"] == "GLOBAL_ANIO"}

    assert set(fact_pob_df["iso3"]).issubset(valid_iso3), "ISO3 huérfano en fact_poblacion"
    assert set(fact_ind_df["iso3"]).issubset(valid_iso3), "ISO3 huérfano en fact_indicadores_pais"
    assert set(fact_pob_df["anio"]).issubset(valid_anios), "Año fuera de rango en fact_poblacion"
    assert set(fact_ind_df["anio"]).issubset(valid_anios), "Año fuera de rango en fact_indicadores_pais"
    assert set(fact_clima_df["anio"]).issubset(valid_anios), "Año fuera de rango en fact_clima_global"
    assert set(fact_ind_df["indicador_id"]).issubset(valid_ind_pais), "Indicador inválido en fact_indicadores_pais"
    assert set(fact_clima_df["indicador_id"]).issubset(valid_ind_global), "Indicador inválido en fact_clima_global"
    assert not fact_pob_df.duplicated(subset=["iso3", "anio"]).any(), "PK duplicada en fact_poblacion"
    assert not fact_ind_df.duplicated(subset=pk_cols).any(), "PK duplicada en fact_indicadores_pais"
    assert not fact_clima_df.duplicated(subset=["anio", "indicador_id"]).any(), "PK duplicada en fact_clima_global"

    # 5. Escritura final en data/03_model/
    tables = {
        "dim_tiempo": dim_tiempo_tbl,
        "dim_indicador": dim_indicador_tbl,
        "dim_pais": _to_arrow(dim_pais_df, "dim_pais"),
        "fact_poblacion": _to_arrow(fact_pob_df, "fact_poblacion"),
        "fact_indicadores_pais": _to_arrow(fact_ind_df, "fact_indicadores_pais"),
        "fact_clima_global": _to_arrow(fact_clima_df, "fact_clima_global"),
    }

    print("=== CONSTRUCCIÓN ESQUEMA EN ESTRELLA (data/03_model/) ===")
    for name, table in tables.items():
        path = DATA_MODEL / f"{name}.parquet"
        pq.write_table(table, path)
        print(f"[OK] {path.name:<30} | filas: {table.num_rows:>6} | columnas: {table.num_columns}")


if __name__ == "__main__":
    build_star_schema()