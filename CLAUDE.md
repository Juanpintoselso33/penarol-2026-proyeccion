# Proyección — elecciones del Club Atlético Peñarol, sábado 12-dic-2026 (10 a 20 h)

Hermano de `~/dev/{brasil,bps,espana,midterms}-2026-proyeccion`. Relevamiento y supuestos: `REPORTE.md`.

- **No hay feed ni datos por mesa.** Fuente oficial: imágenes de «informe oficial de escrutinio primario» que sube
  @OficialCAP a X (2023: 21:15, 21:45, 22:20) y la participación de día (13:00, 15:30, 18:30). Se leen con el Chrome
  de Juan (X pide sesión) y se cargan a mano con `model/cargar.py`. Respaldo: `model/prensa.py URL…` sobre los
  «en vivo» de prensa, que sólo SUGIERE la línea de carga (data/live/sugerencias.jsonl): no carga solo.
- Modelo: `model/project.py` (previa = promedio de la última encuesta de cada difusor de parte; en vivo =
  escrutado + resto con desvío K*(1-f), K=5,5 pts calibrado en 2023; observados aparte). Reparto: `model/seats.py`
  (D'Hondt entre fórmulas que superan válidos/11; verificado con 2017, 2020 y 2023). Ensayo: `model/rehearse.py`
  → `research/ensayo_2023.md` (K está calibrado con la misma noche: la cobertura real 12/12 es optimista).
- Tablero: `dash/index.html` lee `data/out/data.json` cada 30 s. Local:
  `python3 -m http.server 8765` en la raíz → http://localhost:8765/dash/. **No se publica sin OK de Juan.**
- Python: `uv run --python 3.12 --with numpy [--with tqdm] python model/…` (el python3 del sistema es viejo).

## La noche (runbook)
1. Participación: `uv run --python 3.12 --with numpy python model/cargar.py part 13:00 4100 --fuente "@OficialCAP"`.
2. Cada informe: `… cargar.py esc 21:15 --mesas 21 --total 65 damiani=.. solomita=.. evaristo=.. sanchez=.. garcia=..`
   (en % como en 2023; si vienen votos, la suma pasa de 100 y se toman como votos). `cargar.py deshacer` revierte.
3. Mesas: 44 Palacio + 2 observados (A, B) + 19 interior = 65. Observados (~7,5 %) se cuentan el miércoles:
   el presidente queda matemáticamente definido el sábado sólo si la diferencia supera los observados.

Reglas: todo número con fuente (o [SIN FUENTE]); procesos largos con claude_tqdm y en background; nada en /tmp;
lectores con un hilo y backoff (Retry-After); siempre todas las fórmulas en tabla, gráfico e intervalo.

Decisión 11/12/2026 (Juan, vía sesión «Traspaso desde HANDOFF.md»): todo queda local, sin publicar; la noche del
12/12 Claude lee los informes de @OficialCAP con el Chrome de Juan y los carga con `cargar.py`.
