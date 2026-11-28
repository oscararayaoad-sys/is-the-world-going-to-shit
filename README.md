# ¿El mundo está mejor o peor que hace 30 años? (1995–2025)

[![Abrir Dashboard en Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://is-the-world-going-to-sht.streamlit.app/)

**Explora la app en vivo:** [https://is-the-world-going-to-sht.streamlit.app/](https://is-the-world-going-to-sht.streamlit.app/)

---

## ¿Qué responde este proyecto?

Todos tenemos la sensación de que el mundo va a peor, pero ¿qué dicen los datos cuando miramos tres décadas completas? Este dashboard interactivo cruza **10 indicadores oficiales** de salud, nutrición, economía, desigualdad, violencia y clima entre **1995 y 2025** para responder la pregunta sin sesgos de titulares.

### El veredicto en corto
Los datos muestran dos historias ocurriendo al mismo tiempo:
* **En bienestar humano, el mundo mejoró de forma contundente:** vivimos más años (de 66,2 a 73,5 años en promedio), la mortalidad infantil cayó más de un 60%, el acceso a electricidad pasó del 72% al 92% y el ingreso promedio por persona (PIB per cápita PPA) casi se duplicó.
* **En el frente climático, el retroceso es sostenido:** la concentración de $CO_2$ subió de 361 a 427 ppm y la anomalía térmica global pasó de +0,44 °C a +1,19 °C respecto al promedio 1951–1980.
* **En desigualdad, pobreza extrema y violencia, el panorama es mixto y exige cautela:** dependen de encuestas no anuales con rezago de publicación en 2024–2025, por lo que la app muestra siempre qué porcentaje de la población tiene datos reales en cada año.

---

## ¿Qué puedes explorar en el dashboard?

1. **Resumen Global (`Home`):** 10 tarjetas en formato pregunta + subtítulo métrico, gráfico de qué mejoró y qué empeoró desde 1995 y evolución comparada en Índice Base 100.
2. **Progreso Humano:** tendencias ponderadas por población de salud, nutrición, electricidad e ingresos, más un gráfico animado de burbujas (estilo Gapminder) que cruza ingresos vs. salud por país.
3. **Tensión y Clima:** series planetarias de $CO_2$ y temperatura, comparación entre promedio y mediana en homicidios, y desigualdad (Gini) separada por encuestas de ingresos vs. consumo.
4. **Explorador y Cobertura:** comparador de hasta 5 países con descarga directa en CSV y mapa de calor para auditar qué tan completos están los datos año a año.

### Diseño accesible y 100% en español
* **Paleta apta para daltonismo:** escala **Okabe-Ito** (azul/naranja en lugar de verde/rojo) y `YlGnBu` en el mapa de calor, combinada con distintos estilos de línea y marcadores.
* **Interfaz unificada:** países, regiones, niveles de ingreso y notas metodológicas (`?`) traducidos y centralizados en `src/app/i18n_es.py`.

---

## Los 10 indicadores y sus fuentes

| Pregunta | Métrica | Fuente principal | Dirección deseable | Escala |
| :--- | :--- | :--- | :---: | :--- |
| ¿Vivimos más años? | Esperanza de vida al nacer (años) | OMS / ONU | Mayor es mejor | País / Año |
| ¿Sobreviven más niños? | Mortalidad infantil (<5 años, por 1.000 nac. vivos) | UNICEF / UN IGME | Menor es mejor | País / Año |
| ¿Crecen mejor nutridos los niños? | Desnutrición crónica infantil (% <5 años) | UNICEF / OMS | Menor es mejor | País / Año |
| ¿Más gente tiene luz en casa? | Acceso a electricidad (% población) | Banco Mundial | Mayor es mejor | País / Año |
| ¿Produce más riqueza cada persona? | Ingreso promedio · PIB per cápita (USD PPA 2021) | Banco Mundial | Mayor es mejor | País / Año |
| ¿Hay menos personas en pobreza extrema? | Pobreza extrema (% < $2,15/día PPA 2021) | Banco Mundial | Menor es mejor | País / Año |
| ¿Somos más o menos desiguales? | Desigualdad de ingresos · Índice de Gini (0–100) | Banco Mundial (PIP) | Menor es mejor | País / Año |
| ¿Es el mundo menos violento? | Tasa de homicidios intencionales (por 100.000 hab.) | UNODC / Banco Mundial | Menor es mejor | País / Año |
| ¿Cuánto $CO_2$ acumulamos en el aire? | Concentración atmosférica de $CO_2$ (ppm) | NOAA Mauna Loa | Menor es mejor | Global / Año |
| ¿Cuánto se calentó el planeta? | Anomalía de temperatura global (°C vs. 1951–1980) | NASA GISS | Menor es mejor | Global / Año |

---

## Rigor metodológico y limitaciones transparentes

* **Ponderación poblacional:** los promedios globales y regionales se ponderan con la población anual de cada país (UN WPP), para que cada persona pese igual sin importar el tamaño del país.
* **Control de casos extremos en homicidios:** se complementa el promedio ponderado con la **mediana** y se aclara explícitamente que UNODC excluye muertes por guerras o conflictos armados.
* **Transparencia en desigualdad (Gini):** nunca se mezclan encuestas de *ingresos* y *consumo* sin visibilidad. El usuario puede activar o desactivar desde el menú lateral el relleno lineal acotado entre encuestas (máx. 3 años).
* **Comparabilidad monetaria:** PIB per cápita y pobreza extrema están homologados a **dólares internacionales constantes PPA 2021**.
* **Separación de granularidad:** los datos climáticos viven en una tabla de hechos independiente (`fact_clima_global`) para evitar duplicaciones y garantizar que no se alteren con filtros regionales.
* **Alertas de rezago de publicación:** cuando la cobertura poblacional del año más reciente cae bajo el 50% (como ocurre en desnutrición crónica, pobreza extrema y Gini en 2024–2025), el dashboard muestra una alerta visible (`⚠️ Muestra pequeña`).

---

## Arquitectura técnica (para perfiles de datos)

El proyecto sigue una arquitectura **Medallion** ligera con esquema en estrella en **Parquet** consultado en memoria con **DuckDB**:

~~~text
is-the-world-going-to-shit/
├── data/
│   ├── 01_raw/                  # CSV originales de Banco Mundial, PIP, NOAA y NASA GISS
│   ├── 02_staging/              # Series normalizadas a ISO-3 e interpolación acotada de Gini
│   └── 03_model/                # Capa Gold (Esquema en Estrella en Parquet)
│       ├── dim_pais.parquet
│       ├── dim_tiempo.parquet
│       ├── dim_indicador.parquet
│       ├── fact_poblacion.parquet
│       ├── fact_indicadores_pais.parquet
│       └── fact_clima_global.parquet
├── src/
│   ├── config.py                # Rutas, constantes y metadatos base
│   ├── etl/                     # Validación, transformación y construcción del modelo
│   ├── metrics/                 # Consultas DuckDB, agregaciones ponderadas e Índice Base 100
│   └── app/                     # Interfaz Streamlit, componentes y glosario/traducciones (i18n_es.py)
├── tests/
│   └── test_metrics.py          # Pruebas unitarias de polaridad, cobertura y granularidad
├── requirements.txt
└── README.md
~~~

### Ejecución local (Windows / CMD)

~~~cmd
# 1. Crear y activar entorno virtual
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# 2. (Opcional) Reconstruir el esquema en estrella desde data/01_raw/
python -m src.etl.01_extract_validate
python -m src.etl.02_transform
python -m src.etl.03_build_star_schema

# 3. Ejecutar pruebas unitarias
python -m pytest -v

# 4. Iniciar el dashboard
python -m streamlit run src/app/Home.py
~~~

Abrir en el navegador: `http://localhost:8501`