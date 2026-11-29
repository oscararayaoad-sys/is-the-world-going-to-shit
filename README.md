# ¿El mundo está mejor o peor que hace 30 años? (1995–2025)

**Global Indicators Analytical Dashboard** · Creado por **Oscar Araya D.**

Dashboard analítico interactivo construido en **Python + Streamlit + Plotly** que evalúa con rigor empírico la evolución global entre **1995 y 2025** a través de **10 indicadores clave** de progreso humano, tensión sistémica y clima.

---

## Arquitectura y Funcionalidades Principales

* **Navegación fluida sin recargas:** Enrutamiento centralizado mediante `st.navigation()` en `src/app/Home.py`, eliminando parpadeos visuales al cambiar de sección.
* **Interfaz bilingüe (ES / EN):** Traducción completa de interfaz, metadatos de indicadores, regiones, grupos de ingreso y países centralizada en `src/app/i18n.py`.
* **Accesibilidad y diseño ejecutivo:**
  * **Modo oscuro por defecto** con alternancia en vivo a modo claro (`src/app/theme.py`).
  * **Modo daltónico (paleta Okabe-Ito)** con diferenciación adicional mediante estilos de trazo y marcadores.
  * Diseño limpio orientado a lectura analítica, sin emojis y con barra fija superior de autoría.
* **Filtros globales persistentes (`render_sidebar`):** Sincronizados entre todas las páginas para ventana temporal (`1995–2025`), regiones del mundo, grupos de ingreso del Banco Mundial, **aislamiento por países específicos (`iso3_list`)**, imputación acotada de Gini y tipo de encuesta (ingreso vs. consumo).

---

## Matriz de Indicadores (10 Métricas)

| Dimensión | Indicador | Fuente principal | Polaridad ("Mejor") | Granularidad |
| :--- | :--- | :--- | :--- | :--- |
| Salud | Mortalidad infantil (menores de 5 años) | UNICEF / UN IGME | Menor es mejor (`-1`) | País / Año |
| Salud | Esperanza de vida al nacer | OMS / ONU | Mayor es mejor (`+1`) | País / Año |
| Nutrición | Retraso en crecimiento (*Stunting* <5 años) | UNICEF / OMS | Menor es mejor (`-1`) | País / Año |
| Infraestructura | Acceso a electricidad (% población) | Banco Mundial | Mayor es mejor (`+1`) | País / Año |
| Economía | PIB per cápita (USD PPA 2021 constante) | Banco Mundial | Mayor es mejor (`+1`) | País / Año |
| Economía | Tasa de pobreza extrema ($2.15 PPA) | Banco Mundial (PIP) | Menor es mejor (`-1`) | País / Año |
| Desigualdad | Índice de Gini | Banco Mundial (PIP) | Menor es mejor (`-1`) | País / Año (disperso) |
| Seguridad | Homicidios intencionales (por 100k hab.) | UNODC / Banco Mundial | Menor es mejor (`-1`) | País / Año |
| Clima | Concentración de CO₂ (ppm) | NOAA / OWID | Menor es mejor (`-1`) | Global / Año |
| Clima | Anomalía de temperatura global (°C) | NASA GISS / OWID | Menor es mejor (`-1`) | Global / Año |

---

## Reglas Metodológicas Implementadas

1. **Ponderación poblacional:** Ningún indicador de nivel país se agrega mediante promedios simples. Todas las agregaciones cruzan contra población anual (`fact_poblacion`, UN World Population Prospects) y reportan el porcentaje de cobertura poblacional.
2. **Control de asimetría extrema:** La tasa de homicidios intencionales se reporta contrastando el promedio ponderado con la **mediana global** para evitar distorsiones por valores atípicos.
3. **Manejo de series dispersas (Gini):** Incorpora interpolación acotada a un máximo de 3 años (activable/desactivable desde la barra lateral) y separación explícita entre encuestas de **ingreso** y **consumo**.
4. **Comparabilidad monetaria:** PIB per cápita y pobreza extrema utilizan dólares internacionales constantes ajustados por paridad de poder adquisitivo (PPA).
5. **Estandarización comparativa (Índice Base 100):** Las trayectorias multi-indicador se normalizan a `Año inicio = 100` y se ajustan por polaridad (`+1` o `-1`), garantizando que subir sobre 100 siempre indique mejora.
6. **Separación de granularidad (Esquema en Estrella):** Las métricas climáticas planetarias (`fact_clima_global`) se modelan separadas de las socioeconómicas (`fact_indicadores_pais`) para evitar duplicaciones en cruces y mantener su independencia frente a filtros geográficos.

---

## Estructura de Páginas del Dashboard

1. **Resumen Global (`1_Resumen_Global.py`):**
   * Tablero de 10 tarjetas KPI con último valor disponible, variación porcentual ajustada por polaridad y cobertura poblacional.
   * Gráfico de barras divergentes de balance neto de progreso.
   * Comparador de trayectorias normalizadas (Índice Base 100).
2. **Progreso Humano (`2_Progreso_Humano.py`):**
   * Panel 2×3 de tendencias ponderadas (salud, nutrición, electricidad, PIB per cápita y pobreza extrema).
   * Gráfico de burbujas animado estilo Gapminder (`animation_frame`) con selector para 5 indicadores de bienestar frente a PIB per cápita (escala logarítmica).
3. **Tensión Sistémica y Clima (`3_Tension_y_Clima.py`):**
   * Evolución planetaria de CO₂ atmosférico (ppm) y anomalía de temperatura superficial (°C).
   * Contraste de homicidios intencionales (promedio ponderado vs. mediana entre países).
   * Desigualdad interna (Gini de ingreso vs. consumo) y auditoría apilada de países observados vs. imputados.
4. **Explorador y Cobertura (`4_Explorador_y_Cobertura.py`):**
   * Comparador multi-país (hasta 5 países en valores reales o Índice Base 100) con tabla auditable y exportación a CSV.
   * Mapa mundial animado (`px.choropleth`) con escala estable por percentiles y visualización de brechas de reporte.
   * Mapa de calor de cobertura poblacional (Indicador × Año).

---

## Estructura del Repositorio

```text
is-the-world-going-to-shit/
├── src/
│   ├── config.py
│   ├── metrics/
│   │   ├── data_loader.py
│   │   ├── aggregations.py
│   │   └── indexing.py
│   └── app/
│       ├── Home.py
│       ├── components.py
│       ├── i18n.py
│       ├── theme.py
│       └── pages/
│           ├── 1_Resumen_Global.py
│           ├── 2_Progreso_Humano.py
│           ├── 3_Tension_y_Clima.py
│           └── 4_Explorador_y_Cobertura.py
├── tests/
│   └── test_metrics.py
├── requirements.txt
└── README.md
```

---

## Ejecución Local y Pruebas

### 1. Clonar e instalar dependencias

```bash
git clone https://github.com/oscararayaoad-sys/is-the-world-going-to-shit.git
cd is-the-world-going-to-shit
python -m venv .venv
```

Activar entorno virtual e instalar paquetes:

```bash
# Windows (CMD)
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Ejecutar pruebas unitarias

Valida la lógica de Índice Base 100, polaridad, ausencia de duplicación climática y rangos de cobertura poblacional:

```bash
python -m pytest -v
```

### 3. Iniciar el dashboard

```bash
python -m streamlit run src/app/Home.py
```

---

## Autor

**Oscar Araya D.**  
Repositorio: [github.com/oscararayaoad-sys/is-the-world-going-to-shit](https://github.com/oscararayaoad-sys/is-the-world-going-to-shit)