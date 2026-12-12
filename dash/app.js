/* Tablero de las elecciones de Peñarol 2026. Lee data.json e history.json (common.js) cada POLL_MS. */
const $ = id => document.getElementById(id);
const fmt = n => (n == null ? '–' : Number(n).toLocaleString('es-UY'));
const pc = (x, d = 1) => (x == null ? '–' : Number(x).toLocaleString('es-UY', { minimumFractionDigits: d, maximumFractionDigits: d }));
const charts = {};
let D = null, H = [];

Chart.defaults.color = '#aaa';
Chart.defaults.borderColor = '#2c2c30';
Chart.defaults.font.family = 'system-ui,-apple-system,sans-serif';

function chart(id, cfg) {
  if (charts[id]) { charts[id].data = cfg.data; charts[id].options = cfg.options || {}; charts[id].update('none'); return; }
  charts[id] = new Chart($(id), cfg);
}

// ---------- pestañas
document.querySelectorAll('nav button').forEach(b => b.onclick = () => {
  document.querySelectorAll('nav button').forEach(x => x.classList.toggle('on', x === b));
  document.querySelectorAll('.tab').forEach(t => t.classList.toggle('on', t.id === b.dataset.tab));
  history.replaceState(null, '', '#' + b.dataset.tab);
  Object.values(charts).forEach(c => c.resize());
});
if (location.hash) document.querySelector(`nav button[data-tab="${location.hash.slice(1)}"]`)?.click();

const meta = k => D.formulas_meta[k];
const sw = k => `<span class="sw" style="background:${meta(k).color}"></span>`;

