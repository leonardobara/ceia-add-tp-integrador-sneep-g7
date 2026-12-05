# Perfil de la población penitenciaria argentina
### TP integrador · Análisis de Datos · CEIA FIUBA · 5B 2026

Análisis exploratorio y preparación para modelado del **censo 2023 del Sistema Nacional de Estadísticas sobre Ejecución de la Pena (SNEEP)**.

**Integrantes:** Leonardo Barahona · Brayan Torrealba

---

## 📊 Dataset

| | |
|---|---|
| **Fuente** | [datos.jus.gob.ar — SNEEP](https://datos.jus.gob.ar/dataset/sneep) (Ministerio de Justicia de la Nación) |
| **Licencia** | CC BY 4.0 |
| **Censo** | 2023 |
| **Tamaño** | 111.967 filas × 86 columnas |
| **Unidad** | 1 fila = 1 persona privada de libertad |

**Desafíos principales:** pares `_id`/`_descripcion` redundantes, faltantes estructurales (datos de condena y delitos 2–5), códigos de faltante (`edad = 0`), alta cardinalidad (delitos, establecimientos) y fuerte desbalance de género. Ver `docs/diccionario-datos.md`.

> **Por que utilizar sneep 2023:** Se utiliza un único censo (2023) porque los censos anuales registran a las mismas personas en años sucesivos: combinarlos generaría observaciones repetidas no identificables y riesgo de data leakage entre train y test.

---

## 📂 Estructura

```
├── datos/
│   ├── raw/                    # censo original sneep-2023.csv (versionado)
│   └── processed/              # X/y train y test (parquet), salidas de 02
├── docs/
│   ├── diccionario-datos.md
│   ├── decisiones.md           # decisiones y pendientes por etapa
│   └── guia-de-estudio.md
├── informe/
│   ├── diapositivas/           # entregas parciales
│   └── infografia/             # entrega final (HTML, PNG, PDF y script generador)
├── notebooks/
│   ├── 00-caracterizacion.ipynb     # carga, tipos, nulos, cardinalidad
│   ├── 00b-seleccion-target.ipynb   # problema de ML, target y leakage
│   ├── 01-eda.ipynb                 # univariado, bivariado, faltantes, outliers
│   ├── 02-preprocesamiento.ipynb    # limpieza, split, imputación, escalado, codificación, balanceo
│   └── 03-seleccion-features.ipynb  # Spearman, V de Cramér, ANOVA, chi², MI, PCA
├── src/sneep/                  # funciones compartidas (carga de datos, rutas)
└── pyproject.toml / uv.lock
```

---

## ⚙️ Cómo ejecutar

Requiere [uv](https://docs.astral.sh/uv/) y Python 3.11–3.12.

```bash
git clone https://github.com/leonardobara/ceia-add-tp-integrador-sneep-g7.git
cd ceia-add-tp-integrador-sneep-g7
uv sync
```

1. El censo ya está en `datos/raw/sneep-2023.csv`. Si hace falta volver a descargarlo, ver [`datos/README.md`](datos/README.md).
2. Abrir los notebooks en orden (VS Code / Cursor con el kernel `.venv`, o `uv run jupyter lab`).

---

## 🗺️ Avance

- [x] Caracterización inicial del dataset
- [x] EDA: univariado, bivariado, asociación, faltantes y outliers
- [x] Planteo del problema de ML (clasificación binaria: condenado vs. procesado) y split train/test 70/30
- [x] Preprocesamiento: outliers, faltantes, codificación, escalamiento, balanceo
- [x] Selección de features y PCA
- [x] Infografía
- [ ] Pasar a NaN los 240 casos con detención antes de los 16 años y reejecutar `02` y `03`
- [ ] Formulario de entrega

El detalle por ítem de la consigna está en [`CONSIGNA.md`](CONSIGNA.md).

## 📅 Fechas

| Entrega | Fecha |
|---|---|
| Repo + infografía | Domingo 6/12/2026 |
| Coloquio | Miércoles 9/12/2026 |
