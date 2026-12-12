#!/bin/zsh
# Lo llama launchd (com.juan.penarol-live) cada 120 s. Sólo actúa en la ventana de la elección.
export PATH="/Users/juan/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"
cd /Users/juan/dev/penarol-2026-proyeccion || exit 1
AHORA=$(TZ=America/Montevideo date +%Y%m%d%H%M)
[[ $AHORA -lt 202612120930 || $AHORA -gt 202612130300 ]] && exit 0
# que la Mac no se duerma durante la noche (una sola instancia)
pgrep -f "caffeinate -dims -t 3600" >/dev/null || (caffeinate -dims -t 3600 &)
# un ciclo por vez (la lectura de una imagen puede tardar más de 2 min)
exec /usr/bin/lockf -t 0 /Users/juan/dev/penarol-2026-proyeccion/data/live/.lock \
  uv run --python 3.12 --with numpy python model/live.py >> logs/launchd.out 2>&1
