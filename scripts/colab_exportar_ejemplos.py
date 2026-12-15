# ======================================================================================
# CELDA PARA GOOGLE COLAB: exporta ECG de ejemplo para el dashboard ("Pruebe el modelo").
#
# Cómo usarla: en Colab, crear una celda nueva, pegar TODO este archivo y ejecutarla.
# Funciona en una sesión nueva: monta Drive, descarga la parte 0 si no está (≈20 min)
# y lee predicciones_prueba.csv, que el notebook 03 dejó en Drive.
# Resultado: ejemplos_ecg.npz en la carpeta de Drive ecg_fase3/partes_0/ (≈2 MB).
#
# Qué elige: un ECG del conjunto de PRUEBA por cada combinación de grupo (más joven /
# acorde / más viejo, según la brecha corregida de NUESTRA red) y franja de edad
# (<40, 40-64, >=65). Hasta 9 ejemplos. No guarda muerte ni seguimiento: un ejemplo no
# debe leerse como pronóstico de una persona.
# ======================================================================================
import os
import sys
from pathlib import Path

import h5py
import numpy as np
import pandas as pd

if "google.colab" in sys.modules:
    from google.colab import drive
    drive.mount("/content/drive")
    CARPETA_EXP = Path("/content/drive/MyDrive/ecg_fase3/partes_0")
    CARPETA_DATOS = Path("/content/datos")
else:  # prueba local: python colab_exportar_ejemplos.py CARPETA_EXP CARPETA_DATOS
    CARPETA_EXP, CARPETA_DATOS = Path(sys.argv[1]), Path(sys.argv[2])

UMBRAL = 8.0
SEMILLA = 42

# 1. Señales de la parte 0 (las mismas con que se evaluó el modelo)
h5 = CARPETA_DATOS / "exams_part0.hdf5"
if not h5.exists():
    CARPETA_DATOS.mkdir(parents=True, exist_ok=True)
    zip_ = CARPETA_DATOS / "exams_part0.zip"
    url = "https://zenodo.org/records/4916206/files/exams_part0.zip?download=1"
    print("Descargando la parte 0 (≈2,7 GB). Cada línea de puntos = 32 MB...")
    os.system(f'wget -c --progress=dot:giga -O {zip_} "{url}"')
    os.system(f"unzip -q -o {zip_} -d {CARPETA_DATOS} && rm {zip_}")

# 2. Predicciones de prueba y recta de corrección de NUESTRA red
prueba = pd.read_csv(CARPETA_EXP / "predicciones_prueba.csv")
pendiente, intercepto = np.polyfit(prueba["age"], prueba["edad_cnn_propia"], 1)
p = prueba.copy()
p["brecha_propia"] = p["edad_cnn_propia"] - (pendiente * p["age"] + intercepto)
p["grupo"] = np.select([p["brecha_propia"] > UMBRAL, p["brecha_propia"] < -UMBRAL],
                       ["corazón más viejo", "corazón más joven"], "acorde")
p = p[(p["grupo"] != "acorde") | (p["brecha_propia"].abs() < 3)]   # "acorde" claro
p["franja"] = pd.cut(p["age"], [0, 40, 65, 200], right=False, labels=["<40", "40-64", ">=65"])
elegidos = (p.groupby(["grupo", "franja"], observed=True)
             .sample(1, random_state=SEMILLA)
             .sort_values(["franja", "grupo"]))

# 3. Leer solo esas señales del HDF5 (buscando por exam_id) y guardar
with h5py.File(h5, "r") as f:
    ids = f["exam_id"][:]
    filas = [int(np.flatnonzero(ids == e)[0]) for e in elegidos["exam_id"]]
    senales = np.stack([f["tracings"][i] for i in filas]).astype(np.float32)

destino = CARPETA_EXP / "ejemplos_ecg.npz"
np.savez_compressed(
    destino,
    tracings=senales,
    exam_id=elegidos["exam_id"].to_numpy(),
    age=elegidos["age"].to_numpy(dtype=np.float32),
    is_male=elegidos["is_male"].astype(bool).to_numpy(),
    nn_predicted_age=elegidos["nn_predicted_age"].to_numpy(dtype=np.float32),
    edad_cnn_colab=elegidos["edad_cnn_propia"].to_numpy(dtype=np.float32),
    recta_propia=np.array([pendiente, intercepto]),
    mae_prueba=np.array([(prueba["edad_cnn_propia"] - prueba["age"]).abs().mean(),
                         (prueba["nn_predicted_age"] - prueba["age"]).abs().mean()]),
    n_prueba=np.array(len(prueba)),
)
print(f"\nGuardado: {destino} ({destino.stat().st_size / 1e6:.1f} MB), {len(elegidos)} ECG")
print(elegidos[["exam_id", "age", "is_male", "edad_cnn_propia", "nn_predicted_age",
                "brecha_propia", "grupo", "franja"]].round(1).to_string(index=False))
