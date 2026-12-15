"""Convierte el modelo de la fase 3 (mejor.pt) a ONNX para el dashboard.

Uso:  python scripts/exportar_modelo_onnx.py RUTA/mejor.pt

¿Por qué ONNX? El dashboard corre en Streamlit Community Cloud (servidor gratuito, sin GPU y con
poca memoria). Instalar PyTorch allá es pesado; ONNX es un formato estándar para modelos ya
entrenados que se ejecuta con `onnxruntime`, mucho más liviano.

Requiere torch, onnx y onnxruntime (solo en el computador que hace la conversión).
Al final comprueba que ONNX y PyTorch dan la misma edad para las mismas señales.
"""
import sys
from pathlib import Path

import numpy as np
import torch

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from src.ecg_cnn import DERIVACIONES, MUESTRAS, ResNet1D  # noqa: E402

DESTINO = RAIZ / "app" / "modelo_edad_ecg.onnx"


def main(ruta_pt: str) -> None:
    modelo = ResNet1D()
    modelo.load_state_dict(torch.load(ruta_pt, map_location="cpu", weights_only=True))
    modelo.eval()

    ejemplo = torch.randn(1, DERIVACIONES, MUESTRAS)
    torch.onnx.export(
        modelo, (ejemplo,), DESTINO, dynamo=False,
        input_names=["ecg"], output_names=["edad"],
        dynamic_axes={"ecg": {0: "lote"}, "edad": {0: "lote"}},
        opset_version=17,
    )

    import onnxruntime as ort
    sesion = ort.InferenceSession(str(DESTINO), providers=["CPUExecutionProvider"])
    x = torch.randn(4, DERIVACIONES, MUESTRAS)
    with torch.no_grad():
        esperado = modelo(x).numpy()
    obtenido = sesion.run(None, {"ecg": x.numpy()})[0]
    diferencia = float(np.max(np.abs(esperado - obtenido)))
    print(f"Guardado: {DESTINO} ({DESTINO.stat().st_size / 1e6:.1f} MB)")
    print(f"Diferencia máxima PyTorch vs ONNX: {diferencia:.2e} años")
    if diferencia > 1e-2:
        raise SystemExit("ONNX y PyTorch no coinciden: revisar la exportación.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
