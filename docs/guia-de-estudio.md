# Guía de estudio · TP integrador SNEEP 2023

Esta guía recorre el trabajo completo desde el dataset original hasta la matriz final, explicando **qué se hizo en cada paso y para qué**. Sirve para entender el proyecto en pocos días y para responder preguntas en el coloquio.

- Los números salen de la ejecución de los notebooks con el CSV de Leo (86 columnas).
- La fuente de verdad son los notebooks. Si algo de esta guía no coincide con ellos, valen los notebooks.
- Los pasos indican el notebook y la clase de la materia donde se vio la técnica.

---

## 1. Resumen en un minuto

Partimos del censo SNEEP 2023: **111.967 personas privadas de libertad** y **86 variables**. Planteamos un problema de **clasificación binaria**: predecir si una persona está **condenada** o **procesada** (60,8 % contra 39,2 %).

Primero sacamos **21 columnas que describen la condena** (fuga de información) y **1.156 personas** de dos categorías muy poco frecuentes. Quedaron 110.811 filas y 65 columnas. Después exploramos los datos, clasificamos los faltantes, buscamos errores y outliers, y limpiamos. Creamos 4 variables nuevas, separamos 70/30 de forma estratificada, imputamos, codificamos (165 columnas) y escalamos, **ajustando todo solo con train**.

Conclusiones:
- **No hace falta balancear** las clases (razón 1,55 a 1).
- La **selección de variables** deja 19 variables y 74 columnas, con una pérdida de apenas 0,006 de F1.
- **PCA no ayuda**: hacen falta 85 componentes para el 90 % de la varianza y el F1 baja a 0,758.
- **Hallazgo central:** casi toda la señal está en `establecimiento` y en `anios_detenido`.

El trabajo es **académico**: practica la preparación de datos y no entrena un modelo final.

---

## 2. El mapa

```mermaid
flowchart TD
    subgraph S1["A · Entender y definir el problema"]
        A["<b>Dataset completo</b><br/>111.967 filas × 86 columnas<br/><i>00-caracterizacion</i>"]
        B["<b>Definir el problema</b><br/>clasificación binaria<br/>condenada = 1 · procesada = 0<br/><i>00b-seleccion-target</i>"]
        C["<b>Sacar fuga y categorías raras</b><br/>−21 columnas de la condena<br/>−1.156 filas (1 %)<br/>110.811 × 65<br/><i>00b-seleccion-target</i>"]
        D["<b>Depurar columnas</b><br/>sin _id duplicados ni constantes<br/>34 columnas<br/><i>01-eda</i>"]
        E["<b>EDA</b><br/>tipos · distribuciones · relación con el target<br/>faltantes · errores · outliers<br/><i>01-eda</i>"]
        A --> B --> C --> D --> E
    end

    subgraph S2["B · Preparar los datos"]
        F["<b>Limpieza</b><br/>códigos disfrazados a NaN<br/>sacar columnas redundantes<br/><i>02-preprocesamiento</i>"]
        G["<b>Variables nuevas</b><br/>cantidad_delitos · es_federal<br/>es_extranjero · anios_detenido"]
        H["<b>Split 70/30 estratificado</b><br/>77.567 train · 33.244 test"]
        I["<b>Imputar faltantes</b><br/>mediana · moda · 'Sin dato'<br/>aprendido solo con train"]
        J["<b>Outliers</b><br/>se conservan (2,2 % de edad)"]
        K["<b>Codificar</b><br/>ordinal · one-hot · frecuencia · target encoding<br/>165 columnas"]
        L["<b>Escalar</b><br/>RobustScaler + MinMaxScaler"]
        F --> G --> H --> I --> J --> K --> L
    end

    subgraph S3["C · Equilibrar y reducir"]
        M["<b>Balance de clases</b><br/>probar SMOTE y undersampling<br/>decisión: no remuestrear<br/><i>02b-balanceo</i>"]
        N["<b>Selección de variables</b><br/>Spearman · V de Cramér<br/>ANOVA · chi² · información mutua<br/>35 a 19 variables · 74 columnas<br/><i>03b-seleccion-features</i>"]
        O["<b>PCA</b><br/>85 componentes para el 90 %<br/>se evalúa y no se usa<br/><i>03b-seleccion-features</i>"]
        M --> N --> O
    end

    E --> F
    L --> M
    O --> P(["<b>Resultado</b><br/>matriz de 74 columnas<br/>+ conclusiones e infografía"])

    classDef dato fill:#EFEAF0,stroke:#734B67,color:#2B2433;
    classDef decision fill:#FFF4E5,stroke:#B5543C,color:#2B2433;
    class A,D,E,F,G,H,I,K,L dato;
    class B,C,J,M,N,O decision;
```