// ---------- EN VIVO
function renderVivo() {
  const v = D.vivo, e = D.estado;
  const badge = $('badge');
  badge.className = 'vivo' + (e === 'escrutinio' || e === 'votacion' || e === 'cerrado' ? ' on' : e === 'escrutinio_completo' ? ' fin' : '');
  badge.textContent = { previa: 'Antes de la votación', votacion: '● Votación en curso', cerrado: '● Urnas cerradas: esperando el primer informe', escrutinio: '● Escrutinio en curso',
    escrutinio_completo: 'Escrutinio primario completo' }[e] || e;

  const part = D.participacion.at(-1);
  const k = [];
  k.push([part ? fmt(part.votos) : '–', part ? `votos emitidos a las ${part.hora}` : 'votos emitidos (sin dato oficial aún)']);
  k.push([fmt(D.votantes_esperados.mediana), `votantes esperados (${fmt(D.votantes_esperados.p10)}–${fmt(D.votantes_esperados.p90)})`]);
  k.push([v ? `${v.mesas_escrutadas ?? '–'}/${v.mesas_total ?? 65}` : '0/65', 'mesas escrutadas']);
  k.push([v ? pc(v.fraccion_escrutada * 100, 0) + ' %' : '0 %', 'de los votos ya contados (estimado)']);
  $('kpis').innerHTML = k.map(([b, s]) => `<div class="kpi"><b>${b}</b><span>${s}</span></div>`).join('');

  const avisos = [];
  if (!v) avisos.push(e === 'previa'
    ? 'La votación es el sábado 12/12 de 10 a 20 h. Hasta el primer informe oficial (en 2023 fue a las 21:15) la proyección es la de las encuestas.'
    : e === 'cerrado' ? 'Urnas cerradas a las 20:00. El primer informe oficial de escrutinio se espera alrededor de las 21:15 (como en 2023). Mientras tanto se muestra la proyección por encuestas.'
    : 'Votación en curso. El primer informe de escrutinio se espera alrededor de las 21:15 (como en 2023). Mientras tanto se muestra la proyección por encuestas.');
  if (v) {
    const ord = v.formulas.slice().sort((a, b) => b.p_presidente - a.p_presidente)[0];
    avisos.push(`<b>${ord.nombre}</b>: ${pc(ord.p_presidente * 100, 0)} % de probabilidad de presidir según el informe de las ${v.hora}.`);
    avisos.push(`Probabilidad de que el presidente quede matemáticamente definido sin esperar los observados (el club los cuenta entre domingo y lunes): ${pc(v.p_presidente_sin_observados * 100, 0)} %.`);
  }
  if (D.ciclo?.informes_pendientes_de_verificacion) avisos.push(`Hay ${D.ciclo.informes_pendientes_de_verificacion} imagen(es) del club en revisión: no cerró su aritmética y no se cargaron.`);
  $('aviso').innerHTML = avisos.join('<br>');

  // conteo oficial
  if (v) {
    $('conteo-hora').textContent = `informe de las ${v.hora}`;
    const filas = Object.entries(v.contado).sort((a, b) => b[1].votos - a[1].votos);
    const max = Math.max(...filas.map(f => f[1].pct));
    $('conteo').innerHTML = `<table><tr><th>Fórmula</th><th>Votos</th><th>%</th><th class="hide-m"></th></tr>` +
      filas.map(([key, c]) => `<tr><td>${sw(key)}${meta(key).nombre}<small>${meta(key).listas}</small></td><td>${fmt(c.votos)}</td><td>${pc(c.pct)}</td>
      <td class="hide-m"><div class="bar"><i style="width:${c.pct / max * 100}%;background:${meta(key).color}"></i></div></td></tr>`).join('') +
      `<tr><td>En blanco · anulados · observados</td><td colspan="3">${fmt(v.blanco)} · ${fmt(v.anulados)} · ${fmt(v.observados_informados)}</td></tr>
       <tr><td><b>Total del informe</b></td><td colspan="3"><b>${fmt(v.total_informe)}</b></td></tr></table>
       <p class="nota">% sobre votos a fórmulas. Fuente: ${v.fuente}${v.tweet_id ? ` · <a href="https://x.com/OficialCAP/status/${v.tweet_id}" target="_blank" rel="noopener">ver tuit</a>` : ''}</p>`;
  } else {
    $('conteo-hora').textContent = '';
    $('conteo').innerHTML = `<p class="nota">Todavía no hay informes de escrutinio. Se cargan solos desde @OficialCAP apenas el club los publica.</p>`;
  }
  // proyección
  const b = v || D.previa;
  $('proy-hora').textContent = v ? `con el informe de las ${v.hora}` : '(por encuestas)';
  $('proy').innerHTML = tablaProy(b.formulas, v);
  // consejo
  $('consejo').innerHTML = consejoHTML(b.consejo.reparto) + `<p class="nota">Probabilidad de este reparto exacto: ${pc(b.consejo.prob * 100, 0)} %.</p>`;
  // listas
  if (v && Object.keys(v.listas).length) {
    const ls = Object.entries(v.listas).sort((a, c) => c[1] - a[1]);
    $('listas').innerHTML = `<table><tr><th>Lista</th><th>Votos</th></tr>${ls.map(([l, n]) => `<tr><td>${l}</td><td>${fmt(n)}</td></tr>`).join('')}</table>`;
  } else $('listas').innerHTML = '<p class="nota">Aparecen con el primer informe oficial (el club informa los votos de cada lista).</p>';

  // participación
  const toMin = h => { const [a, c] = h.split(':').map(Number); return a * 60 + c; };
  chart('ch-part', { type: 'scatter', data: { datasets: [
    { label: '2026', data: [{ x: 600, y: 0 }, ...D.participacion.map(p => ({ x: toMin(p.hora), y: p.votos }))], showLine: true, borderColor: '#f5c400', backgroundColor: '#f5c400' },
    { label: '2023', data: [{ x: 600, y: 0 }, ...D.ritmo_2023.map(p => ({ x: toMin(p.hora), y: p.votos }))], showLine: true, borderDash: [5, 4], borderColor: '#888', backgroundColor: '#888' }] },
    options: { animation: false, scales: { x: { min: 600, max: 1200, ticks: { stepSize: 120, callback: x => `${Math.floor(x / 60)}:00` } }, y: { beginAtZero: true } } } });
  // evolución
  const labs = ['previa', ...H.map(h => h.hora)];
  chart('ch-evol', { type: 'line', data: { labels: labs, datasets: D.previa.formulas.map(f => ({
    label: f.nombre, borderColor: f.color, backgroundColor: f.color,
    data: [f.pct, ...H.map(h => h.formulas.find(g => g.key === f.key).pct)] })) },
    options: { animation: false, scales: { y: { title: { display: true, text: '% proyectado' } } } } });
}

