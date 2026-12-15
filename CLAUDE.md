# Contexto del proyecto para Claude Code

## Qué es
Proyecto final grupal de la materia **IA para Médicos** (Universidad Nacional de Colombia).
Tema: "¿Tu corazón es más viejo que tú?" — la brecha entre la edad estimada por IA a partir
del ECG y la edad real, y si predice mortalidad. Equipo interdisciplinario de 3 personas
(ingeniería de sistemas + perfil clínico + tercer perfil).

## Datos
- CODE-15% (Zenodo 4916206, CC BY 4.0). `data/raw/exams.csv` (~35 MB) para fases 1-2.
- Señales `exams_partN.zip` (~2.7 GB c/u) solo en fase 3; usar 1-2 partes, nunca todo.
- `death` y `timey` solo vienen en el primer examen de cada paciente.
- Columnas: exam_id, age, is_male, nn_predicted_age, 1dAVb, RBBB, LBBB, SB, AF, ST,
  patient_id, normal_ecg, death, timey, trace_file.

## Fases (estado a 15-dic-2026)
1. ✅ Exploración y brecha de edad (`notebooks/01_fase1_exploracion.ipynb`, `src/datos.py`).
   Decisiones metodológicas D1–D6 en `docs/decisiones_fase1.md`.
2. ✅ Supervivencia: Kaplan-Meier y Cox con `lifelines` (`notebooks/02_supervivencia.ipynb`,
   `src/supervivencia.py`). Cox B (principal): "corazón más viejo" HR 1,51 (1,43–1,58).
3. ✅ CNN 1D propia en PyTorch (`notebooks/03_cnn_edad.ipynb`), entrenada en Colab con la parte 0,
   split por paciente. MAE en prueba 9,20 años frente a 8,37 de la red original. El modelo se
   exporta a ONNX (`scripts/exportar_modelo_onnx.py` → `app/modelo_edad_ecg.onnx`) y los ECG de
   ejemplo con `scripts/colab_exportar_ejemplos.py`. Trabajo futuro: entrenar con `PARTES = [0, 1]`.
4. ✅ Dashboard en Streamlit (`app/dashboard.py`, publicado en https://ecg-edad-cardiaca.streamlit.app;
   se actualiza con cada push a `main`). Lee `app/resultados.json`, generado por
   `scripts/exportar_dashboard.py`, y `app/requirements.txt` es el que usa Streamlit Cloud.
   Entregables de la sustentación en `entregables/` (informe LaTeX → PDF, guion, guía de defensa,
   enlace a Canva). Si cambian las cifras, actualizarlas allí y regenerar con `entregables/generar_pdf.py`.

## Reglas de trabajo
- Responder en español. Explicar decisiones técnicas paso a paso: el estudiante está aprendiendo.
- Python + pandas; lógica reutilizable en `src/`, análisis en `notebooks/`.
- No modificar `data/raw/`. Las salidas van a `data/processed/` y `reports/figures/`.
- Usar `brecha_corregida` (ajustada por edad), no la cruda, para conclusiones.
- Resultados = asociación, no causalidad. No inventar resultados ni cifras.
- Pedir confirmación antes de borrar archivos o descargar las señales pesadas.
- Commits con el correo *noreply* de GitHub de quien hace el commit (ya configurado con
  `git config --local`), nunca con un correo personal: el repositorio es público (D6).
- Detalle del plan y roles: `docs/plan_trabajo.md`, `docs/fase1_tareas.md`.
