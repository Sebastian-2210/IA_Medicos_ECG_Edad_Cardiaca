"""Descarga exams.csv de CODE-15% (Zenodo) en data/raw/.

Uso:  python scripts/descargar_datos.py
Las señales (exams_partN.zip, ~2.7 GB c/u) NO se descargan aquí: se usan en la fase 3.
"""
from pathlib import Path

import requests

URL = "https://zenodo.org/records/4916206/files/exams.csv?download=1"
DESTINO = Path(__file__).resolve().parents[1] / "data" / "raw" / "exams.csv"


def main() -> None:
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    if DESTINO.exists():
        print(f"Ya existe: {DESTINO}")
        return
    print(f"Descargando {URL} ...")
    with requests.get(URL, stream=True, timeout=60) as r:
        r.raise_for_status()
        with open(DESTINO, "wb") as f:
            for bloque in r.iter_content(chunk_size=1 << 20):
                f.write(bloque)
    print(f"Listo: {DESTINO} ({DESTINO.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
