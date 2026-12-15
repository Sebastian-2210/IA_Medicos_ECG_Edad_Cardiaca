# Decisiones metodológicas — cierre de la fase 1

Acordadas en la reunión de cierre de la fase 1 (15-dic-2026). Cada decisión trae el **porqué**
para poder defenderla en la sustentación. Las cifras salen de `notebooks/01_fase1_exploracion.ipynb`
y de Lima et al. (2021), que es el artículo que generó la columna `nn_predicted_age`
(ver `docs/referencias.md`, ref. 4).

---

## D1. Cómo definimos los grupos de brecha

**Decisión:** el análisis **principal** usa un umbral fijo de **±8 años** sobre la brecha corregida
(`grupo`). Como análisis de **sensibilidad** repetimos todo con **terciles** (`grupo_tercil`).

**Por qué ±8 años como análisis principal:**
1. **No es un número arbitrario: es el error típico del modelo.** El error absoluto medio (MAE) de la
   red es de ~8 años. Lima et al. lo dicen textualmente: *"The MAE in the CODE dataset is ~8 years,
   which motivates our choice for the thresholds used."* En nuestra base el MAE es de 8,45 años
   (Lima reporta 8,38). La lógica es que una diferencia menor que el error habitual del modelo
   puede ser ruido, y una mayor probablemente refleja algo del corazón.
2. **Es comparable con la literatura.** Es el mismo corte que usó el artículo original, así que nuestros
   resultados se pueden poner al lado de los suyos.
3. **Es fácil de explicar en clínica.** "Tu ECG aparenta más de 8 años más que tu edad" se entiende sin estadística.

**Por qué terciles como sensibilidad:**
1. **±8 es una decisión humana.** Si la conclusión solo se sostuviera con ese número exacto, sería frágil.
   Con los terciles comprobamos que el resultado no depende del corte elegido.
2. **Los terciles dan grupos del mismo tamaño** (77.876–77.877 pacientes cada uno), lo que da más potencia
   estadística en los extremos. Con ±8, el grupo "acorde" concentra al 60 % de la muestra.
3. Lima et al. hicieron algo equivalente con **quintiles** y reportan que *"alternative choices of threshold
   yield qualitatively similar results"*.

**Qué vimos ya en la fase 1:** el gradiente crudo de mortalidad es casi idéntico con los dos métodos
(±8: 2,57 % / 3,38 % / 5,14 %; terciles: 2,46 % / 3,25 % / 5,01 %). Los cortes de los terciles
quedaron en −4,4 y +3,8 años.

**Diferencia importante con Lima et al.:** ellos aplicaron el umbral de ±8 sobre la brecha **cruda**;
nosotros lo aplicamos sobre la brecha **corregida por edad**. La razón es la regresión a la media: en
nuestros datos la brecha cruda tiene una correlación de −0,38 con la edad, así que los jóvenes tienden
a salir "más viejos" y los ancianos "más jóvenes". Lo confirma un dato del propio artículo: el grupo
"ECG > 8 años mayor" tiene la edad media **más baja** (42,2 años en CODE-15 %; en nuestra base, con la
brecha cruda, también da 42,2). Los autores lo explican por supervivencia selectiva (los ancianos con
un ECG "viejo" ya murieron); nosotros añadimos que la regresión a la media produce el mismo patrón y
que la brecha corregida la elimina (correlación con la edad = 0,00). No decimos que el artículo esté
equivocado: es una elección metodológica distinta y la declaramos.

---

## D2. Variables de ajuste del modelo de Cox (fase 2)

**Decisión:** el Cox principal se ajusta por **edad + sexo + las 6 anomalías del ECG**
(1dAVb, RBBB, LBBB, SB, AF, ST).

**Por qué edad y sexo:**
- **Edad:** es el principal predictor de muerte. Aunque la brecha corregida ya no depende de la edad,
  la mortalidad sí; sin ajustar por edad compararíamos poblaciones distintas.
- **Sexo:** la mortalidad y el ECG difieren entre hombres y mujeres. En la Tabla 1 el grupo
  "corazón más viejo" tiene más hombres (43,1 % frente a 38,5 % en "más joven").
- Es además el ajuste mínimo que usó Lima et al., lo que permite comparar.

**Por qué las 6 anomalías:**
1. **Son confusores potenciales.** Para confundir, una variable debe asociarse con la exposición y con
   el desenlace. Con la exposición se asocian: en la fase 1 la AF está en el 3,45 % del grupo
   "más viejo" frente al 0,39 % del "más joven", y la RBBB en el 4,76 % frente al 1,12 %. Con el
   desenlace también: la literatura las asocia con mortalidad (ver `docs/clinico_anomalias.md`).
2. **Responde la pregunta clínicamente útil.** Si un médico ya ve una FA en el ECG, ya sabe que el
   paciente tiene más riesgo. La pregunta interesante es si la brecha de edad aporta información
   **además** de lo que el cardiólogo ya lee en el trazado. Ajustar por las anomalías responde eso.
3. **Lima et al. no ajustaron por ellas.** Abordaron el problema de otra forma, repitiendo el análisis
   solo en pacientes con ECG normal. Al ajustar, complementamos su trabajo en lugar de copiarlo.

