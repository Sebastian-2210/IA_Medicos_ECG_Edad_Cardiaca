"""Dashboard: ¿Tu corazón es más viejo que tú?

Ejecutar desde la raíz del proyecto:
    streamlit run app/dashboard.py

Lee app/resultados.json (generado por scripts/exportar_dashboard.py), con resultados agregados.
La pestaña "Pruebe el modelo" usa además la red propia de la fase 3 (app/modelo_edad_ecg.onnx, de
scripts/exportar_modelo_onnx.py) y unos pocos ECG públicos de CODE-15 % (app/ejemplos_ecg.npz, de
scripts/colab_exportar_ejemplos.py). Herramienta EDUCATIVA, no clínica.
"""
import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

RUTA_RESULTADOS = Path(__file__).with_name("resultados.json")
RUTA_MODELO = Path(__file__).with_name("modelo_edad_ecg.onnx")
RUTA_EJEMPLOS = Path(__file__).with_name("ejemplos_ecg.npz")
DERIVACIONES = ["DI", "DII", "DIII", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6"]
GRUPOS = ["corazón más joven", "acorde", "corazón más viejo"]
ANOMALIAS = {
    "1dAVb": "Bloqueo AV de primer grado",
    "RBBB": "Bloqueo de rama derecha",
    "LBBB": "Bloqueo de rama izquierda",
    "SB": "Bradicardia sinusal",
    "AF": "Fibrilación auricular",
    "ST": "Taquicardia sinusal",
}
# Escala divergente validada para daltonismo (azul / gris neutro / rojo), un juego por modo.
PALETA = {
    "light": {"corazón más joven": "#2a78d6", "acorde": "#8a8984", "corazón más viejo": "#d64545"},
    "dark": {"corazón más joven": "#3987e5", "acorde": "#a8a7a2", "corazón más viejo": "#e66767"},
}

st.set_page_config(page_title="Edad cardiaca por ECG", page_icon="🫀", layout="wide")


# ---------------------------------------------------------------- utilidades
@st.cache_data
def cargar() -> dict:
    return json.loads(RUTA_RESULTADOS.read_text(encoding="utf-8"))


@st.cache_resource
def sesion_modelo():
    """Carga la red de la fase 3 una sola vez (onnxruntime: liviano, solo CPU)."""
    import onnxruntime as ort
    return ort.InferenceSession(str(RUTA_MODELO), providers=["CPUExecutionProvider"])


@st.cache_data
def cargar_ejemplos() -> dict:
    with np.load(RUTA_EJEMPLOS) as d:
        return {k: d[k] for k in d.files}


def grafico_ecg(senal: np.ndarray) -> alt.Chart:
    """Las 12 derivaciones (4096 x 12), sin el relleno de ceros y a 200 Hz para dibujar rápido."""
    activas = np.flatnonzero(np.abs(senal).sum(axis=1) > 0)
    if len(activas):
        senal = senal[activas[0]:activas[-1] + 1]
    senal = senal[::2]
    t = np.arange(len(senal)) / 200
    largo = pd.DataFrame({
        "t": np.tile(t, 12),
        "mV": senal.T.reshape(-1),
        "derivación": np.repeat(DERIVACIONES, len(t)),
    })
    return alt.Chart(largo).mark_line(strokeWidth=1).encode(
        x=alt.X("t:Q", title="segundos"),
        y=alt.Y("mV:Q", title=None, axis=alt.Axis(labels=False, ticks=False)),
    ).properties(width=330, height=55).facet(
        facet=alt.Facet("derivación:N", sort=DERIVACIONES, title=None,
                        header=alt.Header(labelOrient="left", labelAngle=0, labelFontWeight="bold")),
        columns=2,
    ).resolve_scale(y="independent")


def modo() -> str:
    try:
        return "dark" if st.context.theme.type == "dark" else "light"
    except Exception:
        return "light"


def num(x: float, dec: int = 2) -> str:
    """Número con coma decimal y punto de miles (formato colombiano)."""
    s = f"{x:,.{dec}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def ic(d: dict) -> str:
    return f"{num(d['HR'])} (IC 95 % {num(d['inf'])}–{num(d['sup'])})"


def escala_color() -> alt.Scale:
    p = PALETA[modo()]
    return alt.Scale(domain=GRUPOS, range=[p[g] for g in GRUPOS])


def calcular(r: dict, edad: float, edad_ecg: float) -> dict:
    """Brecha cruda, brecha corregida, percentil y grupo de un paciente."""
    b = r["brecha"]
    cruda = edad_ecg - edad
    esperada = b["pendiente"] * edad + b["intercepto"]
    corregida = edad_ecg - esperada
    percentil = sum(p <= corregida for p in b["percentiles"]) - 1
    if corregida > b["umbral"]:
        grupo = "corazón más viejo"
    elif corregida < -b["umbral"]:
        grupo = "corazón más joven"
    else:
        grupo = "acorde"
    return {"cruda": cruda, "esperada": esperada, "corregida": corregida,
            "percentil": max(0, min(100, percentil)), "grupo": grupo}


r = cargar()
meta = r["meta"]

st.title("🫀 ¿Tu corazón es más viejo que tú?")
st.caption(
    f"El ECG como reloj biológico · IA para Médicos, Universidad Nacional de Colombia · "
    f"{num(meta['pacientes'], 0)} pacientes, {num(meta['muertes'], 0)} muertes, "
    f"seguimiento mediano {num(meta['seguimiento_mediano_anios'])} años · {meta['fuente']}"
)

alt.data_transformers.disable_max_rows()  # el ECG tiene ~20 mil puntos

tab_calc, tab_cnn, tab_res, tab_exp, tab_info = st.tabs(
    ["Calculadora", "Pruebe el modelo", "Resultados", "Explorar los datos", "Sobre el proyecto"])

# ---------------------------------------------------------------- 1. calculadora
with tab_calc:
    st.warning(
        "**Herramienta educativa, no de uso clínico.** Muestra asociaciones observadas en una cohorte "
        "brasileña; no estima el riesgo individual de nadie ni reemplaza una valoración médica.",
        icon="⚠️")

    col_in, col_out = st.columns([1, 2], gap="large")
    with col_in:
        st.subheader("Datos del paciente")
        edad = st.number_input("Edad real (años)", min_value=16, max_value=85, value=55, step=1,
                               help="El estudio solo incluye personas de 16 a 85 años.")
        edad_ecg = st.number_input(
            "Edad estimada por la IA a partir del ECG (años)", min_value=16.0, max_value=110.0,
            value=66.0, step=0.5,
            help="Es la salida de la red neuronal de Lima et al. (2021) para el trazado del paciente. "
                 "El mínimo es 16: una edad ECG menor se trató como error de la red y se excluyó del estudio.")
        sexo = st.radio("Sexo", ["Mujer", "Hombre"], horizontal=True)
        anomalias = st.multiselect(
            "Anomalías en el ECG", options=list(ANOMALIAS), format_func=lambda k: f"{k} · {ANOMALIAS[k]}")

    res = calcular(r, edad, edad_ecg)
    p = PALETA[modo()]
    with col_out:
        st.subheader("Resultado")
        c1, c2, c3 = st.columns(3)
        c1.metric("Brecha cruda", f"{num(res['cruda'], 1)} años",
                  help="Edad ECG − edad real. Está sesgada por la edad (regresión a la media).")
        c2.metric("Brecha corregida", f"{num(res['corregida'], 1)} años",
                  help=f"Edad ECG − edad ECG esperada para {edad} años ({num(res['esperada'], 1)}). "
                       "Es la que usamos para conclusiones.")
        c3.metric("Percentil en la cohorte", f"{res['percentil']}",
                  help="Porcentaje de pacientes de la cohorte con una brecha corregida menor o igual.")

        st.markdown(
            f"<div style='border-left:6px solid {p[res['grupo']]};padding:.4rem .9rem;margin:.6rem 0'>"
            f"<b>Grupo:</b> {res['grupo']} "
            f"<span style='opacity:.75'>(umbral ±{num(r['brecha']['umbral'], 0)} años sobre la brecha corregida)"
            f"</span></div>", unsafe_allow_html=True)

        # Riesgo relativo según el modelo de Cox B.
        cox = r["cox_B"]
        if res["grupo"] == "acorde":
            hr_grupo = {"HR": 1.0, "inf": 1.0, "sup": 1.0}
            texto_grupo = "Es el grupo de referencia (HR = 1)."
        else:
            hr_grupo = cox[res["grupo"]]
            cambio = (hr_grupo["HR"] - 1) * 100
            palabra = "más" if cambio > 0 else "menos"
            texto_grupo = (f"HR {ic(hr_grupo)}: en la cohorte, este grupo tuvo un "
                           f"**{num(abs(cambio), 0)} % {palabra} riesgo** de morir durante el seguimiento.")
        cont = r["cox_continuo"]["brecha (por 5 años)"]["HR"] ** (res["corregida"] / 5)
        combinado = hr_grupo["HR"] * (cox["is_male"]["HR"] if sexo == "Hombre" else 1)
        for a in anomalias:
            combinado *= cox[a]["HR"]

        st.markdown("**Riesgo relativo frente a una persona de la misma edad y sexo, "
                    "con las mismas anomalías y un corazón \"acorde\":**")
        st.markdown(f"- Por grupo (análisis principal): {texto_grupo}")
        cambio_5 = (r["cox_continuo"]["brecha (por 5 años)"]["HR"] - 1) * 100
        st.markdown(f"- Como variable continua ({cambio_5:+.0f} % por cada 5 años de brecha): "
                    f"HR ≈ **{num(cont)}**")
        with st.expander("¿Y si sumamos el sexo y las anomalías?"):
            st.markdown(
                f"Frente a una **mujer** de {edad} años **sin anomalías** y con corazón acorde, el modelo B "
                f"multiplica los HR de cada característica: HR combinado ≈ **{num(combinado)}**.\n\n"
                "Supone que los efectos se multiplican sin interactuar entre sí (así es el modelo de Cox "
                "que ajustamos). Es una aproximación ilustrativa, sin intervalo de confianza.")

        # Dónde cae el paciente en la distribución de la cohorte.
        h = r["brecha"]["histograma"]
        bordes = h["bordes"]
        dist = pd.DataFrame({"desde": bordes[:-1], "hasta": bordes[1:], "pacientes": h["conteos"]})
        centro = (dist["desde"] + dist["hasta"]) / 2
        umbral = r["brecha"]["umbral"]
        dist["grupo"] = ["corazón más viejo" if c > umbral else "corazón más joven" if c < -umbral else "acorde"
                         for c in centro]
        # Pequeño margen a cada lado para que las barras no se toquen (separación de 2 px aprox.).
        dist["x0"], dist["x1"] = dist["desde"] + 0.15, dist["hasta"] - 0.15
        barras = alt.Chart(dist).mark_rect(cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
            x=alt.X("x0:Q", title="Brecha corregida (años)", scale=alt.Scale(domain=[-40, 40], nice=False)),
            x2="x1:Q",
            y=alt.Y("pacientes:Q", title="Pacientes"),
            y2=alt.datum(0),
            color=alt.Color("grupo:N", scale=escala_color(), title="Grupo",
                            legend=alt.Legend(orient="top")),
            tooltip=[alt.Tooltip("desde:Q", title="Desde (años)"), alt.Tooltip("hasta:Q", title="Hasta (años)"),
                     alt.Tooltip("pacientes:Q", title="Pacientes", format=",")],
        )
        marca = alt.Chart(pd.DataFrame({"x": [max(-40, min(40, res["corregida"]))]})).mark_rule(
            strokeWidth=2, strokeDash=[4, 3]).encode(x="x:Q")
        st.altair_chart((barras + marca).properties(
            height=230, title="Dónde cae el paciente (línea punteada) en la cohorte"), width="stretch")

        if abs(res["corregida"]) > 40:
            st.info("Brecha mayor de ±40 años: muy infrecuente en la cohorte. Revise el dato.")

# ---------------------------------------------------------------- 1b. pruebe el modelo (fase 3)
with tab_cnn:
    st.warning(
        "**Ejercicio académico, no de uso clínico.** Nuestra red se entrenó con unos 16 mil ECG "
        "(la de Lima et al., con más de 2 millones). Los ECG son de la base pública CODE-15 %, anonimizados.",
        icon="⚠️")
    if not (RUTA_MODELO.exists() and RUTA_EJEMPLOS.exists()):
        st.info("Faltan el modelo o los ECG de ejemplo en la carpeta app/ "
                "(ver scripts/exportar_modelo_onnx.py y scripts/colab_exportar_ejemplos.py).")
    else:
        ej = cargar_ejemplos()
        pend, inter = (float(v) for v in ej["recta_propia"])
        mae_propia, mae_original = (float(v) for v in ej["mae_prueba"])
        etiquetas = [f"ECG {i + 1} · {'hombre' if ej['is_male'][i] else 'mujer'} de {ej['age'][i]:.0f} años"
                     for i in range(len(ej["age"]))]

        st.markdown(
            "Elija un ECG real de nuestro **conjunto de prueba**: la red **no lo vio** al entrenar. "
            "Al pulsar el botón, la red de la fase 3 lee las 12 derivaciones y estima la edad **en vivo**.")
        i = st.selectbox("ECG de ejemplo", range(len(etiquetas)), format_func=lambda k: etiquetas[k])
        senal = ej["tracings"][i]

        if st.button("🫀 Estimar la edad con nuestra red", type="primary"):
            x = np.ascontiguousarray(senal.T[None], dtype=np.float32)   # (1, 12, 4096)
            st.session_state["estimacion"] = (i, float(sesion_modelo().run(None, {"ecg": x})[0][0]))

        est = st.session_state.get("estimacion")
        if est is None or est[0] != i:
            st.markdown("La edad real y las estimaciones aparecerán aquí.")
        else:
            edad_real = float(ej["age"][i])
            edad_propia = est[1]
            edad_lima = float(ej["nn_predicted_age"][i])
            c1, c2, c3 = st.columns(3)
            c1.metric("Edad real", f"{num(edad_real, 0)} años")
            c2.metric("Nuestra red", f"{num(edad_propia, 1)} años",
                      f"{num(edad_propia - edad_real, 1)} vs. real", delta_color="off")
            c3.metric("Red de Lima", f"{num(edad_lima, 1)} años",
                      f"{num(edad_lima - edad_real, 1)} vs. real", delta_color="off")

            esperada = pend * edad_real + inter
            brecha = edad_propia - esperada
            umbral = r["brecha"]["umbral"]
            grupo = ("corazón más viejo" if brecha > umbral else
                     "corazón más joven" if brecha < -umbral else "acorde")
            res_lima = calcular(r, edad_real, edad_lima)
            p = PALETA[modo()]
            st.markdown(
                f"<div style='border-left:6px solid {p[grupo]};padding:.4rem .9rem;margin:.6rem 0'>"
                f"<b>Brecha corregida con nuestra red:</b> {num(brecha, 1)} años → <b>{grupo}</b><br>"
                f"<span style='opacity:.75'>Con la red de Lima: {num(res_lima['corregida'], 1)} años → "
                f"{res_lima['grupo']}</span></div>", unsafe_allow_html=True)
            st.caption(
                f"Brecha corregida = edad estimada − edad esperada para {num(edad_real, 0)} años según cada "
                f"red (la nuestra: {num(esperada, 1)}). Umbral ±{num(umbral, 0)} años, como en el análisis "
                "principal. Es una descripción del trazado, **no un pronóstico** para esta persona.")
            with st.expander("Verificación técnica"):
                st.markdown(
                    f"En Colab, con PyTorch, la misma red dio **{num(float(ej['edad_cnn_colab'][i]), 2)}** "
                    f"años para este ECG; aquí, con ONNX, **{num(edad_propia, 2)}**. "
                    "Si coinciden, la conversión del modelo es fiel.")

        st.altair_chart(grafico_ecg(senal), width="content")
        st.caption(f"exam_id {int(ej['exam_id'][i])} · CODE-15 % (Ribeiro et al., 2021, CC BY 4.0). "
                   "Se dibuja sin el relleno de ceros que completa los 10 s hasta 4.096 muestras.")

        st.divider()
        st.markdown(f"""
**¿Qué tan buena es nuestra red?** En los {num(int(ej['n_prueba']), 0)} ECG de prueba, su error
absoluto medio fue de **{num(mae_propia)} años**, frente a **{num(mae_original)}** de la red de Lima
en esos mismos ECG. Las dos son comparables entre los 16 y los 69 años; la nuestra **subestima la
edad de las personas mayores de 70**, probablemente porque vio pocos ejemplos de esas edades.

**Cómo funciona:** es una red neuronal convolucional 1D (ResNet) que recorre la señal de las 12
derivaciones (400 Hz, 10 s) buscando patrones, y al final los resume en un solo número: la edad.
Detalles en `notebooks/03_cnn_edad.ipynb`.
""")

# ---------------------------------------------------------------- 2. resultados
with tab_res:
    st.subheader("Supervivencia por grupo de brecha (Kaplan-Meier)")
    st.caption("Sin ajustar. Pase el cursor sobre la gráfica para ver la supervivencia de cada grupo en ese año.")
    filas = []
    for g, c in r["km"]["grupo"].items():
        filas += [{"grupo": g, "t": t, "s": s, "inf": i, "sup": u}
                  for t, s, i, u in zip(c["t"], c["s"], c["inf"], c["sup"])]
    km = pd.DataFrame(filas)
    sel = alt.selection_point(on="pointerover", nearest=True, fields=["t"], empty=False)
    eje_y = alt.Scale(domain=[0.9, 1], nice=False)
    base_km = alt.Chart(km).encode(x=alt.X("t:Q", title="Años desde el ECG"),
                                   color=alt.Color("grupo:N", scale=escala_color(), title="Grupo",
                                                   legend=alt.Legend(orient="top", symbolType="stroke",
                                                                     symbolOpacity=1, symbolStrokeWidth=3)))
    banda = base_km.mark_area(opacity=0.18, clip=True).encode(y=alt.Y("inf:Q", scale=eje_y), y2="sup:Q")
    lineas = base_km.mark_line(strokeWidth=2, clip=True).encode(
        y=alt.Y("s:Q", title="Probabilidad de seguir vivo", scale=eje_y, axis=alt.Axis(format="%")))
    puntos = base_km.mark_point(size=60, filled=True).encode(
        y=alt.Y("s:Q", scale=eje_y), opacity=alt.condition(sel, alt.value(1), alt.value(0)),
        tooltip=[alt.Tooltip("grupo:N", title="Grupo"), alt.Tooltip("t:Q", title="Años", format=".2f"),
                 alt.Tooltip("s:Q", title="Supervivencia", format=".2%"),
                 alt.Tooltip("inf:Q", title="IC 95 % inf.", format=".2%"),
                 alt.Tooltip("sup:Q", title="IC 95 % sup.", format=".2%")]).add_params(sel)
    regla = alt.Chart(km).mark_rule(strokeWidth=1, opacity=0.4).encode(x="t:Q").transform_filter(sel)
    st.altair_chart((banda + lineas + regla + puntos).properties(height=380), width="stretch")

    tasas = pd.DataFrame(r["grupos"])
    cols = st.columns(3)
    for col, (_, fila) in zip(cols, tasas.iterrows()):
        col.metric(fila["grupo"].capitalize(), f"{num(fila['tasa_x1000_pa'])} muertes",
                   help="Por cada 1.000 persona-años de seguimiento.")
        col.caption(f"por 1.000 persona-años · {num(fila['pacientes'], 0)} pacientes")

    st.divider()
    st.subheader("Hazard ratios: ¿se sostiene el resultado? (referencia: \"acorde\")")
    st.caption("HR > 1 = más riesgo que \"acorde\"; HR < 1 = menos. Cada fila es un modelo distinto; "
               "si todas apuntan en la misma dirección, el hallazgo es robusto.")
    filas = [{"modelo": m, "grupo": g, **v} for m, d in r["sensibilidad"].items() for g, v in d.items()]
    fp = pd.DataFrame(filas)
    fp["texto"] = fp.apply(lambda f: ic(f), axis=1)
    orden = list(r["sensibilidad"])
    extremos = ["corazón más joven", "corazón más viejo"]
    pal = PALETA[modo()]
    base_fp = alt.Chart(fp).encode(
        y=alt.Y("modelo:N", sort=orden, title=None, axis=alt.Axis(labelLimit=260)),
        yOffset=alt.YOffset("grupo:N", sort=extremos),
        color=alt.Color("grupo:N", title="Grupo", legend=alt.Legend(orient="top"),
                        scale=alt.Scale(domain=extremos, range=[pal[g] for g in extremos])),
        tooltip=[alt.Tooltip("modelo:N", title="Modelo"), alt.Tooltip("grupo:N", title="Grupo"),
                 alt.Tooltip("texto:N", title="HR (IC 95 %)")])
    escala_log = alt.Scale(type="log", domain=[0.6, 2.0], nice=False, zero=False)
    x_log = alt.X("HR:Q", title="Hazard ratio frente a \"acorde\" (escala log)", scale=escala_log,
                  axis=alt.Axis(values=[0.6, 0.8, 1, 1.25, 1.5, 2], grid=True))
    reglas = base_fp.mark_rule(strokeWidth=2).encode(x=alt.X("inf:Q", scale=escala_log), x2="sup:Q")
    pts = base_fp.mark_point(filled=True, size=70, opacity=1).encode(x=x_log)
    uno = alt.Chart(pd.DataFrame({"x": [1.0]})).mark_rule(strokeDash=[4, 3]).encode(
        x=alt.X("x:Q", scale=escala_log))
    st.altair_chart((reglas + pts + uno).properties(height=420), width="stretch")
    st.caption(
        f"Modelo B como variable continua: cada 5 años de brecha corregida → HR "
        f"{ic(r['cox_continuo']['brecha (por 5 años)'])}. "
        f"C-index: modelo A {num(r['c_index']['A'], 3)}, modelo B {num(r['c_index']['B'], 3)}.")
    with st.expander("Ver la tabla de hazard ratios"):
        st.dataframe(fp.pivot(index="modelo", columns="grupo", values="texto").reindex(orden),
                     width="stretch")

# ---------------------------------------------------------------- 3. explorar
with tab_exp:
    st.subheader("Mortalidad por década de edad y grupo")
    st.caption("Tasa de mortalidad cruda por 1.000 persona-años. Dentro de cada década, el grupo "
               "\"corazón más viejo\" tiene la tasa más alta: el efecto no se explica solo por la edad.")
    me = pd.DataFrame(r["mortalidad_por_edad"])
    decadas = list(dict.fromkeys(me["decada"]))
    grafico = alt.Chart(me).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
        x=alt.X("decada:N", sort=decadas, title="Edad real (años)"),
        xOffset=alt.XOffset("grupo:N", sort=GRUPOS),
        y=alt.Y("tasa_x1000_pa:Q", title="Muertes por 1.000 persona-años"),
        color=alt.Color("grupo:N", scale=escala_color(), title="Grupo", legend=alt.Legend(orient="top")),
        tooltip=[alt.Tooltip("decada:N", title="Edad"), alt.Tooltip("grupo:N", title="Grupo"),
                 alt.Tooltip("tasa_x1000_pa:Q", title="Tasa x 1.000 PA", format=".2f"),
                 alt.Tooltip("muertes:Q", title="Muertes", format=","),
                 alt.Tooltip("pacientes:Q", title="Pacientes", format=",")])
    st.altair_chart(grafico.properties(height=380), width="stretch")
    with st.expander("Ver los datos de la gráfica"):
        st.dataframe(me, width="stretch", hide_index=True)

    st.subheader("Tabla 1 · características por grupo")
    st.dataframe(pd.DataFrame(r["tabla1"]).set_index("variable"), width="stretch")

