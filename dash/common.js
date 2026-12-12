/* Dónde están los datos y cada cuánto se releen. Patrón de espana-2026-proyeccion/dash/common.js. */
const GH_REPO = 'Juanpintoselso33/penarol-2026-proyeccion';
const EN_PAGES = location.hostname.endsWith('github.io');
const QS = new URLSearchParams(location.search);
const POLL_MS = +QS.get('poll') >= 5000 ? +QS.get('poll') : 60000;
// raw.githubusercontent cachea las URL de rama ~5 min; las fijadas a un commit son frescas.
async function dataBase() {
  if (QS.get('base')) { const b = QS.get('base'); return b.endsWith('/') ? b : b + '/'; }
  if (!EN_PAGES) return '../data/out/';
  try {
    const r = await fetch(`https://api.github.com/repos/${GH_REPO}/commits/datos`,
      { headers: { Accept: 'application/vnd.github.sha' }, cache: 'no-store' });
    if (r.ok) { const sha = (await r.text()).trim(); if (/^[0-9a-f]{40}$/.test(sha)) return `https://raw.githubusercontent.com/${GH_REPO}/${sha}/`; }
  } catch (e) { /* sigue con la rama */ }
  return `https://raw.githubusercontent.com/${GH_REPO}/datos/`;
}
