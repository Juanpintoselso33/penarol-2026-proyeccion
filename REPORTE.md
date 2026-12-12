# Reporte Parte 1 — Elecciones del Club Atlético Peñarol, sábado 12-dic-2026

Relevado el 11-dic-2026 (noche). Todo dato lleva fuente; lo no confirmado va marcado [SIN FUENTE].
Bases en `data/base/`; detalle y razonamiento en `research/relevamiento.md`.

## 1. La elección
- **Fecha y horario:** sábado 12/12/2026, 10:00 a 20:00, en Palacio Peñarol (Cr. Gastón Guelfi) y en el interior a la misma hora
  (peñarol.org «Elecciones 2026: listas autorizadas»; El País 11/12/2026).
- **Organiza:** Comisión Electoral del club (Antonella Tamilia, Nicolás Scarela, Myriam Silva Berrueta; dos del oficialismo y uno
  de la oposición), con aval/colaboración de la Corte Electoral (El Observador 09/10/2026; El País 16/10/2026). Voto en papel:
  el voto electrónico se descartó porque la Corte no lo avalaba.
- **Padrón:** 26.651 habilitados (El País 11/12/2026); al cierre del padrón se informaron 26.659 (El Observador 05/11/2026).
  Votan activos, vitalicios y honorarios con cuota al día.
- **Mesas:** 44 en el Palacio (1–20 cancha, 21–26 hall Minas, 27–40 carpa en Galicia, 41–44 hall Magallanes) + 2 de observados
  (A y B) + 19 en el interior (una por capital salvo Canelones; Maldonado tiene 3). Total 65 (El Observador 10/12/2026; El País 11/12).
- **Se elige:** presidente + 10 consejeros (11) para 2027-2029. Cinco fórmulas y 13 listas:
  Damiani–Ruibal (listas 10, 3, 11, 66) · Solomita–Trostchansky, oficialismo (1891, 14) · Evaristo González–Guerra (21, 135, 7, 82) ·
  Santiago Sánchez–Alejandro González (6, 87) · Freddy García–Gedanke (1414) (El País 11/12/2026).
- **Regla de reparto:** cociente = votos válidos / 11 (art. 136 del Reglamento General, El País 18/11/2023). Reconstruido por mí:
  **D'Hondt entre las fórmulas que superan el cociente** reproduce exactamente los consejos con fuente de 2017 (4-4-3),
  2020 (4-4-2-1; sin el umbral daría un cargo a Colla) y 2023 (5-5-1), y es coherente con 2014 (Ruglio 2, Welker 1)
  (`model/seats.py`). El texto del reglamento no lo leí: la regla exacta es [SIN FUENTE] aunque encaja en las 4 elecciones.
  Presidente: la fórmula (lema) más votada; en 2017 Barrera ganó por suma de listas aunque la lista más votada era otra.

## 2. Cómo se reportan los resultados
- **No hay feed ni resultados por mesa públicos.** En 2023 el club publicó en X (@OficialCAP) **imágenes** con «informes oficiales
  de escrutinio primario» acumulados: 21:15 (21 de 64 mesas), ~21:45 (40 de 64) y ~22:20 el primario completo. De día publicó
  participación: 13:00 (3.901), 15:30 (8.501), 18:30 (11.872) (Telenoche y El País en vivo, 18-19/11/2023).
- La prensa (El País «en vivo», Sport 890/Subrayado con conteo propio a las 21:30, Montevideo Portal, El Observador) repite esas
  cifras con minutos de demora. Primer dato útil: ~1 h 15 min después del cierre. Presidente conocido ~21:55-22:20.
- **Observados** (votar fuera de tu circuito; en 2023 fueron 987, 7,3 %) no se escrutan el sábado: se contaron el miércoles
  siguiente a las 18:00. Si la diferencia entre 1.º y 2.º supera los observados, el presidente se sabe el sábado; el consejo no.
- Lo que se puede leer en vivo: tuits de @OficialCAP (imagen, con lectura humana o por captura) y los en vivo de la prensa.
  Demora: 0-10 min tras cada informe. Son 2-3 cortes, no un flujo.

