# Consigna — TP Integrador · Análisis de Datos · CEIA FIUBA 5B 2026

**Integrantes:** Leonardo Barahona · Brayan Torrealba  
**Dataset:** Censo SNEEP 2023 — Sistema Nacional de Estadísticas sobre Ejecución de la Pena  
**Entrega:** domingo 6/12/2026 · Coloquio individual: miércoles 9/12/2026

---

## 1. Dataset ✅

Censo 2023 del SNEEP (Ministerio de Justicia de la Nación).  
111.967 filas × 86 columnas (archivo `sneep-2023.csv` de Leo, el que usa todo el repo). Una fila = una persona privada de libertad.  
Ver detalles en [`datos/README.md`](datos/README.md) y [`docs/diccionario-datos.md`](docs/diccionario-datos.md).

---

## 2. Exploración y comprensión de los datos (clases 1, 2 y 3)

| Estado | Sub-ítem | Notebook | Descripción del avance |
|:---:|---|---|---|
| ✅ | Cargar el dataset proporcionado y realizar un análisis exploratorio de los datos | `00-caracterizacion` | `df = pd.read_csv(...)` → 111.967 filas × 86 columnas. El output guardado en `00` muestra 94 porque se ejecutó con otra versión del CSV: conviene reejecutarlo |
| ✅ | Describir las características principales del dataset, incluyendo el número de observaciones, número de variables y tipos de datos | `00-caracterizacion` | Tabla con dtype, % nulos, cardinalidad y ejemplos por columna; `df.info()` |
| ✅ | Identificar patrones generales y distribuciones | `00-caracterizacion` · `01-eda` | Distribuciones de situación legal, género (95.7% varones), edad (mediana 34, IQR 15, asimetría 0.92), top-10 delitos, duración de condena. Tabla de tipos: 29 nominales, 3 ordinales, 1 numérica, 1 fecha |
| ✅ | Identificar errores, outliers (anomalías), valores faltantes y su tipo (MCAR, MAR, MNAR, estructural/por diseño) | `00-caracterizacion` · `01-eda` | Faltantes explícitos y códigos disfrazados (`edad = 0`, binarias con 0 = sin dato) en §5.1; patrón con missingno en §5.2; relación del faltante con el target en §5.3; tipología en §5.4 con el tratamiento hacia el preprocesamiento (estructurales y MAR, según la variable). Outliers de `edad` en §6: IQR con límite 64 años (2.443 casos, 2,23 %) y z-score 1.006 casos; son valores reales y se conservan. Errores e inconsistencias en la tabla de §6.1 |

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
| ✅ | Realizar una limpieza general del dataset, eliminando o corrigiendo datos inconsistentes o irrelevantes | `02-preprocesamiento` | `edad = 0` y los códigos 0 de las binarias pasan a NaN. Se elimina `mujer_tiene_hijos_intramuro` y `delito2`–`delito5` (resumidas en `cantidad_delitos`). Queda documentada, sin corregir, la inconsistencia de 240 casos en train con detención antes de los 16 años. Pendiente: `03b` muestra que `anios_detenido` se conserva, así que esos 240 casos deberían pasar a NaN antes de imputar |
| ✅ | Realizar el split del dataset (ej: train y test) | `02-preprocesamiento` | 70/30 con `stratify` y `random_state=42`: train 77.567 y test 33.244 filas, con 60,8 % de condenados en ambos |
| ✅ | Identificar y tratar los valores faltantes en el dataset | `02-preprocesamiento` | Imputación ajustada solo con train: mediana para `edad` y `anios_detenido`, moda para las binarias y "Sin dato" para las categóricas. Resultado: 0 faltantes en train y test |
| ✅ | Detectar y manejar los outliers utilizando técnicas estadísticas o visuales apropiadas | `02-preprocesamiento` | IQR sobre `edad` (límite 64,5 años, 2,23 %) y `anios_detenido` (límite 9,6 años, 5,50 %). Se conservan por ser valores plausibles, sin winsorizar ni eliminar filas |
| ✅ | Escalar/normalizar los features | `02-preprocesamiento` | `RobustScaler` para `edad`, `anios_detenido`, `establecimiento_freq` y `establecimiento_te`; `MinMaxScaler` para ordinales y conteos; binarias y one-hot sin escalar. Ajustado solo con train. Incluye comparación contra `StandardScaler` sobre `anios_detenido`. Pendiente: confirmar con el material de clase que `RobustScaler` se vio |

