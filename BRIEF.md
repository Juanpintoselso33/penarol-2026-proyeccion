# Brief: proyección en vivo de las elecciones del Club Atlético Peñarol (Juan dice que son «mañana»; hoy es 11/12/2026)

Proyecto hermano de ~/dev/brasil-2026-proyeccion, ~/dev/bps-2026-proyeccion, ~/dev/espana-2026-proyeccion y
~/dev/midterms-2026-proyeccion. Leé sus CLAUDE.md, model/ y dash/ antes de empezar: el patrón es research → bases
históricas → modelo con ensayo (rehearse) → colector en vivo → tablero. Iterá sobre eso, no arranques de cero.

## Parte 1: relevamiento (lo primero y lo más urgente)
Verificá con fuentes y fecha (no supongas nada, marcá [SIN FUENTE] lo que no confirmes):
1. Fecha y horario exactos de la elección, quién la organiza (Corte/Comisión Electoral del club), padrón (cuántos
   socios habilitados), sedes/mesas/circuitos, listas y candidatos a presidente.
2. Cómo se reportan los resultados: ¿hay escrutinio público por mesa o por sede?, ¿web del club, redes, X/Twitter,
   prensa (Ovación, Referí, Tenfield, Montevideo Portal, El Observador)?, ¿a qué hora salen los primeros datos?,
   ¿parciales o solo final? Si no hay feed, decí qué se puede leer en vivo y con qué demora.
3. Elecciones previas (todas las que encuentres: 2022, 2018, 2014, …): resultados totales y, si existen, por mesa o
   sede; participación; cronología de la noche (a qué hora se supo qué). Bajá todo a data/base/ con fuente.
4. Con eso, decidí si se puede proyectar: (a) antes de la elección (encuestas, antecedentes) y (b) en vivo a partir
   de resultados parciales. Si los datos en vivo no van a existir, decilo claro y proponé lo que sí se puede hacer.

## Parte 2: proyecto
Armá lo que el relevamiento justifique (CLAUDE.md + AGENTS.md que apunte a él, research/, data/base/, model/, dash/),
con las mismas reglas de los hermanos: claude_tqdm y background para lo largo, scrapers con pocos hilos y backoff,
nada en /tmp, todo número con fuente.

## Parte 3: skill reutilizable
Creá ~/.claude/skills/proyeccion-electoral/SKILL.md: el procedimiento para arrancar un proyecto de proyección
electoral cualquiera, destilado de los cuatro hermanos + Peñarol (checklist de relevamiento: fuente oficial, formato,
calendario y horario, antecedentes por unidad; elección de modelo según datos disponibles; ensayo con la elección
anterior; colector en vivo; tablero; trampas conocidas de cada proyecto). Descripción con triggers claros
(«proyección electoral», «elecciones de X», «armame un tablero para la elección»). No inventes trampas: sacalas de
los CLAUDE.md, logs y research de los hermanos.

## Reporte
Juan escribe en castellano rioplatense y quiere respuestas cortas. Cuando termines la Parte 1, dejá REPORTE.md y
mandale un resumen de 8 líneas a la sesión «Traspaso desde HANDOFF.md» con SendMessage (fecha/horario, cómo se
reporta, qué antecedentes hay, si se puede proyectar y cómo). Después seguí con las partes 2 y 3 y avisá al terminar.
No publiques nada ni mandes nada afuera (ni GitHub Pages, ni mails) sin OK de Juan.