## 3. Antecedentes (data/base/)
| Año | Habilitados | Votaron | Ganador | 2.º |
|---|---|---|---|---|
| 2008 | 6.159 | 3.092 | Damiani 45,3 % | Benech 29,8 % |
| 2011 | 7.443 | 3.646 | Damiani 58 % | D. Viñas 25 % |
| 2014 | 15.034 | 7.853 | Damiani 41 % | Areco 29 % |
| 2017 | 17.496 | 8.815 | Barrera 35,8 % | Areco 29,6 % |
| 2020 | 22.293 | 9.405 | Ruglio 33,8 % | Damiani 31,4 % |
| 2023 | 26.513 | 13.043 | Ruglio 43,8 % | E. González 38,5 % |
Fuente principal: El Observador 16/10/2026 (n6059854), con cruces en la diaria, Montevideo Portal y El País. Participación estable
~50 % (41 % en 2020, pandemia). **No encontré resultados por mesa ni por sede de ninguna elección**: sólo el cualitativo de 2020
(Damiani ganó en el Palacio, «donde estaban vitalicios y socios mayores»; Ruglio en Antel Arena y Campeón del Siglo).
Cronología de 2023 completa en `data/base/noche_2023.csv`.

## 4. ¿Se puede proyectar?
**(a) Antes:** sólo hay encuestas de parte (oficialismo, lista 21, listas 6/53) y una de Fradata (oct.), sin historia para
medir su sesgo. Coinciden en **Damiani primero (~29-31 %)** y discrepan en el 2.º: Solomita 18-24 % (encuestas del oficialismo)
o Evaristo 25-29 % (encuestas de Evaristo). Indecisos 5-20 %. El título uruguayo del 6/12 favorece al oficialismo según la
prensa (El País 07/12). Se puede dar un rango por fórmula y probabilidades **muy anchas**, nada más.

**(b) En vivo:** no existe un flujo por mesa, así que no se puede replicar el modelo por unidad de los hermanos. Lo que sí:
1. Participación de día (3-4 cortes) → votos totales esperados.
2. Con cada informe acumulado (2-3 cortes): proyección del final con el escrutado + lo que falta, con incertidumbre calibrada
   en 2023 (el 1.er corte de 21 mesas sobreestimó al líder en 4,1 pts: 48,1 % contra 44,0 % final, sobre votos a fórmulas), y probabilidad de que el líder gane.
3. Reparto de los 11 consejeros (D'Hondt con umbral) y si los observados pueden dar vuelta el presidente o un consejero.
Entrada: manual (yo o Juan cargamos cada informe en 30 s) + un lector de los en vivo de prensa como respaldo.

## 5. Parte 2 (hecha 11/12, noche)
- Previa del modelo (promedio de la última encuesta de cada difusor al 07/12, normalizado sin indecisos):
  Damiani 34 % [28-42] P(pres.) 72 % · Evaristo 26 % [18-34] 18 % · Solomita 24 % [16-32] 10 % · Sánchez 10 % · García 6 %.
  Consejo más probable: 4-3-3-1-0. Son encuestas de parte: tomalo como rango, no como pronóstico fino.
- Ensayo 2023 (`research/ensayo_2023.md`): con el 1.er corte (33 % de las mesas) el modelo ya daba ganador a Ruglio
  (98 %) con el final dentro del intervalo; el consejo exacto (5-5-1) recién salía con el primario completo.
- Runbook de la noche en `CLAUDE.md`. Tablero local en http://localhost:8765/dash/ (sin publicar).

## 6. Actualización 12/12 (madrugada): publicado y automático
- Sitio: https://juanpintoselso33.github.io/penarol-2026-proyeccion/ (pestañas En vivo, Previa, Encuestas con
  promediador, Historia, Metodología). Datos en la rama `datos`; job de launchd cada 2 min.
- **Corrección importante:** los informes oficiales de @OficialCAP traen **votos absolutos** por fórmula y por lista
  (vistos en las imágenes de 2023, `data/raw/ensayo2023/`). Con 21 de 64 mesas había 1.738 votos (13 %), no un 33 %.
  El modelo ahora mide el avance por votos; K se recalibró a 5 pts.
- El club avisó el 9/12 (@OficialCAP) que el resultado final no sale el sábado: los observados se cuentan entre
  domingo y lunes.
- No existe API ni página de resultados del club. Fuente única: imágenes en X, leídas solas y con aritmética validada.
