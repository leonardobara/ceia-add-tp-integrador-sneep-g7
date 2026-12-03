# Decisiones y pendientes del TP

Registro de las decisiones tomadas durante el análisis y de lo que falta aplicar en cada etapa.
Se actualiza a medida que avanza el trabajo.

---

## 🎯 Definiciones generales

| Tema | Decisión | Dónde |
|---|---|---|
| Dataset | Censo SNEEP **2023** (un solo año: los censos anuales repiten personas → riesgo de leakage entre train y test) | README |
| Target | `situacion_legal_descripcion` binaria: **Condenado/a = 1**, **Procesado/a = 0** | `00b-seleccion-target` |
| Filas excluidas | "Otra situación" e "Inimputable" (1.156 filas, aprox. 1 %): baja frecuencia y no corresponden a la misma pregunta | `src/sneep` → `cargar_dataset_modelo()` |
| Leakage | Bloque de condena + `fecha_condenado` + `situacion_legal_id` | `src/sneep` → `COLS_LEAKAGE` |
| Entrenamiento | No se entrena un modelo (la consigna no lo requiere) | — |

---

## 📊 01 · EDA — pendientes

- [x] §5: completar la tipología de faltantes (estructural / MCAR / MAR / MNAR)
- [x] §6: errores detectados (ver tabla abajo) + outliers de `edad`
- [x] §7: conclusiones + decisiones para el preprocesamiento

### Errores e inconsistencias detectados

| Error | Casos | Tratamiento propuesto |
|---|---|---|
| `edad = 0` (código de faltante) | 1.145 | → NaN |
| Edad 16–17 años en establecimientos de adultos | 12 | Revisar; documentar |
| Procesados con `fecha_condenado` (posible condena no firme o causa anterior) | 1.620 | Columna excluida por leakage; documentar |
| Sanción aplicada sin infracción registrada | 1.257 | Inconsistencia entre `tipo_infraccion` y `sancion_aplicada`; se documenta |
| `delito3` cargado sin `delito2` | 3 | Sin impacto en `cantidad_delitos`; documentar |
| Binarias Sí/No con `0 = sin datos` (no lo detecta `isna()`) | según variable | → NaN |

---

## 🧹 02 · Preprocesamiento — por aplicar

### Limpieza y recodificación (antes del split: no requieren ajuste)
- [ ] Binarias Sí/No según el diccionario: `0` → NaN, `2` → 0 (queda 1 = Sí, 0 = No)
- [ ] `edad = 0` → NaN
- [ ] Crear **`cantidad_delitos`** y eliminar `delito2`–`delito5` (faltante estructural con patrón anidado)
- [ ] `delito1`: NaN → "Sin dato" (576 casos, asociados a procesados: no se eliminan para no sesgar la muestra)

### Features nuevos
- [ ] **`es_federal`** a partir de `jurisdiccion` (combina tipo de justicia + provincia)
- [ ] **`es_extranjero`** a partir de `nacionalidad` (93,8 % argentina)
- [ ] **`anios_detenido`** a partir de `fecha_detencion` (ref. 2023-12-31)
- [ ] **Rangos de edad** (discretización)

### Split y transformaciones ajustadas solo con train
- [ ] Split train/test estratificado (`random_state` fijo)
- [ ] Imputación de faltantes MAR
- [ ] Tratamiento de outliers
- [ ] Codificación:
  - Ordinal con orden explícito: `nivel_instruccion`, `calificacion_conducta`
  - Binarias directas: `reparticion`, `ultimo_lugar_residencia`
  - `delito1`: top 10 + "Otros" (cubre más del 85 % de los casos) → one-hot
  - `establecimiento` (335 categorías): frequency encoding o descarte por redundancia con `provincia`
  - Resto de nominales de baja cardinalidad: one-hot
- [ ] Escalado (método robusto a la asimetría de `edad`)
- [ ] Balance: proporción 60/40 (moderada) → justificar si se aplica o no

### Variables sensibles
- `tentativa_suicidio`: se conserva y se reporta solo de forma agregada

---

## 🔎 03 · Selección de features — por aplicar

- [ ] Redundancias con V de Cramér: `provincia` / `establecimiento` / `jurisdiccion` / `ultima_provincia_residencia`
- [ ] Variables casi constantes (moda > 90 %): `genero`, `fue_lesionado`, `participo_alteracion_orden`
- [ ] Relación de `cantidad_delitos` con el target (Spearman / ANOVA)
- [ ] Evaluar **`anios_detenido`**: asociación con el target, riesgo de proxy temporal y decisión de inclusión
- [ ] Selección con chi², ANOVA e información mutua
- [ ] **PCA**: varianza explicada + ventajas y desventajas

---

## ⚠️ Limitaciones a mencionar

- **Leakage leve en `cantidad_delitos`:** los condenados podrían acumular delitos durante el proceso judicial.
- **Proxy temporal:** las variables de la vida en prisión y `anios_detenido` se asocian al target en parte
  por el tiempo transcurrido, no por características de la persona.
- **V de Cramér inflada** en variables de alta cardinalidad (`establecimiento`).
- **Categorías con pocos casos** (identidades trans y no binarias, algunas nacionalidades): no se analizan
  de forma desagregada para evitar conclusiones poco confiables y riesgo de reidentificación.

---

## 📝 Documentación

- [ ] Actualizar en README y diapositiva el desafío "sin diccionario de datos" → citar la fuente del diccionario encontrado
- [ ] Completar `docs/diccionario-datos.md` con la convención 1 = Sí / 2 = No / 0 = Sin datos