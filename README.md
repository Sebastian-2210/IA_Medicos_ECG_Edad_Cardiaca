# ¿Tu corazón es más viejo que tú? — El ECG como reloj biológico

Proyecto final · **IA para Médicos** · Universidad Nacional de Colombia

**Dashboard en línea:** https://ecg-edad-cardiaca.streamlit.app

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
│   ├── 01_fase1_exploracion.ipynb
│   ├── 02_supervivencia.ipynb   ← Kaplan-Meier, Cox y sensibilidad
│   └── 03_cnn_edad.ipynb        ← CNN 1D propia (fase 3, para Google Colab con GPU)
├── src/
│   ├── datos.py            ← carga, validación, limpieza y brecha de edad
│   ├── supervivencia.py    ← Kaplan-Meier, Cox, prueba de Schoenfeld, forest plot
│   └── ecg_cnn.py          ← fase 3: lectura de señales, split por paciente, ResNet 1D, entrenamiento
├── app/
│   ├── dashboard.py        ← dashboard en Streamlit (fase 4)
│   └── resultados.json     ← resultados agregados que lee el dashboard (sin datos de pacientes)
├── scripts/
│   ├── descargar_datos.py  ← descarga exams.csv desde Zenodo
│   └── exportar_dashboard.py ← genera app/resultados.json
├── reports/figures/        ← gráficas para la presentación
└── docs/
    ├── plan_trabajo.md     ← fases, roles y entregables
    ├── fase1_tareas.md     ← checklist de la fase 1 por integrante
    ├── decisiones_fase1.md ← decisiones metodológicas y su justificación
    ├── clinico_anomalias.md← las 6 anomalías del ECG y su relación con mortalidad
    ├── marco_teorico.md    ← resúmenes, relojes biológicos y contexto de telesalud
    └── referencias.md      ← referencias verificadas (PubMed/Zenodo)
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

## Dashboard

Publicado en Streamlit Community Cloud: **https://ecg-edad-cardiaca.streamlit.app**
(se actualiza solo con cada `git push` a `main`; usa `app/requirements.txt`).
Si lleva días sin visitas, se "duerme": al abrirlo hay que pulsar el botón para despertarlo (~30 s).

Para correrlo en local:

```powershell
.venv\Scripts\activate
streamlit run app\dashboard.py               # se abre en http://localhost:8501
```

El dashboard **no necesita los datos**: lee `app/resultados.json`, que ya está en el repositorio.
Si cambian los análisis, se regenera con (requiere haber ejecutado los notebooks 01 y 02):

```powershell
python scripts\exportar_dashboard.py
```

Es una herramienta **educativa, no clínica**: muestra asociaciones observadas en una cohorte brasileña.
