"""Colector de @OficialCAP vía el Chrome de Juan (X pide sesión; patrón AppleScript de espana/model/collect.py).

Cada corrida:
  1. Busca una pestaña https://x.com/OficialCAP (si no hay, la abre), la recarga y lee los tuits del perfil:
     id, texto e ids de imágenes (pbs.twimg.com/media/<id>, públicas sin sesión).
  2. Tuits nuevos desde el 12/12 09:00 (hora por el snowflake del id):
     - texto «se han emitido N votos» / «hasta la hora HH:MM» -> corte de participación;
     - imágenes -> se bajan a data/raw/2026/ y se leen con ocr.py; un informe de escrutinio válido
       (aritmética cerrada, fórmulas reconocidas, total y mesas que no retroceden) -> corte de escrutinio.
     Lo que no valida va a data/live/pendientes.json y NO se carga.
  3. Escribe data/live/cortes.json y data/live/vistos.json. Devuelve True si hubo cortes nuevos.

    uv run --python 3.12 python model/collect_x.py [--desde 2026-12-12T09:00]
"""
import argparse
import json
import re
import subprocess
import sys
import time
import unicodedata
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ocr  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
LIVE = ROOT / "data" / "live"
RAW = ROOT / "data" / "raw" / "2026"
UY = timezone(timedelta(hours=-3))
PERFIL = "https://x.com/OficialCAP"

APPLESCRIPT = '''
on run argv
  set js to item 1 of argv
  tell application "Google Chrome"
    repeat with w in windows
      repeat with t in tabs of w
        if URL of t starts with "https://x.com/OficialCAP" or URL of t is "https://x.com/explore" then
          return execute t javascript js
        end if
      end repeat
    end repeat
    if (count of windows) = 0 then make new window
    tell window 1 to make new tab with properties {URL:"https://x.com/OficialCAP"}
  end tell
  return "NOTAB"
end run
'''

LEER = r"""JSON.stringify([...document.querySelectorAll('article')].map(a=>{
 const st=[...a.querySelectorAll('a[href*="/status/"]')].map(x=>x.getAttribute('href')).find(h=>/^\/OficialCAP\/status\/\d+$/.test(h));
 return {id:st?st.split('/').pop():null, txt:(a.querySelector('div[lang]')?.innerText||''),
   media:[...new Set([...a.querySelectorAll('img')].map(i=>i.src.split('?')[0]).filter(s=>s.includes('/media/')).map(s=>s.split('/').pop()))]};
}).filter(t=>t.id))"""


