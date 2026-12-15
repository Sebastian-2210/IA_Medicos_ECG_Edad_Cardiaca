# Fase 1 — Checklist (semana 1)

## Ingeniería (técnico)
- [x] Crear entorno virtual e instalar `requirements.txt`
- [x] Correr `scripts/descargar_datos.py` (o bajar `exams.csv` a mano)
- [x] Ejecutar `notebooks/01_fase1_exploracion.ipynb` completo
- [x] Revisar el reporte de validación y anotar hallazgos (nulos, duplicados, rangos)
- [x] Guardar las figuras en `reports/figures/`
- [x] Escribir 5-6 líneas de "hallazgos de la fase 1" para el equipo (última celda del notebook)
- [x] Tabla 1 descriptiva por grupo → `data/processed/tabla1_descriptiva.csv`
- [ ] Mover el repositorio git a la carpeta del proyecto (hoy la raíz es `C:\Users\User`) y hacer el primer commit

## Perfil clínico
- [ ] Explicar en una página qué es cada anomalía del dataset: 1dAVb, RBBB, LBBB, SB, AF, ST
- [ ] ¿Cuáles se asocian con envejecimiento cardiaco y mortalidad? (con 1 referencia cada una)
- [ ] Revisar las figuras del EDA: ¿la distribución de edades y la mortalidad tienen sentido clínico?
- [ ] Opinar sobre el umbral de ±8 años para "corazón más viejo"

## Tercer perfil
- [ ] Leer los artículos 1 y 2 de `docs/referencias.md` y resumir cada uno en media página
- [ ] Marco teórico: qué es un reloj biológico y qué es la "brecha de edad"
- [ ] Contexto: telesalud en Brasil (Red de Minas Gerais) y su paralelo en Colombia
- [ ] Verificar las referencias 3, 4 y 5 (DOI, revista, volumen, año)
- [ ] Revisar en Lima et al. (2021) si CODE-15% se usó para entrenar o para probar la red de `nn_predicted_age` (posible fuga de información)

## Reunión de cierre de la fase 1 (30 min)
- [ ] Cada uno presenta sus hallazgos en 5 minutos
- [ ] Decidir: umbral fijo vs terciles; variables de ajuste para el Cox
- [ ] Decidir qué hacer con los extremos: 2 edades ECG negativas, 17 edades ECG < 16, 439 con |brecha corregida| > 40 años, 47 con `timey` = 0
- [ ] Declarar como limitación: casi no hay pacientes > 85 años
