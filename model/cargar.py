"""Carga manual de respaldo (si el colector de X falla o un informe queda pendiente de verificación).

    python model/cargar.py part 13:00 4100 [--fuente "@OficialCAP"]
    python model/cargar.py esc 21:15 --mesas 21 [--total-mesas 65] damiani=520 solomita=380 evaristo=450 \
        sanchez=150 garcia=70 --observados 250 --blanco 3 --anulados 4 --total 1827 [--fuente ...]
    python model/cargar.py deshacer | ver

Escribe data/live/cortes.json (el mismo archivo que usa el colector) y reproyecta data/out/.
El ciclo de launchd lo publica en su próxima vuelta (≤ 2 min).
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import project as P  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("accion", choices=["part", "esc", "deshacer", "ver"])
    ap.add_argument("hora", nargs="?")
    ap.add_argument("resto", nargs="*")
    ap.add_argument("--mesas", type=int)
    ap.add_argument("--total-mesas", type=int, default=65)
    ap.add_argument("--observados", type=int, default=0)
    ap.add_argument("--blanco", type=int, default=0)
    ap.add_argument("--anulados", type=int, default=0)
    ap.add_argument("--total", type=int)
    ap.add_argument("--fuente", default="carga manual")
    a = ap.parse_args()
    cortes = P.leer_cortes()
    if a.accion == "deshacer":
        cortes = cortes[:-1]
    elif a.accion == "part":
        cortes.append({"tipo": "participacion", "hora": a.hora, "votos_emitidos": int(a.resto[0].replace(".", "")),
                       "fuente": a.fuente})
    elif a.accion == "esc":
        f = {}
        for kv in a.resto:
            k, v = kv.split("=")
            if k not in P.KEYS:
                sys.exit(f"fórmula desconocida: {k} (usar {', '.join(P.KEYS)})")
            f[k] = int(v.replace(".", ""))
        if set(f) != set(P.KEYS):
            sys.exit(f"faltan fórmulas: {set(P.KEYS) - set(f)}")
        tot = a.total or sum(f.values()) + a.observados + a.blanco + a.anulados
        cortes.append({"tipo": "escrutinio", "hora": a.hora, "mesas_escrutadas": a.mesas, "mesas_total": a.total_mesas,
                       "formulas": f, "blanco": a.blanco, "anulados": a.anulados, "observados": a.observados,
                       "total": tot, "listas": {}, "fuente": a.fuente})
    if a.accion != "ver":
        P.LIVE.parent.mkdir(parents=True, exist_ok=True)
        P.LIVE.write_text(json.dumps(cortes, ensure_ascii=False, indent=1), encoding="utf-8")
    for c in cortes:
        print(c["tipo"], c["hora"], c.get("formulas") or c.get("votos_emitidos"))
    d = P.run()
    for x in (d["vivo"] or d["previa"])["formulas"]:
        print(f"  {x['nombre']:26s} {x['pct']:5.1f} [{x['p10']:4.1f}-{x['p90']:4.1f}]  P(pres) {x['p_presidente']:.2f}")


if __name__ == "__main__":
    main()