def log(msg):
    line = datetime.now(UY).strftime("%H:%M:%S ") + msg
    print(line, flush=True)
    (ROOT / "logs").mkdir(exist_ok=True)
    with open(ROOT / "logs" / "collect.log", "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def js(code):
    r = subprocess.run(["osascript", "-e", APPLESCRIPT, code], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip()[:300])
    return r.stdout.rstrip("\n")


def nav(path):
    return f"history.pushState({{}},'','{path}');dispatchEvent(new PopStateEvent('popstate'));'ok'"


def leer_perfil():
    # Nada de location.reload(): tras una recarga X tarda minutos en dejar de «cargar» y Chrome
    # retiene cada execute javascript hasta entonces (12/12 09:3x, timeouts de 40 y 120 s).
    # Navegación interna de la SPA ida y vuelta: X vuelve a pedir el timeline sin recargar la pestaña.
    if js("'ok'") == "NOTAB":  # la pestaña recién se creó: dejar que cargue una vez
        time.sleep(20)
    # dos llamadas separadas, sin setTimeout: Chrome frena los timers de ventanas en segundo plano y
    # el execute javascript siguiente quedaba esperando 80-120 s (12/12 10:03)
    js(nav("/explore"))
    time.sleep(3)
    js(nav("/OficialCAP"))
    time.sleep(6)
    if js("document.querySelectorAll('article').length+''") == "0":  # SPA trabada: carga completa
        js("location.href='https://x.com/OficialCAP';'ok'")
        time.sleep(25)
    tuits = {}
    for y in (0, 1500, 3000):  # el timeline es virtual: juntar varias alturas
        js(f"window.scrollTo(0,{y});'ok'")
        time.sleep(2.5)
        out = js(LEER)
        if out and out != "NOTAB":
            for t in json.loads(out):
                # el club escribe con letras negrita Unicode (𝗜𝗡𝗙𝗢𝗥𝗠𝗘): NFKC las vuelve texto normal
                t["txt"] = unicodedata.normalize("NFKC", t["txt"])
                tuits[t["id"]] = t
    js("window.scrollTo(0,0);'ok'")
    return list(tuits.values())


def hora_tuit(tid):
    ms = (int(tid) >> 22) + 1288834974657
    return datetime.fromtimestamp(ms / 1000, UY)


def clave_formula(nombre):
    n = nombre.upper().replace("Á", "A").replace("Í", "I")
    for clave, rx in (("damiani", "DAMIANI|RUIBAL"), ("solomita", "SOLOMITA|TROSTCH"), ("sanchez", "SANCHEZ"),
                      ("evaristo", "GUERRA|EVARISTO"), ("garcia", "GARCIA|GEDANKE")):
        if re.search(rx, n):
            return clave
    return None


def participacion(txt):
    if not re.search(r"emitid|votaron|han votado|sufragaron", txt, re.I):
        return None
    m = re.search(r"(\d{1,2}(?:\.\d{3})+|\d{3,5})\s+(?:votos|socios|sufragios)", txt)
    h = re.search(r"hora\s+(\d{1,2})[:.](\d{2})", txt)
    if not m:
        return None
    return {"votos": int(m.group(1).replace(".", "")), "hora": f"{int(h.group(1)):02d}:{h.group(2)}" if h else None}


def bajar(media_id):
    RAW.mkdir(parents=True, exist_ok=True)
    p = RAW / f"{media_id}.jpg"
    if not p.exists():
        req = urllib.request.Request(f"https://pbs.twimg.com/media/{media_id}?format=jpg&name=large",
                                     headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            p.write_bytes(r.read())
    return p


def cargar_json(p, defecto):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else defecto


def guardar_json(p, obj):
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(p)


def ciclo(desde):
    LIVE.mkdir(parents=True, exist_ok=True)
    cortes = cargar_json(LIVE / "cortes.json", [])
    vistos = set(cargar_json(LIVE / "vistos.json", []))
    pendientes = cargar_json(LIVE / "pendientes.json", [])
    nuevos = 0
    for t in sorted(leer_perfil(), key=lambda x: int(x["id"])):
        if t["id"] in vistos or hora_tuit(t["id"]) < desde:
            continue
        h = hora_tuit(t["id"]).strftime("%H:%M")
        p = participacion(t["txt"])
        if p and not t["media"]:
            cortes.append({"tipo": "participacion", "hora": p["hora"] or h, "votos_emitidos": p["votos"],
                           "tweet_id": t["id"], "fuente": f"@OficialCAP {h}: {t['txt'][:120]}"})
            nuevos += 1
            log(f"participación {p}")
        relevante = re.search(r"escrutinio|escrutad|informe|resultado|votos|datos oficiales|mesas|electo|conteo|primario", t["txt"], re.I)
        for m in (t["media"][:4] if relevante else []):
            img = bajar(m)
            try:
                d = ocr.leer_validado(img)
            except Exception as e:  # noqa: BLE001
                pendientes.append({"tweet_id": t["id"], "media": m, "error": str(e)[:200]})
                log(f"OCR falló {m}: {e}")
                continue
            (RAW / f"{m}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
            if not d.get("es_informe"):
                if d.get("votos_emitidos_participacion") and p:
                    cortes.append({"tipo": "participacion", "hora": p["hora"] or h,
                                   "votos_emitidos": d["votos_emitidos_participacion"], "tweet_id": t["id"],
                                   "fuente": f"@OficialCAP {h} (imagen)"})
                    nuevos += 1
                continue
            formulas = {clave_formula(f["nombre"]): f["votos"] for f in d["formulas"]}
            ultimo = [c for c in cortes if c["tipo"] == "escrutinio"]
            problemas = list(d["errores"])
            if None in formulas or len(formulas) != 5:
                problemas.append(f"fórmulas no reconocidas: {[f['nombre'] for f in d['formulas']]}")
            if ultimo and (d["total"] or 0) < (ultimo[-1].get("total") or 0):
                problemas.append("el total retrocede respecto del corte anterior")
            if problemas:
                pendientes.append({"tweet_id": t["id"], "media": m, "problemas": problemas, "lectura": d})
                log(f"informe NO cargado {m}: {problemas}")
                continue
            cortes.append({"tipo": "escrutinio", "hora": h, "tweet_id": t["id"],
                           "mesas_escrutadas": d["mesas_escrutadas"], "mesas_total": d["mesas_total"],
                           "formulas": formulas, "blanco": d["blanco"], "anulados": d["anulados"],
                           "observados": d["observados"], "total": d["total"],
                           "listas": {x["lista"]: x["votos"] for x in d["listas"]},
                           "fuente": f"@OficialCAP {h}, imagen {m} (lectura validada, {d['modelo']})"})
            nuevos += 1
            log(f"ESCRUTINIO {d['mesas_escrutadas']}/{d['mesas_total']} mesas, total {d['total']}: {formulas}")
        vistos.add(t["id"])
    guardar_json(LIVE / "cortes.json", cortes)
    guardar_json(LIVE / "vistos.json", sorted(vistos))
    guardar_json(LIVE / "pendientes.json", pendientes)
    return nuevos


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--desde", default="2026-12-12T09:00")
    a = ap.parse_args()
    print("nuevos:", ciclo(datetime.fromisoformat(a.desde).replace(tzinfo=UY)))