**Cómo leerlo:** los recuadros violetas son pasos de transformación de datos. Los recuadros naranjas son puntos donde se **tomó una decisión importante** y conviene saber justificarla.

### Qué se aprende solo con train

```mermaid
flowchart LR
    D["Dataset<br/>110.811 filas"] --> S{"Split<br/>70 / 30"}
    S --> TR["Train<br/>77.567"]
    S --> TE["Test<br/>33.244"]
    TR -->|"fit: aprende mediana, moda,<br/>categorías, escala, PCA"| T["Transformaciones"]
    T -->|"transform"| TR2["Train transformado"]
    T -->|"transform con lo aprendido en train"| TE2["Test transformado"]
```

Si alguna transformación aprendiera algo de test, la evaluación quedaría contaminada. Esa es la razón de hacer el split **antes** de imputar, codificar o escalar.

### Dónde está cada cosa

| Notebook | Qué responde | Pasos |
|---|---|---|
| `00-caracterizacion` | ¿Cómo es el dataset? | 0 |
| `00b-seleccion-target` | ¿Qué predecimos y qué columnas no podemos usar? | 1, 2 |
| `01-eda` | ¿Qué hay en los datos y qué problemas tienen? | 3 a 7 |
| `02-preprocesamiento` | ¿Cómo dejamos los datos listos? | 8 a 14 |
| `02b-balanceo` | ¿Hace falta balancear? Guarda los datasets procesados. | 15 |
| `03b-seleccion-features` | ¿Qué variables importan? ¿Sirve PCA? | 16, 17 |

---

## 3. Números para tener a mano

| Dato | Valor |
|---|---|
| Filas y columnas originales | 111.967 y 86 |
| Condenadas, procesadas, otras situaciones | 67.352, 43.459 y 1.156 (864 "otra situación" + 292 inimputables) |
| Población del modelo | 110.811 filas |
| Columnas con fuga de información | 21 (20 detectadas + `fecha_condenado`) |
| Columnas tras la exclusión | 65 |
| Proporción de condenadas | 60,8 % (razón 1,55 a 1, entropía de Shannon 0,966 sobre 1) |
| Perfil | 95,7 % varones · edad mediana 34 (IQR 27–42, asimetría +0,92) · 50,4 % en Buenos Aires |
| V de Cramér con el target | establecimiento 0,53 · provincia 0,28 · jurisdicción 0,26 · última provincia de residencia 0,25 |
| `edad = 0` | 1.134 casos en el modelo (1.145 en el dataset completo) |
| Outliers de edad | límite 64,5 años · 2,23 % · hasta 93 años · z-score: 1.006 personas |
| Faltantes estructurales | `delito2`–`delito5` 78–99 % · `sancion_aplicada` 85 % |
| Split | 70/30 · 77.567 train y 33.244 test · `random_state=42` |
| Columnas tras codificar | 165 (9 numéricas u ordinales y 156 binarias) |
| Balance, F1 macro | sin tocar 0,807 · pesos de clase 0,810 · SMOTE 0,808 · undersampling 0,803 |
| Información mutua | `establecimiento_te` 0,163 · `establecimiento_freq` 0,154 · `anios_detenido` 0,109 · el resto < 0,015 |
| Selección final | 35 a 19 variables · 165 a 74 columnas |
| F1 macro de referencia | todas 0,810 · selección 0,804 · PCA 90 % 0,758 · PCA 10 comp. 0,739 |
| PCA | 66, 85 y 97 componentes para el 80, 90 y 95 % de la varianza |

---

## 4. Paso a paso

### Paso 0 · El punto de partida
- **Qué se hizo:** se cargó el censo SNEEP 2023 y se describió: tamaño, tipos, nulos y cardinalidad. Una fila es una persona privada de libertad.
- **Objetivo:** conocer el material antes de decidir nada. Detectar desafíos desde el principio.
- **Qué se vio:** 111.967 filas y 86 columnas, casi todas en pares `_id` y `_descripcion`. Mucha columna casi vacía (`delito5` 99,5 % de nulos, `delito4` 98,3 %). Códigos de faltante como `edad = 0`.
- **Dónde:** `00-caracterizacion`. **Clase:** 1 y 2.
- **Pregunta probable:** *¿Por qué usaron un solo año?* → Los censos anuales vuelven a registrar a las mismas personas. Combinarlos generaría observaciones repetidas y riesgo de que la misma persona quede en train y en test.