function tablaProy(fs, v) {
  const s = fs.slice().sort((a, b) => b.pct - a.pct);
  const max = Math.max(50, ...s.map(f => f.p90)) + 2, X = x => (x / max * 100) + '%';
  return `<table><tr><th>Fórmula</th><th>%</th><th class="hide-m">rango 10–90</th><th>Presidir</th><th>Cargos</th></tr>` + s.map(f => `
   <tr><td>${sw(f.key)}${f.nombre}</td><td><b>${pc(f.pct)}</b><small>${pc(f.p10, 0)}–${pc(f.p90, 0)}</small></td>
   <td class="hide-m"><div class="ic"><div class="r" style="left:${X(f.p10)};width:calc(${X(f.p90)} - ${X(f.p10)})"></div>
   <div class="m" style="left:${X(f.pct)};background:${f.color}"></div>${v ? `<div class="c" style="left:${X(v.contado[f.key].pct)}"></div>` : ''}</div></td>
   <td class="prob">${f.p_presidente >= 0.995 ? '>99' : f.p_presidente > 0 && f.p_presidente < 0.005 ? '<1' : pc(f.p_presidente * 100, 0)} %</td>
   <td>${f.consejeros_med}</td></tr>`).join('') + `</table>` +
   (v ? '<p class="nota">Rayita de color: proyección; línea gris: rango 10–90; cuadradito blanco: lo contado.</p>' : '');
}

function consejoHTML(rep) {
  const ks = Object.keys(rep).filter(k => rep[k] > 0).sort((a, b) => rep[b] - rep[a]);
  return `<div class="asientos">${ks.flatMap(k => Array(rep[k]).fill(`<span style="background:${meta(k).color}" title="${meta(k).nombre}"></span>`)).join('')}</div>
   <div class="leyenda">${ks.map(k => `<span>${sw(k)}${meta(k).nombre}: <b>${rep[k]}</b></span>`).join('')}</div>`;
}

// ---------- PREVIA
function renderPrevia() {
  const p = D.previa;
  $('previa-nota').textContent = `${p.nota} Encuestas usadas: ${p.encuestas_usadas.join(' · ')}. Votantes esperados ${fmt(p.votantes_p10_p90[0])}–${fmt(p.votantes_p10_p90[1])}.`;
  $('previa-tabla').innerHTML = tablaProy(p.formulas, null);
  $('previa-consejo').innerHTML = consejoHTML(p.consejo.reparto) + `<table><tr><th>Fórmula</th>${[0,1,2,3,4,5,6].map(i => `<th>${i}</th>`).join('')}</tr>` +
    p.formulas.map(f => `<tr><td>${sw(f.key)}${f.nombre}</td>${f.consejeros_dist.slice(0, 7).map(x => `<td>${x >= 0.005 ? pc(x * 100, 0) + ' %' : '·'}</td>`).join('')}</tr>`).join('') +
    `</table><p class="nota">Probabilidad de obtener 0, 1, 2… cargos.</p>`;
}

// ---------- ENCUESTAS + PROMEDIADOR
const KEYS = () => Object.keys(D.formulas_meta);
let incluidas = null;
function renderEncuestas() {
  const E = D.encuestas;
  if (!incluidas) incluidas = new Set(E.map((e, i) => i).filter(i => E[i].fecha >= '2026-11-25'));
  $('enc-lista').innerHTML = E.map((e, i) => `<label><input type="checkbox" data-i="${i}" ${incluidas.has(i) ? 'checked' : ''}>${e.fecha.slice(5)} ${e.casa}${e.n ? ` (n=${e.n})` : ''}</label>`).join('');
  $('enc-lista').querySelectorAll('input').forEach(c => c.onchange = () => { c.checked ? incluidas.add(+c.dataset.i) : incluidas.delete(+c.dataset.i); promediar(); });
  const cols = [...KEYS(), 'ruglio', 'lazzarino', 'indecisos'];
  const nom = k => D.formulas_meta[k]?.nombre.split(' – ')[0] || { ruglio: 'Ruglio', lazzarino: 'Lazzarino', indecisos: 'Indecisos' }[k];
  $('enc-tabla').innerHTML = `<div style="overflow-x:auto"><table><tr><th>Fecha</th><th>Difundida por</th><th>n</th>${cols.map(c => `<th>${nom(c)}</th>`).join('')}</tr>` +
    E.slice().reverse().map(e => `<tr><td>${e.fecha}</td><td>${e.casa}<small>${e.encuestadora} · ${e.metodo}</small></td><td>${e.n ?? '–'}</td>${cols.map(c => `<td>${e.valores[c] == null ? '·' : pc(e.valores[c])}</td>`).join('')}</tr>`).join('') + '</table></div>';
  chart('ch-enc', { type: 'scatter', data: { datasets: KEYS().map(k => ({ label: meta(k).nombre, backgroundColor: meta(k).color, borderColor: meta(k).color,
    data: E.filter(e => e.valores[k] != null).map(e => ({ x: Date.parse(e.fecha), y: e.valores[k] })) })) },
    options: { animation: false, scales: { x: { type: 'linear', ticks: { callback: x => new Date(x).toLocaleDateString('es-UY', { day: '2-digit', month: '2-digit' }) } }, y: { title: { display: true, text: '% (con indecisos)' } } } } });
  ['c-vida', 'c-err', 'c-n', 'c-casa'].forEach(id => $(id).oninput = promediar);
  promediar();
}

