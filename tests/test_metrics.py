import pandas as pd
import pytest

from src.metrics.aggregations import get_resumen_30_anos, get_serie_agregada
from src.metrics.indexing import calcular_indice_base_100


def test_indice_base_100_polaridad_positiva():
    df = pd.DataFrame({
        "anio": [1995, 2005, 2025],
        "valor_ponderado": [50.0, 75.0, 100.0],
        "valor_mediana": [50.0, 75.0, 100.0],
        "polaridad": [1, 1, 1],
    })
    res = calcular_indice_base_100(df, anio_base=1995)
    assert list(res["indice_base_100"]) == [100.0, 150.0, 200.0]


def test_indice_base_100_polaridad_negativa():
    df = pd.DataFrame({
        "anio": [1995, 2005, 2025],
        "valor_ponderado": [100.0, 50.0, 150.0],
        "valor_mediana": [100.0, 50.0, 150.0],
        "polaridad": [-1, -1, -1],
    })
    res = calcular_indice_base_100(df, anio_base=1995)
    # Bajar de 100 a 50 es mejora (+50 -> 150); subir de 100 a 150 es retroceso (-50 -> 50)
    assert list(res["indice_base_100"]) == [100.0, 150.0, 50.0]


def test_clima_global_sin_duplicacion():
    df = get_serie_agregada("co2_ppm")
    assert len(df) == 31
    assert df["cobertura_poblacional_pct"].eq(100.0).all()


def test_cobertura_poblacional_en_rango():
    df = get_serie_agregada("esperanza_vida")
    valid_cov = df["cobertura_poblacional_pct"].dropna()
    assert (valid_cov >= 0).all() and (valid_cov <= 100.01).all()


def test_resumen_polaridad_coherente():
    # CO2 subió entre 1995 y 2025 y tiene polaridad -1 -> delta_pct_mejora debe ser negativo
    res = get_resumen_30_anos("co2_ppm")
    assert res["delta_pct_bruto"] > 0
    assert res["delta_pct_mejora"] < 0