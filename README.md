# ¿El mundo está mejor o peor que hace 30 años? (1995–2025)

Dashboard analítico *end-to-end* construido en **Python, DuckDB, Parquet, Plotly y Streamlit** para evaluar con rigor empírico la evolución socioeconómica, de salud, seguridad y clima global entre **1995 y 2025**.

## Matriz de Indicadores

| Dimensión | `indicador_id` | Fuente principal | Polaridad ("Mejor") | Granularidad | Base PPA | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| Salud | `mort_infantil_u5` | UNICEF / UN IGME | Menor ($-1$) | `PAIS_ANIO` | — | 
| Salud | `esperanza_vida` | OMS / ONU | Mayor ($+1$) | `PAIS_ANIO` | — | 
| Nutrición | `stunting_u5` | UNICEF / OMS | Menor ($-1$) | `PAIS_ANIO` | — | 
| Infraestructura | `acceso_electricidad` | Banco Mundial | Mayor ($+1$) | `PAIS_ANIO` | — | 
| Economía | `pib_pc_ppa` | Banco Mundial | Mayor ($+1$) | `PAIS_ANIO` | **2021** | 
| Economía | `pobreza_extrema_215` | Banco Mundial | Menor ($-1$) | `PAIS_ANIO` | **2021** | 
| Desigualdad | `indice_gini` | Banco Mundial (PIP) | Menor ($-1$) | `PAIS_ANIO` | — | 
| Seguridad | `homicidios_100k` | UNODC / Banco Mundial | Menor ($-1$) | `PAIS_ANIO` | — | 
| Clima | `co2_ppm` | NOAA Mauna Loa / OWID | Menor ($-1$) | `GLOBAL_ANIO` | — | 
| Clima | `anomalia_temp_c` | NASA GISS (J-D) / OWID | Menor ($-1$) | `GLOBAL_ANIO` | — | 

## Reglas Metodológicas Implementadas

1. **Ponderación poblacional estricta:** Todas las agregaciones de indicadores `PAIS_ANIO` se ponderan por `poblacion_total` (UN World Population Prospects). Nunca se utilizan promedios simples entre países.

2. **Asimetría en seguridad:** `homicidios_100k` se evalúa mediante **mediana** en KPIs e Índice Base 100, y se contrasta frente al promedio ponderado en la Página 3.

3. **Control de dispersión y sesgo en Gini:** Se conserva el metadato `tipo_medicion_gini` (`income` vs. `consumption`), se resuelven colisiones país-año priorizando observaciones reales y se aplica interpolación lineal acotada ($\le 3$ años) con bandera auditable (`es_imputado`) y control de activación en el sidebar.

4. **Comparabilidad monetaria:** `pib_pc_ppa` y `pobreza_extrema_215` operan homologados en dólares internacionales constantes **PPA 2021**.

5. **Índice Base 100 polarizado (`1995 = 100`):** Permite comparar variables con unidades distintas en un mismo eje donde subir sobre 100 siempre indica progreso:

   * Polaridad $+1$:
     $$
     I_t = 100 \times \frac{V_t}{V_{\text{base}}}
     $$

   * Polaridad $-1$:
     $$
     I_t = 100 \times \left(2 - \frac{V_t}{V_{\text{base}}}\right)
     $$

6. **Separación de granularidad:** Las series climáticas (`GLOBAL_ANIO`) residen en `fact_clima_global.parquet`, aisladas de `fact_indicadores_pais.parquet` para impedir duplicaciones *many-to-many* y mantenerlas inmunes a filtros regionales.

## Arquitectura del Proyecto

