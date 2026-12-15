"""Exporta a app/resultados.json lo que el dashboard necesita, sin datos individuales.

Uso (desde la raíz del proyecto, después de ejecutar los notebooks 01 y 02):
    python scripts/exportar_dashboard.py

Por qué existe: data/processed/ no se sube a GitHub. Este script calcula coeficientes, curvas y
tablas AGREGADAS (nunca filas de pacientes), y el dashboard solo lee ese JSON. Así la app funciona
en cualquier computador y se puede publicar en internet.
"""
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from lifelines import KaplanMeierFitter

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from src import datos  # noqa: E402
from src import supervivencia as sv  # noqa: E402

SALIDA = RAIZ / "app" / "resultados.json"


def _hr(cph, variables) -> dict:
    s = cph.summary
    return {
        v: {
            "HR": round(float(s.loc[v, "exp(coef)"]), 4),
            "inf": round(float(s.loc[v, "exp(coef) lower 95%"]), 4),
            "sup": round(float(s.loc[v, "exp(coef) upper 95%"]), 4),
            "p": float(s.loc[v, "p"]),
        }
        for v in variables if v in s.index
    }


def _km(base: pd.DataFrame, col: str, paso: float = 0.05) -> dict:
    """Curvas de Kaplan-Meier muestreadas en una grilla de tiempo (cada 0,05 años)."""
    curvas = {}
    for g in sv.ORDEN_GRUPOS:
        sub = base[base[col] == g]
        kmf = KaplanMeierFitter().fit(sub[sv.TIEMPO], sub[sv.EVENTO])
        tmax = float(sub[sv.TIEMPO].max())
        grilla = np.round(np.arange(0, tmax, paso), 3)
        s = kmf.survival_function_at_times(grilla).to_numpy()
        ic = kmf.confidence_interval_.reindex(kmf.confidence_interval_.index.union(grilla)).ffill()
        ic = ic.loc[grilla].to_numpy()
        curvas[g] = {
            "t": grilla.tolist(),
            "s": np.round(s, 5).tolist(),
            "inf": np.round(ic[:, 0], 5).tolist(),
            "sup": np.round(ic[:, 1], 5).tolist(),
        }
    return curvas


def main() -> None:
    crudos = datos.cargar_examenes()
    base_raw = datos.base_por_paciente(crudos)
    pendiente, intercepto = datos.recta_correccion(base_raw)
    base = sv.agregar_grupo_crudo(sv.cargar_base())

    # Comprobación de coherencia: la recta debe reproducir la brecha guardada en la fase 1.
    recalculada = base["nn_predicted_age"] - (pendiente * base["age"] + intercepto)
    assert np.allclose(recalculada, base["brecha_corregida"], atol=1e-6), "Recta incoherente con la base"

    expos = ["corazón más joven", "corazón más viejo"]
    cox_A = sv.ajustar_cox(sv.preparar_cox(base, "grupo", sv.AJUSTE_A))
    cox_B = sv.ajustar_cox(sv.preparar_cox(base, "grupo", sv.AJUSTE_B))
    cox_cont = sv.ajustar_cox(sv.preparar_cox(base, "brecha_corregida", sv.AJUSTE_B))
    sin_ext = base[base["brecha_extrema"] == 0]
    normales = base[base["normal_ecg"] == 1]
    sensibilidad = {
        "A: edad + sexo": _hr(cox_A, expos),
        "B: + anomalías (principal)": _hr(cox_B, expos),
        "Terciles (B)": _hr(sv.ajustar_cox(sv.preparar_cox(base, "grupo_tercil", sv.AJUSTE_B)), expos),
        "Sin extremos (B)": _hr(sv.ajustar_cox(sv.preparar_cox(sin_ext, "grupo", sv.AJUSTE_B)), expos),
        "Estratificado AF/ST/SB (B)": _hr(
            sv.ajustar_cox(sv.preparar_cox(base, "grupo", sv.AJUSTE_B), estratos=["AF", "ST", "SB"]), expos),
        "Solo ECG normal (A)": _hr(sv.ajustar_cox(sv.preparar_cox(normales, "grupo", sv.AJUSTE_A)), expos),
        "Método Lima: brecha cruda (A)": _hr(
            sv.ajustar_cox(sv.preparar_cox(base, "grupo_crudo", sv.AJUSTE_A)), expos),
    }

    # Mortalidad por década de edad y grupo (para la pestaña de exploración).
    base["decada"] = pd.cut(base["age"], bins=[15, 30, 40, 50, 60, 70, 80, 101],
                            labels=["16-30", "31-40", "41-50", "51-60", "61-70", "71-80", "81+"])
    por_edad = (base.groupby(["decada", "grupo"], observed=True)
                .agg(pacientes=("death", "size"), muertes=("death", "sum"),
                     persona_anios=(sv.TIEMPO, "sum"))
                .reset_index())
    por_edad["tasa_x1000_pa"] = (1000 * por_edad["muertes"] / por_edad["persona_anios"]).round(2)
    por_edad["persona_anios"] = por_edad["persona_anios"].round(0)

    seguimiento = sv.resumen_seguimiento(base).reset_index()
    bordes = np.arange(-40, 42, 2)
    conteos, _ = np.histogram(base["brecha_corregida"].clip(-40, 40), bins=bordes)

    resultados = {
        "meta": {
            "generado": date.today().isoformat(),
            "pacientes": int(len(base)),
            "muertes": int(base["death"].sum()),
            "seguimiento_mediano_anios": round(float(base[sv.TIEMPO].median()), 2),
            "fuente": "CODE-15% (Zenodo 4916206, CC BY 4.0)",
        },
        "brecha": {
            "pendiente": pendiente,
            "intercepto": intercepto,
            "umbral": 8.0,
            "edad_min": 16, "edad_max": 85,
            "percentiles": np.round(np.percentile(base["brecha_corregida"], np.arange(101)), 3).tolist(),
            "histograma": {"bordes": bordes.tolist(), "conteos": conteos.tolist()},
        },
        "grupos": seguimiento.to_dict(orient="records"),
        "km": {"grupo": _km(base, "grupo")},
        "cox_B": _hr(cox_B, list(cox_B.summary.index)),
        "cox_continuo": _hr(cox_cont, ["brecha (por 5 años)"]),
        "c_index": {"A": round(cox_A.concordance_index_, 3), "B": round(cox_B.concordance_index_, 3)},
        "sensibilidad": sensibilidad,
        "mortalidad_por_edad": por_edad.astype({"decada": str, "grupo": str}).to_dict(orient="records"),
        "tabla1": datos.tabla_descriptiva(base).reset_index().rename(columns={"index": "variable"})
                  .to_dict(orient="records"),
    }
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(json.dumps(resultados, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Listo: {SALIDA} ({SALIDA.stat().st_size / 1e3:.0f} KB)")


if __name__ == "__main__":
    main()
