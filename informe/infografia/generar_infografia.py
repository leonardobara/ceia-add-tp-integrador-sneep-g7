"""Genera la infografía del TP (HTML + PNG + PDF) a partir de los datos reales.

Requisitos:
  - datos/raw/sneep-2023.csv (ver datos/README.md)
  - haber ejecutado notebooks/02b-balanceo.ipynb (genera datos/processed/*.parquet)
  - Microsoft Edge o Google Chrome instalado (para exportar a PNG y PDF)

Uso:  python informe/infografia/generar_infografia.py
"""
import subprocess
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image
from sklearn.decomposition import PCA
from sklearn.feature_selection import mutual_info_classif
from sklearn.preprocessing import StandardScaler

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path.insert(0, str(RAIZ / "src"))
from sneep import RUTA_PROCESSED, cargar_dataset_modelo, cargar_sneep  # noqa: E402

ASSETS = AQUI / "assets"
ASSETS.mkdir(exist_ok=True)

MORADO, AZUL, GRIS, CLARO, TINTA = "#734B67", "#596781", "#959EBB", "#EFEAF0", "#2B2433"

# Métricas obtenidas en los notebooks (RandomForest de referencia, una partición y una semilla)
F1_BALANCE = {"Sin tocar": 0.807, "Pesos de\nclase": 0.810, "SMOTE": 0.808, "Undersampling": 0.803}   # 02b
F1_REDUCCION = {"Todas\n(165 col.)": 0.810, "Selección\n(74 col.)": 0.804,
                "PCA 90 %\n(85 comp.)": 0.758, "PCA\n(10 comp.)": 0.739}                      # 03b


def n(x):
    return f"{x:,.0f}".replace(",", ".")


def pct(x, d=1):
    return f"{x:.{d}f}".replace(".", ",") + " %"


def dec(x, d=3):
    return f"{x:.{d}f}".replace(".", ",")


def estilo():
    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#BBBBBB", "axes.labelcolor": TINTA, "xtick.color": TINTA,
                         "ytick.color": TINTA, "axes.titleweight": "bold", "axes.titlesize": 12})


def guardar(fig, nombre, transparente=False):
    fig.savefig(ASSETS / nombre, dpi=200, bbox_inches="tight", facecolor="none" if transparente else "white", transparent=transparente)
    plt.close(fig)


# ───────────────────────── Datos ─────────────────────────
raw = cargar_sneep()
modelo = cargar_dataset_modelo()
F = {}
F["filas"], F["cols"] = raw.shape
F["modelo"] = len(modelo)
F["excluidas"] = F["filas"] - F["modelo"]
F["leakage"] = raw.shape[1] - modelo.shape[1]
y_all = (modelo["situacion_legal_descripcion"] == "Condenado/a")
F["pct_cond"] = y_all.mean() * 100
edad = modelo["edad"].replace(0, np.nan)
F["edad_med"] = edad.median()
F["edad_cero"] = int((modelo["edad"] == 0).sum())
q1, q3 = edad.quantile([0.25, 0.75])
F["lim"] = q3 + 1.5 * (q3 - q1)
F["pct_out"] = (edad > F["lim"]).sum() / edad.notna().sum() * 100
F["edad_max"] = int(edad.max())
F["pct_var"] = (modelo["genero_descripcion"] == "Varón").mean() * 100
F["pct_ba"] = (modelo["provincia_descripcion"] == "Buenos Aires").mean() * 100

X_train = pd.read_parquet(RUTA_PROCESSED / "X_train.parquet")
X_test = pd.read_parquet(RUTA_PROCESSED / "X_test.parquet")
X_raw = pd.read_parquet(RUTA_PROCESSED / "X_train_raw.parquet")
y_train = pd.read_parquet(RUTA_PROCESSED / "y_train.parquet")["condenado"]
F["train"], F["test"] = len(X_train), len(X_test)
F["razon"] = (y_train == 1).sum() / (y_train == 0).sum()
F["vars_raw"], F["cols_cod"] = X_raw.shape[1], X_train.shape[1]
print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in F.items()})

