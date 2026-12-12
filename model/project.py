"""Proyección de la elección de Peñarol (12-dic-2026): previa (encuestas) y en vivo (informes oficiales).

Fuente en vivo: los «informes oficiales de escrutinio primario» de @OficialCAP. Son imágenes con votos absolutos
por fórmula y por lista, blancos, anulados, observados y total, y «N mesas de un total de M»
(ver data/raw/ensayo2023/). `model/ocr.py` las lee y valida la aritmética.

Modelo en vivo, por corte:
    votos finales = contados + resto + observados
    resto     = (válidos esperados sin observados - contados) con shares ~ N(share contado, K) por fórmula
    observados = max(observados ya informados, ~7,5 % del total) con shares ~ N(share final, 6 pts)
Los válidos esperados salen de la última participación oficial y del ritmo de 2023. K se calibró con 2023:
el desvío del líder entre el corte y el final fue 4,1 pts con f=0,12 de los votos y 2,1 pts con f=0,45,
o sea K≈4,7 y 3,8 con desvío final K·(1-f); se usa K=5 (`model/rehearse.py`, research/ensayo_2023.md).

Salida: data/out/data.json y history.json.
    uv run --python 3.12 --with numpy python model/project.py [cortes.json]
"""
from __future__ import annotations

import csv
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from seats import dhondt_umbral  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "out"
LIVE = ROOT / "data" / "live" / "cortes.json"

FORMULAS = {  # clave: (nombre, listas, color) — El País 11/12/2026
    "damiani": ("Damiani – Ruibal", "10 · 3 · 11 · 66", "#f5c400"),
    "solomita": ("Solomita – Trostchansky", "1891 · 14 (oficialismo)", "#e8e8e8"),
    "evaristo": ("E. González – Guerra", "21 · 135 · 7 · 82", "#4fa3e0"),
    "sanchez": ("S. Sánchez – A. González", "6 · 87", "#e07b39"),
    "garcia": ("F. García – Gedanke", "1414", "#a27ae0"),
}
KEYS = list(FORMULAS)
PADRON = 26651              # El País 11/12/2026
PART_PRIOR = (0.49, 0.04)   # ~50 % 2008-2023 salvo 2020 (El Observador 16/10/2026); sd a juicio
OBS_SHARE = (0.075, 0.015)  # observados/votos: 7,6 % en 2023 (987/13.043 final; 1.000/13.051 primario)
BLANK_NULL = 0.0055         # blancos+anulados 2023: 0,25 % + 0,30 % (El País 22/11/2023)
K_DESVIO = 5.0              # pts, ver docstring
OBS_DESVIO = 6.0            # pts; 2023: líder 38,4 % en observados vs 44,0 % total (Montevideo Portal 22/11/2023)
RITMO_2023 = {"13:00": 3901 / 13051, "15:30": 8501 / 13051, "18:30": 11872 / 13051}  # @OficialCAP 2023
N_SIM = 20000


# ---------------------------------------------------------------- encuestas y previa
def leer_encuestas():
    rows = list(csv.DictReader(open(ROOT / "data/base/encuestas_2026.csv", encoding="utf-8")))
    out = []
    for r in rows:
        out.append({"fecha": r["fecha_fin"], "casa": r["difundida_por"], "encuestadora": r["encuestadora"],
                    "n": int(r["n"]) if r["n"] else None, "metodo": r["metodo"], "fuente": r["fuente"],
                    "valores": {k: (float(r[k]) if r.get(k) else None) for k in
                                [*KEYS, "lasalvia", "schiavi", "ruglio", "lazzarino", "indecisos"]}})
    return out


