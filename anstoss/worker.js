// Cloudflare-Worker "strom-anstoss": stößt die GitHub-Läufe pünktlich an, weil GitHub geplante Läufe oft auslässt.
// Zeitpläne (UTC, im Cloudflare-Dashboard unter Settings → Trigger Events). Im Dashboard steht der Code einzeilig, gleicher Inhalt:
//   "15,45 11-16 * * *"  Strompreis-Anzeige: Preise für morgen holen, nur solange sie noch fehlen
//   "40 13 * * *"        Verbrauchsseite: Preise für vorhandene Tage holen
// Secret GITHUB_TOKEN: fein abgestufter GitHub-Token, nur "Actions: Read and write" für strompreis-anzeige und stromverbrauch.
const BESITZER = 'Undertaker289';
const PREISSEITE = 'https://undertaker289.github.io/strompreis-anzeige/preise.json';

async function anstossen(env, repo, workflow) {
  const r = await fetch(`https://api.github.com/repos/${BESITZER}/${repo}/actions/workflows/${workflow}/dispatches`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${env.GITHUB_TOKEN}`, Accept: 'application/vnd.github+json', 'User-Agent': 'strom-anstoss', 'X-GitHub-Api-Version': '2022-11-28' },
    body: JSON.stringify({ ref: 'main' }),
  });
  console.log(`${repo}/${workflow}: ${r.status}`);
  if (r.status !== 204) throw new Error(`${repo}: GitHub antwortet ${r.status} ${await r.text()}`);
}

// Liegen die Viertelstundenpreise für morgen (Wiener Zeit) schon auf der Seite?
async function morgenDa() {
  const r = await fetch(`${PREISSEITE}?t=${Date.now()}`, { cf: { cacheTtl: 0 } });
  if (!r.ok) return false;
  const { unix_seconds: s } = await r.json();
  const tag = d => new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Vienna' }).format(d);
  const morgen = tag(new Date(Date.now() + 864e5));
  return Array.isArray(s) && s.filter(x => tag(new Date(x * 1000)) === morgen).length >= 92;
}

export default {
  async scheduled(event, env) {
    if (event.cron === '40 13 * * *') return anstossen(env, 'stromverbrauch', 'seite.yml');
    if (await morgenDa()) { console.log('Preise für morgen schon da'); return; }
    await anstossen(env, 'strompreis-anzeige', 'preise.yml');
  },
};