function dhondt(votos) {
  const tot = votos.reduce((a, b) => a + b, 0), q = tot / 11;
  const eleg = votos.map(v => v >= q);
  const cs = [];
  votos.forEach((v, j) => { if (eleg[j]) for (let d = 1; d <= 11; d++) cs.push([v / d, j]); });
  cs.sort((a, b) => b[0] - a[0]);
  const out = votos.map(() => 0);
  cs.slice(0, 11).forEach(([, j]) => out[j]++);
  return out;
}

function randn() { let u = 0, v = 0; while (!u) u = Math.random(); while (!v) v = Math.random(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }

function promediar() {
  const vida = +$('c-vida').value, err = +$('c-err').value, usarN = $('c-n').checked, unaPorCasa = $('c-casa').checked;
  $('v-vida').textContent = vida; $('v-err').textContent = pc(err, 1);
  const ks = KEYS();
  let sel = [...incluidas].map(i => D.encuestas[i]).filter(e => ks.some(k => e.valores[k] != null));
  if (unaPorCasa) { const u = {}; sel.forEach(e => { if (!u[e.casa] || e.fecha > u[e.casa].fecha) u[e.casa] = e; }); sel = Object.values(u); }
  if (!sel.length) { $('prom-tabla').innerHTML = '<p class="nota">Elegí al menos una encuesta.</p>'; $('prom-consejo').innerHTML = ''; return; }
  const hoy = Date.parse('2026-12-12');
  let W = 0; const m = ks.map(() => 0); const filas = [];
  sel.forEach(e => {
    const v = ks.map(k => e.valores[k] || 0), s = v.reduce((a, b) => a + b, 0);
    const w = Math.pow(0.5, (hoy - Date.parse(e.fecha)) / 864e5 / vida) * (usarN && e.n ? Math.sqrt(e.n) : (usarN ? Math.sqrt(400) : 1));
    v.forEach((x, j) => m[j] += w * x / s); W += w; filas.push(v.map(x => x / s));
  });
  m.forEach((x, j) => m[j] = x / W);
  const casaSd = ks.map((_, j) => filas.length > 1 ? Math.sqrt(filas.reduce((a, f) => a + (f[j] - m[j]) ** 2, 0) / (filas.length - 1)) : 0);
  const sd = m.map((x, j) => Math.sqrt(casaSd[j] ** 2 + (err / 100 * Math.sqrt(x / 0.3)) ** 2));
  const N = 4000, gana = ks.map(() => 0), sims = ks.map(() => []), combos = {};
  const cargos = ks.map(() => Array(12).fill(0));
  for (let i = 0; i < N; i++) {
    let x = m.map((mu, j) => Math.max(0.002, mu + sd[j] * randn())); const s = x.reduce((a, b) => a + b, 0); x = x.map(y => y / s);
    gana[x.indexOf(Math.max(...x))]++;
    x.forEach((y, j) => sims[j].push(y * 100));
    const a = dhondt(x.map(y => y * 13000)); a.forEach((c, j) => cargos[j][c]++); combos[a.join('-')] = (combos[a.join('-')] || 0) + 1;
  }
  const q = (arr, p) => { const s = arr.slice().sort((a, b) => a - b); return s[Math.floor(p * (s.length - 1))]; };
  const fs = ks.map((k, j) => ({ key: k, nombre: meta(k).nombre, color: meta(k).color, pct: m[j] * 100, p10: q(sims[j], 0.1), p90: q(sims[j], 0.9),
    p_presidente: gana[j] / N, consejeros_med: cargos[j].indexOf(Math.max(...cargos[j])) }));
  $('prom-tabla').innerHTML = `<p class="nota">${sel.length} encuesta(s): ${sel.map(e => `${e.casa} ${e.fecha.slice(5)}`).join(' · ')}. Sin indecisos.</p>` + tablaProy(fs, null);
  const top = Object.entries(combos).sort((a, b) => b[1] - a[1])[0];
  const rep = {}; ks.forEach((k, j) => rep[k] = +top[0].split('-')[j]);
  $('prom-consejo').innerHTML = '<h2>Consejo más probable</h2>' + consejoHTML(rep) + `<p class="nota">${pc(top[1] / N * 100, 0)} % de las simulaciones.</p>`;
}

// ---------- HISTORIA
function renderHistoria() {
  const pad = D.historia.padron.filter(p => p.votaron);
  chart('ch-padron', { type: 'bar', data: { labels: D.historia.padron.map(p => p.anio), datasets: [
    { label: 'Habilitados', data: D.historia.padron.map(p => +p.habilitados), backgroundColor: '#444' },
    { label: 'Votaron', data: D.historia.padron.map(p => p.votaron ? +p.votaron : null), backgroundColor: '#f5c400' }] },
    options: { animation: false } });
  const por = {}; D.historia.resultados.forEach(r => (por[r.anio] = por[r.anio] || []).push(r));
  $('hist-tabla').innerHTML = Object.keys(por).sort().reverse().map(a => `<h3 style="font-size:14px;margin:12px 0 4px">${a}${pad.find(p => p.anio === a) ? ` · votaron ${fmt(+pad.find(p => p.anio === a).votaron)}` : ''}</h3>
    <table><tr><th>Candidato</th><th>Votos</th><th>%</th><th>Cargos</th></tr>${por[a].map(r => `<tr><td>${r.candidato}</td><td>${fmt(+r.votos)}</td><td>${r.pct_sobre_votantes}</td><td>${r.consejeros || '·'}</td></tr>`).join('')}</table>`).join('') +
    '<p class="nota">Fuentes por fila en data/base/resultados_historicos.csv (El Observador 16/10/2026, la diaria, Montevideo Portal, El País).</p>';
  const n = D.historia.noche_2023 || [];
  $('noche23').innerHTML = `<table><tr><th>Hora</th><th>Qué se supo</th></tr>${n.map(r => `<tr><td>${r.hora}</td><td>${r.texto}</td></tr>`).join('')}</table>`;
}

function renderFuentes() {
  $('fuentes').innerHTML = `<ul>
   <li>Fecha, horario y listas: peñarol.org («Elecciones 2026: listas autorizadas»).</li>
   <li>Padrón (26.651), mesas y locales: El País 11/12/2026; El Observador 10/12/2026.</li>
   <li>Encuestas: El País (11/10, 20/10, 27/10, 29/10, 08/12), la diaria (02/12), Cadena del Mar (22/11).</li>
   <li>Antecedentes 2008–2023: El Observador 16/10/2026, la diaria 11/12/2017, Montevideo Portal 05/12/2020 y 22/11/2023, El País en vivo 18/11/2023.</li>
   <li>Informes oficiales en vivo: @OficialCAP en X.</li></ul>`;
  $('pie').innerHTML = `Actualizado ${new Date(D.actualizado).toLocaleString('es-UY')}${D.ciclo ? ` · última revisión de @OficialCAP ${D.ciclo.hora} (${D.ciclo.colector_x})` : ''} · sitio independiente, no oficial`;
}

async function cargar() {
  try {
    const base = await dataBase(), t = '?t=' + Date.now();
    D = await (await fetch(base + 'data.json' + t, { cache: 'no-store' })).json();
    try { H = await (await fetch(base + 'history.json' + t, { cache: 'no-store' })).json(); } catch (e) { H = []; }
    renderVivo(); renderPrevia(); renderHistoria(); renderFuentes();
    if (!$('enc-lista').children.length) renderEncuestas();
  } catch (e) { $('badge').textContent = 'sin conexión a los datos'; console.error(e); }
}
cargar();
setInterval(cargar, POLL_MS);
