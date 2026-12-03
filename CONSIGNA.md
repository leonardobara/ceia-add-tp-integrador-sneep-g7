# Consigna — TP Integrador · Análisis de Datos · CEIA FIUBA 5B 2026

**Integrantes:** Leonardo Barahona · Braian Torrealba  
**Dataset:** Censo SNEEP 2023 — Sistema Nacional de Estadísticas sobre Ejecución de la Pena  
**Entrega:** domingo 6/12/2026 · Coloquio individual: miércoles 9/12/2026

---

## 1. Dataset ✅

Censo 2023 del SNEEP (Ministerio de Justicia de la Nación).  
111.967 filas × 94 columnas. Una fila = una persona privada de libertad.  
Ver detalles en [`datos/README.md`](datos/README.md) y [`docs/diccionario-datos.md`](docs/diccionario-datos.md).

---

## 2. Exploración y comprensión de los datos (clases 1, 2 y 3)

| Estado | Sub-ítem | Notebook | Descripción del avance |
|:---:|---|---|---|
| ✅ | Cargar el dataset proporcionado y realizar un análisis exploratorio de los datos | `00-caracterizacion` | `df = pd.read_csv(...)` → shape `(111967, 94)` |
| ✅ | Describir las características principales del dataset, incluyendo el número de observaciones, número de variables y tipos de datos | `00-caracterizacion` | Tabla con dtype, % nulos, cardinalidad y ejemplos por columna; `df.info()` |
| ✅ | Identificar patrones generales y distribuciones | `00-caracterizacion` · `01-eda` | Distribuciones de situación legal, género (95.7% varones), edad (mediana 34, IQR 15, asimetría 0.92), top-10 delitos, duración de condena. Tabla de tipos: 29 nominales, 3 ordinales, 1 numérica, 1 fecha |
| ⚠️ | Identificar errores, outliers (anomalías), valores faltantes y su tipo (MCAR, MAR, MNAR, estructural/por diseño) | `00-caracterizacion` · `00b-seleccion-target` · `01-eda` | Top-10 nulos identificados; `edad = 0` como faltante MNAR (1.134 casos); faltantes de `es_reincidente` y bloque de condena clasificados como **estructurales**. Outliers de `edad`: IQR límite 64 años (2.443 casos, 2.23%), z-score 1.006 casos — valores reales, no se eliminan. **Pendiente:** missingno y tabla sistemática MCAR/MAR/MNAR → `01-eda` sec. 5 (Leo) |

---

## 3. Aplicación de técnicas de visualización (clases 1, 2 y 3)

| Estado | Sub-ítem | Notebook | Descripción del avance |
|:---:|---|---|---|
| ✅ | Utilizar los gráficos y técnicas de visualización aprendidos para ilustrar las principales características del dataset | `00-caracterizacion` · `01-eda` | Barras apiladas, histograma, scatter, pirámide de edad, boxplot edad vs. target, barras de tasa de condena por categoría, barplot de V de Cramér |
| ✅ | Emplear el gráfico correcto en función del tipo de variable y del análisis que se está realizando | `00-caracterizacion` · `01-eda` | Boxplot para numérica vs. categórica, barras para frecuencias, scatter para numérica vs. numérica |
| ✅ | Interpretar los resultados obtenidos a partir de las visualizaciones | `01-eda` | Interpretaciones en univariado (edad, cardinalidad) y bivariado (V de Cramér: establecimiento 0.53, provincia 0.28, jurisdicción 0.26) |

---

## 4. Plantear un posible problema de ML supervisado (clase 1)

| Estado | Sub-ítem | Notebook | Descripción del avance |
|:---:|---|---|---|
| ✅ | Describir el problema de clasificación o de regresión | `00b-seleccion-target` | Clasificación binaria: Condenado/a = 1, Procesado/a = 0. Se compararon `situacion_legal_descripcion` vs. `es_reincidente_descripcion` con matriz de decisión explícita |
| ✅ | Definir la variable target | `00b-seleccion-target` | Target: `situacion_legal_descripcion`. Población: 110.811 filas (se excluyen "Otra situación" e "Inimputable", ~1%). 20 columnas de leakage identificadas y excluidas |

---

## 5. Preprocesamiento y limpieza del dataset (clases 4 y 5)

| Estado | Sub-ítem | Notebook | Descripción del avance |
|:---:|---|---|---|
| 🔲 | Realizar una limpieza general del dataset, eliminando o corrigiendo datos inconsistentes o irrelevantes | `02-preprocesamiento` | Pendiente |
| 🔲 | Realizar el split del dataset (ej: train y test) | `02-preprocesamiento` | Pendiente |
| 🔲 | Identificar y tratar los valores faltantes en el dataset | `02-preprocesamiento` | Pendiente |
| 🔲 | Detectar y manejar los outliers utilizando técnicas estadísticas o visuales apropiadas | `02-preprocesamiento` | Pendiente |
| 🔲 | Escalar/normalizar los features | `02-preprocesamiento` | Pendiente |

---

## 6. Feature engineering (clases 4 y 5)

| Estado | Sub-ítem | Notebook | Descripción del avance |
|:---:|---|---|---|
| 🔲 | Crear nuevos features en caso de ser necesario. Justificar | `02-preprocesamiento` | Pendiente |
| 🔲 | Aplicar técnicas de conversión de variables: codificación, discretización | `02-preprocesamiento` | Pendiente — one-hot (baja cardinalidad), ordinal (`nivel_instruccion`), target/frequency encoding (`delito1`, `establecimiento`) |
| 🔲 | Analizar el balance/desbalance de clases (en el caso que se trate de un problema de clasificación) | `02-preprocesamiento` | Pendiente — distribución conocida: 60.8% condenados / 39.2% procesados |
| 🔲 | Proponer y aplicar mecanismos de balance en caso de ser necesario y justificar la selección | `02-preprocesamiento` | Pendiente |

---

## 7. Reducción de dimensionalidad (clases 6 y 7)

| Estado | Sub-ítem | Notebook | Descripción del avance |
|:---:|---|---|---|
| 🔲 | Evaluar relaciones entre variables (Spearman, V de Cramer, etc.) y realizar una selección de features con los mecanismos vistos en clase (ANOVA, Chi cuadrado, Información Mutua) | `03-seleccion-features` | Pendiente — V de Cramér ya calculado en `01-eda`, falta ANOVA, chi², información mutua |
| 🔲 | Implementar la técnica de extracción de features vista en clase (PCA). Evaluar ventajas y desventajas de la reducción | `03-seleccion-features` | Pendiente |

---

## 8. Entrega

| Estado | Ítem |
|:---:|---|
| 🔲 | Infografía reflejando el análisis completo, desafíos encontrados, criterios aplicados y conclusiones obtenidas |
| 🔲 | Repositorio público en GitHub con todo el código desarrollado |
| 🔲 | Formulario de entrega enviado antes del domingo 6/12/2026 (un formulario por grupo) |

---

**Referencias de estado:** ✅ listo · ⚠️ parcial · 🔲 pendiente
