from pathlib import Path

import pandas as pd

from src.config import ANIO_FIN, ANIO_INICIO, DATA_MODEL
from src.metrics.data_loader import get_connection


def get_serie_agregada(
    indicador_id: str,
    regiones: list[str] | None = None,
    grupos_ingreso: list[str] | None = None,
    iso3_list: list[str] | None = None,
    incluir_imputados: bool = True,
    tipo_medicion_gini: str | None = None,
    model_dir: Path = DATA_MODEL,
) -> pd.DataFrame:
    """
    Retorna la serie anual agregada (1995-2025) respetando granularidad:
    - GLOBAL_ANIO: lee directo de fact_clima_global (sin cruce poblacional).
    - PAIS_ANIO: promedio ponderado por población, mediana y % de cobertura poblacional.
    """
    with get_connection(model_dir) as con:
        meta = con.execute(
            "SELECT granularidad, polaridad, unidad FROM dim_indicador WHERE indicador_id = ?",
            [indicador_id],
        ).fetchone()
        if not meta:
            raise ValueError(f"Indicador no encontrado en dim_indicador: {indicador_id}")

        granularidad, polaridad, unidad = meta

        if granularidad == "GLOBAL_ANIO":
            df = con.execute(
                """
                SELECT
                    t.anio,
                    c.valor AS valor_ponderado,
                    c.valor AS valor_mediana,
                    100.0 AS cobertura_poblacional_pct,
                    1 AS paises_con_dato,
                    0 AS paises_imputados
                FROM dim_tiempo t
                LEFT JOIN fact_clima_global c
                    ON t.anio = c.anio AND c.indicador_id = ?
                ORDER BY t.anio
                """,
                [indicador_id],
            ).df()
            df["indicador_id"] = indicador_id
            df["polaridad"] = polaridad
            df["unidad"] = unidad
            return df

        # Construcción de filtros dinámicos sobre dim_pais (universo del denominador)
        pais_where = ["1=1"]
        pais_params: list = []

        if regiones:
            placeholders = ", ".join(["?"] * len(regiones))
            pais_where.append(f"p.region IN ({placeholders})")
            pais_params.extend(regiones)

        if grupos_ingreso:
            placeholders = ", ".join(["?"] * len(grupos_ingreso))
            pais_where.append(f"p.grupo_ingreso IN ({placeholders})")
            pais_params.extend(grupos_ingreso)

        if iso3_list:
            placeholders = ", ".join(["?"] * len(iso3_list))
            pais_where.append(f"p.iso3 IN ({placeholders})")
            pais_params.extend(iso3_list)

        pais_clause = " AND ".join(pais_where)

        # Filtros específicos de fact_indicadores_pais
        fact_where = ["f.indicador_id = ?"]
        fact_params: list = [indicador_id]

        if not incluir_imputados:
            fact_where.append("f.es_imputado = FALSE")

        if tipo_medicion_gini and indicador_id == "indice_gini":
            fact_where.append("f.tipo_medicion_gini = ?")
            fact_params.append(tipo_medicion_gini.lower())

        fact_clause = " AND ".join(fact_where)

        query = f"""
        WITH universo_pais AS (
            SELECT p.iso3
            FROM dim_pais p
            WHERE {pais_clause}
        ),
        pob_universo AS (
            SELECT
                pop.anio,
                SUM(pop.poblacion_total) AS poblacion_universo
            FROM fact_poblacion pop
            INNER JOIN universo_pais u ON pop.iso3 = u.iso3
            GROUP BY pop.anio
        ),
        datos_filtrados AS (
            SELECT
                f.anio,
                f.iso3,
                f.valor,
                f.es_imputado,
                pop.poblacion_total
            FROM fact_indicadores_pais f
            INNER JOIN universo_pais u ON f.iso3 = u.iso3
            INNER JOIN fact_poblacion pop
                ON f.iso3 = pop.iso3 AND f.anio = pop.anio
            WHERE {fact_clause}
              AND f.valor IS NOT NULL
              AND pop.poblacion_total IS NOT NULL
        ),
        agregado AS (
            SELECT
                anio,
                SUM(valor * poblacion_total) / NULLIF(SUM(poblacion_total), 0) AS valor_ponderado,
                MEDIAN(valor) AS valor_mediana,
                SUM(poblacion_total) AS poblacion_cubierta,
                COUNT(DISTINCT iso3) AS paises_con_dato,
                SUM(CASE WHEN es_imputado THEN 1 ELSE 0 END) AS paises_imputados
            FROM datos_filtrados
            GROUP BY anio
        )
        SELECT
            t.anio,
            a.valor_ponderado,
            a.valor_mediana,
            ROUND((a.poblacion_cubierta / NULLIF(pu.poblacion_universo, 0)) * 100.0, 2) AS cobertura_poblacional_pct,
            COALESCE(a.paises_con_dato, 0) AS paises_con_dato,
            COALESCE(a.paises_imputados, 0) AS paises_imputados
        FROM dim_tiempo t
        LEFT JOIN pob_universo pu ON t.anio = pu.anio
        LEFT JOIN agregado a ON t.anio = a.anio
        ORDER BY t.anio
        """

        df = con.execute(query, pais_params + fact_params).df()
        df["indicador_id"] = indicador_id
        df["polaridad"] = polaridad
        df["unidad"] = unidad
        return df


