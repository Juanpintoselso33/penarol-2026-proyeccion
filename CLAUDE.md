# Proyección — elecciones del Club Atlético Peñarol, sábado 12-dic-2026 (10 a 20 h)

Hermano de `~/dev/{brasil,bps,espana,midterms}-2026-proyeccion`. Relevamiento y supuestos: `REPORTE.md`.
Sitio: https://juanpintoselso33.github.io/penarol-2026-proyeccion/ (gh-pages; datos en la rama `datos`).

- **Fuente en vivo: @OficialCAP en X.** No hay API ni datos por mesa. Durante el día tuitea la participación en
  texto; desde el cierre, imágenes de «informe oficial de escrutinio primario» con votos por fórmula y por lista,
  blancos, anulados, observados, total y «N mesas de un total de M» (ejemplos reales en `data/raw/ensayo2023/`).
  El club avisó el 9/12 que los observados se cuentan entre domingo y lunes: el sábado no hay resultado final.
- **Circuito automático:** launchd `com.juan.penarol-live` cada 120 s → `scripts/ciclo.sh` (ventana 12/12 09:30 a
  15/12 00:00, lock, caffeinate) → `model/live.py`: `collect_x.py` (Chrome de Juan por AppleScript, pestaña
  x.com/OficialCAP) → `ocr.py` (`claude -p` lee la imagen; se valida la aritmética) → `project.py` → push a la rama
  `datos` (worktree `../penarol-2026-datos`) sólo si cambian los datos, más un latido cada 10 min.
  Lo que no valida queda en `data/live/pendientes.json` y no se carga. Logs: `logs/live.log`, `logs/collect.log`.
- **Carga manual de respaldo:** `uv run --python 3.12 --with numpy python model/cargar.py esc 21:15 --mesas 21
  damiani=520 solomita=380 evaristo=450 sanchez=150 garcia=70 --observados 250 --total 1827`; `cargar.py deshacer`.
- Modelo: `model/project.py` (contado + resto con desvío K=5 pts + observados aparte; K calibrado con los informes de
  2023). Reparto: `model/seats.py` (D'Hondt entre fórmulas que superan válidos/11; reproduce 2017, 2020 y 2023).
  Ensayo: `model/rehearse.py` → `research/ensayo_2023.md`.
- Tablero: `dash/` (pestañas En vivo, Previa, Encuestas con promediador, Historia, Metodología). Para publicar
  cambios: copiar `dash/*` a `../penarol-2026-pages` y empujar gh-pages. Local: `python3 -m http.server 8765` en
  la raíz → http://localhost:8765/dash/ (lee `data/out/`; `?base=/data/out_prueba/` para datos de prueba).
- Python: `uv run --python 3.12 --with numpy [--with tqdm] python model/…`.

Reglas: todo número con fuente (o [SIN FUENTE]); procesos largos con claude_tqdm y en background; nada en /tmp;
lectores con un hilo y backoff; siempre todas las fórmulas en tabla, gráfico e intervalo. Sitio sin logo ni marca
del club: es independiente.

Decisión 12/12/2026 (Juan): publicado como los hermanos (página + datos + actualización automática). Reemplaza la
decisión anterior de dejarlo local.