# ---------------------------------------------------------------- 4. sobre el proyecto
with tab_info:
    st.markdown("""
### Pregunta
¿La diferencia entre la edad que una red neuronal estima a partir del ECG y la edad real
(**brecha de edad cardiaca**) se asocia con mortalidad en población de atención primaria?

### Cómo lo hicimos
1. **Datos:** CODE-15 %, el conjunto de prueba de la red de Lima et al. (2021), con ECGs de la Red de
   Telesalud de Minas Gerais (Brasil) enlazados con el registro nacional de mortalidad.
2. **Brecha corregida:** la red sobreestima la edad de los jóvenes y subestima la de los mayores
   (regresión a la media). Usamos el residuo de regresar la edad ECG sobre la edad real.
3. **Grupos:** ±8 años, que es el error medio del modelo (principal), y terciles (sensibilidad).
4. **Supervivencia:** Kaplan-Meier y modelos de Cox ajustados por edad, sexo y 6 anomalías del ECG,
   con 6 análisis de sensibilidad.

### Limitaciones
- Son **asociaciones, no causalidad**. No hay datos de hipertensión, diabetes ni tabaquismo.
- Es la **misma cohorte** de Lima et al.: replicamos y extendemos su trabajo, pero no es una
  validación independiente.
- Las edades se muestrearon de forma uniforme entre 16 y 85 años, así que las tasas crudas no son las
  de la población general.
- El modelo se entrenó con población brasileña; antes de usarlo en Colombia habría que validarlo aquí.

### Referencias principales
- Lima EM, et al. *Deep neural network-estimated electrocardiographic age as a mortality predictor.*
  Nat Commun 2021;12:5117. doi:10.1038/s41467-021-25351-7
- Ribeiro AH, et al. *CODE-15%: a large scale annotated dataset of 12-lead ECGs.* Zenodo, 2021.
  doi:10.5281/zenodo.4916206 (CC BY 4.0)
- Lista completa en `docs/referencias.md` del repositorio.
""")
    st.caption(f"Resultados generados el {meta['generado']} con scripts/exportar_dashboard.py.")