**Limitación que hay que decir:** las anomalías salen del propio ECG, así que en parte pueden ser el
**camino** por el que el "corazón viejo" se traduce en riesgo (mediadoras) y no solo confusoras.
Si lo son, ajustar por ellas **subestima** el efecto total de la brecha. Por eso conviene reportar
los dos modelos: (a) solo edad + sexo y (b) edad + sexo + anomalías. CODE-15 % **no trae**
hipertensión, diabetes ni tabaquismo (Lima los tenía en su base completa), así que no podemos ajustar
por ellos. Esto refuerza que nuestros resultados son de **asociación, no de causalidad**.

*Sugerencia opcional (no decidida):* repetir el Cox solo en ECG normales (`normal_ecg`, 92.134
pacientes), como hizo Lima, para comparar directamente con su resultado.

---

## D3. Valores extremos y datos atípicos

| Caso | Pacientes | Decisión | Por qué |
|---|---|---|---|
| Edad ECG < 16 años (incluye 2 negativas) | 17 | **Excluidos** | Una edad negativa es imposible y la cohorte solo incluye a mayores de 16 años, así que son errores de la red, no información fisiológica. |
| \|brecha corregida\| > 40 años | 435 (0,19 %) | **Se conservan**, con análisis de sensibilidad (`brecha_extrema`) | No hay razón clínica para creer que sean errores: su mortalidad (7,1 %) es el doble que la media, así que podrían ser los casos más enfermos. Borrarlos sin motivo sería sesgar. Repetir el Cox sin ellos muestra si dominan el resultado. |
| `timey` = 0 | 47 | **Se conservan**, con `timey_analisis` = 1 día | Un tiempo cero no aporta tiempo en riesgo y algunos programas de supervivencia lo descartan o fallan. Llevarlo a 1 día los conserva con un cambio despreciable. |

En el código, `src/datos.py` define `EDAD_ECG_MINIMA`, `TIEMPO_MINIMO_ANIOS` y `LIMITE_BRECHA_EXTREMA`.
La muestra analítica final es de **233.630 pacientes**.

---

## D4. Pacientes mayores de 85 años

**Decisión:** **no se excluyen** los 13 pacientes mayores de 85 años; se declara la limitación.

**Por qué casi no hay mayores de 85 (dato confirmado en Lima et al., Métodos):** CODE-15 % se armó
por **muestreo estratificado por edad**, tomando el mismo número de exámenes (~3.100) por cada año de
edad entre 16 y 85: *"We do not sample from patients older than 85 or younger than 16 years"*.
Los 13 que superan los 85 son pocos y probablemente artefactos del muestreo. Excluirlos no cambia
nada y conservarlos es más transparente.

**Consecuencias que hay que declarar:**
1. Los resultados no se extrapolan a mayores de 85 años.
2. **La distribución de edades es artificialmente uniforme por diseño.** La mortalidad cruda (3,57 %)
   **no es la mortalidad de la población** de atención primaria de Minas Gerais. Las cifras crudas
   describen la muestra; para comparar se usan los modelos ajustados.

---

## D5. ¿Hay fuga de información en `nn_predicted_age`?

**Pregunta:** si la red que estimó la edad se hubiera entrenado con estos mismos pacientes, habría
"memorizado" su edad. La brecha sería artificialmente pequeña y el análisis no sería válido.

**Respuesta: no hay fuga para la predicción de edad.** Lo dice Lima et al. (Métodos):
*"The CODE cohort was divided into 85-15% splits, with the 85% split being used for developing the
model and 15% hold-out being the one used in subsequent analyses and referred to as CODE-15%."*
En Resultados añaden que las cohortes de evaluación fueron *"unseen by the DNN model during its
development"*. La página de Zenodo del dataset lo confirma: CODE-15 % es el subconjunto *"used for
assessing model performance"*.

**Pero hay un matiz importante:** nuestro análisis **no es una validación independiente**. Usamos los
mismos pacientes (CODE-15 %) con los que Lima et al. ya publicaron que la brecha predice mortalidad
(HR 1,79; IC 95 % 1,69–1,90 para ECG > 8 años mayor, ajustado por edad y sexo). Lo que hacemos es
**replicar y extender** ese análisis con brecha corregida y ajuste por anomalías, no confirmarlo en
otra población. Hay que decirlo así en la presentación.

**Cómo se verificó (para que lo puedan repetir):**
1. Se buscó en PubMed el artículo de Lima et al. 2021 (PMID 34433816) y se obtuvo su texto completo
   de acceso abierto en PubMed Central (PMC8387361).
2. Se leyó la sección *Methods → The CODE-15% cohort*, que describe la división 85/15.
3. Se contrastó con la descripción del dataset en Zenodo (registro 4916206).

---

## D6. Autoría de los commits

Cada integrante firma sus commits con su propio usuario y con su correo *noreply* de GitHub
(`<id>+<usuario>@users.noreply.github.com`), configurado con `git config --local user.email`, para
no publicar correos personales en un repositorio público. Los primeros commits los firmó `Sebastian-2210`.
