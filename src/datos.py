"""Carga, validación y limpieza de CODE-15% (exams.csv).

Pipeline de la fase 1:
    cargar_examenes -> validar -> base_por_paciente -> agregar_brecha
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
RUTA_CSV = RAIZ / "data" / "raw" / "exams.csv"
RUTA_PROCESADO = RAIZ / "data" / "processed" / "base_pacientes.csv"

COLUMNAS_ESPERADAS = [
    "exam_id", "age", "is_male", "nn_predicted_age",
    "1dAVb", "RBBB", "LBBB", "SB", "AF", "ST",
    "patient_id", "normal_ecg", "death", "timey", "trace_file",
]
ANOMALIAS = ["1dAVb", "RBBB", "LBBB", "SB", "AF", "ST"]


def _a_booleano(serie: pd.Series) -> pd.Series:
    """Convierte True/False/'True'/'False'/1/0 a booleano, respetando nulos."""
    mapa = {True: True, False: False, "True": True, "False": False,
            "true": True, "false": False, 1: True, 0: False, 1.0: True, 0.0: False}
    return serie.map(mapa).astype("boolean")


def cargar_examenes(ruta: Path = RUTA_CSV) -> pd.DataFrame:
    """Lee exams.csv y normaliza tipos."""
    if not Path(ruta).exists():
        raise FileNotFoundError(
            f"No encuentro {ruta}. Corre primero: python scripts/descargar_datos.py"
        )
    df = pd.read_csv(ruta)
    for col in ["is_male", "normal_ecg", "death", *ANOMALIAS]:
        if col in df.columns:
            df[col] = _a_booleano(df[col])
    return df


def validar(df: pd.DataFrame) -> dict:
    """Chequeos de calidad. Devuelve un reporte; no modifica los datos."""
    faltantes = [c for c in COLUMNAS_ESPERADAS if c not in df.columns]
    reporte = {
        "filas": len(df),
        "pacientes_unicos": df["patient_id"].nunique(),
        "columnas_faltantes": faltantes,
        "exam_id_duplicados": int(df["exam_id"].duplicated().sum()),
        "nulos_por_columna": df.isna().sum().to_dict(),
        "edad_fuera_de_rango(<16 o >110)": int(((df["age"] < 16) | (df["age"] > 110)).sum()),
        "timey_negativo": int((df["timey"] < 0).sum()),
        # timey == 0: el paciente sale del estudio el mismo día del ECG.
        # No es un error, pero hay que declararlo en la fase 2 (supervivencia).
        "timey_cero": int((df["timey"] == 0).sum()),
        "filas_con_seguimiento": int(df[["death", "timey"]].notna().all(axis=1).sum()),
        "pacientes_sin_seguimiento": int(
            df["patient_id"].nunique()
            - df.loc[df[["death", "timey"]].notna().all(axis=1), "patient_id"].nunique()
        ),
        # La edad PREDICHA por la red también puede salir absurda (incluso negativa).
        "edad_ecg_negativa": int((df["nn_predicted_age"] < 0).sum()),
        "edad_ecg_menor_16": int((df["nn_predicted_age"] < 16).sum()),
    }
    return reporte


def resumen_extremos(base: pd.DataFrame, limite: float = 40.0) -> dict:
    """Cuenta pacientes con brecha corregida extrema (|brecha| > limite años).

    No los elimina: excluirlos o no es una decisión del equipo (reunión de cierre).
    Se reportan porque en el Cox pueden tener mucho peso.
    """
    extremos = base["brecha_corregida"].abs() > limite
    return {
        f"brecha_corregida_|>{limite:g}|": int(extremos.sum()),
        "porcentaje": round(100 * extremos.mean(), 3),
        "mortalidad_en_extremos": round(float(base.loc[extremos, "death"].mean()), 4),
    }


def tabla_descriptiva(base: pd.DataFrame) -> pd.DataFrame:
    """'Tabla 1' clásica de un artículo clínico: características por grupo de brecha.

    Variables continuas como media (DE); binarias como %.
    """
    filas = {}
    grupos = [("Total", base)] + [
        (str(g), sub) for g, sub in base.groupby("grupo", observed=True)
    ]
    for nombre, sub in grupos:
        col = {
            "n": f"{len(sub):,}",
            "Edad real, media (DE)": f"{sub['age'].mean():.1f} ({sub['age'].std():.1f})",
            "Edad ECG, media (DE)": f"{sub['nn_predicted_age'].mean():.1f} ({sub['nn_predicted_age'].std():.1f})",
            "Brecha corregida, media (DE)": f"{sub['brecha_corregida'].mean():.1f} ({sub['brecha_corregida'].std():.1f})",
            "Hombres, %": f"{100 * sub['is_male'].astype(float).mean():.1f}",
            "ECG normal, %": f"{100 * sub['normal_ecg'].astype(float).mean():.1f}",
        }
        for a in ANOMALIAS:
            col[f"{a}, %"] = f"{100 * sub[a].astype(float).mean():.2f}"
        col["Seguimiento, mediana (años)"] = f"{sub['timey'].median():.2f}"
        col["Fallecidos, %"] = f"{100 * sub['death'].astype(float).mean():.2f}"
        filas[nombre] = col
    return pd.DataFrame(filas)


EDAD_ECG_MINIMA = 16.0       # Decisión D3: edad ECG < 16 = error de la red (población adulta)
TIEMPO_MINIMO_ANIOS = 1 / 365.25  # Decisión D3: timey = 0 se lleva a 1 día
LIMITE_BRECHA_EXTREMA = 40.0  # Decisión D3: |brecha| > 40 -> análisis de sensibilidad


def base_por_paciente(df: pd.DataFrame) -> pd.DataFrame:
    """Una fila por paciente: el examen que trae death y timey (el primero).

    En CODE-15%, death/timey solo vienen en el primer examen de cada paciente.
    Aplica las exclusiones acordadas (ver docs/decisiones_fase1.md, D3):
    - edad ECG < 16 años (incluye las negativas): errores de la red.
    Agrega `timey_analisis`: timey con los ceros llevados a 1 día (para Cox).
    """
    base = df.dropna(subset=["death", "timey", "age", "nn_predicted_age"]).copy()
    base = base[(base["age"] >= 16) & (base["age"] <= 110) & (base["timey"] >= 0)]
    antes = len(base)
    base = base.drop_duplicates(subset="patient_id", keep="first")
    if len(base) < antes:
        print(f"Aviso: se eliminaron {antes - len(base)} filas de pacientes repetidos.")
    errores_red = base["nn_predicted_age"] < EDAD_ECG_MINIMA
    print(f"Excluidos por edad ECG < {EDAD_ECG_MINIMA:g} (error de la red): {int(errores_red.sum())}")
    base = base[~errores_red].copy()
    base["timey_analisis"] = base["timey"].clip(lower=TIEMPO_MINIMO_ANIOS)
    return base.reset_index(drop=True)


def recta_correccion(base: pd.DataFrame) -> tuple[float, float]:
    """Recta edad_ECG = pendiente * edad + intercepto (mínimos cuadrados).

    La brecha corregida de una persona es su edad ECG menos lo que esta recta predice para su edad.
    El dashboard usa estos dos números para calcular la brecha de un paciente nuevo.
    """
    pendiente, intercepto = np.polyfit(base["age"], base["nn_predicted_age"], 1)
    return float(pendiente), float(intercepto)


def agregar_brecha(base: pd.DataFrame, umbral: float = 8.0) -> pd.DataFrame:
    """Brecha = edad ECG - edad real, versión corregida por edad y grupo.

    - brecha_cruda: diferencia directa.
    - brecha_corregida: residuo de regresar la edad ECG sobre la edad real.
      Corrige el sesgo de regresión a la media (jóvenes salen 'viejos' y viceversa).
    - grupo: más joven / acorde / más viejo según la brecha corregida y el umbral (años).
      Es la definición PRINCIPAL (decisión D1).
    - grupo_tercil: la misma idea con terciles de la brecha corregida.
      Es el análisis de SENSIBILIDAD (decisión D1).
    - brecha_extrema: |brecha corregida| > 40 años; para repetir el Cox sin ellos (D3).
    """
    out = base.copy()
    out["brecha_cruda"] = out["nn_predicted_age"] - out["age"]
    pendiente, intercepto = recta_correccion(out)
    out["brecha_corregida"] = out["nn_predicted_age"] - (pendiente * out["age"] + intercepto)
    etiquetas = ["corazón más joven", "acorde", "corazón más viejo"]
    out["grupo"] = pd.cut(
        out["brecha_corregida"],
        bins=[-np.inf, -umbral, umbral, np.inf],
        labels=etiquetas,
    )
    out["grupo_tercil"] = pd.qcut(out["brecha_corregida"], q=3, labels=etiquetas)
    out["brecha_extrema"] = out["brecha_corregida"].abs() > LIMITE_BRECHA_EXTREMA
    return out


def guardar(base: pd.DataFrame, ruta: Path = RUTA_PROCESADO) -> Path:
    Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    base.to_csv(ruta, index=False)
    return Path(ruta)
