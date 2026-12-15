# Fase 1 — Checklist (semana 1)

## Ingeniería (técnico)
- [x] Crear entorno virtual e instalar `requirements.txt`
- [x] Correr `scripts/descargar_datos.py` (o bajar `exams.csv` a mano)
- [x] Ejecutar `notebooks/01_fase1_exploracion.ipynb` completo
- [x] Revisar el reporte de validación y anotar hallazgos (nulos, duplicados, rangos)
- [x] Guardar las figuras en `reports/figures/`
- [x] Escribir 5-6 líneas de "hallazgos de la fase 1" para el equipo (última celda del notebook)
- [x] Tabla 1 descriptiva por grupo → `data/processed/tabla1_descriptiva.csv`
- [x] Repositorio git en la carpeta del proyecto y publicado en GitHub
- [x] Aplicar las decisiones D1–D4 en `src/datos.py` (terciles, exclusiones, `timey_analisis`, `brecha_extrema`)
- [ ] Invitar a los compañeros como colaboradores en GitHub

## Perfil clínico — borrador en `docs/clinico_anomalias.md` (revisar y hacerlo propio)
- [ ] Explicar en una página qué es cada anomalía del dataset: 1dAVb, RBBB, LBBB, SB, AF, ST → *borrador listo*
- [ ] ¿Cuáles se asocian con envejecimiento cardiaco y mortalidad? (con 1 referencia cada una) → *borrador listo*
- [ ] Revisar las figuras del EDA: ¿la distribución de edades y la mortalidad tienen sentido clínico? → *borrador listo*
- [x] Opinar sobre el umbral de ±8 años para "corazón más viejo" → decidido (D1)

## Tercer perfil — borrador en `docs/marco_teorico.md` (revisar y hacerlo propio)
- [ ] Leer los artículos 1 y 2 de `docs/referencias.md` y resumir cada uno en media página → *borrador desde los resúmenes; falta leer los textos completos*
- [ ] Marco teórico: qué es un reloj biológico y qué es la "brecha de edad" → *borrador listo*
- [ ] Contexto: telesalud en Brasil (Red de Minas Gerais) y su paralelo en Colombia → *borrador; falta leer la Res. 1644 de 2026 y buscar redes de tele-ECG en Colombia*
- [x] Verificar las referencias 3, 4 y 5 (DOI, revista, volumen, año)
- [x] Revisar en Lima et al. (2021) si CODE-15% se usó para entrenar la red → no hay fuga; es el conjunto de prueba (D5)

## Reunión de cierre de la fase 1
- [x] Cada uno presenta sus hallazgos
- [x] Decidir: umbral fijo vs terciles; variables de ajuste para el Cox → D1, D2
- [x] Decidir qué hacer con los extremos → D3
- [x] Mayores de 85 años → se conservan y se declara la limitación (D4)
