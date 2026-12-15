"""Análisis de supervivencia de la fase 2: Kaplan-Meier y Cox.

Pipeline:
    cargar_base -> preparar_cox -> ajustar_cox -> tabla_hr / grafico_bosque

Conceptos:
- Tiempo: `timey_analisis` (años de seguimiento; los ceros se llevaron a 1 día, decisión D3).
- Evento: `death` (1 = murió durante el seguimiento, 0 = censurado: seguía vivo al final).
- Hazard ratio (HR): cuántas veces mayor es el riesgo instantáneo de morir en un grupo frente al de
  referencia, con las demás variables del modelo fijas. HR 1,5 = 50 % más riesgo; HR 0,8 = 20 % menos.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from lifelines import CoxPHFitter, KaplanMeierFitter
from lifelines.statistics import multivariate_logrank_test

from src.datos import ANOMALIAS, RUTA_PROCESADO

TIEMPO = "timey_analisis"
EVENTO = "death"
ORDEN_GRUPOS = ["corazón más joven", "acorde", "corazón más viejo"]
REFERENCIA = "acorde"
# Escala divergente azul (más joven) / gris neutro (acorde) / rojo (más viejo).
# Validada para daltonismo con el validador de paleta (dic-2026); evita el par rojo-verde.
COLORES = {"corazón más joven": "#2a78d6", "acorde": "#8a8984", "corazón más viejo": "#d64545"}

# Decisión D2: dos niveles de ajuste.
AJUSTE_A = ["age", "is_male"]                 # comparable con Lima et al. (2021)
AJUSTE_B = AJUSTE_A + ANOMALIAS               # + anomalías del ECG (análisis principal)


def cargar_base(ruta: Path = RUTA_PROCESADO) -> pd.DataFrame:
    """Lee la base de la fase 1 y deja los tipos listos para lifelines (números, no booleanos)."""
    base = pd.read_csv(ruta)
    for col in [EVENTO, "is_male", "normal_ecg", "brecha_extrema", *ANOMALIAS]:
        base[col] = base[col].astype(int)
    for col in ["grupo", "grupo_tercil"]:
        base[col] = pd.Categorical(base[col], categories=ORDEN_GRUPOS, ordered=True)
    return base


def resumen_seguimiento(base: pd.DataFrame) -> pd.DataFrame:
    """Pacientes, muertes, persona-años y tasa de mortalidad por 1.000 persona-años, por grupo."""
    g = base.groupby("grupo", observed=True)
    tabla = pd.DataFrame({
        "pacientes": g.size(),
        "muertes": g[EVENTO].sum(),
        "persona_anios": g[TIEMPO].sum().round(0),
    })
    tabla["tasa_x1000_pa"] = (1000 * tabla["muertes"] / tabla["persona_anios"]).round(2)
    return tabla


def kaplan_meier(base: pd.DataFrame, col_grupo: str = "grupo", ax=None, titulo: str = ""):
    """Dibuja una curva de Kaplan-Meier por grupo (con IC 95 %) y devuelve el eje."""
    if ax is None:
        _, ax = plt.subplots(figsize=(7, 5))
    for nombre in ORDEN_GRUPOS:
        sub = base[base[col_grupo] == nombre]
        kmf = KaplanMeierFitter(label=f"{nombre} (n={len(sub):,})")
        kmf.fit(sub[TIEMPO], sub[EVENTO])
        kmf.plot_survival_function(ax=ax, color=COLORES[nombre], ci_show=True)
    ax.set_xlabel("Años desde el ECG")
    ax.set_ylabel("Probabilidad de seguir vivo")
    ax.set_title(titulo)
    return ax


def logrank(base: pd.DataFrame, col_grupo: str = "grupo"):
    """Prueba log-rank: ¿las curvas de supervivencia de los grupos son iguales? (H0: sí)."""
    return multivariate_logrank_test(base[TIEMPO], base[col_grupo], base[EVENTO])


def agregar_grupo_crudo(base: pd.DataFrame, umbral: float = 8.0) -> pd.DataFrame:
    """Grupos con la brecha CRUDA y ±umbral: el método de Lima et al. (2021).

    Solo para comparar con el artículo original; nuestras conclusiones usan la brecha corregida.
    """
    out = base.copy()
    out["grupo_crudo"] = pd.Categorical(
        pd.cut(out["brecha_cruda"], bins=[-np.inf, -umbral, umbral, np.inf], labels=ORDEN_GRUPOS),
        categories=ORDEN_GRUPOS, ordered=True,
    )
    return out


def supuesto_riesgos_proporcionales(cph: CoxPHFitter, datos: pd.DataFrame) -> pd.DataFrame:
    """Prueba de Schoenfeld por variable (H0: el HR es constante en el tiempo).

    Con 233.000 pacientes, cualquier desviación mínima da p < 0,05: hay que mirar también las
    curvas de Kaplan-Meier (¿se cruzan?) y no decidir solo por el p.

    Implementa la prueba de Grambsch-Therneau con transformación 'rank' del tiempo (la misma de
    `lifelines.statistics.proportional_hazard_test`), pero con sumas acumuladas: la versión de
    lifelines no termina en tiempo razonable con este tamaño de muestra.
    """
    from scipy.stats import chi2, rankdata

    covs = list(cph.params_.index)
    t = datos[TIEMPO].to_numpy()
    e = datos[EVENTO].to_numpy().astype(bool)
    X = datos[covs].to_numpy(dtype=float)
    X = X - cph._norm_mean[covs].to_numpy()          # igual que lifelines (centrado)
    w = np.exp(X @ cph.params_.to_numpy())

    # Riesgo en el tiempo t_i = todos con tiempo >= t_i. Ordenamos de mayor a menor tiempo y
    # acumulamos: la suma del conjunto de riesgo es la acumulada hasta el último empate de t_i.
    orden = np.argsort(-t, kind="mergesort")
    t_ord = t[orden]
    s_w = np.cumsum(w[orden])
    s_wx = np.cumsum(w[orden, None] * X[orden], axis=0)
    idx_eventos = np.where(e)[0]
    fin = np.searchsorted(-t_ord, -t[idx_eventos], side="right") - 1
    x_barra = s_wx[fin] / s_w[fin, None]
    r = X[idx_eventos] - x_barra                       # residuos de Schoenfeld (no escalados)

    d = len(idx_eventos)
    V = cph.variance_matrix_.to_numpy()
    escalados = d * r @ V                              # (sin sumar beta: no cambia la prueba)
    g = rankdata(t[idx_eventos])
    g = g - g.mean()
    stat = (g @ escalados) ** 2 / (d * np.diag(V) * (g @ g))
    return pd.DataFrame({"test_statistic": stat, "p": chi2.sf(stat, 1)}, index=covs).round(4)


def preparar_cox(base: pd.DataFrame, exposicion: str = "grupo", ajustes=AJUSTE_B) -> pd.DataFrame:
    """Arma la matriz para el Cox.

    - Si la exposición es un grupo (categórica), crea variables indicadoras (0/1) con 'acorde'
      como referencia: así los HR comparan "más viejo vs acorde" y "más joven vs acorde".
    - Si es `brecha_corregida`, la expresa por cada 5 años para que el HR sea interpretable.
    """
    if isinstance(base[exposicion].dtype, pd.CategoricalDtype):
        X = pd.DataFrame({
            "corazón más joven": (base[exposicion] == "corazón más joven").astype(int),
            "corazón más viejo": (base[exposicion] == "corazón más viejo").astype(int),
        })
    elif exposicion == "brecha_corregida":
        X = pd.DataFrame({"brecha (por 5 años)": base["brecha_corregida"] / 5})
    else:
        raise ValueError(f"Exposición no soportada: {exposicion}")
    X[list(ajustes)] = base[list(ajustes)]
    X[TIEMPO] = base[TIEMPO]
    X[EVENTO] = base[EVENTO]
    return X


def ajustar_cox(datos: pd.DataFrame, estratos=None) -> CoxPHFitter:
    """Ajusta un modelo de Cox de riesgos proporcionales.

    `estratos`: variables que violan el supuesto de riesgos proporcionales. En vez de estimarles
    un HR, el modelo permite que cada estrato tenga su propia curva de riesgo basal.
    """
    cph = CoxPHFitter()
    cph.fit(datos, duration_col=TIEMPO, event_col=EVENTO, strata=estratos)
    return cph


def tabla_hr(modelos: dict, variables=None) -> pd.DataFrame:
    """Une los HR (IC 95 %) y p de varios modelos en una sola tabla larga."""
    filas = []
    for nombre, cph in modelos.items():
        s = cph.summary
        for var in (variables or s.index):
            if var not in s.index:
                continue
            filas.append({
                "modelo": nombre,
                "variable": var,
                "HR": s.loc[var, "exp(coef)"],
                "IC95_inf": s.loc[var, "exp(coef) lower 95%"],
                "IC95_sup": s.loc[var, "exp(coef) upper 95%"],
                "p": s.loc[var, "p"],
                "n": cph._n_examples,
                "eventos": int(cph.event_observed.sum()),
            })
    return pd.DataFrame(filas)


def formatear_hr(tabla: pd.DataFrame) -> pd.Series:
    """'1,79 (1,69–1,90)' para la presentación."""
    def f(r):
        return f"{r.HR:.2f} ({r.IC95_inf:.2f}–{r.IC95_sup:.2f})".replace(".", ",")
    return tabla.apply(f, axis=1)


def grafico_bosque(tabla: pd.DataFrame, titulo: str = "", ax=None):
    """Forest plot: un punto (HR) con su IC 95 % por fila. La línea en 1 = sin efecto."""
    t = tabla.iloc[::-1].reset_index(drop=True)
    if ax is None:
        _, ax = plt.subplots(figsize=(8, 0.45 * len(t) + 1.2))
    etiquetas = t["modelo"] + " · " + t["variable"]
    colores = [COLORES["corazón más viejo"] if "viejo" in v
               else COLORES["corazón más joven"] if "joven" in v else "#4a4a46"
               for v in t["variable"]]
    for i, (fila, color) in enumerate(zip(t.itertuples(), colores)):
        ax.errorbar(fila.HR, i, xerr=[[fila.HR - fila.IC95_inf], [fila.IC95_sup - fila.HR]],
                    fmt="o", color=color, elinewidth=2, capsize=3)
    ax.axvline(1, color="black", lw=1, ls="--")
    ax.set_yticks(np.arange(len(t)))
    ax.set_yticklabels(etiquetas)
    ax.set_xscale("log")
    marcas = [0.6, 0.8, 1.0, 1.25, 1.5, 2.0]
    ax.set_xticks(marcas)
    ax.set_xticklabels([f"{m:g}".replace(".", ",") for m in marcas])
    ax.minorticks_off()
    ax.set_xlabel("Hazard ratio (IC 95 %, escala log)")
    ax.set_title(titulo)
    return ax