### Paso 1 · Definir el problema y el target
- **Qué se hizo:** se compararon dos candidatos y se eligió `situacion_legal_descripcion`.

| Criterio | `situacion_legal` | `es_reincidente` |
|---|---|---|
| Filas disponibles | ~110.800 | ~63.000 (solo condenadas) |
| Clases | 2: condenada o procesada | 3: primaria, reincidente y reiterante |
| Balance | 60 / 40 | desbalanceado |
| Faltantes del target | 0 % | 43,7 %, de los cuales el 91 % son estructurales |

- **Objetivo:** elegir una pregunta con datos suficientes, sin faltantes en el target y con sentido: *¿qué se asocia a tener condena firme o seguir procesada?*
- **Dónde:** `00b-seleccion-target`. **Clase:** 1 (planteo del problema de ML).
- **Pregunta probable:** *¿Por qué clasificación y no regresión?* → El target es una categoría con dos valores, no una cantidad.

### Paso 2 · Sacar la fuga de información y las categorías raras
- **Qué se hizo:**
  - Se excluyeron `Otra situación` (864) e `Inimputable` (292): 1.156 filas, el 1 %.
  - Se excluyeron **21 columnas** que describen la condena.
- **Objetivo:** que el modelo no pueda "hacer trampa". Una variable con fuga de información (*data leakage*) solo existe si ya se conoce la respuesta. Un modelo que la use parece perfecto, pero no sirve para una persona sin condena.
- **Cómo se detectó:**
  1. Columnas con **exactamente 67.352 valores no nulos**, el número de condenadas: duración y tipo de condena, reincidencia, régimen de ejecución (progresividad, salidas transitorias, semilibertad, prisión discontinua, semidetención, pre-libertad, reducción de pena).
  2. Los pares `_descripcion` de esas columnas.
  3. Columnas vacías para casi todos los procesados.
  4. Además: `situacion_legal_id` (duplica el target) y `fecha_condenado` (1.620 procesados la tienen, pero una fecha de sentencia anticipa el target).
- **Resultado:** 110.811 filas y 65 columnas. Se implementa en `COLS_LEAKAGE` (`src/sneep/__init__.py`) y `cargar_dataset_modelo()`.
- **Dónde:** `00b-seleccion-target` §4. **Clase:** 1.
- **Pregunta probable:** *¿Cómo detectaron la fuga?* → Por la cantidad de no nulos, que coincidía con la de condenadas, y por el cruce con la situación legal.

### Paso 3 · Depurar columnas redundantes
- **Qué se hizo:** de 65 columnas se descartaron 31 y quedaron 34. Las 31 son:
  - 26 columnas `_id` que ya tienen su `_descripcion`.
  - `censo_anio`, que es constante (2023).
  - 2 códigos de provincia (`provincia_sneep_id` y `ultima_provincia_residencia_sneep_id`) que duplican la columna con el nombre.
  - `recibio_atencion_medica_ult_anio` y su descripción (ver el punto 7 de los puntos débiles de la sección 6).
- **Objetivo:** quedarse con una sola versión de cada información.
- **Dónde:** `01-eda` §1.

### Paso 4 · Tipos de variables y análisis univariado
- **Qué se hizo:** se clasificó cada variable (nominal, ordinal, numérica, fecha) y se miró su distribución.
- **Qué se vio:**
  - Es un dataset casi **todo categórico**: 32 categóricas, 1 numérica (`edad`) y 1 fecha.
  - `edad`: mediana 34, IQR 27–42, asimetría +0,92 (cola hacia las edades altas).
  - **Alta cardinalidad:** `establecimiento` 335 categorías, `delito1` a `delito5` de 21 a 30, jurisdicción 26, provincias 24.
  - **Casi constantes:** género (95,7 % varones), `fue_lesionado` (94,4 %), `participo_alteracion_orden` (90,6 %).
  - `nacionalidad`: 93,8 % argentina.
- **Objetivo:** decidir qué técnicas aplican a cada variable. Con tantas categóricas, la correlación de Pearson casi no sirve y se usa V de Cramér y chi².
- **Dónde:** `01-eda` §2 y §3. **Clase:** 2.

### Paso 5 · Relación de cada variable con el target
- **Qué se hizo:** boxplot de edad por situación legal, porcentaje de condenadas por categoría y V de Cramér con el target.
- **Qué se vio:**
  - La edad casi no discrimina: mediana 34 contra 33.
  - Justicia provincial 61,2 % de condenadas contra federal 53,8 %. Por provincia, de ~53 % (Buenos Aires) a ~92 % (Tucumán).
  - V de Cramér: establecimiento 0,53, provincia 0,28, jurisdicción 0,26.
  - Hay redundancia entre las variables geográficas: cada establecimiento pertenece a una sola provincia.
