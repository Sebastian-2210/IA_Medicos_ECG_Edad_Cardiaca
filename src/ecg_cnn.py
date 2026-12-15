"""Fase 3: CNN 1D propia que estima la edad a partir del ECG (CODE-15%).

Pipeline:
    indice_examenes -> dividir_por_paciente -> DatasetECG -> ResNet1D -> entrenar -> predecir

Ideas clave (explicadas en notebooks/03_cnn_edad.ipynb):
- Las señales viven en archivos HDF5 de ~4 GB. No se cargan enteros en RAM: DatasetECG
  lee cada ECG del disco solo cuando el entrenamiento lo pide (lectura "perezosa").
- La división entrenamiento/validación/prueba se hace POR PACIENTE. Si un mismo paciente
  tuviera ECG en entrenamiento y en prueba, el modelo podría "reconocerlo" y el error de
  prueba saldría optimista (fuga de información).
- Cada época se guarda un checkpoint para poder retomar si Colab se desconecta.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import h5py
import numpy as np
import pandas as pd
import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset

FRECUENCIA_HZ = 400
MUESTRAS = 4096          # 10,24 s a 400 Hz (los ECG de 10 s vienen rellenados con ceros)
DERIVACIONES = 12
EDAD_MIN, EDAD_MAX = 16, 110  # mismo rango que la fase 1 (src/datos.py)


# --------------------------------------------------------------------------------------
# 1. Índice: qué ECG hay en cada HDF5 y qué edad / paciente les corresponde
# --------------------------------------------------------------------------------------
def indice_examenes(rutas_hdf5: list[str | Path], examenes: pd.DataFrame) -> pd.DataFrame:
    """Une los exam_id guardados en los HDF5 con exams.csv.

    Devuelve una fila por ECG utilizable con: exam_id, patient_id, age, is_male,
    nn_predicted_age, archivo (ruta del HDF5) y fila (posición dentro del HDF5).

    Se descartan las filas de relleno (exam_id = 0) y las edades fuera de [16, 110].
    """
    partes = []
    for ruta in rutas_hdf5:
        with h5py.File(ruta, "r") as f:
            ids = np.asarray(f["exam_id"][:], dtype=np.int64)
        partes.append(pd.DataFrame({"exam_id": ids, "archivo": str(ruta), "fila": np.arange(len(ids))}))
    indice = pd.concat(partes, ignore_index=True)
    indice = indice[indice["exam_id"] != 0]

    columnas = ["exam_id", "patient_id", "age", "is_male", "nn_predicted_age"]
    indice = indice.merge(examenes[columnas], on="exam_id", how="inner")
    indice = indice[indice["age"].between(EDAD_MIN, EDAD_MAX)]
    return indice.reset_index(drop=True)


# --------------------------------------------------------------------------------------
# 2. División por paciente
# --------------------------------------------------------------------------------------
def dividir_por_paciente(
    indice: pd.DataFrame,
    fracciones: tuple[float, float, float] = (0.8, 0.1, 0.1),
    semilla: int = 42,
) -> pd.DataFrame:
    """Agrega la columna `conjunto` (entrenamiento / validacion / prueba).

    Se sortean PACIENTES, no ECG: todos los ECG de un paciente caen en el mismo conjunto.
    """
    if not np.isclose(sum(fracciones), 1.0):
        raise ValueError("Las fracciones deben sumar 1.")
    pacientes = np.sort(indice["patient_id"].unique())
    rng = np.random.default_rng(semilla)
    rng.shuffle(pacientes)
    n_ent = int(round(fracciones[0] * len(pacientes)))
    n_val = int(round(fracciones[1] * len(pacientes)))
    asignacion = {}
    for p in pacientes[:n_ent]:
        asignacion[p] = "entrenamiento"
    for p in pacientes[n_ent:n_ent + n_val]:
        asignacion[p] = "validacion"
    for p in pacientes[n_ent + n_val:]:
        asignacion[p] = "prueba"
    out = indice.copy()
    out["conjunto"] = out["patient_id"].map(asignacion)
    return out


def verificar_sin_fuga(indice: pd.DataFrame) -> None:
    """Lanza un error si algún paciente aparece en más de un conjunto."""
    conjuntos_por_paciente = indice.groupby("patient_id")["conjunto"].nunique()
    repetidos = int((conjuntos_por_paciente > 1).sum())
    if repetidos:
        raise AssertionError(f"{repetidos} pacientes aparecen en más de un conjunto.")


# --------------------------------------------------------------------------------------
# 3. Dataset perezoso de PyTorch
# --------------------------------------------------------------------------------------
class DatasetECG(Dataset):
    """Entrega (señal, edad) leyendo cada ECG del HDF5 solo cuando se pide.

    La señal sale con forma (12, 4096): canales primero, como espera nn.Conv1d.
    El archivo se abre dentro de __getitem__ (y no en __init__) para que cada proceso
    del DataLoader (num_workers > 0) tenga su propio manejador de h5py.
    """

    def __init__(self, indice: pd.DataFrame):
        self.archivos = indice["archivo"].to_numpy()
        self.filas = indice["fila"].to_numpy()
        self.edades = indice["age"].to_numpy(dtype=np.float32)
        self._abiertos: dict[str, h5py.File] = {}

    def __len__(self) -> int:
        return len(self.filas)

    def _archivo(self, ruta: str) -> h5py.File:
        if ruta not in self._abiertos:
            self._abiertos[ruta] = h5py.File(ruta, "r")
        return self._abiertos[ruta]

    def __getitem__(self, i: int):
        senal = self._archivo(self.archivos[i])["tracings"][self.filas[i]]  # (4096, 12)
        x = torch.from_numpy(np.ascontiguousarray(senal.T, dtype=np.float32))
        y = torch.tensor(self.edades[i])
        return x, y

    def __getstate__(self):
        # Los manejadores de h5py no se pueden copiar entre procesos: cada worker abre los suyos.
        estado = self.__dict__.copy()
        estado["_abiertos"] = {}
        return estado


# --------------------------------------------------------------------------------------
# 4. Modelo: ResNet 1D pequeña (inspirada en Ribeiro et al. 2020 / Lima et al. 2021)
# --------------------------------------------------------------------------------------
class BloqueResidual(nn.Module):
    """Dos convoluciones + atajo (skip connection). Reduce la longitud en `reduccion`.

    El atajo deja pasar la entrada casi sin cambios, lo que facilita entrenar redes
    profundas: el bloque solo tiene que aprender la "corrección" sobre la entrada.
    """

    def __init__(self, c_in: int, c_out: int, reduccion: int, k: int = 17, dropout: float = 0.2):
        super().__init__()
        pad = k // 2
        self.conv1 = nn.Conv1d(c_in, c_out, k, padding=pad, bias=False)
        self.bn1 = nn.BatchNorm1d(c_out)
        self.conv2 = nn.Conv1d(c_out, c_out, k, stride=reduccion, padding=pad, bias=False)
        self.bn2 = nn.BatchNorm1d(c_out)
        self.relu = nn.ReLU()
        self.drop = nn.Dropout(dropout)
        self.atajo = nn.Sequential(
            nn.MaxPool1d(reduccion) if reduccion > 1 else nn.Identity(),
            nn.Conv1d(c_in, c_out, 1, bias=False) if c_in != c_out else nn.Identity(),
        )

    def forward(self, x):
        y = self.drop(self.relu(self.bn1(self.conv1(x))))
        y = self.bn2(self.conv2(y))
        return self.drop(self.relu(y + self.atajo(x)))


class ResNet1D(nn.Module):
    """Entrada (lote, 12, 4096) -> edad estimada (lote,).

    Cada bloque divide la longitud entre 4: 4096 -> 1024 -> 256 -> 64 -> 16.
    Lima et al. usaron canales (64, 128, 196, 256, 320); aquí la mitad, para Colab gratis.
    """

    def __init__(self, canales=(32, 64, 96, 128, 160), k: int = 17, dropout: float = 0.2):
        super().__init__()
        self.entrada = nn.Sequential(
            nn.Conv1d(DERIVACIONES, canales[0], k, padding=k // 2, bias=False),
            nn.BatchNorm1d(canales[0]),
            nn.ReLU(),
        )
        bloques = [BloqueResidual(canales[i], canales[i + 1], 4, k, dropout) for i in range(len(canales) - 1)]
        self.bloques = nn.Sequential(*bloques)
        largo_final = MUESTRAS // 4 ** len(bloques)
        self.salida = nn.Linear(canales[-1] * largo_final, 1)

    def forward(self, x):
        x = self.bloques(self.entrada(x))
        return self.salida(x.flatten(1)).squeeze(1)


def contar_parametros(modelo: nn.Module) -> int:
    return sum(p.numel() for p in modelo.parameters() if p.requires_grad)


# --------------------------------------------------------------------------------------
# 5. Entrenamiento con checkpoints
# --------------------------------------------------------------------------------------
def _evaluar(modelo, cargador, dispositivo) -> tuple[float, np.ndarray]:
    modelo.eval()
    predicciones = []
    with torch.no_grad():
        for x, _ in cargador:
            with torch.autocast(device_type=dispositivo.type, enabled=dispositivo.type == "cuda"):
                predicciones.append(modelo(x.to(dispositivo, non_blocking=True)).float().cpu())
    pred = torch.cat(predicciones).numpy()
    mae = float(np.mean(np.abs(pred - cargador.dataset.edades)))
    return mae, pred


def entrenar(
    modelo: nn.Module,
    ds_entrenamiento: DatasetECG,
    ds_validacion: DatasetECG,
    carpeta_checkpoints: str | Path,
    epocas: int = 20,
    tam_lote: int = 64,
    lr: float = 1e-3,
    paciencia: int = 5,
    num_workers: int = 2,
    dispositivo: str | None = None,
    max_lotes_por_epoca: int | None = None,
) -> pd.DataFrame:
    """Entrena con pérdida MSE (como Lima et al.) y reporta el MAE en validación.

    - Guarda `ultimo.pt` cada época y `mejor.pt` cuando mejora el MAE de validación.
    - Si `ultimo.pt` ya existe, RETOMA desde ahí (útil cuando Colab se desconecta).
    - Detención temprana: para si el MAE de validación no mejora en `paciencia` épocas.
    - `max_lotes_por_epoca` sirve para pruebas rápidas; en el entrenamiento real se deja en None.
    Devuelve el historial (una fila por época), que también se guarda en historial.json.
    """
    dispositivo = torch.device(dispositivo or ("cuda" if torch.cuda.is_available() else "cpu"))
    carpeta = Path(carpeta_checkpoints)
    carpeta.mkdir(parents=True, exist_ok=True)
    modelo.to(dispositivo)

    usa_cuda = dispositivo.type == "cuda"
    kw = dict(batch_size=tam_lote, num_workers=num_workers, pin_memory=usa_cuda,
              persistent_workers=num_workers > 0)
    cargador_ent = DataLoader(ds_entrenamiento, shuffle=True, drop_last=True, **kw)
    cargador_val = DataLoader(ds_validacion, shuffle=False, **kw)

    optimizador = torch.optim.Adam(modelo.parameters(), lr=lr)
    programador = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizador, factor=0.1, patience=2)
    escalador = torch.amp.GradScaler(enabled=usa_cuda)
    perdida_fn = nn.MSELoss()

    historial, mejor_mae, epoca_inicial, sin_mejora = [], float("inf"), 0, 0
    ruta_ultimo = carpeta / "ultimo.pt"
    if ruta_ultimo.exists():
        ck = torch.load(ruta_ultimo, map_location=dispositivo, weights_only=False)
        modelo.load_state_dict(ck["modelo"])
        optimizador.load_state_dict(ck["optimizador"])
        programador.load_state_dict(ck["programador"])
        historial, mejor_mae = ck["historial"], ck["mejor_mae"]
        epoca_inicial, sin_mejora = ck["epoca"] + 1, ck["sin_mejora"]
        print(f"Retomando desde la época {epoca_inicial} (mejor MAE val = {mejor_mae:.2f})")
    else:
        # Arrancar la salida en la edad media acelera mucho los primeros pasos.
        with torch.no_grad():
            modelo.salida.bias.fill_(float(ds_entrenamiento.edades.mean()))

    for epoca in range(epoca_inicial, epocas):
        if sin_mejora >= paciencia:
            print("Detención temprana: el MAE de validación dejó de mejorar.")
            break
        inicio = time.time()
        modelo.train()
        suma_perdida, suma_error_abs, n = 0.0, 0.0, 0
        for lote, (x, y) in enumerate(cargador_ent):
            if max_lotes_por_epoca is not None and lote >= max_lotes_por_epoca:
                break
            x, y = x.to(dispositivo, non_blocking=True), y.to(dispositivo, non_blocking=True)
            optimizador.zero_grad(set_to_none=True)
            with torch.autocast(device_type=dispositivo.type, enabled=usa_cuda):
                pred = modelo(x)
                perdida = perdida_fn(pred.float(), y)
            escalador.scale(perdida).backward()
            escalador.step(optimizador)
            escalador.update()
            suma_perdida += perdida.item() * len(y)
            suma_error_abs += (pred.float() - y).abs().sum().item()
            n += len(y)

        mae_val, _ = _evaluar(modelo, cargador_val, dispositivo)
        programador.step(mae_val)
        fila = {
            "epoca": epoca,
            "mse_entrenamiento": suma_perdida / n,
            "mae_entrenamiento": suma_error_abs / n,
            "mae_validacion": mae_val,
            "lr": optimizador.param_groups[0]["lr"],
            "segundos": round(time.time() - inicio, 1),
        }
        historial.append(fila)
        print(f"Época {epoca:2d} | MAE ent {fila['mae_entrenamiento']:.2f} | "
              f"MAE val {mae_val:.2f} | lr {fila['lr']:.0e} | {fila['segundos']:.0f} s")

        if mae_val < mejor_mae:
            mejor_mae, sin_mejora = mae_val, 0
            torch.save(modelo.state_dict(), carpeta / "mejor.pt")
        else:
            sin_mejora += 1
        torch.save({
            "modelo": modelo.state_dict(), "optimizador": optimizador.state_dict(),
            "programador": programador.state_dict(), "historial": historial,
            "mejor_mae": mejor_mae, "epoca": epoca, "sin_mejora": sin_mejora,
        }, ruta_ultimo)
        (carpeta / "historial.json").write_text(json.dumps(historial, indent=2))

    return pd.DataFrame(historial)


def predecir(modelo: nn.Module, ds: DatasetECG, tam_lote: int = 128, num_workers: int = 2,
             dispositivo: str | None = None) -> np.ndarray:
    """Edad estimada por el modelo para cada ECG de `ds`, en el mismo orden."""
    dispositivo = torch.device(dispositivo or ("cuda" if torch.cuda.is_available() else "cpu"))
    modelo.to(dispositivo)
    cargador = DataLoader(ds, batch_size=tam_lote, shuffle=False, num_workers=num_workers)
    _, pred = _evaluar(modelo, cargador, dispositivo)
    return pred


# --------------------------------------------------------------------------------------
# 6. Comparación con la red original (nn_predicted_age)
# --------------------------------------------------------------------------------------
def comparar_con_original(prueba: pd.DataFrame, col_propia: str = "edad_cnn_propia") -> pd.DataFrame:
    """MAE, error medio (sesgo) y correlación con la edad real, para ambas redes,
    sobre EXACTAMENTE los mismos ECG de prueba."""
    filas = {}
    for nombre, col in [("Red propia (fase 3)", col_propia), ("Red original (Lima et al.)", "nn_predicted_age")]:
        error = prueba[col] - prueba["age"]
        filas[nombre] = {
            "n ECG": len(prueba),
            "MAE (años)": round(float(error.abs().mean()), 2),
            "Error medio (años)": round(float(error.mean()), 2),
            "r con edad real": round(float(prueba[col].corr(prueba["age"])), 3),
        }
    return pd.DataFrame(filas).T
