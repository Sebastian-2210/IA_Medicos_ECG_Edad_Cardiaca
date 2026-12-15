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
2. **Fuga de información (resuelto):** CODE-15 % fue el conjunto de prueba de la red, no el de
   entrenamiento, así que no hay fuga (ver `docs/decisiones_fase1.md`, D5). Pero nuestro análisis
   **replica** a Lima et al. en los mismos pacientes: no es una validación independiente.
3. **Confusión:** no hay diabetes, tabaquismo, etc. → resultados de asociación, no causalidad.
4. **Umbral de ±8 años:** corresponde al error medio del modelo (~8 años); el análisis principal usa ±8 y la sensibilidad, terciles (D1).
5. **Rango y distribución de edad:** CODE-15 % se muestreó con el mismo número de exámenes por cada año de edad entre 16 y 85. Los resultados no se extrapolan a mayores de 85 años y la mortalidad cruda no es la de la población general (D4).