- **Objetivo:** ver qué parece informativo y qué está repetido.
- **Dónde:** `01-eda` §4. **Clase:** 3 (medidas de asociación).

### Paso 6 · Faltantes: qué son y de qué tipo
- **Qué se hizo:** se midió el porcentaje de nulos y se clasificó **por qué** faltan. Para distinguir si falta al azar, se comparó el porcentaje de faltantes entre condenadas y procesadas: si difiere mucho, no es MCAR.

| Tipo | Variables | Tratamiento |
|---|---|---|
| **Estructural** (no aplica) | `delito2`–`delito5`, `sancion_aplicada`, `mujer_tiene_hijos_intramuro`, bloque de condena | Resumir, categoría propia o eliminar |
| **Código disfrazado** | `edad = 0`, binarias Sí/No con `0` = sin datos | Pasar a NaN |
| **No MCAR (hipótesis MAR)** | `delito1` vacío (≈580 personas; entre las 576 sin ningún delito solo ~31 % están condenadas), `nivel_instruccion`, `fecha_detencion` | No borrar filas; imputar |
| **Posible MNAR** | Conducta y sanciones | Documentar como limitación, sin forzar una conclusión |

- **Objetivo:** el tratamiento depende del tipo. Imputar algo que no aplica (estructural) sería inventar un dato.
- **Dónde:** `01-eda` §5 y `00b` §3. **Clase:** 2 y 3 (análisis de faltantes).
- **Pregunta probable:** *¿Cómo distinguen MCAR de MAR?* → Comparando el patrón de faltantes entre grupos del target y contra otras variables. Si el faltante cambia con otra variable observada, es MAR.

### Paso 7 · Errores y outliers
- **Errores detectados** (menos del 3 % de las filas): `edad = 0`, 12 personas de 16–17 años en establecimientos de adultos, 1.257 con sanción pero sin infracción, 3 con `delito3` sin `delito2`. Ninguno justifica borrar filas.
- **Outliers de edad:**
  - **IQR:** Q3 + 1,5·IQR = 64,5 años → 2.443 personas (2,23 %).
  - **z-score |z| > 3:** 1.006 personas (0,92 %).
  - Son edades reales, hasta 93. **Se conservan.**
- **Objetivo:** separar lo que es un error (corregir) de lo que es un valor real extremo (dejar).
- **Dónde:** `01-eda` §6. **Clase:** 2 y 3.

### Paso 8 · Limpieza
- **Qué se hizo:**
  - `edad = 0` y los `0` de las preguntas Sí/No pasan a NaN. En las binarias, el `2` pasa a `0` (queda 1 = Sí, 0 = No).
  - `delito1` vacío pasa a "Sin dato"; `sancion_aplicada` vacía pasa a "Sin sanción" (la ausencia es información).
  - Se eliminan `mujer_tiene_hijos_intramuro` (solo aplica a mujeres, ~4 %) y `delito2`–`delito5`.
- **Objetivo:** que los faltantes y errores sean visibles para el código y no queden escondidos en un `0`.
- **Dónde:** `02-preprocesamiento` §1. **Clase:** 4.

### Paso 9 · Variables nuevas
- **Qué se hizo:** se crearon, **antes del split** (son transformaciones fila a fila):

| Variable | Qué resume | Por qué |
|---|---|---|
| `cantidad_delitos` | Cuántos delitos tiene (0 a 5) | Resume `delito2`–`delito5`; sube de 59 % a 81 % de condenadas |
| `es_federal` | Si la jurisdicción es federal | Resume la jurisdicción (6 %) |
| `es_extranjero` | Si no es argentina | Resume la nacionalidad (93,8 % argentina) |
| `anios_detenido` | Tiempo desde la fecha de detención | Mediana de 2,3 años; resultó muy informativa |

- **Objetivo:** resumir información dispersa y bajar la cantidad de categorías.
- **Pregunta probable:** *¿Por qué antes del split?* → No aprenden nada de los datos; se calculan fila por fila, así que no filtran información de test.

### Paso 10 · Split train y test
- **Qué se hizo:** 70/30 con `stratify` y `random_state=42`. Train 77.567 filas, test 33.244, con 60,8 % de condenadas en ambos.
- **Objetivo:** reservar datos que el modelo nunca vea, para evaluar de forma honesta. `stratify` mantiene la proporción de clases en ambos conjuntos.
- **Dónde:** `02-preprocesamiento` §3. **Clase:** 4 (split y stratify).

