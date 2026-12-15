# Anomalías del ECG en CODE-15 %: qué son y qué significan

> **Borrador para el perfil clínico.** Las definiciones son de fisiología/electrocardiografía básica;
> las cifras de riesgo vienen de las referencias citadas (verificadas en PubMed, dic-2026).
> El perfil clínico debe revisarlo, corregirlo y hacerlo suyo antes de la sustentación.

Las 6 anomalías son las que la red de Ribeiro et al. (2020) aprendió a detectar
(ref. 5 de `docs/referencias.md`). En el dataset cada una es una columna verdadero/falso.

> ⚠️ **Ojo con "ST":** en este dataset **ST = taquicardia sinusal** (*sinus tachycardia*),
> **no** alteraciones del segmento ST. Es fácil confundirlo en la sustentación.

## Resumen

| Código | Nombre | Prevalencia en nuestra base | Brecha corregida media si presente | ¿Mortalidad en la literatura? |
|---|---|---|---|---|
| 1dAVb | Bloqueo AV de primer grado | 1,44 % | +5,5 años | Sí, aumento moderado |
| RBBB | Bloqueo de rama derecha | 2,43 % | +5,6 años | Sí |
| LBBB | Bloqueo de rama izquierda | 1,44 % | +5,4 años | Sí, la más ligada a cardiopatía |
| SB | Bradicardia sinusal | 1,57 % | −0,5 años | En general no (si es asintomática) |
| AF | Fibrilación auricular | 1,50 % | +7,3 años | Sí, clara |
| ST | Taquicardia sinusal | 2,23 % | −0,7 años | Sí, la FC alta se asocia a más mortalidad |

Prevalencias y brechas: `notebooks/01_fase1_exploracion.ipynb`, sección 6 (n = 233.630).

---

## 1. Bloqueo AV de primer grado (1dAVb)
**Qué es:** la conducción del impulso de las aurículas a los ventrículos se enlentece, sin que se
pierda ningún latido. En el ECG se ve como un **intervalo PR > 200 ms**.
**Envejecimiento:** se vuelve más frecuente con la edad, por fibrosis del sistema de conducción.
**Mortalidad:** en Framingham, el bloqueo AV de primer grado se asoció con el doble de riesgo de FA
(HR 2,06), el triple de necesidad de marcapasos (HR 2,89) y **1,4 veces más mortalidad por cualquier
causa (HR 1,44; IC 95 % 1,09–1,91)**, ajustando por otros factores.
**Referencia:** Cheng S, et al. *JAMA* 2009;301(24):2571-7. doi:10.1001/jama.2009.888

## 2. Bloqueo de rama derecha (RBBB)
**Qué es:** la rama derecha del haz de His no conduce y el ventrículo derecho se activa tarde.
En el ECG: **QRS ≥ 120 ms**, patrón rSR' en V1 y S ancha en I y V6.
**Envejecimiento:** su prevalencia aumenta con la edad y es 2 a 3 veces más común en hombres.
**Mortalidad:** en el Copenhagen City Heart Study (18.441 personas), el RBBB se asoció con más
mortalidad por todas las causas (**HR 1,31; IC 95 % 1,11–1,54**) y cardiovascular (HR 1,87),
ajustando por edad. El bloqueo **incompleto** no se asoció con desenlaces adversos.
**Referencia:** Bussink BE, et al. *Eur Heart J* 2013;34(2):138-46. doi:10.1093/eurheartj/ehs291

## 3. Bloqueo de rama izquierda (LBBB)
**Qué es:** la rama izquierda no conduce y el ventrículo izquierdo se activa tarde y de forma
desincronizada. En el ECG: **QRS ≥ 120 ms**, R ancha y mellada en I, aVL, V5 y V6.
**Envejecimiento:** es raro en jóvenes y frecuente con cardiopatía hipertensiva, isquémica o miocardiopatía.
Suele ser marcador de **enfermedad estructural** del corazón.
**Mortalidad:** en la Women's Health Initiative, el LBBB predijo muerte por enfermedad coronaria tanto
en mujeres sin enfermedad cardiovascular previa como en las que la tenían (en estas últimas,
**HR 2,92; IC 95 % 2,08–4,08**).
**Referencia:** Zhang ZM, et al. *Am J Cardiol* 2012;110(10):1489-95. doi:10.1016/j.amjcard.2012.06.060

