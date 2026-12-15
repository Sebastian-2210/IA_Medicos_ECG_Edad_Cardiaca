# Marco teórico y contexto

> **Borrador para el tercer perfil.** Las cifras vienen de los resúmenes en PubMed o del texto
> completo (indicado en cada caso), verificados en dic-2026. El tercer perfil debe revisarlo,
> reescribirlo con su voz y leer los artículos completos antes de la sustentación.

---

## 1. Resúmenes de los artículos base

### 1.1 MULTI Consortium (2026). *Sleep chart of biological ageing clocks in middle and late life.* Nature.
*Fuente: resumen en PubMed (PMID 42129562).*

**Pregunta:** ¿cómo se relaciona la duración del sueño con la "edad biológica" de distintos órganos?

**Qué hicieron:** usaron datos del UK Biobank (personas de 37 a 84 años) y **23 relojes de
envejecimiento biológico**, construidos a partir de imágenes (resonancia, entre otras), proteómica y
metabolómica del plasma. Cada reloj estima la edad de un órgano o sistema; la diferencia con la edad
real es la **brecha de edad biológica** (*biological age gap*).

**Qué encontraron:**
- Una **relación en forma de U** entre horas de sueño y brecha de edad en nueve sistemas del cuerpo y
  tres tecnologías ómicas. Las brechas más bajas se ven con **6,4 a 7,8 horas** de sueño, según el
  órgano y el sexo.
- Dormir **menos de 6 h o más de 8 h** se asoció con más riesgo de enfermedades sistémicas (por ejemplo
  depresión y diabetes) y de **mortalidad por cualquier causa**.
- La aleatorización mendeliana no dio evidencia fuerte de que la enfermedad cause el mal sueño, pero
  los autores reconocen que no pueden descartar del todo la causalidad inversa.

**Por qué nos sirve:** es el respaldo conceptual de nuestro proyecto. Muestra que la **brecha de edad
por órgano** es una medida reconocida, que se asocia con mortalidad y que se estudia en revistas de
primer nivel. Nuestro "reloj" es el del corazón, medido con el ECG.

**Cuidado:** el artículo tiene una corrección de los autores (*Nature* 2026;656:E39) y una de la
editorial (*Nature* 2026;658:E12). Hay que revisar qué cambiaron antes de citar cifras concretas.

### 1.2 Simonetto DA, et al. (2026). *Detection of undiagnosed liver cirrhosis via AI-enabled electrocardiogram.* Nature Medicine 32(1):160-167.
*Fuente: resumen en PubMed (PMID 41408416).*

**Pregunta:** ¿un modelo de IA aplicado a un ECG de rutina ayuda a detectar enfermedad hepática
crónica avanzada que nadie había diagnosticado, en atención primaria?

**Diseño:** **ensayo clínico pragmático aleatorizado por conglomerados**. Se asignaron 98 equipos de
atención primaria de la Clínica Mayo a dos grupos: uno recibía el resultado del modelo de IA sobre el
ECG (123 clínicos) y el otro trabajaba como siempre (122 clínicos). Participaron 15.596 adultos con un
ECG de rutina.

**Resultados:**
- Más diagnósticos nuevos de enfermedad hepática avanzada en el grupo con IA: **1,0 % frente a 0,5 %**
  (OR 2,09; IC 95 % 1,22–3,55).
- Entre los pacientes con resultado positivo del modelo: **4,4 % frente a 1,1 %** (OR 4,37).
- El rendimiento fue menor de lo esperado, probablemente porque los médicos no siempre siguieron
  las alertas de la IA.

**Por qué nos sirve:**
1. Demuestra que el **ECG, un examen barato y disponible en atención primaria, contiene información
   que va más allá del corazón** y que la IA la puede extraer. Es el mismo principio de la "edad
   cardiaca".
2. Es un **ensayo clínico**, el nivel de evidencia que a nuestro proyecto le falta (el nuestro es
   observacional). Sirve para mostrar el camino: de la asociación a la utilidad demostrada.
3. Muestra un obstáculo real: aunque la IA funcione, su impacto depende de que los médicos actúen
   según sus resultados.

**Conflicto de interés declarado:** el modelo está licenciado a una empresa (Anumana) y varios
autores podrían beneficiarse de su comercialización. Es bueno mencionarlo en la discusión de ética.

---

## 2. Marco teórico: relojes biológicos y brecha de edad

### 2.1 Edad cronológica y edad biológica
- La **edad cronológica** es el tiempo vivido. La **edad biológica** es qué tan "gastado" está el
  organismo o un órgano. Dos personas de 50 años pueden envejecer a ritmos distintos.
- Un **reloj biológico** es un modelo que estima la edad a partir de medidas del cuerpo. Se entrena
  para predecir la edad cronológica, y lo interesante es **en qué se equivoca**.
- La **brecha de edad** (*age gap*) es edad estimada − edad real. Si es positiva, el órgano "aparenta"
  más edad de la que tiene; la hipótesis es que eso indica envejecimiento acelerado y más riesgo.

