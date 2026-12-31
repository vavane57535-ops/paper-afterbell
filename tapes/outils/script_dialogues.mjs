// Écrit docs/SCRIPT-DIALOGUES.md d'après les textes du jeu : l'introduction, puis la cassette 01.
// node outils/script_dialogues.mjs
import fs from 'node:fs'; import path from 'node:path'; const R = path.resolve(import.meta.dirname, '..');
const b = t => String(t ?? '').replace(/\|/g, '/').replace(/\n/g, ' '), canaux = { direct: 'en face', combine: 'au téléphone', hp: 'par un haut-parleur', moi: 'à voix basse' }; let total = 0;
const L = ['# Tous les dialogues', '', 'Fichier écrit par `outils/script_dialogues.mjs`. Pour changer une réplique, change-la dans le fichier de textes indiqué, puis relance le script.', '', 'Aucune voix n’est enregistrée ni synthétisée : chaque personnage parle en petits bips réglés sur son physique, avec le texte écrit à l’écran.'];
for (const [titre, f] of [['Introduction', 'js/bandes/avant/textes.js'], ['Cassette 01 : Daniel n’est pas là', 'js/bandes/maison/textes.js'], ['Cassette 02 : La dernière danse', 'js/bandes/bal/textes.js'], ['Cassette 03 : Les traces du retour', 'js/bandes/ski/textes.js'], ['Cassette 04 : Qui est Shawn ?', 'js/bandes/labo/textes.js']]) {
  const src = fs.readFileSync(path.join(R, f), 'utf8'), m = await import('data:text/javascript,' + encodeURIComponent(src)), T = m.REPLIQUES || m.TEXTES, ou = {}; let der = '';
  for (const l of src.split('\n')) { const x = l.match(/^\s*\/\/ (?:── )?(.*)/); if (x) der = x[1].replace(/[─ ]+$/, ''); for (const k of l.matchAll(/(?:^|[\s{,])([A-Z]{1,2}\d\d?\w?):/g)) ou[k[1]] ??= der; }
  L.push('', '# ' + titre, '', `Dans \`${f}\`.`); if (m.CARTONS) for (const [k, c] of Object.entries(Array.isArray(m.CARTONS) ? { début: m.CARTONS } : m.CARTONS)) L.push('', `**Écrit à l’écran, ${{ debut: 'début', fin: 'fin', cachee: 'autre fin' }[k] || k}** : ` + c.map(x => [].concat(x).join(' ')).join(' / '));
  if (m.OBJECTIFS) L.push('', '**Objectifs affichés, un seul à la fois** : ' + Object.values(m.OBJECTIFS).map(b).join(' · ')); let s = null;
  for (const [id, r] of Object.entries(T)) { if (!r?.t) continue; if (ou[id] !== s) { s = ou[id]; const t = String(s || '').replace(/^./, c => c.toUpperCase()); L.push('', '## ' + t, '', '| | Qui | Comment | Quand | Réplique |', '|---|---|---|---|---|'); } total++; L.push(`| ${id} | ${b(r.q)} | ${canaux[r.canal || 'direct'] || r.canal} | ${b(r.si)} | ${b(r.t)} |`); }
}
fs.writeFileSync(R + '/docs/SCRIPT-DIALOGUES.md', L.join('\n') + '\n'); console.log(total + ' répliques');
