"""Reparto de los 11 cargos del Consejo Directivo de Peñarol.

Regla reconstruida (no leída en el Reglamento General): cociente = válidos / 11 (art. 136, citado por El País
18/11/2023); las fórmulas por debajo del cociente quedan afuera; entre las que lo superan, D'Hondt.
`python model/seats.py` verifica que reproduce los consejos de 2014, 2017, 2020 y 2023 (data/base/).
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEATS = 11


def dhondt_umbral(votos: dict, validos: float | None = None, n: int = SEATS) -> dict:
    validos = validos if validos is not None else sum(votos.values())
    cociente = validos / n
    elegibles = {k: v for k, v in votos.items() if v >= cociente}
    if not elegibles:  # caso degenerado: nadie llega al cociente
        elegibles = dict(votos)
    cocientes = sorted(((v / d, k) for k, v in elegibles.items() for d in range(1, n + 1)), reverse=True)
    out = {k: 0 for k in votos}
    for _, k in cocientes[:n]:
        out[k] += 1
    return out


def verificar():
    rows = list(csv.DictReader(open(ROOT / "data/base/resultados_historicos.csv", encoding="utf-8")))
    ok = True
    for anio in ("2014", "2017", "2020", "2023"):
        rs = [r for r in rows if r["anio"] == anio and r["consejeros"] != ""]
        votos = {r["candidato"]: int(r["votos"]) for r in rs}
        real = {r["candidato"]: int(r["consejeros"]) for r in rs}
        calc = dhondt_umbral(votos)
        flag = "OK " if calc == real else "MAL"
        ok &= calc == real
        print(anio, flag, {k: (calc[k], real[k]) for k in votos})
    return ok


if __name__ == "__main__":
    raise SystemExit(0 if verificar() else 1)