---

## 6. Feature engineering (clases 4 y 5)

| Estado | Sub-ítem | Notebook | Descripción del avance |
|:---:|---|---|---|
| ✅ | Crear nuevos features en caso de ser necesario. Justificar | `02-preprocesamiento` | `cantidad_delitos`, `es_federal`, `es_extranjero` y `anios_detenido`, calculados por fila antes del split. Falta decidir si `anios_detenido` se conserva |
| ✅ | Aplicar técnicas de conversión de variables: codificación, discretización | `02-preprocesamiento` | Discretización: `rango_edad` con cortes por década. Ordinal: `nivel_instruccion`, `calificacion_conducta`, `horas_trabajo_remunerado`, `rango_edad`. One-hot con `min_frequency` 0,5 % para las nominales. `delito1` top 10 + "Otros". `establecimiento` con frequency encoding y target encoding con validación cruzada (la elección final se hace en `03`) |
| ✅ | Analizar el balance/desbalance de clases (en el caso que se trate de un problema de clasificación) | `02b-balanceo` | 60,8 % condenados y 39,2 % procesados en train y test (razón 1,55 a 1, entropía de Shannon 0,966 sobre un máximo de 1). Gráfico y tabla comparativa del original contra SMOTE y undersampling |
| ✅ | Proponer y aplicar mecanismos de balance en caso de ser necesario y justificar la selección | `02b-balanceo` | Se aplicaron `SMOTE` y `RandomUnderSampler` solo sobre train y se compararon con un RandomForest de referencia: el F1 macro queda entre 0,803 y 0,810 en las cuatro variantes. Decisión: no remuestrear y usar `class_weight="balanced"` si se entrena un modelo. Limitación: una sola partición y una semilla |

---

## 7. Reducción de dimensionalidad (clases 6 y 7)

| Estado | Sub-ítem | Notebook | Descripción del avance |
|:---:|---|---|---|
| ✅ | Evaluar relaciones entre variables (Spearman, V de Cramer, etc.) y realizar una selección de features con los mecanismos vistos en clase (ANOVA, Chi cuadrado, Información Mutua) | `03b-seleccion-features` | Spearman entre numéricas y V de Cramér entre categóricas (con heatmaps). ANOVA, chi² e información mutua comparados por variable original. Se verificaron los supuestos de ANOVA (no se cumplen). Selección en dos pasos (redundancia y relevancia): de 35 variables a 19 y de 165 a 74 columnas, con una pérdida de 0,006 de F1 macro |
| ✅ | Implementar la técnica de extracción de features vista en clase (PCA). Evaluar ventajas y desventajas de la reducción | `03b-seleccion-features` | PCA con `StandardScaler`, ajustado solo con train: 85 componentes para el 90 % de la varianza, de 165 columnas. Sin separación de clases en PC1–PC2 y peor desempeño (F1 macro 0,758 contra 0,810). Conclusión: se implementa y se evalúa, pero no se usa en el modelo |

---

## 8. Entrega

| Estado | Ítem |
|:---:|---|
| 🔲 | Infografía reflejando el análisis completo, desafíos encontrados, criterios aplicados y conclusiones obtenidas |
| 🔲 | Repositorio público en GitHub con todo el código desarrollado |
| 🔲 | Formulario de entrega enviado antes del domingo 6/12/2026 (un formulario por grupo) |

---

---

## 9. Pendientes abiertos (fuera de los sub-ítems de la consigna)

| Estado | Ítem |
|:---:|---|
| 🔲 | Commitear y subir `02b-balanceo` y `03b-seleccion-features`, y que Leo los revise |
| 🔲 | Decidir si `02b` y `03b` se integran al `02` y `03` o se reemplazan, y actualizar el README |
| 🔲 | Pasar a NaN los 240 casos con detención antes de los 16 años antes de imputar, y reejecutar `02b` y `03b` |
| 🔲 | Confirmar con el material de clase que `RobustScaler` se vio. En el repo de los profesores solo aparecen `StandardScaler` y `MinMaxScaler` |

**Referencias de estado:** ✅ listo · ⚠️ parcial · 🔲 pendiente