# Información mutua por variable original (mismo criterio que 03b-seleccion-features)
CONTINUAS = ["edad", "anios_detenido", "establecimiento_freq", "establecimiento_te"]
raw_cols = list(X_raw.columns)
EXTRA = {"establecimiento_freq": "establecimiento_descripcion", "establecimiento_te": "establecimiento_descripcion",
         "horas_trabajo_remunerado": "horas_trabajo_remunerado_descripcion",
         "horas_trabajo_remunerado_sin_dato": "horas_trabajo_remunerado_descripcion"}


def variable_original(col):
    if col in EXTRA:
        return EXTRA[col]
    if col in raw_cols:
        return col
    cands = [r for r in raw_cols if col.startswith(r + "_")]
    return max(cands, key=len)


var_de = pd.Series({c: variable_original(c) for c in X_train.columns})
mi = mutual_info_classif(X_train, y_train, discrete_features=np.array([c not in CONTINUAS for c in X_train.columns]),
                         random_state=42)
mi_var = pd.Series(mi, index=X_train.columns).groupby(var_de).max().sort_values(ascending=False)

# PCA (estandarizado, ajustado solo con train)
Xs = StandardScaler().fit_transform(X_train)
cum = np.cumsum(PCA(random_state=42).fit(Xs).explained_variance_ratio_)
k90 = int(np.searchsorted(cum, 0.90) + 1)
F["k90"] = k90
print("k90 =", k90, "| MI top:", mi_var.head(4).round(4).to_dict())

ETIQUETA = {"establecimiento_descripcion": "Establecimiento", "anios_detenido": "Años detenido/a",
            "provincia_descripcion": "Provincia", "calificacion_conducta_sin_dato": "Conducta: sin dato",
            "ultima_provincia_residencia_descripcion": "Últ. provincia de residencia",
            "jurisdiccion_descripcion": "Jurisdicción", "horas_trabajo_remunerado_descripcion": "Horas de trabajo",
            "edad": "Edad"}

# ───────────────────────── Gráficos ─────────────────────────
estilo()

# 1) Edad
fig, ax = plt.subplots(figsize=(6.4, 3.4))
ax.hist(edad.dropna(), bins=np.arange(16, 96, 2), color=MORADO, edgecolor="white")
ax.axvline(F["edad_med"], color=TINTA, lw=1.5)
ax.axvspan(F["lim"], 95, color=AZUL, alpha=0.18)
ax.text(F["edad_med"] + 1, ax.get_ylim()[1] * 0.92, f"mediana {F['edad_med']:.0f} años", color=TINTA, fontsize=10)
ax.text(F["lim"] + 1, ax.get_ylim()[1] * 0.55, f"> {F['lim']:.0f} años\n({pct(F['pct_out'])})", color=AZUL, fontsize=10)
ax.set(xlabel="Edad (años)", ylabel="Personas")
ax.yaxis.set_major_formatter(lambda v, _: n(v))
guardar(fig, "edad.png")

# 2) Target
fig, ax = plt.subplots(figsize=(3.6, 3.6))
ax.pie([F["pct_cond"], 100 - F["pct_cond"]], colors=[MORADO, GRIS], startangle=90, counterclock=False,
       wedgeprops={"width": 0.38, "edgecolor": "white"})
ax.text(0, 0.06, pct(F["pct_cond"]), ha="center", va="center", fontsize=22, fontweight="bold", color=MORADO)
ax.text(0, -0.2, "condenadas", ha="center", va="center", fontsize=11, color=TINTA)
ax.legend(handles=[plt.matplotlib.patches.Patch(color=MORADO, label=f"Condenadas ({pct(F['pct_cond'])})"),
                   plt.matplotlib.patches.Patch(color=GRIS, label=f"Procesadas ({pct(100 - F['pct_cond'])})")],
          loc="upper center", bbox_to_anchor=(0.5, 0.02), ncol=1, frameon=False, fontsize=11)
