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

## Fases
1. Exploración y brecha de edad (`notebooks/01_fase1_exploracion.ipynb`, `src/datos.py`)
2. Supervivencia: Kaplan-Meier y Cox con `lifelines`
3. (Opcional) CNN 1D en PyTorch, split por paciente
4. Dashboard en Streamlit y presentación

## Reglas de trabajo
- Responder en español. Explicar decisiones técnicas paso a paso: el estudiante está aprendiendo.
- Python + pandas; lógica reutilizable en `src/`, análisis en `notebooks/`.
- No modificar `data/raw/`. Las salidas van a `data/processed/` y `reports/figures/`.
- Usar `brecha_corregida` (ajustada por edad), no la cruda, para conclusiones.
- Resultados = asociación, no causalidad. No inventar resultados ni cifras.
- Pedir confirmación antes de borrar archivos o descargar las señales pesadas.
- Detalle del plan y roles: `docs/plan_trabajo.md`, `docs/fase1_tareas.md`.
