# Entregables de la sustentación

| Archivo | Qué es |
|---|---|
| `informe.tex` → `informe.pdf` | Informe en LaTeX con el formato del Taller 3 (portada UNAL, APA 7) |
| `generar_pdf.py` | Compila el informe y, si existen en local, los PDF del guion y la guía de defensa |
| Presentación en Canva | https://www.canva.com/d/KmQ0J7izd1l7fx1 (13 diapositivas, colores UNAL) |

## Regenerar los PDF
Desde la raíz del repositorio:

```powershell
python entregables\generar_pdf.py
```

- El informe se compila desde `informe.tex` con [Tectonic](https://tectonic-typesetting.github.io) (LaTeX). En este equipo está en `~/tools/tectonic/`. También se puede subir `informe.tex`, `figuras/` y las figuras de `reports/figures/` a Overleaf.
- El guion y la guía de defensa son de uso personal: se quedan solo en local y no se versionan (están en `.gitignore`). Si existen, el script los convierte desde Markdown con Edge o, si no está, con `xhtml2pdf` (`pip install markdown xhtml2pdf`); si no existen, los omite.

## Fase 3
La Fase 3 ya está incorporada con las cifras de `notebooks/03_cnn_edad.ipynb`. Sus figuras se extrajeron del notebook y están en `entregables/figuras/` (07: edad real frente a predicha; 08: curva de aprendizaje).
Si se vuelve a entrenar la red (por ejemplo con `PARTES = [0, 1]`), hay que actualizar las cifras en `informe.tex`, en el guion y la guía locales y en la diapositiva 9 de Canva, y regenerar los PDF.
