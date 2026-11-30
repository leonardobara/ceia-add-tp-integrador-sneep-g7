# Diccionario de datos — SNEEP 2023

La fuente no publica un diccionario: lo construimos a partir de los datos.
Unidad de observación: **1 fila = 1 persona privada de libertad** al momento del censo.

| Variable | Tipo | Descripción | Valores / rango | Notas |
|---|---|---|---|---|
| `edad` | Numérica discreta | Edad en años | 0–93 | 0 = sin dato (1.145 casos) |
| `genero_descripcion` | Categórica nominal | Género | Varón, Mujer, Trans Mujer/Travesti, Trans Varón, No Binario | 95,7 % varones |
| `situacion_legal_descripcion` | Categórica nominal | Situación procesal | Condenado/a, Procesado/a, Otra situación, Inimputable | Candidato a target |
| `duracion_condena_anios` | Numérica continua | Años de condena | | Solo condenados |
| `delito1_descripcion` | Categórica nominal | Delito principal | | Alta cardinalidad |
| `nivel_instruccion_descripcion` | Categórica ordinal | Máximo nivel educativo alcanzado | | |
| `es_reincidente_descripcion` | Categórica | Reincidencia | | Solo condenados; candidato a target |
| ... | | | | |

## Convenciones del dataset
- Las variables vienen en pares `X_id` (código) + `X_descripcion` (texto).
- `delito2`…`delito5` vacíos = la persona tiene menos delitos (faltante estructural).
- Columnas de condena vacías = persona sin condena firme (faltante estructural).
