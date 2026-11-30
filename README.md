# Perfil de la población penitenciaria argentina
### TP integrador · Análisis de Datos · CEIA FIUBA · 5B 2026

Análisis exploratorio y preparación para modelado del **censo 2023 del Sistema Nacional de Estadísticas sobre Ejecución de la Pena (SNEEP)**.

**Integrantes:** Leonardo Barahona · Braian Torrealba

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
│   ├── raw/                    # censo original (no versionado)
│   └── processed/              # salidas del preprocesamiento
├── docs/
│   └── diccionario-datos.md
├── informe/
│   ├── diapositivas/           # entregas parciales
│   └── infografia/             # entrega final
├── notebooks/
│   ├── 00-caracterizacion.ipynb     ✅ actividad grupal 2
│   ├── 01-eda.ipynb                 
│   ├── 02-preprocesamiento.ipynb    
│   └── 03-seleccion-features.ipynb  
├── src/sneep/                  # funciones compartidas (carga de datos, rutas)
└── pyproject.toml / uv.lock
```

---

## ⚙️ Cómo ejecutar

Requiere [uv](https://docs.astral.sh/uv/) y Python 3.11–3.12.

```bash
git clone https://github.com/<usuario>/perfil-penitenciario-sneep.git
cd perfil-penitenciario-sneep
uv sync
```

1. Descargar los datos siguiendo [`datos/README.md`](datos/README.md).
2. Abrir los notebooks en orden (VS Code / Cursor con el kernel `.venv`, o `uv run jupyter lab`).

---

## 🗺️ Avance

- [x] Caracterización inicial del dataset
- [ ] EDA: univariado, bivariado, asociación, faltantes y outliers
- [ ] Planteo del problema de ML y split train/test
- [ ] Preprocesamiento: outliers, faltantes, codificación, escalamiento, balanceo
- [ ] Selección de features
- [ ] Infografía

## 📅 Fechas

| Entrega | Fecha |
|---|---|
| Repo + infografía | Domingo 6/12/2026 |
| Coloquio | Miércoles 9/12/2026 |
