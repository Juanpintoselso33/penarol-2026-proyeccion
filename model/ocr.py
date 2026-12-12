"""Lee una imagen de «informe oficial de escrutinio primario» de @OficialCAP y devuelve JSON validado.

Formato real (2023, data/raw/ensayo2023/informe1_2023.jpg): «N Mesas de un total de M»; tabla de fórmulas con
VOTOS y %, EN BLANCO, ANULADOS, OBSERVADOS, TOTAL; tabla de LISTAS con VOTOS (incluye «LEMA X-Y») y TOTAL.
La lectura la hace `claude -p` (visión) y después se valida la aritmética: fórmulas + blanco + anulados + observados
= TOTAL, y suma de listas = TOTAL de listas. Si no cierra, se reintenta una vez y si sigue sin cerrar se marca
`valido: false` (el colector no la carga sola).

    uv run --python 3.12 python model/ocr.py data/raw/ensayo2023/informe1_2023.jpg
"""
import json
import re
import subprocess
import sys
from pathlib import Path

PROMPT = """Leé la imagen {img} con la herramienta Read. Es un informe de escrutinio de una elección de club.
Devolvé SOLO un objeto JSON (sin texto alrededor, sin ```), con exactamente estas claves:
{{"es_informe": true/false, "titulo": "...", "mesas_escrutadas": int o null, "mesas_total": int o null,
 "formulas": [{{"nombre": "TEXTO TAL CUAL", "votos": int}}], "blanco": int, "anulados": int, "observados": int,
 "total": int, "listas": [{{"lista": "TEXTO TAL CUAL", "votos": int}}], "total_listas": int o null,
 "votos_emitidos_participacion": int o null}}
Si la imagen no es un informe de escrutinio (por ejemplo un dato de participación «se han emitido N votos»),
poné es_informe=false y completá votos_emitidos_participacion si aparece. Copiá los números exactos; no calcules."""


def leer(img: Path, modelo="sonnet") -> dict:
    r = subprocess.run(
        ["claude", "-p", "--model", modelo, "--allowedTools", "Read", "--output-format", "text",
         PROMPT.format(img=str(img.resolve()))],
        capture_output=True, text=True, timeout=240, cwd=str(img.resolve().parent), stdin=subprocess.DEVNULL)
    m = re.search(r"\{.*\}", r.stdout, re.S)
    if not m:
        raise RuntimeError(f"sin JSON: {r.stdout[:300]} {r.stderr[:300]}")
    return json.loads(m.group(0))


def validar(d: dict) -> list:
    errores = []
    if not d.get("es_informe"):
        return errores
    s = sum(f["votos"] for f in d["formulas"]) + d.get("blanco", 0) + d.get("anulados", 0) + d.get("observados", 0)
    if s != d.get("total"):
        errores.append(f"fórmulas+blanco+anulados+observados={s} != total {d.get('total')}")
    if d.get("listas") and d.get("total_listas") is not None:
        sl = sum(x["votos"] for x in d["listas"])
        if sl != d["total_listas"]:
            errores.append(f"suma listas={sl} != total listas {d['total_listas']}")
    if d.get("mesas_escrutadas") is not None and d.get("mesas_total") and d["mesas_escrutadas"] > d["mesas_total"]:
        errores.append("mesas escrutadas > total")
    return errores


def leer_validado(img: Path) -> dict:
    ultimo = None
    for modelo in ("sonnet", "opus"):
        d = leer(img, modelo)
        d["errores"] = validar(d)
        d["valido"] = not d["errores"]
        d["modelo"] = modelo
        if d["valido"]:
            return d
        ultimo = d
    return ultimo


if __name__ == "__main__":
    print(json.dumps(leer_validado(Path(sys.argv[1])), ensure_ascii=False, indent=1))