def get_resumen_30_anos(
    indicador_id: str,
    anio_inicio: int = ANIO_INICIO,
    anio_fin: int = ANIO_FIN,
    usar_mediana: bool = False,
    regiones: list[str] | None = None,
    grupos_ingreso: list[str] | None = None,
    incluir_imputados: bool = True,
    tipo_medicion_gini: str | None = None,
    iso3_list: list[str] | None = None,
    model_dir: Path = DATA_MODEL,
) -> dict:
    """
    Calcula valor inicial, valor final, variación % bruta y variación % ajustada por polaridad.
    Si el año exacto de inicio/fin no tiene datos, toma el primer/último año disponible en la ventana.
    """
    df = get_serie_agregada(
        indicador_id=indicador_id,
        regiones=regiones,
        grupos_ingreso=grupos_ingreso,
        iso3_list=iso3_list,
        incluir_imputados=incluir_imputados,
        tipo_medicion_gini=tipo_medicion_gini,
        model_dir=model_dir,
    )
    col_val = "valor_mediana" if usar_mediana else "valor_ponderado"
    valid = df[df["anio"].between(anio_inicio, anio_fin) & df[col_val].notna()].copy()

    if valid.empty:
        return {
            "indicador_id": indicador_id,
            "anio_ini_efectivo": None,
            "anio_fin_efectivo": None,
            "valor_ini": None,
            "valor_fin": None,
            "delta_pct_bruto": None,
            "delta_pct_mejora": None,
            "cobertura_ini_pct": None,
            "cobertura_fin_pct": None,
        }

    first_row = valid.iloc[0]
    last_row = valid.iloc[-1]
    v_ini = float(first_row[col_val])
    v_fin = float(last_row[col_val])
    polaridad = int(first_row["polaridad"])

    delta_bruto = ((v_fin - v_ini) / abs(v_ini)) * 100.0 if v_ini != 0 else None
    delta_mejora = (delta_bruto * polaridad) if delta_bruto is not None else None

    return {
        "indicador_id": indicador_id,
        "anio_ini_efectivo": int(first_row["anio"]),
        "anio_fin_efectivo": int(last_row["anio"]),
        "valor_ini": round(v_ini, 4),
        "valor_fin": round(v_fin, 4),
        "delta_pct_bruto": round(delta_bruto, 2) if delta_bruto is not None else None,
        "delta_pct_mejora": round(delta_mejora, 2) if delta_mejora is not None else None,
        "cobertura_ini_pct": float(first_row["cobertura_poblacional_pct"]),
        "cobertura_fin_pct": float(last_row["cobertura_poblacional_pct"]),
    }