"""Cargar un corte a mano (lo más rápido la noche de la elección) y reproyectar.

Participación (de los tuits de @OficialCAP durante el día):
    python model/cargar.py part 13:00 4100 --fuente "@OficialCAP 13:00"
Escrutinio acumulado, en % (como los informes de 2023) o en votos (si la suma pasa de 100 se toman como votos):
    python model/cargar.py esc 21:15 --mesas 21 --total 65 damiani=31.2 solomita=22 evaristo=25 sanchez=8 garcia=4
Deshacer el último corte:
    python model/cargar.py deshacer

Cada carga reescribe data/out/data.json y history.json (el tablero los relee solo cada 30 s).
"""
import argparse
import csv
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import project as P  # noqa: E402

CAMPOS = ["tipo", "hora", "mesas_escrutadas", "mesas_total", "votos_emitidos", *P.KEYS, "fuente"]


def leer():
    if not P.LIVE.exists():
        return []
    return list(csv.DictReader(open(P.LIVE, encoding="utf-8")))


def escribir(rows):
    P.LIVE.parent.mkdir(parents=True, exist_ok=True)
    tmp = P.LIVE.with_suffix(".tmp")
    with open(tmp, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, CAMPOS)
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, P.LIVE)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("accion", choices=["part", "esc", "deshacer", "ver"])
    ap.add_argument("hora", nargs="?")
    ap.add_argument("resto", nargs="*")
    ap.add_argument("--mesas", type=int)
    ap.add_argument("--total", type=int, default=65)  # 44 Palacio + 2 observados + 19 interior (El País 11/12/2026)
    ap.add_argument("--fuente", default="")
    a = ap.parse_args()
    rows = leer()
    if a.accion == "deshacer":
        rows = rows[:-1]
    elif a.accion == "part":
        rows.append({"tipo": "participacion", "hora": a.hora, "votos_emitidos": a.resto[0], "fuente": a.fuente})
    elif a.accion == "esc":
        r = {"tipo": "escrutinio", "hora": a.hora, "mesas_escrutadas": a.mesas or "", "mesas_total": a.total,
             "fuente": a.fuente}
        for kv in a.resto:
            k, v = kv.split("=")
            if k not in P.KEYS:
                sys.exit(f"fórmula desconocida: {k} (usar {', '.join(P.KEYS)})")
            r[k] = v.replace(",", ".")
        faltan = [k for k in P.KEYS if k not in r]
        if faltan:
            print("aviso: sin dato para", faltan, "(se toman como 0)")
        rows.append(r)
    if a.accion != "ver":
        escribir(rows)
    for r in rows:
        print({k: v for k, v in r.items() if v})
    d = P.run()
    blo = d["vivo"] or d["previa"]
    print("\n", "VIVO" if d["vivo"] else "PREVIA", "· votantes esperados", d["votantes_esperados"]["mediana"])
    for f in blo["formulas"]:
        print(f"  {f['nombre']:26s} {f['pct']:5.1f} [{f['p10']:4.1f}-{f['p90']:4.1f}]  P(pres) {f['p_presidente']:.2f}"
              f"  consejeros {f['consejeros_med']}")
    if d["vivo"]:
        print("  P(presidente definido sin observados):", d["vivo"]["p_presidente_sin_observados"])


if __name__ == "__main__":
    main()