guardar(fig, "target.png", transparente=True)

# 3) Faltantes
falt = modelo.isna().mean().mul(100).sort_values(ascending=False).head(5)
CORR = {"Sancion aplicada": "Sanción aplicada"}
nombres = [CORR.get(x, x) for x in (c.replace("_descripcion", "").replace("_", " ").capitalize() for c in falt.index)]
fig, ax = plt.subplots(figsize=(5.2, 2.7))
ax.barh(nombres[::-1], falt.values[::-1], color=MORADO)
for i, v in enumerate(falt.values[::-1]):
    ax.text(v - 1.5, i, pct(v), va="center", ha="right", color="white", fontsize=10, fontweight="bold")
ax.set(xlim=(0, 100), xlabel="% de faltantes")
guardar(fig, "faltantes.png")

# 4) Balance
fig, ax = plt.subplots(figsize=(5.6, 3.2))
barras = ax.bar(list(F1_BALANCE), list(F1_BALANCE.values()), color=[MORADO, MORADO, GRIS, GRIS])
for b, v in zip(barras, F1_BALANCE.values()):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.02, dec(v), ha="center", fontsize=10, fontweight="bold")
ax.set(ylim=(0, 1), ylabel="F1 macro (test)")
ax.tick_params(axis="x", labelsize=9)
guardar(fig, "balance.png")

# 5) Información mutua
top = mi_var.head(8)
fig, ax = plt.subplots(figsize=(5.0, 3.5))
colores = [MORADO if i < 2 else GRIS for i in range(len(top))]
ax.barh([ETIQUETA.get(v, v) for v in top.index][::-1], top.values[::-1], color=colores[::-1])
for i, v in enumerate(top.values[::-1]):
    ax.text(v + 0.003, i, dec(v), va="center", fontsize=10)
ax.set(xlabel="Información mutua con el target", xlim=(0, top.max() * 1.25))
ax.tick_params(labelsize=10.5)
guardar(fig, "mi.png")

# 6) PCA
fig, ax = plt.subplots(figsize=(5.4, 3.3))
ax.plot(range(1, len(cum) + 1), cum * 100, color=MORADO, lw=2.4)
ax.axhline(90, color=GRIS, ls=":", lw=1)
ax.axvline(k90, color=GRIS, ls=":", lw=1)
ax.scatter([k90], [90], color=MORADO, zorder=3)
ax.annotate(f"{k90} componentes\npara el 90 %", (k90, 90), (k90 + 12, 66), fontsize=10, color=TINTA,
            arrowprops={"arrowstyle": "->", "color": TINTA})
ax.set(xlabel="Componentes", ylabel="Varianza acumulada (%)", ylim=(0, 102))
guardar(fig, "pca.png")

# 7) Reducción: comparación
fig, ax = plt.subplots(figsize=(5.4, 3.3))
barras = ax.bar(list(F1_REDUCCION), list(F1_REDUCCION.values()), color=[GRIS, MORADO, AZUL, AZUL])
for b, v in zip(barras, F1_REDUCCION.values()):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.02, dec(v), ha="center", fontsize=10, fontweight="bold")
ax.set(ylim=(0, 1), ylabel="F1 macro (test)")
ax.tick_params(axis="x", labelsize=8.5)
guardar(fig, "reduccion.png")

