# ¿Tu corazón es más viejo que tú? — El ECG como reloj biológico

Proyecto final · **IA para Médicos** · Universidad Nacional de Colombia

## Pregunta de investigación

¿La diferencia entre la edad estimada por una red neuronal a partir del ECG y la edad real
("brecha de edad cardiaca") predice mortalidad en población latinoamericana de atención
primaria? ¿Podemos reproducir ese estimador con un modelo propio?

## Dataset

**CODE-15%** — Red de Telesalud de Minas Gerais (Brasil). Licencia CC BY 4.0.
https://zenodo.org/records/4916206

- `exams.csv` (≈35 MB): metadatos, edad real, edad predicha por red neuronal, muerte y seguimiento.
- `exams_part0.zip` … `exams_part17.zip` (≈2.7 GB c/u): señales ECG de 12 derivaciones, 400 Hz.

## Estructura

```
IA_Medicos_ECG_Edad_Cardiaca/
├── README.md               ← este archivo
├── requirements.txt        ← librerías de Python
├── .gitignore              ← evita subir datos pesados a Git
├── data/
│   ├── raw/                ← datos originales (NO se modifican)
│   └── processed/          ← datos limpios generados por el código
├── notebooks/
│   └── 01_fase1_exploracion.ipynb
├── src/
│   └── datos.py            ← carga, validación, limpieza y brecha de edad
├── scripts/
│   └── descargar_datos.py  ← descarga exams.csv desde Zenodo
├── reports/figures/        ← gráficas para la presentación
└── docs/
    ├── plan_trabajo.md     ← fases, roles y entregables
    ├── fase1_tareas.md     ← checklist de la fase 1 por integrante
    └── referencias.md      ← artículos base (Doctor Penguin) y del dataset
```

## Cómo empezar (Windows)

```powershell
cd $HOME\Documents\IA_Medicos_ECG_Edad_Cardiaca
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts\descargar_datos.py          # descarga solo exams.csv (fase 1)
jupyter notebook notebooks\01_fase1_exploracion.ipynb
```

Si la descarga falla, baja `exams.csv` a mano desde Zenodo y guárdalo en `data/raw/`.
