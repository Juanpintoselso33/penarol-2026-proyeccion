"""Lector de respaldo de los "en vivo" de prensa: baja cada URL cada N segundos (un hilo, backoff con Retry-After),
busca "N mesas" y el % de cada candidato y, si cambió, lo anota en data/live/sugerencias.jsonl con la línea de
`cargar.py` lista para copiar. NO carga solo: los en vivo mezclan cortes oficiales, rumores y conteos propios
(en 2023 Sport 890 dio un conteo propio a las 21:30), así que la carga la confirma una persona.

    uv run --python 3.12 --with tqdm python model/prensa.py URL [URL ...] --cada 90

URLs candidatas para el 12/12 (se conocen recién ese día): el "en vivo" de El País/Ovación, Montevideo Portal,
El Observador/Referí. La fuente oficial (imágenes de @OficialCAP en X) se lee con el Chrome de Juan.
"""
import argparse
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

sys.path.insert(0, os.path.expanduser("~/.claude/tools"))
from claude_tqdm import tqdm  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SUG = ROOT / "data" / "live" / "sugerencias.jsonl"
NOMBRES = {"damiani": r"Damiani", "solomita": r"Solomita", "evaristo": r"Evaristo|E\. González",
           "sanchez": r"S(?:antiago)?\.? S[áa]nchez", "garcia": r"(?:Freddy )?Garc[íi]a"}
PCT = r"[^%\n]{0,60}?(\d{1,2}(?:[.,]\d{1,2})?)\s?%"


def bajar(url, intento=0):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (proyeccion-electoral; lectura cada 90 s)"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        if e.code in (429, 503) and intento < 4:
            espera = int(e.headers.get("Retry-After") or 30 * 2**intento)
            time.sleep(min(espera, 300))
            return bajar(url, intento + 1)
        raise


def extraer(texto):
    t = re.sub(r"<[^>]+>", " ", html.unescape(texto))
    t = re.sub(r"[ \t]+", " ", t)
    out = {}
    m = re.search(r"(\d{1,2})\s+(?:de las\s+)?(?:\d{1,2}\s+)?mesas", t)
    if m:
        out["mesas"] = int(m.group(1))
    for k, rx in NOMBRES.items():
        m = re.search(f"(?:{rx}){PCT}", t)
        if m:
            out[k] = float(m.group(1).replace(",", "."))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("urls", nargs="+")
    ap.add_argument("--cada", type=int, default=90)
    ap.add_argument("--vueltas", type=int, default=200)
    a = ap.parse_args()
    SUG.parent.mkdir(parents=True, exist_ok=True)
    ultimo = {}
    bar = tqdm(range(a.vueltas), desc="prensa", unit="vuelta")
    for _ in bar:
        for u in a.urls:
            try:
                d = extraer(bajar(u))
            except Exception as e:  # noqa: BLE001 — el lector sigue aunque una fuente falle
                bar.log(f"{u}: {e}")
                continue
            if len(d) >= 3 and d != ultimo.get(u):
                ultimo[u] = d
                hora = datetime.now().strftime("%H:%M")
                cmd = (f"python model/cargar.py esc {hora} " + (f"--mesas {d['mesas']} " if "mesas" in d else "")
                       + " ".join(f"{k}={v}" for k, v in d.items() if k != "mesas") + f' --fuente "{u}"')
                with open(SUG, "a", encoding="utf-8") as fh:
                    fh.write(json.dumps({"hora": hora, "url": u, "datos": d, "cargar": cmd}, ensure_ascii=False) + "\n")
                bar.log("NUEVO: " + cmd)
            bar.status(f"{len(ultimo)} fuentes con datos")
        time.sleep(a.cada)


if __name__ == "__main__":
    main()