### Paso 11 · Imputación (solo con train)
- **Qué se hizo:** mediana para las numéricas (`edad` = 34, `anios_detenido` = 2,28), moda para las binarias y "Sin dato" para las categóricas. Resultado: 0 faltantes en train y test.
- **Por qué mediana:** las variables son asimétricas y la media se desplaza hacia la cola.
- **Por qué no eliminar filas:** sesgaría la muestra. Por ejemplo, entre quienes no tienen ningún delito registrado solo ~31 % están condenadas, y borrarlas empujaría la muestra hacia las condenadas.
- **Dónde:** `02-preprocesamiento` §4. **Clase:** 4 y 5 (faltantes).

### Paso 12 · Tratamiento de outliers
- **Qué se hizo:** IQR sobre `edad` (límite 64,5; 2,23 %) y `anios_detenido` (límite 9,6; 5,50 %). **Se conservan.** No se winsoriza.
- **Por qué:** son valores plausibles. En lugar de tocarlos, el escalado robusto reduce su influencia.
- **Pendiente anotado:** 240 casos (0,31 %) figuran detenidos antes de los 16 años. Quedaron documentados y sin corregir.
- **Dónde:** `02-preprocesamiento` §5. **Clase:** 4 y 5 (outliers).

### Paso 13 · Discretización y codificación
- **Qué se hizo:**

| Tipo de variable | Técnica |
|---|---|
| Edad en tramos | `rango_edad` con cortes por década (18–24 … 65+), codificada como ordinal |
| Con orden natural | **Ordinal**: `nivel_instruccion` (0 a 6), `calificacion_conducta` (0 a 5), `horas_trabajo_remunerado` (0 a 4) |
| Con dos valores en texto | Binaria: `reparticion` (federal = 1), `ultimo_lugar_residencia` (rural = 1) |
| Nominales de pocas categorías | **One-hot** con `min_frequency` 0,5 % (lo infrecuente se agrupa) |
| `delito1` | Top 10 + "Otros" (cubre más del 85 %) |
| `establecimiento` (335 categorías) | **Frequency encoding** y **target encoding** con validación cruzada interna |
| `nacionalidad` | Se elimina; ya está en `es_extranjero` |

- **Resultado:** 165 columnas (9 numéricas u ordinales y 156 binarias). Los encoders se ajustan solo con train.
- **Objetivo:** que el modelo reciba solo números, sin inventar un orden donde no lo hay. Un one-hot de `establecimiento` generaría 335 columnas.
- **Dónde:** `02-preprocesamiento` §6 y §7. **Clase:** 4 (codificación) y 5 (discretización).
- **Pregunta probable:** *¿Por qué target encoding con validación cruzada?* → El target encoding usa el target para calcular el valor de cada categoría. Sin validación cruzada, cada fila vería su propia respuesta (fuga). La validación cruzada y el suavizado lo evitan.

### Paso 14 · Escalado
- **Qué se hizo:** `RobustScaler` para `edad`, `anios_detenido` y las dos columnas de establecimiento; `MinMaxScaler` para ordinales y conteos. Las binarias no se escalan.
- **Objetivo:** que ninguna variable domine por tener otra escala. `RobustScaler` usa mediana e IQR, así que los outliers conservados distorsionan menos que con `StandardScaler`.
- **Dónde:** `02-preprocesamiento` §8. **Clase:** 5 (normalización).
- **Ojo:** en los notebooks de la materia solo aparecen `StandardScaler` y `MinMaxScaler`. Ver la sección 6.

### Paso 15 · Balance de clases
- **Qué se hizo:** se midió el desbalance y se aplicaron dos mecanismos **solo sobre train**: `SMOTE` (crea muestras sintéticas de la clase minoritaria) y `RandomUnderSampler` (descarta muestras de la mayoritaria). Se compararon con un `RandomForest` de referencia.
- **Resultado:** el F1 macro queda entre 0,803 y 0,810 en las cuatro variantes. **Decisión: no remuestrear.**
- **Por qué:** desbalance moderado, y remuestrear tiene costo: el undersampling descarta el 21 % de train, y SMOTE genera valores intermedios (por ejemplo 0,4) en columnas que son 0 o 1. Si se entrena un modelo, la alternativa es `class_weight="balanced"`.
- **Dónde:** `02b-balanceo` §9. **Clase:** 5 (desbalance).

