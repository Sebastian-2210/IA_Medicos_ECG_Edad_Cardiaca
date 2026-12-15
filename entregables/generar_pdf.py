"""Genera los PDF de entregables/.

Uso (desde la raíz del repositorio):
    python entregables/generar_pdf.py

- informe.pdf: se compila desde informe.tex con Tectonic (LaTeX, formato del Taller 3).
  Tectonic se busca en el PATH o en ~/tools/tectonic/tectonic.exe.
- guion.pdf y guia_defensa.pdf: Markdown -> HTML -> PDF (Edge en modo headless o xhtml2pdf).
"""
import shutil
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

CARPETA = Path(__file__).resolve().parent
DOCUMENTOS = ["guion", "guia_defensa"]  # el informe va por LaTeX
EDGE = [
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
]

CSS = """
@page { size: A4; margin: 18mm 17mm 16mm 17mm; }
body { font-family: 'Segoe UI', Calibri, Arial, sans-serif; font-size: 10.3pt; line-height: 1.42;
       color: #1d1d1b; }
h1 { color: #94B43B; font-size: 19pt; margin: 0 0 6px; }
h2 { color: #4A4A49; font-size: 13pt; border-bottom: 2px solid #94B43B; padding-bottom: 2px;
     margin: 16px 0 6px; }
h3 { color: #4A4A49; font-size: 11pt; margin: 12px 0 4px; }
p { margin: 4px 0 7px; text-align: justify; }
a { color: #2d6a8a; }
.portada { border-left: 6px solid #94B43B; padding: 4px 0 4px 12px; margin-bottom: 10px; }
.portada p { text-align: left; margin: 2px 0; font-size: 9.6pt; }
table { border-collapse: collapse; width: 100%; font-size: 9pt; margin: 6px 0 10px; }
th { background: #4A4A49; color: white; padding: 3px 6px; text-align: left; }
td { border-bottom: 1px solid #ddd; padding: 2px 6px; }
tr:nth-child(even) td { background: #f3f6ea; }
.fig { margin: 6px 0 10px; text-align: center; break-inside: avoid; }
.fig img { width: 100%; }
img.chica { width: 55% !important; }
.cap { text-align: center !important; font-size: 8.6pt; color: #555; margin-top: 2px; }
.f3 { background: #fff6cc; border-left: 4px solid #e0b000; padding: 1px 6px; display: inline; }
div.f3 { display: block; padding: 4px 10px; margin: 6px 0; }
.refs p { padding-left: 2em; text-indent: -2em; text-align: left; font-size: 9.2pt; }
ul, ol { margin: 4px 0 8px; }
li { margin-bottom: 2px; }
code { background: #f0f0f0; padding: 0 3px; font-size: 9pt; }
blockquote { border-left: 4px solid #94B43B; margin: 6px 0; padding: 2px 10px; color: #444; }
hr { border: none; border-top: 1px solid #ccc; margin: 10px 0; }
"""

# Ajustes para xhtml2pdf, que no entiende algunos estilos de navegador.
CSS_XHTML2PDF = """
@page { size: a4; margin: 1.7cm; }
body { font-family: Helvetica; font-size: 10pt; }
.fig img { width: 16cm; }
img.chica { width: 9cm; }
span.f3 { background-color: #fff6cc; }
"""


def buscar_edge():
    for ruta in EDGE:
        if ruta.exists():
            return ruta
    return None


def convertir(nombre: str, sin_fase3: bool, edge: Path) -> None:
    md = (CARPETA / f"{nombre}.md").read_text(encoding="utf-8")
    cuerpo = markdown.markdown(md, extensions=["tables", "md_in_html", "sane_lists"])
    # .f3 = partes de la Fase 3; .sinf3 = texto que solo aparece si la Fase 3 no se logra.
    if sin_fase3:
        cuerpo = re.sub(r'<(span|div) class="f3".*?</\1>', "", cuerpo, flags=re.S)
    else:
        cuerpo = re.sub(r'<span class="sinf3">.*?</span>', "", cuerpo, flags=re.S)
    css = CSS
    html = (f"<!DOCTYPE html><html lang='es'><head><meta charset='utf-8'><title>{nombre}</title>"
            f"<style>{css}</style></head><body>{cuerpo}</body></html>")
    ruta_html = CARPETA / f"{nombre}.html"
    ruta_html.write_text(html, encoding="utf-8")
    ruta_pdf = CARPETA / f"{nombre}.pdf"
    if ruta_pdf.exists():
        ruta_pdf.unlink()
    if edge is not None:
        # Perfil temporal propio: si Edge ya está abierto, sin esto le delega el trabajo y no escribe el PDF.
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as perfil:
            subprocess.run([str(edge), "--headless", "--disable-gpu", "--no-pdf-header-footer",
                            f"--user-data-dir={perfil}", f"--print-to-pdf={ruta_pdf}",
                            ruta_html.as_uri()], capture_output=True, timeout=120)
    if not ruta_pdf.exists():
        # Plan B: xhtml2pdf (pip install xhtml2pdf). Soporta menos CSS, pero no necesita navegador.
        from xhtml2pdf import pisa
        html_b = html.replace(CSS, CSS.split("}", 1)[1] + CSS_XHTML2PDF)  # quita el @page original

        def ruta_local(uri, _rel):  # las figuras se piden con ruta relativa a entregables/
            return str((CARPETA / uri).resolve()) if not uri.startswith("http") else uri

        with open(ruta_pdf, "wb") as salida:
            pisa.CreatePDF(html_b, dest=salida, link_callback=ruta_local, encoding="utf-8")
    ruta_html.unlink()  # el HTML es intermedio
    print(f"OK  {ruta_pdf.relative_to(CARPETA.parent)}")


def compilar_informe() -> None:
    tectonic = shutil.which("tectonic") or str(Path.home() / "tools" / "tectonic" / "tectonic.exe")
    if not Path(tectonic).exists() and not shutil.which("tectonic"):
        sys.exit("No encontré Tectonic. Instálalo o sube informe.tex y las figuras a Overleaf.")
    r = subprocess.run([tectonic, "informe.tex"], cwd=CARPETA, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("Error de LaTeX:\n" + r.stderr[-3000:])
    print("OK  entregables\\informe.pdf (LaTeX)")


if __name__ == "__main__":
    compilar_informe()
    edge = buscar_edge()
    sin_fase3 = "--sin-fase3" in sys.argv
    for doc in DOCUMENTOS:
        # El guion y la guía son de uso personal y no están en el repositorio.
        if not (CARPETA / f"{doc}.md").exists():
            print(f"--  {doc}.md no existe; se omite")
            continue
        convertir(doc, sin_fase3, edge)
