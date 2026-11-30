"""Funciones compartidas entre notebooks del TP."""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
RUTA_RAW = RAIZ / "datos" / "raw"
RUTA_PROCESSED = RAIZ / "datos" / "processed"
ARCHIVO_CENSO = "sneep-2023.csv"


def cargar_sneep(archivo: str = ARCHIVO_CENSO) -> pd.DataFrame:
    """Carga el censo SNEEP desde datos/raw/ (sin limpiar)."""
    ruta = RUTA_RAW / archivo
    if not ruta.exists():
        raise FileNotFoundError(
            f"No se encontró {ruta}. Descargalo siguiendo datos/README.md"
        )
    return pd.read_csv(ruta, low_memory=False)