### Paso 16 · Selección de variables
- **Qué se hizo:**
  1. **Relaciones:** Spearman entre numéricas y V de Cramér entre categóricas. Se vio que `edad` y `rango_edad` son casi lo mismo (0,96) y que el bloque geográfico está muy asociado (`establecimiento` con provincia 1,00, jurisdicción 0,91).
  2. **Tres métodos contra el target:** ANOVA (numéricas), chi² (categóricas, ordinales y binarias) e información mutua (todas).
  3. **Criterio en dos pasos:** primero redundancia (V ≥ 0,85 o |ρ| ≥ 0,90: se conserva la de mayor información mutua) y luego relevancia (se descarta si la información mutua es menor a 0,002).
- **Resultado:** 35 a **19 variables** y 165 a **74 columnas**. F1 macro 0,810 a 0,804, con la mitad del tiempo de entrenamiento.
  - Descartadas por redundancia: `provincia`, `ultima_provincia_residencia`, `jurisdiccion`, `es_federal`, `reparticion`, `nivel_instruccion_sin_dato`, `rango_edad`.
  - Descartadas por baja información: `genero`, `es_extranjero`, `fue_lesionado`, `recibio_visitas_ultimo_anio`, `capacitacion_laboral_al_ingresar`, `tentativa_fugas_evasiones`, `ultima_situacion_laboral`, `tentativa_suicidio`, `ultimo_lugar_residencia`.
- **Hallazgo:** casi toda la señal está en `establecimiento` y `anios_detenido`.
- **Dónde:** `03b-seleccion-features` §1, §2 y §4. **Clase:** 6.

### Paso 17 · PCA
- **Qué se hizo:** se estandarizó, se ajustó PCA solo con train y se midió la varianza explicada, las contribuciones por variable y la proyección en PC1–PC2.
- **Resultado:** hacen falta **85 de 165 componentes** para el 90 % de la varianza. Los 5 primeros explican solo el 14,5 %. En el plano PC1–PC2 las clases se superponen. Con 85 componentes el F1 baja a 0,758.
- **Por qué funciona mal acá:** la matriz es casi toda binaria (156 de 165 columnas) y las columnas one-hot de variables distintas están poco correlacionadas. Además, PCA no mira el target: busca varianza, no relación con lo que se predice.
- **Decisión:** se implementa y se evalúa, pero **no se usa**. La selección de variables logra más, y conserva la interpretación.
- **Dónde:** `03b-seleccion-features` §3. **Clase:** 7 (extracción de features).

### Paso 18 · Resultado
La matriz final es la de **74 columnas** (19 variables), con train y test transformados con lo aprendido solo en train. Está definida en `03b` como `X_train_sel` y `X_test_sel`.

---

## 5. Decisiones y alternativas descartadas

| Tema | Se eligió | Se descartó | Por qué |
|---|---|---|---|
| Target | Condenada / procesada | Reincidencia | Más filas, sin faltantes y 2 clases |
| Categorías raras | Excluir (1 %) | Conservarlas | Pocos casos: desbalance extremo y test sin casos |
| Fuga de información | Excluir 21 columnas | Dejarlas | Solo existen si ya se conoce la respuesta |
| Faltantes | Imputar o categoría propia | Eliminar filas | Sesgaría la muestra |
| Estructurales | Resumir o eliminar | Imputar | No son un dato perdido: no aplican |
| Outliers | Conservar | Winsorizar o eliminar | Son valores reales |
| Edad | `edad` continua | `rango_edad` | Casi igual (ρ = 0,96) y con menos información |
| Alta cardinalidad | Frecuencia y target encoding | One-hot (335 columnas) | Demasiadas columnas casi vacías |
| Escalado | Robust + MinMax | Solo `StandardScaler` | Outliers conservados |
| Balance | No remuestrear | SMOTE y undersampling | Desbalance moderado y sin mejora |
| Reducción | Selección de variables | PCA | PCA comprime poco y empeora |

---

## 6. Preguntas difíciles

### Sobre el problema
**¿Para qué sirve predecir si alguien está condenado o procesado?**
No es el objetivo: el trabajo es académico y practica la preparación de datos. No se entrena un modelo final. Además, con estas variables el modelo aprende sobre todo qué establecimiento aloja a quién.

**¿Qué es la entropía de Shannon que mencionan?**
Mide qué tan equilibradas están las clases. Vale 1 si están 50/50. Nuestro 60,8 / 39,2 da 0,966: muy cerca de equilibrado.

### Sobre los datos y el preprocesamiento
**¿Cuál es la diferencia entre `fit` y `transform`?**
`fit` aprende los parámetros de los datos (la mediana, las categorías, la escala). `transform` los aplica. Se hace `fit` solo en train y `transform` en train y test.

