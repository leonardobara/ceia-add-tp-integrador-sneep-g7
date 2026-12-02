"""Funciones compartidas entre notebooks del TP."""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
RUTA_RAW = RAIZ / "datos" / "raw"
RUTA_PROCESSED = RAIZ / "datos" / "processed"
ARCHIVO_CENSO = "sneep-2023.csv"
COLS_LEAKAGE = ['duracion_condena_anios',
                'duracion_condena_meses',
                'duracion_condena_rango',
                'es_reincidente_descripcion',
                'es_reincidente_id',
                'incorporado_reg_semi_libertad_descripcion',
                'incorporado_reg_semi_libertad_id',
                'participa_programa_pre_libertad',
                'participa_programa_prision_discontinua_descripcion',
                'participa_programa_prision_discontinua_id',
                'participa_programa_semi_detencion_descripcion',
                'participa_programa_semi_detencion_id',
                'situacion_legal_id',
                'tiene_periodo_progresividad_descripcion',
                'tiene_periodo_progresividad_id',
                'tipo_condena',
                'tuvo_reduccion_pena_descripcion',
                'tuvo_reduccion_pena_id',
                'tuvo_salidas_transitorias_descripcion',
                'tuvo_salidas_transitorias_id',
                'fecha_condenado']
CLASES_TARGET = ["Condenado/a", "Procesado/a",]
TARGET = "situacion_legal_descripcion"

def cargar_sneep(archivo: str = ARCHIVO_CENSO) -> pd.DataFrame:
    """Carga el censo SNEEP desde datos/raw/ (sin limpiar)."""
    ruta = RUTA_RAW / archivo
    if not ruta.exists():
        raise FileNotFoundError(
            f"No se encontró {ruta}. Descargalo siguiendo datos/README.md"
        )
    return pd.read_csv(ruta, low_memory=False)

def cargar_dataset_modelo(archivo: str = ARCHIVO_CENSO) -> pd.DataFrame:
    """Censo filtrado a Condenado/a vs. Procesado/a, sin columnas con leakage.
    Conserva la columna target (TARGET)."""
    df = cargar_sneep(archivo)
    df = df[df[TARGET].isin(CLASES_TARGET)]
    return df.drop(columns=COLS_LEAKAGE, errors="ignore").copy()