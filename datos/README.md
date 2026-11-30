# Datos

Los datos **no se suben al repo** (pesan y están en `.gitignore`). Para reproducir:

1. Descargar el ZIP *"SNEEP 2002-2024 - por año"* desde
   https://datos.jus.gob.ar/dataset/sneep/archivo/5fd7ce53-c741-4837-9850-d2879fec8a6b
2. Extraer el archivo del censo **2023** y guardarlo como `datos/raw/sneep-2023.csv`.

| Carpeta | Contenido |
|---|---|
| `raw/` | Datos originales. **Nunca se editan.** |
| `processed/` | Datasets generados por `notebooks/02-preprocesamiento.ipynb`. |

**Fuente:** Dirección Nacional de Política Criminal, Ministerio de Justicia de la Nación — Sistema Nacional de Estadísticas sobre Ejecución de la Pena (SNEEP). Licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es).
