# Plan de trabajo (6 semanas, ajustable)

| Fase | Semana | Qué se hace | Entregable |
|---|---|---|---|
| 1. Datos y exploración | 1 | Descargar `exams.csv`, validar, limpiar, EDA, calcular brecha | Notebook 01 + `base_pacientes.csv` + 4 figuras |
| 2. Supervivencia | 2-3 | Kaplan-Meier por grupo, Cox ajustado (edad, sexo, anomalías ECG) | Notebook 02 + tabla de hazard ratios |
| 3. CNN propia (opcional) | 4-5 | CNN 1D con 1-2 partes de señales, split por paciente, comparar MAE | Notebook 03 + modelo |
| 4. Cierre | 6 | Dashboard Streamlit, documento, ensayo de sustentaciones | App + presentación |

## Roles

| Integrante | Rol principal | Aporte en la sustentación |
|---|---|---|
| Ingeniería de Sistemas | Pipeline de datos, modelos, dashboard | Cómo funciona la IA y cómo se validó |
| Perfil clínico | Interpretación de ECG y resultados, plausibilidad clínica | Qué significa para el paciente y el médico |
| Tercer perfil | Marco teórico, contexto (telesalud LatAm/Colombia), ética, referencias | Por qué importa y qué límites tiene |

## Limitaciones a declarar desde ya

1. **Regresión a la media:** la brecha cruda depende de la edad → usamos `brecha_corregida` y ajustamos por edad.
2. **Posible fuga de información (hipótesis):** `nn_predicted_age` probablemente se entrenó con la cohorte CODE.
3. **Confusión:** no hay diabetes, tabaquismo, etc. → resultados de asociación, no causalidad.
4. **Umbral de ±8 años:** es una decisión nuestra; se comparará con terciles.
5. **Rango de edad:** la base llega prácticamente hasta los 85 años (solo 13 pacientes por encima); los resultados no se extrapolan a mayores de 85.
