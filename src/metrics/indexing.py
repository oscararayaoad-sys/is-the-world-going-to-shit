import pandas as pd

from src.config import ANIO_BASE_INDICE
from src.metrics.aggregations import get_serie_agregada


def calcular_indice_base_100(
    df: pd.DataFrame,
    anio_base: int = ANIO_BASE_INDICE,
    usar_mediana: bool = False,
) -> pd.DataFrame:
    """
    Agrega la columna 'indice_base_100' ajustada por polaridad:
    - polaridad = +1: 100 * (V_t / V_base)
    - polaridad = -1: 100 * (2 - V_t / V_base)
    Si el año base exacto no tiene dato, usa el primer año disponible >= anio_base.
    """
    out = df.copy()
    col_val = "valor_mediana" if usar_mediana else "valor_ponderado"

    valid = out[(out["anio"] >= anio_base) & out[col_val].notna()]
    if valid.empty:
        out["indice_base_100"] = pd.NA
        out["anio_base_efectivo"] = pd.NA
        return out

    base_row = valid.iloc[0]
    v_base = float(base_row[col_val])
    anio_base_efectivo = int(base_row["anio"])
    polaridad = int(base_row["polaridad"])

    if v_base == 0:
        out["indice_base_100"] = pd.NA
    elif polaridad == 1:
        out["indice_base_100"] = (100.0 * (out[col_val] / v_base)).round(2)
    else:
        out["indice_base_100"] = (100.0 * (2.0 - (out[col_val] / v_base))).round(2)

    out["anio_base_efectivo"] = anio_base_efectivo
    return out


def get_panel_base_100(
    indicadores: list[str],
    anio_base: int = ANIO_BASE_INDICE,
    **kwargs,
) -> pd.DataFrame:
    """Construye un DataFrame consolidado con las series Base 100 para gráficos comparativos."""
    frames = []
    for ind_id in indicadores:
        serie = get_serie_agregada(ind_id, **kwargs)
        usar_mediana = ind_id == "homicidios_100k"
        serie_idx = calcular_indice_base_100(serie, anio_base=anio_base, usar_mediana=usar_mediana)
        frames.append(serie_idx)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()