## 4. Bradicardia sinusal (SB)
**Qué es:** ritmo normal (sinusal) pero lento: **FC < 50–60 lpm** según la definición usada.
Es frecuente en deportistas, durante el sueño o con betabloqueadores.
**Envejecimiento:** puede reflejar disfunción del nodo sinusal en adultos mayores, pero en la
mayoría de las personas es un hallazgo benigno.
**Mortalidad:** en MESA (6.733 adultos), una FC < 50 lpm **no** se asoció con más eventos
cardiovasculares ni con más mortalidad en quienes no tomaban fármacos que bajan la FC
(HR 0,71; IC 95 % 0,41–1,09). Sí se asoció en quienes tomaban esos fármacos (HR 2,42).
**Coherencia con nuestros datos:** la SB **no** eleva la brecha (−0,5 años).
**Referencia:** Dharod A, et al. *JAMA Intern Med* 2016;176(2):219-27. doi:10.1001/jamainternmed.2015.7655

## 5. Fibrilación auricular (AF)
**Qué es:** las aurículas se activan de forma caótica y el ritmo ventricular es irregular. En el ECG
no hay ondas P (hay ondas f) y los intervalos RR son irregularmente irregulares.
Aumenta el riesgo de ACV embólico y de insuficiencia cardiaca.
**Envejecimiento:** es la arritmia sostenida más ligada a la edad; su prevalencia sube mucho
después de los 60–65 años.
**Mortalidad:** en Framingham, tras ajustar por edad, hipertensión, diabetes, infarto, insuficiencia
cardiaca y otras condiciones, la FA se asoció con **1,5 veces (hombres) y 1,9 veces (mujeres) más riesgo
de muerte**. El efecto se vio en un rango amplio de edades.
**Coherencia con nuestros datos:** es la anomalía con mayor brecha (+7,3 años) y la que más se
concentra en el grupo "corazón más viejo" (3,45 % frente a 0,39 %).
**Referencia:** Benjamin EJ, et al. *Circulation* 1998;98(10):946-52. doi:10.1161/01.cir.98.10.946

## 6. Taquicardia sinusal (ST)
**Qué es:** ritmo sinusal rápido, **FC > 100 lpm**. Casi siempre es una respuesta a algo: fiebre,
anemia, dolor, ansiedad, deshidratación, hipertiroidismo, insuficiencia cardiaca o mala condición física.
**Envejecimiento:** no es típica del envejecimiento. Más bien refleja el estado agudo o la condición
física del paciente en el momento del examen.
**Mortalidad:** un metaanálisis de 46 estudios (más de 1,2 millones de personas) encontró que cada
aumento de 10 lpm en la FC en reposo se asocia con un **9 % más de mortalidad por todas las causas
(RR 1,09; IC 95 % 1,07–1,12)**.
**Coherencia con nuestros datos:** la ST no eleva la brecha (−0,7 años). Esto tiene sentido: la red
estima la edad, y la taquicardia no es un rasgo de envejecimiento.
**Referencia:** Zhang D, et al. *CMAJ* 2016;188(3):E53-E63. doi:10.1503/cmaj.150535

---

## ¿Cuáles se asocian con envejecimiento cardiaco?
- **Sí, de forma clara:** AF, 1dAVb, RBBB y LBBB. Son trastornos del ritmo o de la conducción ligados
  a fibrosis y remodelación con la edad. En nuestros datos elevan la brecha entre 5 y 7 años.
- **No:** SB y ST. Son variaciones de la frecuencia que dependen más del estado del paciente (fármacos,
  entrenamiento, enfermedad aguda) que del envejecimiento del tejido. En nuestros datos no mueven la brecha.

**Implicación para el análisis (decisión D2):** como las cuatro primeras se asocian a la vez con la
brecha y con la mortalidad, pueden **confundir** la relación entre brecha y muerte. Por eso entran
como variables de ajuste en el Cox.

## Revisión de plausibilidad de las figuras (para que el perfil clínico confirme)
- **Edad (figura 1):** la distribución es casi plana entre 16 y 85 años. Eso **no** es la pirámide
  poblacional: es el diseño del muestreo (mismo número de exámenes por año de edad; ver D4).
- **Edad real vs. ECG (figura 2):** la red sobreestima la edad en jóvenes y la subestima en ancianos.
  Es la regresión a la media, que se corrige con la brecha corregida (figura 3).
- **Mortalidad (figura 4):** 3,57 % en una mediana de 3,5 años de seguimiento, en población de
  atención primaria. Es similar al 3,7 % que reporta Lima et al. para la misma cohorte. Pero no es la
  mortalidad de la población general, porque la muestra está "aplanada" por edad.

## Sobre el umbral de ±8 años
Ver la decisión D1 en `docs/decisiones_fase1.md`. Desde lo clínico: 8 años equivale aproximadamente
al error típico del modelo, así que solo se llama "corazón más viejo" a quien supera ese margen de error.