def encuestas_previa(desde="2026-11-25"):
    """Última encuesta de cada difusor desde `desde`, normalizada sin indecisos; promedio simple entre difusores
    (son de parte: promediar campos opuestos compensa en parte el sesgo de casa)."""
    ult = {}
    for e in leer_encuestas():
        if e["fecha"] >= desde and (e["casa"] not in ult or e["fecha"] > ult[e["casa"]]["fecha"]):
            ult[e["casa"]] = e
    norm = np.array([[e["valores"][k] or 0 for k in KEYS] for e in ult.values()])
    norm = norm / norm.sum(1, keepdims=True)
    sd = norm.std(0, ddof=1) if len(norm) > 1 else np.zeros(len(KEYS))
    return list(ult.values()), norm.mean(0), sd


def simular_shares(media, sd, n, rng):
    x = np.clip(media[None, :] + rng.standard_normal((n, len(media))) * sd[None, :], 0.002, None)
    return x / x.sum(1, keepdims=True)


def resumen(votos):
    """votos: simulaciones (n x k) de votos finales por fórmula."""
    n = len(votos)
    shares = votos / votos.sum(1, keepdims=True)
    gana = np.bincount(votos.argmax(1), minlength=len(KEYS)) / n
    idx = range(0, n, max(1, n // 2000))
    asientos = np.array([[dhondt_umbral(dict(zip(KEYS, votos[i])))[k] for k in KEYS] for i in idx])
    out = []
    for j, k in enumerate(KEYS):
        s = shares[:, j] * 100
        out.append({
            "key": k, "nombre": FORMULAS[k][0], "listas": FORMULAS[k][1], "color": FORMULAS[k][2],
            "pct": round(float(np.median(s)), 1),
            "p10": round(float(np.percentile(s, 10)), 1), "p90": round(float(np.percentile(s, 90)), 1),
            "votos": int(np.median(votos[:, j])),
            "p_presidente": round(float(gana[j]), 3),
            "consejeros_med": int(np.median(asientos[:, j])),
            "consejeros_dist": [round(float(p), 3) for p in np.bincount(asientos[:, j], minlength=12) / len(asientos)],
        })
    # reparto conjunto más probable (no la suma de medianas)
    combos, cuenta = np.unique(asientos, axis=0, return_counts=True)
    top = combos[cuenta.argmax()]
    return out, {"reparto": dict(zip(KEYS, map(int, top))), "prob": round(float(cuenta.max() / len(asientos)), 3)}


def previa(n=N_SIM, seed=7):
    rng = np.random.default_rng(seed)
    usadas, media, sd_casas = encuestas_previa()
    sd = np.sqrt(sd_casas**2 + (0.082 * np.sqrt(media)) ** 2)  # 4,5 pts a 30 %, a juicio [SIN FUENTE]
    shares = simular_shares(media, sd, n, rng)
    votos = PADRON * np.clip(rng.normal(*PART_PRIOR, n), 0.3, 0.7) * (1 - BLANK_NULL)
    formulas, consejo = resumen(shares * votos[:, None])
    return {"encuestas_usadas": [f"{e['casa']} ({e['fecha']})" for e in usadas], "formulas": formulas,
            "consejo": consejo, "votantes_p10_p90": [int(np.percentile(votos, 10)), int(np.percentile(votos, 90))],
            "nota": "Encuestas de parte, sin historia para medir su sesgo: el rango es ancho a propósito."}


# ---------------------------------------------------------------- en vivo
def leer_cortes(path=LIVE):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def a_minutos(h):
    hh, mm = map(int, h[:5].split(":"))
    return hh * 60 + mm


def total_esperado(cortes, rng, n):
    """Votos emitidos totales (con observados) esperados."""
    part = [c for c in cortes if c["tipo"] == "participacion"]
    esc = [c for c in cortes if c["tipo"] == "escrutinio" and c.get("total")]
    piso = max([c["total"] for c in esc] + [c["votos_emitidos"] for c in part] + [0])
    if part:
        c = part[-1]
        hs = sorted((a_minutos(h), f) for h, f in RITMO_2023.items())
        t = a_minutos(c["hora"])
        frac = 1.0 if t >= 1200 else float(np.interp(t, [600] + [h for h, _ in hs] + [1200],
                                                      [0.0] + [f for _, f in hs] + [1.0]))
        frac = max(frac, 0.05)
        base = c["votos_emitidos"] / frac
        tot = rng.normal(base, base * 0.12 * (1 - frac) + 50, n)
    else:
        tot = PADRON * np.clip(rng.normal(*PART_PRIOR, n), 0.3, 0.7)
    return np.clip(tot, piso, PADRON)


def proyectar_corte(c, tot, n, rng):
    cont = np.array([float(c["formulas"].get(k, 0)) for k in KEYS])
    C = cont.sum()
    share_c = cont / C
    completo = c.get("mesas_escrutadas") and c.get("mesas_total") and c["mesas_escrutadas"] >= c["mesas_total"]
    obs_inf = float(c.get("observados") or 0)
    obs = np.full(n, obs_inf) if completo else np.maximum(obs_inf, rng.normal(OBS_SHARE[0], OBS_SHARE[1], n) * tot)
    validos_no_obs = (tot - obs) * (1 - BLANK_NULL)
    if completo:
        validos_no_obs = np.full(n, C)
    resto_n = np.maximum(validos_no_obs - C, 0)
    f = C / np.maximum(validos_no_obs, C)
    resto_sh = np.clip(share_c[None, :] + rng.standard_normal((n, len(KEYS))) * K_DESVIO / 100, 5e-4, None)
    resto_sh /= resto_sh.sum(1, keepdims=True)
    no_obs = cont[None, :] + resto_n[:, None] * resto_sh
    sh_no = no_obs / no_obs.sum(1, keepdims=True)
    obs_sh = np.clip(sh_no + rng.standard_normal((n, len(KEYS))) * OBS_DESVIO / 100, 5e-4, None)
    obs_sh /= obs_sh.sum(1, keepdims=True)
    final = no_obs + (obs * (1 - BLANK_NULL))[:, None] * obs_sh
    o = np.sort(no_obs, 1)
    definido = float(np.mean(o[:, -1] - o[:, -2] > obs))
    formulas, consejo = resumen(final)
    return {
        "hora": c["hora"], "tweet_id": c.get("tweet_id"), "fuente": c.get("fuente", ""),
        "mesas_escrutadas": c.get("mesas_escrutadas"), "mesas_total": c.get("mesas_total"),
        "votos_contados": int(C), "total_informe": c.get("total"), "observados_informados": int(obs_inf),
        "blanco": c.get("blanco"), "anulados": c.get("anulados"),
        "fraccion_escrutada": round(float(np.median(f)), 3),
        "contado": {k: {"votos": int(v), "pct": round(float(s * 100), 2)} for k, v, s in zip(KEYS, cont, share_c)},
        "listas": c.get("listas") or {},
        "p_presidente_sin_observados": round(definido, 3),
        "formulas": formulas, "consejo": consejo,
    }


def en_vivo(cortes, n=N_SIM, seed=11):
    rng = np.random.default_rng(seed)
    hist = []
    for i, c in enumerate(cortes):
        if c["tipo"] != "escrutinio":
            continue
        tot = total_esperado(cortes[: i + 1], rng, n)
        hist.append(proyectar_corte(c, tot, n, rng))
    return (hist[-1] if hist else None), hist


def historia():
    res = list(csv.DictReader(open(ROOT / "data/base/resultados_historicos.csv", encoding="utf-8")))
    pad = list(csv.DictReader(open(ROOT / "data/base/padron_participacion.csv", encoding="utf-8")))
    return {"resultados": [{k: r[k] for k in ("anio", "candidato", "votos", "pct_sobre_votantes", "consejeros", "fuente")}
                           for r in res],
            "padron": pad,
            "noche_2023": [  # El País en vivo 18-19/11/2023; Telenoche; informes de @OficialCAP; Montevideo Portal 22/11/2023
                {"hora": "13:00", "texto": "3.901 votos emitidos (@OficialCAP)"},
                {"hora": "15:30", "texto": "8.501 votos emitidos"},
                {"hora": "18:30", "texto": "11.872 votos emitidos"},
                {"hora": "20:00", "texto": "Cierre de mesas en el Palacio y en el interior"},
                {"hora": "21:15", "texto": "1.er informe oficial: 21 de 64 mesas, 1.738 votos. Ruglio 706, Evaristo 545, Novick 177, Tealdi 39"},
                {"hora": "21:45", "texto": "2.º informe: 40 de 64 mesas, 6.397 votos. Ruglio 2.484, Evaristo 2.039, Novick 723, Tealdi 136"},
                {"hora": "21:55", "texto": "Ruglio celebra la reelección"},
                {"hora": "22:20", "texto": "Primario completo: 13.051 votos. Ruglio 5.331, Evaristo 4.633, Novick 1.733, Tealdi 289; 1.000 observados"},
                {"hora": "mié 22/11 18:00", "texto": "Final con 987 observados: Ruglio 5.710 (43,8 %), Evaristo 5.025 (38,5 %). Consejo 5-5-1"},
            ]}


def run(cortes_path=LIVE, out_dir=OUT, extra=None):
    cortes = leer_cortes(cortes_path)
    tot = total_esperado(cortes, np.random.default_rng(3), N_SIM)
    actual, hist = en_vivo(cortes)
    estado = "previa"
    ahora = datetime.now(timezone(timedelta(hours=-3)))  # Montevideo
    dia = ahora.replace(year=2026, month=12, day=12)
    if ahora >= dia.replace(hour=20, minute=0, second=0) and ahora.date() >= dia.date():
        estado = "cerrado"  # urnas cerradas, sin informe todavía
    elif ahora >= dia.replace(hour=10, minute=0, second=0) or any(c["tipo"] == "participacion" for c in cortes):
        estado = "votacion"
    if actual:
        estado = "escrutinio_completo" if actual["mesas_escrutadas"] and actual["mesas_total"] and \
            actual["mesas_escrutadas"] >= actual["mesas_total"] else "escrutinio"
    doc = {
        "actualizado": datetime.now().astimezone().isoformat(timespec="seconds"),
        "estado": estado,
        "eleccion": {"nombre": "Elecciones del Club Atlético Peñarol 2026", "fecha": "2026-12-12",
                     "horario": "10:00 a 20:00", "padron": PADRON, "mesas": 65,
                     "fuente": "peñarol.org (listas autorizadas); El País 11/12/2026 (padrón y mesas)"},
        "formulas_meta": {k: {"nombre": v[0], "listas": v[1], "color": v[2]} for k, v in FORMULAS.items()},
        "votantes_esperados": {"mediana": int(np.median(tot)), "p10": int(np.percentile(tot, 10)),
                               "p90": int(np.percentile(tot, 90))},
        "participacion": [{"hora": c["hora"], "votos": c["votos_emitidos"], "fuente": c.get("fuente", "")}
                          for c in cortes if c["tipo"] == "participacion"],
        "ritmo_2023": [{"hora": h, "votos": round(f * 13051)} for h, f in RITMO_2023.items()] +
                      [{"hora": "20:00", "votos": 13051}],
        "previa": previa(),
        "encuestas": leer_encuestas(),
        "historia": historia(),
        "vivo": actual,
        **(extra or {}),
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, obj in (("data.json", doc), ("history.json", hist)):
        tmp = out_dir / (name + ".tmp")
        tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(out_dir / name)
    return doc


if __name__ == "__main__":
    d = run(Path(sys.argv[1]) if len(sys.argv) > 1 else LIVE)
    blo = d["vivo"] or d["previa"]
    print(d["estado"], "· votantes esperados", d["votantes_esperados"])
    for f in blo["formulas"]:
        print(f"  {f['nombre']:26s} {f['pct']:5.1f} [{f['p10']:4.1f}-{f['p90']:4.1f}]  P(pres) {f['p_presidente']:.2f}"
              f"  consejeros {f['consejeros_med']}")
    print("  consejo más probable:", blo["consejo"])