**¿Por qué el split va antes de imputar, codificar y escalar?**
Si el `fit` viera test, el modelo "conocería" información de los datos de prueba. La evaluación sería optimista.

**¿Por qué `stratify`?**
Para que train y test tengan la misma proporción de condenadas (60,8 %). Con un split aleatorio simple podría variar.

**¿Por qué no balancearon?**
La razón es 1,55 a 1, desbalance moderado. Probamos SMOTE y undersampling y el F1 no cambia. Remuestrear tiene costos (perder el 21 % de train, o generar valores sin sentido en columnas 0/1).

**¿Qué es SMOTE?**
Crea ejemplos sintéticos de la clase minoritaria interpolando entre vecinos. Solo se aplica a train.

**¿Por qué mediana y no media?**
Porque `edad` y `anios_detenido` son asimétricas. La media se desplaza hacia los valores extremos.

### Sobre la selección y PCA
**¿Para qué sirven ANOVA, chi² e información mutua, y en qué se diferencian?**
- **ANOVA:** compara la media de una variable numérica entre grupos del target. Supone normalidad y varianzas parecidas.
- **Chi²:** mide dependencia entre categóricas y el target. Exige valores no negativos.
- **Información mutua:** cuánta incertidumbre del target se reduce al conocer la variable. Sirve para cualquier tipo y detecta relaciones no lineales.

**¿Se cumplen los supuestos de ANOVA?**
No. `anios_detenido` tiene asimetría de 3,1 y 2,0 por grupo, y el test de Levene rechaza varianzas iguales en casi todas. Por eso ANOVA se toma como orientativo y se complementa con información mutua.

**¿Por qué los p-valores no sirven para decidir?**
Con 77.567 filas casi todo da significativo (p ≈ 0). Se comparan tamaños de efecto: F, chi² e información mutua.

**¿Cómo eligieron los umbrales (0,85; 0,90; 0,002)?**
Son criterios razonables fijados por el grupo, no resultan de una prueba. Se validó el resultado: con esa selección el F1 baja solo 0,006. No se probaron otros umbrales.

**¿Qué mide la V de Cramér y por qué usaron la corregida?**
Mide la fuerza de asociación entre dos categóricas, de 0 a 1. Se corrige por sesgo porque `establecimiento` tiene 335 categorías, y sin corregir tiende a inflarse.

**¿Por qué estandarizar antes de PCA?**
PCA busca varianza. Si una variable tiene escala grande, domina sin ser más importante. En clase 7 se usa `StandardScaler`.

**¿Por qué PCA no mejoró nada?**
Casi toda la matriz es binaria y poco correlacionada, así que la varianza no se concentra: hacen falta 85 componentes para el 90 %. Además PCA no mira el target.

### Puntos débiles que conviene conocer
**1. `RobustScaler` no aparece en los notebooks de la materia** (solo `StandardScaler` y `MinMaxScaler`). Respuesta posible: es una extensión justificada por los outliers conservados, y se comparó contra `StandardScaler` en el notebook.

**2. `establecimiento` concentra casi toda la señal.** La información mutua es 0,16 contra menos de 0,015 para el resto, y `establecimiento_te` se aprende del propio target. Un modelo así aprende qué cárcel aloja a quién, no características de las personas, y no generalizaría a establecimientos nuevos. Conviene decirlo antes de que lo pregunten.

**3. `calificacion_conducta`.** La categoría "Sin calificación" es 60,7 % procesados. Se evaluó si era fuga de información y se conservó porque no es determinista (también hay condenados). Puede actuar como indicador de tiempo detenido.

**4. Una sola partición y una semilla.** Las diferencias pequeñas (como 0,006 de F1) no son concluyentes.

**5. Las asociaciones no son causales**, y el censo es una foto de un momento.

**6. `cantidad_delitos` podría tener una fuga leve:** quienes están condenados podrían haber acumulado causas durante el proceso.

**7. Una inconsistencia entre notebooks:** el `01-eda` descarta `recibio_atencion_medica_ult_anio` y su descripción, mientras que el `02` solo descarta el código y conserva la descripción. No hay una justificación escrita de por qué se excluye del EDA.

---

## 7. Glosario