```text
is-the-world-going-to-shit/
├── data/
│   ├── 01_raw/                     # 11 CSV crudos (UN, WB, WHO, UNODC, NOAA, NASA)
│   ├── 02_staging/                 # Tablas intermedias limpias (Parquet)
│   └── 03_model/                   # Esquema en Estrella final (6 tablas Parquet)
│       ├── dim_tiempo.parquet            (31 filas | 1995-2025)
│       ├── dim_indicador.parquet         (10 filas | metadatos, polaridad y PPA)
│       ├── dim_pais.parquet              (217 filas | ISO-3, región, grupo ingreso)
│       ├── fact_poblacion.parquet        (6,727 filas | 217 países x 31 años)
│       ├── fact_indicadores_pais.parquet (33,797 filas | métricas PAIS_ANIO)
│       └── fact_clima_global.parquet     (62 filas | 2 indicadores x 31 años)
├── src/
│   ├── config.py                   # Rutas, constantes y semilla de dim_indicador
│   ├── etl/
│   │   ├── 02_transform_gini.py    # Limpieza, homologación e imputación acotada de Gini
│   │   └── 03_build_star_schema.py # Validación de PK/FK y escritura en data/03_model/
│   ├── metrics/
│   │   ├── data_loader.py          # Conexión DuckDB en memoria sobre Parquet
│   │   ├── aggregations.py         # Ponderación poblacional, mediana y cobertura %
│   │   └── indexing.py             # Cálculo del Índice Base 100 polarizado
│   └── app/
│       ├── Home.py                 # Pág. 1: Balance Ejecutivo, KPIs, Barras y Base 100
│       ├── components.py           # Sidebar global, caché DuckDB y tooltips metodológicos
│       └── pages/
│           ├── 2_Progreso_Humano.py        # Pág. 2: Panel 2x3 y Bubble Chart (Gapminder)
│           ├── 3_Tension_y_Clima.py        # Pág. 3: Clima global, Homicidios y Gini
│           └── 4_Explorador_y_Cobertura.py # Pág. 4: Multi-país, CSV auditable y Heatmap
└── tests/
    └── test_metrics.py             # Pruebas unitarias de polaridad, cobertura y granularidad
```

## Instalación y Ejecución (Windows / CMD)

### 1. Entorno virtual y dependencias

```cmd
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Ejecutar el pipeline ETL (Staging a Esquema en Estrella)

```cmd
python -m src.etl.02_transform_gini
python -m src.etl.03_build_star_schema
```

### 3. Ejecutar pruebas unitarias

```cmd
python -m pytest -v
```

### 4. Iniciar el dashboard en Streamlit

```cmd
python -m streamlit run src/app/Home.py
```

Abrir en el navegador: `http://localhost:8501`

## Auditoría de Sesgos y Cobertura

* **Rezago de reporte (*reporting lag*):** `stunting_u5`, `pobreza_extrema_215` e `indice_gini` dependen de encuestas no anuales, cayendo por debajo del $5\%$ de cobertura poblacional en 2024–2025. El dashboard alerta automáticamente con un indicador visual cuando la cobertura de cierre es $< 50\%$ y permite inspeccionar el detalle año a año en el Heatmap de la Página 4.

* **Exclusión de conflictos armados:** `homicidios_100k` (UNODC) mide homicidios intencionales y excluye bajas en guerras o conflictos armados.

* **Línea base climática:** `anomalia_temp_c` (NASA GISS) mide la desviación en $^{\circ}\text{C}$ respecto al promedio **1951–1980**, no respecto a la era preindustrial (1850–1900).

* **Cobertura inicial en infraestructura:** `acceso_electricidad` parte con $62.3\%$ de cobertura poblacional en 1995 y alcanza $\approx 100\%$ desde 2010.

## Transparencia y Asistencia de IA

El diseño técnico de este repositorio —incluyendo la arquitectura del Esquema en Estrella, la estructuración del pipeline ETL en Python, las consultas analíticas en DuckDB, las pruebas unitarias (`pytest`) y la interfaz multipágina en Streamlit/Plotly— fue desarrollado con asistencia de **Google Gemini**. Todas las fuentes de datos, transformaciones, validaciones de integridad y resultados empíricos fueron ejecutados, auditados y verificados localmente sobre los archivos oficiales descargados en `data/01_raw/`.