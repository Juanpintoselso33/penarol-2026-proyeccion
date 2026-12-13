"""Un ciclo de la noche (lo corre launchd cada 2 min vía scripts/ciclo.sh): leer X -> proyectar -> publicar.

- Colector: model/collect_x.py (Chrome de Juan). Si falla, el ciclo igual reproyecta y publica lo que hay.
- Publicación: copia data.json e history.json a la rama `datos` (worktree ../penarol-2026-datos) y empuja sólo si
  cambiaron los datos (no por el sello de hora). La página lee esa rama por commit (common.js).
- Latido: cada 10 min empuja aunque no haya cortes nuevos, para que la página muestre «última revisión».

    uv run --python 3.12 --with numpy python model/live.py [--sin-x] [--sin-push]
"""
import argparse
import json
import shutil
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import project as P  # noqa: E402

ROOT = P.ROOT
DATOS = ROOT.parent / "penarol-2026-datos"
UY = timezone(timedelta(hours=-3))
LATIDO = ROOT / "data" / "live" / "ultimo_push"
FILES = ["data.json", "history.json"]


def log(msg):
    line = datetime.now(UY).strftime("%H:%M:%S ") + msg
    print(line, flush=True)
    with open(ROOT / "logs" / "live.log", "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def sin_sello(p):
    d = json.loads(p.read_text(encoding="utf-8"))
    if isinstance(d, dict):
        d.pop("actualizado", None)
        d.pop("ciclo", None)
    return json.dumps(d, sort_keys=True)


def publicar(forzar):
    cambio = forzar
    for f in FILES:
        src, dst = P.OUT / f, DATOS / f
        if not dst.exists() or sin_sello(src) != sin_sello(dst):
            cambio = True
    if not cambio:
        return False
    for f in FILES:
        shutil.copy(P.OUT / f, DATOS / f)
    g = ["git", "-C", str(DATOS)]
    subprocess.run(g + ["add"] + FILES, check=True)
    r = subprocess.run(g + ["commit", "-q", "-m", "Datos " + datetime.now(UY).strftime("%d/%m %H:%M")],
                       capture_output=True, text=True)
    # empujar aunque no haya commit nuevo: si un push anterior falló (13/12 01:21, sin DNS),
    # el commit quedó local y hay que mandarlo igual; una falla de red no tumba el ciclo
    try:
        subprocess.run(g + ["push", "-q", "origin", "datos"], check=True, timeout=90,
                       capture_output=True, text=True)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
        print("push falló:", (getattr(e, "stderr", "") or str(e)).strip()[:200], flush=True)
        return False
    LATIDO.write_text(str(time.time()))
    return r.returncode == 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sin-x", action="store_true")
    ap.add_argument("--sin-push", action="store_true")
    a = ap.parse_args()
    (ROOT / "logs").mkdir(exist_ok=True)
    estado_x = "sin leer"
    if not a.sin_x:
        try:
            import collect_x
            n = collect_x.ciclo(datetime(2026, 12, 12, 9, 0, tzinfo=UY))
            estado_x = f"ok, {n} cortes nuevos"
        except Exception as e:  # noqa: BLE001 — seguir publicando lo que haya
            estado_x = f"error: {str(e)[:160]}"
            log("colector X: " + estado_x)
    pend = P.ROOT / "data" / "live" / "pendientes.json"
    n_pend = len(json.loads(pend.read_text())) if pend.exists() else 0
    d = P.run(extra={"ciclo": {"hora": datetime.now(UY).strftime("%H:%M:%S"), "colector_x": estado_x,
                               "informes_pendientes_de_verificacion": n_pend}})
    latido = (not LATIDO.exists()) or time.time() - float(LATIDO.read_text() or 0) > 600
    pub = False if a.sin_push else publicar(latido)
    log(f"estado={d['estado']} x={estado_x} pendientes={n_pend} publicado={pub}")


if __name__ == "__main__":
    main()
