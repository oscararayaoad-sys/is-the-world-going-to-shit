from pathlib import Path

import duckdb
import pandas as pd

from src.config import DATA_MODEL

MODEL_TABLES = (
    "dim_tiempo",
    "dim_indicador",
    "dim_pais",
    "fact_poblacion",
    "fact_indicadores_pais",
    "fact_clima_global",
)


def get_connection(model_dir: Path = DATA_MODEL) -> duckdb.DuckDBPyConnection:
    """Crea una conexión DuckDB en memoria con vistas apuntando a los Parquet del modelo."""
    con = duckdb.connect(database=":memory:")
    for table in MODEL_TABLES:
        path = (model_dir / f"{table}.parquet").as_posix()
        con.execute(f"CREATE VIEW {table} AS SELECT * FROM read_parquet('{path}')")
    return con


def load_dim_indicador(model_dir: Path = DATA_MODEL) -> pd.DataFrame:
    with get_connection(model_dir) as con:
        return con.execute("SELECT * FROM dim_indicador ORDER BY dimension, indicador_id").df()


def load_dim_pais(model_dir: Path = DATA_MODEL) -> pd.DataFrame:
    with get_connection(model_dir) as con:
        return con.execute("SELECT * FROM dim_pais ORDER BY region, nombre_pais").df()


def load_dim_tiempo(model_dir: Path = DATA_MODEL) -> pd.DataFrame:
    with get_connection(model_dir) as con:
        return con.execute("SELECT * FROM dim_tiempo ORDER BY anio").df()