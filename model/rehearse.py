"""Ensayo con la noche real del 18-nov-2023: participación de día + 2 informes oficiales leídos por ocr.py +
primario completo (data/base/cortes_2023.json), contra el final oficial con observados. Más 300 noches sintéticas
con sesgo de orden. Escribe research/ensayo_2023.md.

    uv run --python 3.12 --with numpy --with tqdm python model/rehearse.py
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.expanduser("~/.claude/tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from claude_tqdm import tqdm  # noqa: E402
import project as P  # noqa: E402

ROOT = P.ROOT
K23 = ["ruglio", "evaristo", "novick", "tealdi"]
FINAL23 = {"ruglio": 5710, "evaristo": 5025, "novick": 1921, "tealdi": 316}  # Montevideo Portal 22/11/2023
SEATS23 = {"ruglio": 5, "evaristo": 5, "novick": 1, "tealdi": 0}


def usar_2023():
    P.KEYS[:] = K23
    P.FORMULAS.clear()
    P.FORMULAS.update({k: (k.capitalize(), "", "#888") for k in K23})
    P.PADRON = 26513


def ensayo_real(cortes):
    _, hist = P.en_vivo(cortes)
    tot = sum(FINAL23.values())
    L = ["| Corte | Votos contados | f (votos) | Fórmula | Contado % | Proyección [10-90] | Final | P(pres.) | Consejo proy./real |",
         "|---|---|---|---|---|---|---|---|---|"]
    dentro = n = 0
    for h in hist:
        for f in h["formulas"]:
            real = FINAL23[f["key"]] / tot * 100
            ok = f["p10"] <= real <= f["p90"]
            dentro, n = dentro + ok, n + 1
            L.append(f"| {h['hora']} ({h['mesas_escrutadas']}/{h['mesas_total']} mesas) | {h['votos_contados']} | "
                     f"{h['fraccion_escrutada']:.2f} | {f['key']} | {h['contado'][f['key']]['pct']} | "
                     f"{f['pct']} [{f['p10']}-{f['p90']}] | {real:.1f} {'✓' if ok else '✗'} | {f['p_presidente']:.2f} | "
                     f"{h['consejo']['reparto'][f['key']]}/{SEATS23[f['key']]} |")
    return L, dentro, n


def ensayo_sintetico(base_cortes, noches=300, seed=5):
    rng = np.random.default_rng(seed)
    base = np.array([FINAL23[k] for k in K23], float)
    base /= base.sum()
    res = {0.12: [0, 0, 0], 0.45: [0, 0, 0], 0.9: [0, 0, 0]}
    part = [c for c in base_cortes if c["tipo"] == "participacion"]
    for _ in tqdm(range(noches), desc="ensayo sintético", unit="noche"):
        verdad = np.clip(base + rng.normal(0, 0.06, len(base)), 0.005, None)
        verdad /= verdad.sum()
        for f in res:
            j = rng.integers(len(base))
            visto = verdad.copy()
            visto[j] += 0.05 * (1 - f) * rng.uniform(0.3, 1.6) * rng.choice([-1, 1])
            visto = np.clip(visto, 0.001, None)
            visto /= visto.sum()
            C = f * 12050 * 0.9945
            c = {"tipo": "escrutinio", "hora": "21:30", "mesas_escrutadas": int(64 * f), "mesas_total": 64,
                 "formulas": {k: int(v * C) for k, v in zip(K23, visto)}, "observados": 1000 if f > 0.3 else 300,
                 "total": None}
            _, hist = P.en_vivo(part + [c], n=4000, seed=int(rng.integers(1e9)))
            fs = hist[-1]["formulas"]
            for x, v in zip(fs, verdad * 100):
                res[f][0] += x["p10"] <= v <= x["p90"]
                res[f][1] += 1
            res[f][2] += int(np.argmax([x["pct"] for x in fs]) == np.argmax(verdad))
    return {f: (a / b, w / noches) for f, (a, b, w) in res.items()}


if __name__ == "__main__":
    usar_2023()
    cortes = json.loads((ROOT / "data/base/cortes_2023.json").read_text(encoding="utf-8"))
    L, dentro, n = ensayo_real(cortes)
    sint = ensayo_sintetico(cortes)
    txt = ["# Ensayo con la noche de 2023 (Ruglio vs. Evaristo)", "",
           "Cortes reales: participación de @OficialCAP (13:00, 15:30, 18:30), informes oficiales 1 y 2 (imágenes de X",
           "leídas por `model/ocr.py`, aritmética validada) y el primario completo de El País. Final: Montevideo Portal",
           "22/11/2023 con 987 observados. Porcentajes sobre votos a fórmulas. K=5 se calibró con esta misma noche:",
           "la cobertura real es optimista; mirar el ensayo sintético.", "", *L, "",
           f"Cobertura del intervalo 10-90 en la noche real: {dentro}/{n}.", "",
           "## Ensayo sintético (300 noches con sesgo de orden de 5·(1-f)·U(0,3; 1,6) pts sobre una fórmula)", "",
           "| f (votos contados) | Cobertura 10-90 (ideal 0,80) | Ganador acertado |", "|---|---|---|",
           *[f"| {f} | {c:.2f} | {a:.2f} |" for f, (c, a) in sint.items()]]
    (ROOT / "research" / "ensayo_2023.md").write_text("\n".join(txt) + "\n", encoding="utf-8")
    print("\n".join(txt))