| Término | Qué es, en simple |
|---|---|
| **Data leakage** | Que una variable contenga información de la respuesta que no existiría en un caso real |
| **Target** | Lo que se quiere predecir: condenada o procesada |
| **MCAR** | Faltante completamente al azar: no depende de nada |
| **MAR** | Faltante que depende de otras variables que sí se observan |
| **MNAR** | Faltante que depende del propio valor que falta |
| **Estructural** | Falta porque el dato no corresponde (por diseño), no por error |
| **IQR** | Rango intercuartílico: Q3 − Q1. Un outlier es lo que cae fuera de Q1 − 1,5·IQR o Q3 + 1,5·IQR |
| **z-score** | Cuántos desvíos estándar está un valor de la media. Se usa |z| > 3 como umbral |
| **Spearman** | Correlación por rangos entre variables numéricas. No exige normalidad |
| **V de Cramér** | Asociación entre dos variables categóricas, de 0 a 1 |
| **ANOVA** | Compara la media de una variable numérica entre grupos |
| **Chi²** | Mide dependencia entre variables categóricas |
| **Información mutua** | Cuánto reduce la incertidumbre del target conocer una variable |
| **Ordinal** | Codificar categorías con orden natural como 0, 1, 2… |
| **One-hot** | Una columna 0/1 por categoría |
| **Frequency encoding** | Reemplazar la categoría por su frecuencia en train |
| **Target encoding** | Reemplazar la categoría por la proporción del target en esa categoría |
| **Discretización** | Convertir una variable continua en tramos (edad en rangos) |
| **StandardScaler** | Resta la media y divide por el desvío estándar |
| **MinMaxScaler** | Lleva los valores al rango 0–1 |
| **RobustScaler** | Resta la mediana y divide por el IQR. Es menos sensible a los outliers |
| **SMOTE** | Genera ejemplos sintéticos de la clase minoritaria |
| **Undersampling** | Descarta ejemplos de la clase mayoritaria |
| **`class_weight`** | Hace que el modelo pese más los errores en la clase minoritaria, sin tocar los datos |
| **F1 macro** | Promedio del F1 de cada clase. Penaliza fallar en una de ellas |
| **Balanced accuracy** | Promedio de la sensibilidad de cada clase |
| **PCA** | Resume muchas variables en pocos componentes que capturan la mayor varianza |
| **Loadings** | Cuánto aporta cada variable original a cada componente |
| **Varianza explicada** | Porcentaje de la variación total que captura un componente |

---

## 8. Qué todavía puede cambiar

- **Los 240 casos** detenidos antes de los 16 años: el texto del `02` dice que, si `anios_detenido` se conserva, esos casos pasan a NaN antes de imputar. Como la selección de `03b` la conserva, quedaría por hacer. Si se corrige, cambian algunos números y hay que reejecutar `02b` y `03b`.
- **`RobustScaler`:** falta confirmar si se vio en clase y decidir si se deja.
- **`02b` y `03b` son copias de trabajo:** falta decidir si se integran a `02` y `03`.
- **La infografía** se regenera sola con `informe/infografia/generar_infografia.py`. Esta guía hay que actualizarla a mano.

---

## 9. Plan de estudio de 4 días

> La entrega (infografía, repo y formulario) vence el 6/12 y el coloquio es el 9/12. Conviene cerrar la entrega antes del día 3.

**Día 1 · El problema y los datos (pasos 0 a 7)**
- Leer los pasos 0 a 7 y la sección 1.
- Abrir `00-caracterizacion`, `00b-seleccion-target` y `01-eda`.
- Materia: `clase_02_intro_EDA`, `clase_03_analisis_faltantes_outliers`, `clase_03_medidas_asociacion`.
- **Meta:** explicar de memoria qué es la fuga de información y cómo se clasificaron los faltantes.

**Día 2 · Preparar los datos (pasos 8 a 14)**
- Leer los pasos 8 a 14 y abrir `02-preprocesamiento`.
- Materia: `clase_04_split_y_stratify`, `clase_04_codificacion`, `clase_04_tratamiento_datos_faltantes`, `clase_04_tratamiento_outliers`, `clase_05_discretizacion`, `clase_05_normalizacion_estandarizacion`.
- **Meta:** explicar por qué el split va primero y por qué cada variable se codificó como se codificó.

**Día 3 · Balance, selección y PCA (pasos 15 a 18)**
- Leer los pasos 15 a 18 y abrir `02b-balanceo` y `03b-seleccion-features`.
- Materia: `clase_05_desbalance`, `clase_06_seleccion_features`, `clase_07_extraccion_features`.
- **Meta:** explicar ANOVA, chi² e información mutua, y los motivos para no usar PCA.

**Día 4 · Simulacro**
- Responder en voz alta las preguntas de la sección 6, sobre todo los puntos débiles.
- Dibujar el mapa de la sección 2 sin mirarlo.
- Releer los números de la sección 3 y la infografía.
- Preparar una respuesta de 2 minutos para "contame el trabajo", a partir de la sección 1.