### 2.2 Antecedentes clave
1. **Reloj epigenético (Horvath, 2013):** el reloj biológico clásico. Estima la edad a partir de la
   metilación del ADN en muchos tejidos. *Genome Biol* 2013;14(10):R115. doi:10.1186/gb-2013-14-10-r115
2. **El ECG como reloj (Attia et al., 2019):** una red neuronal entrenada con unos 275.000 ECGs de la
   Clínica Mayo estimó la edad con un error medio de 6,9 años. Las personas con edad ECG más de 7 años
   superior a la real tenían más frecuentemente baja fracción de eyección, hipertensión y enfermedad
   coronaria. *Circ Arrhythm Electrophysiol* 2019;12(9):e007284. doi:10.1161/CIRCEP.119.007284
3. **Edad ECG y mortalidad en Brasil (Lima et al., 2021):** el trabajo que replicamos. La red se
   desarrolló con más de 1,5 millones de pacientes de Minas Gerais. En la cohorte de prueba
   CODE-15 %, una edad ECG > 8 años mayor que la real se asoció con más mortalidad (HR 1,79;
   IC 95 % 1,69–1,90) y > 8 años menor con menos mortalidad (HR 0,78), ajustando por edad y sexo.
   Se validó en dos cohortes externas (ELSA-Brasil y SaMi-Trop). *Nat Commun* 2021;12:5117
   (texto completo leído en PMC8387361).

### 2.3 Un problema metodológico: la regresión a la media
Todo reloj biológico tiende a sobreestimar la edad de los jóvenes y a subestimar la de los ancianos,
porque sus predicciones se "encogen" hacia la edad promedio. Si no se corrige, la brecha refleja en
parte la edad y no el envejecimiento. Por eso usamos la **brecha corregida**: el residuo de regresar
la edad ECG sobre la edad real (ver `docs/decisiones_fase1.md`, D1).

---

## 3. Contexto: telesalud en Brasil y en Colombia

### 3.1 La Red de Telesalud de Minas Gerais (Brasil): de dónde vienen los datos
*Fuente: Alkmim MB, et al. Bull World Health Organ 2012;90:373-378 (resumen en PubMed) y Lima et al. 2021.*
- La creó en **2005** el gobierno del estado de Minas Gerais. Conecta hospitales universitarios con
  los servicios de salud de municipios remotos. Su servicio central es el **tele-electrocardiograma**:
  el ECG se toma en el centro de salud local y un cardiólogo lo lee a distancia.
- Entre junio de 2006 y octubre de 2011 hizo **782.773 ECG** y 30.883 teleconsultas en **608 municipios**,
  y capacitó a 6.000 profesionales. Fue costo-efectiva y **evitó el 81 % de las remisiones** a centros lejanos.
- El estudio **CODE** unió esos ECG con el sistema nacional de información de mortalidad mediante
  enlace probabilístico de registros. Así se obtuvieron las columnas `death` y `timey` de nuestro dataset.

### 3.2 El paralelo en Colombia
- **Ley 1419 de 2010:** establece los lineamientos para el desarrollo de la telesalud en Colombia y
  sigue siendo el marco legal vigente.
- **Resolución 2654 de 2019** (MinSalud): reglamentó la telesalud y la práctica de la telemedicina.
  **Según MinSalud fue derogada y reemplazada por la Resolución 1644 de 2026** (agosto de 2026), que
  distingue con más claridad telesalud y telemedicina. *Pendiente: leer la Resolución 1644 en el
  Diario Oficial antes de citar sus detalles.*
- **El paralelo:** Colombia, como Minas Gerais, tiene municipios rurales y dispersos con poco acceso a
  cardiólogos. Un sistema de tele-ECG con IA que, además del diagnóstico, estime la "edad cardiaca"
  podría priorizar a quién remitir. Antes habría que **validarlo en población colombiana**: el modelo
  se entrenó solo con brasileños.
- *Pendiente para el tercer perfil:* buscar si hay redes de tele-ECG en Colombia (por ejemplo en
  departamentos con programas de telemedicina) y citarlas con fuente oficial.

---

## 4. Verificación de referencias
Hecha en PubMed y Zenodo (dic-2026). Los datos completos están en `docs/referencias.md`.

| Ref. | Estado | Observación |
|---|---|---|
| 1. MULTI Consortium 2026 | ✅ Verificada | Nature, en línea el 13-may-2026; tiene 2 correcciones |
| 2. Simonetto 2026 | ✅ Verificada | Nat Med 32(1):160-167; tiene una corrección de autores (32(3):1160) |
| 3. Ribeiro 2021 (Zenodo) | ✅ Verificada | doi:10.5281/zenodo.4916206, v1.0.0, CC BY 4.0 |
| 4. Lima 2021 | ✅ Verificada y completada | Nat Commun 12(1):5117, doi:10.1038/s41467-021-25351-7 |
| 5. Ribeiro 2020 | ✅ Verificada y completada | Nat Commun 11(1):1760, doi:10.1038/s41467-020-15432-4 |