# ───────────────────────── HTML ─────────────────────────
HTML = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><title>Perfil de la población penitenciaria argentina</title>
<style>
@page { size: 1200px %%ALTO%%px; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { background: #FFFFFF; }
body { width: 1200px; font-family: "Segoe UI", Arial, sans-serif; color: #2B2433; font-size: 16px; line-height: 1.45; }
.hero { background: linear-gradient(135deg, #4A2F43 0%, #734B67 60%, #596781 100%); color: white; padding: 52px 60px 40px; }
.hero h1 { font-size: 46px; line-height: 1.1; letter-spacing: -0.5px; max-width: 900px; }
.hero p { font-size: 20px; margin-top: 14px; max-width: 880px; opacity: 0.95; }
.hero small { display: block; margin-top: 22px; font-size: 14px; opacity: 0.8; }
.kpis { display: flex; gap: 18px; padding: 0 60px; margin-top: -34px; }
.kpi { flex: 1; background: white; border-radius: 14px; padding: 18px 16px; text-align: center; box-shadow: 0 6px 18px rgba(43,36,51,0.16); }
.kpi b { display: block; font-size: 34px; color: #734B67; line-height: 1.1; }
.kpi span { font-size: 14px; color: #596781; }
section { padding: 38px 60px 6px; }
section.alt { background: #F6F3F7; margin-top: 30px; padding-bottom: 34px; }
.num { display: inline-block; width: 38px; height: 38px; line-height: 38px; text-align: center; border-radius: 50%; background: #734B67; color: white; font-weight: 700; margin-right: 12px; }
h2 { font-size: 27px; color: #4A2F43; margin-bottom: 8px; }
.lead { font-size: 17px; color: #3b3344; max-width: 1060px; margin-bottom: 18px; }
.row { display: flex; gap: 34px; align-items: center; }
.row > * { flex: 1; }
.row img { width: 100%; display: block; }
.stat { display: flex; gap: 14px; margin-top: 14px; }
.stat div { flex: 1; background: white; border-left: 5px solid #734B67; padding: 10px 14px; border-radius: 6px; box-shadow: 0 2px 8px rgba(43,36,51,0.10); }
.stat b { display: block; font-size: 26px; color: #734B67; }
.stat span { font-size: 13.5px; color: #596781; }
.cards { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
.card { background: white; border-radius: 14px; padding: 20px 22px; box-shadow: 0 3px 12px rgba(43,36,51,0.12); border-top: 5px solid #734B67; }
.card h3 { font-size: 20px; color: #4A2F43; margin-bottom: 6px; }
.card .big { font-size: 40px; font-weight: 800; color: #734B67; line-height: 1; }
.card img { width: 100%; margin-top: 8px; }
.chips { margin-top: 14px; display: flex; flex-wrap: wrap; gap: 8px; }
.chips span { background: #EFEAF0; color: #4A2F43; border-radius: 20px; padding: 4px 12px; font-size: 13.5px; }
.pipe { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-top: 6px; }
.step { background: white; border-radius: 12px; padding: 16px 16px 14px; box-shadow: 0 3px 10px rgba(43,36,51,0.12); position: relative; }
.step i { font-style: normal; font-weight: 800; color: white; background: #596781; border-radius: 50%; width: 28px; height: 28px; line-height: 28px; text-align: center; display: inline-block; margin-bottom: 6px; }
.step b { display: block; font-size: 17px; color: #4A2F43; }
.step p { font-size: 14.5px; margin-top: 4px; color: #3b3344; }
.callout { margin-top: 16px; padding: 14px 18px; border-radius: 10px; background: #EFEAF0; border-left: 6px solid #734B67; font-size: 16.5px; }
.callout b { color: #4A2F43; }
.two { display: flex; gap: 26px; }
.two > div { flex: 1; }
.two img { width: 100%; }
.cap { font-size: 13.5px; color: #596781; text-align: center; margin-top: 4px; }
ul.concl { list-style: none; }
ul.concl li { background: white; border-radius: 10px; padding: 12px 16px 12px 46px; margin-bottom: 10px; position: relative; box-shadow: 0 2px 8px rgba(43,36,51,0.10); font-size: 16.5px; }
ul.concl li:before { content: "✓"; position: absolute; left: 15px; top: 11px; color: #734B67; font-weight: 800; font-size: 20px; }
ul.concl li.warn:before { content: "!"; color: #B5543C; }
footer { background: #2B2433; color: #D8D2DC; padding: 22px 60px; margin-top: 10px; font-size: 13.5px; line-height: 1.6; }
footer b { color: white; }
</style></head><body>

<div class="hero">
  <h1>Perfil de la población penitenciaria argentina</h1>
  <p>Cómo preparar los datos del censo SNEEP 2023 para predecir si una persona está <b>condenada</b> o <b>procesada</b>.</p>
  <small>TP integrador · Análisis de Datos · CEIA FIUBA 5B 2026 · Leonardo Barahona y Brayan Torrealba</small>
</div>
<div class="kpis">
  <div class="kpi"><b>%%FILAS%%</b><span>personas censadas</span></div>
  <div class="kpi"><b>%%COLS%%</b><span>variables originales</span></div>
  <div class="kpi"><b>%%MODELO%%</b><span>personas en el modelo</span></div>
  <div class="kpi"><b>%%PCT_COND%%</b><span>condenadas</span></div>
</div>

<section>
  <h2><span class="num">1</span>Los datos</h2>
  <p class="lead">Cada fila es una persona privada de libertad. La fuente es el Sistema Nacional de Estadísticas sobre Ejecución de la Pena (SNEEP), con datos abiertos del Ministerio de Justicia.</p>
  <div class="row">
    <div><img src="assets/edad.png" alt="Distribución de edad"><div class="cap">Distribución de la edad. La mitad tiene 34 años o menos.</div></div>
    <div>
      <div class="stat" style="flex-direction:column">
        <div><b>%%PCT_VAR%%</b><span>son varones</span></div>
        <div><b>%%EDAD_MED%% años</b><span>edad mediana</span></div>
        <div><b>%%PCT_BA%%</b><span>está en la provincia de Buenos Aires</span></div>
      </div>
    </div>
  </div>
</section>

<section class="alt">
  <h2><span class="num">2</span>La pregunta</h2>
  <div class="row">
    <div>
      <p class="lead">¿Se puede distinguir a una persona condenada de una procesada usando solo su perfil y su historia, sin conocer la condena?</p>
      <p class="lead">Es un problema de <b>clasificación binaria</b>: <b>condenada</b> es quien ya tiene sentencia y <b>procesada</b> quien está detenida sin condena firme. Se excluyen %%EXCLUIDAS%% personas de dos categorías muy poco frecuentes (inimputables y otra situación).</p>
      <p class="lead" style="font-size:15px;color:#596781">El objetivo del trabajo es académico: practicar el análisis y la preparación de los datos. No se entrena un modelo final.</p>
    </div>
    <div style="max-width:330px"><img src="assets/target.png" alt="Condenadas y procesadas"></div>
  </div>
</section>

<section>
  <h2><span class="num">3</span>Los desafíos de los datos</h2>
  <div class="cards">
    <div class="card"><h3>Fuga de información</h3>
      <div class="big">%%LEAK%%</div>
      <p>columnas describen la condena. Solo existen si ya se conoce la respuesta, así que se excluyen: un modelo que las use haría trampa.</p>
      <div class="chips"><span>duración de la condena</span><span>tipo de condena</span><span>reincidencia</span><span>salidas transitorias</span><span>período de progresividad</span><span>reducción de pena</span><span>fecha de condena</span></div></div>
    <div class="card"><h3>Faltantes por diseño</h3>
      <p>Los delitos 2 a 5 y la sanción aplicada están vacíos porque no corresponden, no por error de carga.</p>
      <img src="assets/faltantes.png" alt="Faltantes"></div>
    <div class="card"><h3>Faltantes disfrazados</h3>
      <div class="big">%%EDAD_CERO%%</div>
      <p>personas figuran con <b>edad = 0</b>, y las preguntas de Sí/No usan 0 para «sin datos». Un conteo de nulos no los detecta: se convirtieron a faltantes.</p></div>
    <div class="card"><h3>Valores extremos reales</h3>
      <div class="big">%%PCT_OUT%%</div>
      <p>tiene más de %%LIM%% años (hasta %%EDAD_MAX%%). Son edades posibles, no errores de carga, por eso se conservan.</p></div>
  </div>
</section>

<section class="alt">
  <h2><span class="num">4</span>Preparación de los datos</h2>
  <p class="lead">Todo se ajusta solo con los datos de entrenamiento y se aplica luego a prueba, para que la evaluación no se contamine.</p>
  <div class="pipe">
    <div class="step"><i>1</i><b>Separar</b><p>70 % entrenamiento (%%TRAIN%%) y 30 % prueba (%%TEST%%), con la misma proporción de condenadas.</p></div>
    <div class="step"><i>2</i><b>Completar faltantes</b><p>Mediana para números, moda para Sí/No y «Sin dato» para categorías.</p></div>
    <div class="step"><i>3</i><b>Codificar</b><p>%%VARS%% variables pasan a %%COLS_COD%% columnas numéricas: ordinales, one-hot y codificación especial para el establecimiento.</p></div>
    <div class="step"><i>4</i><b>Escalar</b><p>Los números quedan en escalas comparables, con un escalado robusto a los valores extremos.</p></div>
  </div>
  <div class="callout"><b>Variables nuevas:</b> cantidad de delitos, años detenido/a, federal o provincial, y extranjero/a. Los años de detención resultaron una de las dos señales más fuertes.</div>
</section>

<section>
  <h2><span class="num">5</span>¿Hace falta balancear las clases?</h2>
  <div class="row">
    <div>
      <p class="lead">Hay %%RAZON%% condenadas por cada procesada. Probamos duplicar a la minoría (SMOTE) y recortar a la mayoría (undersampling) y comparamos con un modelo de referencia.</p>
      <div class="callout"><b>Resultado:</b> el F1 queda entre 0,80 y 0,81 en todos los casos. <b>No se remuestrea.</b> Si se entrena un modelo, alcanza con ponderar las clases.</div>
    </div>
    <div><img src="assets/balance.png" alt="F1 según balanceo"><div class="cap">F1 macro en prueba, según cómo se trate el desbalance.</div></div>
  </div>
</section>

<section class="alt">
  <h2><span class="num">6</span>¿Qué variables importan?</h2>
  <div class="row">
    <div><img src="assets/mi.png" alt="Información mutua"><div class="cap">Información mutua de cada variable con el target.</div></div>
    <div>
      <p class="lead">Se compararon ANOVA, chi² e información mutua, y se descartaron las variables redundantes o con poca información.</p>
      <div class="stat" style="flex-direction:column">
        <div><b>35 → 19</b><span>variables</span></div>
        <div><b>165 → 74</b><span>columnas, con solo −0,006 de F1</span></div>
      </div>
    </div>
  </div>
  <div class="callout"><b>Casi toda la señal está en dos variables:</b> el establecimiento y los años de detención. Provincia y jurisdicción casi no suman información extra: cada establecimiento pertenece a una sola provincia y jurisdicción.</div>
</section>

<section>
  <h2><span class="num">7</span>¿Sirve reducir con PCA?</h2>
  <div class="two">
    <div><img src="assets/pca.png" alt="Varianza acumulada"><div class="cap">Varianza acumulada según la cantidad de componentes.</div></div>
    <div><img src="assets/reduccion.png" alt="Comparación"><div class="cap">Desempeño con cada alternativa de reducción.</div></div>
  </div>
  <div class="callout"><b>No en este caso.</b> Hacen falta %%K90%% de %%COLS_COD%% componentes para explicar el 90 % de la varianza, los componentes mezclan variables y cuestan interpretación, y el F1 baja de 0,81 a 0,76. La selección de variables logra más con menos.</div>
</section>

<section class="alt">
  <h2><span class="num">8</span>Conclusiones y advertencias</h2>
  <ul class="concl">
    <li>Elegir bien las variables conserva la calidad con menos de la mitad de las columnas; el PCA no.</li>
    <li>Excluir la fuga de información es lo que da sentido al problema: sin eso, el modelo ya conocería la respuesta.</li>
    <li class="warn">El modelo se apoya sobre todo en <b>qué establecimiento</b> aloja a cada persona. Aprendería cómo se registran y tramitan las causas en cada lugar, no características de las personas, y no serviría para establecimientos nuevos.</li>
    <li class="warn">Las comparaciones usan una sola partición y una sola semilla: las diferencias pequeñas no son concluyentes.</li>
  </ul>
</section>

<footer>
  <b>Fuente:</b> SNEEP 2023, Dirección Nacional de Política Criminal, Ministerio de Justicia de la Nación (datos.jus.gob.ar/dataset/sneep). Licencia CC BY 4.0.<br>
  <b>Código:</b> github.com/leonardobara/ceia-add-tp-integrador-sneep-g7
</footer>
</body></html>
"""

REEMPLAZOS = {
    "%%FILAS%%": n(F["filas"]), "%%COLS%%": str(F["cols"]), "%%MODELO%%": n(F["modelo"]), "%%PCT_COND%%": pct(F["pct_cond"]),
    "%%PCT_VAR%%": pct(F["pct_var"]), "%%EDAD_MED%%": f"{F['edad_med']:.0f}", "%%PCT_BA%%": pct(F["pct_ba"]),
    "%%EXCLUIDAS%%": n(F["excluidas"]), "%%LEAK%%": str(F["leakage"]), "%%EDAD_CERO%%": n(F["edad_cero"]),
    "%%PCT_OUT%%": pct(F["pct_out"]), "%%LIM%%": f"{F['lim']:.0f}", "%%EDAD_MAX%%": str(F["edad_max"]),
    "%%TRAIN%%": n(F["train"]), "%%TEST%%": n(F["test"]), "%%VARS%%": str(F["vars_raw"]), "%%COLS_COD%%": str(F["cols_cod"]),
    "%%RAZON%%": dec(F["razon"], 2), "%%K90%%": str(F["k90"]),
}


def construir_html(alto):
    html = HTML.replace("%%ALTO%%", str(alto))
    for k, v in REEMPLAZOS.items():
        html = html.replace(k, v)
    assert "%%" not in html.replace("%%ALTO%%", ""), "Quedaron marcadores sin reemplazar"
    return html


def navegador():
    for p in [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe"]:
        if Path(p).exists():
            return p
    raise SystemExit("No se encontró Edge ni Chrome para exportar.")


def exportar():
    exe, html_path = navegador(), AQUI / "infografia.html"
    png, pdf = AQUI / "infografia.png", AQUI / "infografia.pdf"
    html_path.write_text(construir_html(6000), encoding="utf-8")
    comun = [exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1", "--no-pdf-header-footer"]
    subprocess.run(comun + ["--window-size=1200,6000", f"--screenshot={png}", html_path.as_uri()], check=True,
                   capture_output=True, timeout=180)
    arr = np.array(Image.open(png).convert("RGB"))
    filas = np.where((arr != 255).any(axis=(1, 2)))[0]
    alto = int(filas.max()) + 1
    assert alto < 5990, "El contenido supera la ventana de captura"
    Image.open(png).crop((0, 0, 1200, alto)).save(png)
    html_path.write_text(construir_html(alto + 8), encoding="utf-8")   # margen para evitar una segunda página vacía en el PDF
    try:
        pdf.unlink(missing_ok=True)   # Edge no avisa si no puede sobrescribir un PDF abierto en otro programa
    except PermissionError:
        raise SystemExit(f"No se puede reemplazar {pdf.name}: está abierto en otro programa. Cerralo y volvé a ejecutar.")
    subprocess.run(comun + [f"--print-to-pdf={pdf}", html_path.as_uri()], check=True, capture_output=True, timeout=180)
    assert pdf.exists() and pdf.stat().st_size > 0, "No se generó el PDF"
    print(f"Infografía generada: {png.name} (1200 x {alto} px), {pdf.name}, infografia.html")


exportar()
