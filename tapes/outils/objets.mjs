// Rassemble les objets utiles dans un seul paquet : node outils/objets.mjs <dossier des lieux d'origine>
// Sortie : res/objets.bin + res/objets.json (position, normale, uv en mètres, couleur, matière). Le jeu ne dépend ensuite d'aucun autre dossier.
import fs from 'node:fs'; import path from 'node:path';
const src = process.argv[2] || path.join(import.meta.dirname, '../../requiem/res/lieux'), res = path.join(import.meta.dirname, '../res');
const LISTE = {
  meubles: 'arbre_mort bureau_prof cadre caisse canape carton chaise commode cuisiniere etagere fauteuil horloge lampe_table lit meuble_tele micro_ondes miroir pile_livres plafonnier plante poubelle radiateur rideau souche suspension table table_basse table_nuit tabouret tele_vieille buisson',
  campagne: 'abreuvoir arbre_sec barriere battant_grange botte_paille caillou charrette cime cime_2 cime_4 feuillu feuillu_8 fourre linge outils_ferme planche porte_ferme portail pre pre_4 pre_6 puits rocher_2 tonneau touffe volets',
  nuit_objets: 'auto auto_feux auto_phares auto_roue auto_volant cassette cle papier tele jerrycan',
};
const out = [], J = {}; let o = 0;
const met = b => { const r = [o, b.length]; out.push(b); o += b.length; const p = (4 - o % 4) % 4; if (p) { out.push(Buffer.alloc(p)); o += p; } return r; };
for (const [lieu, noms] of Object.entries(LISTE)) {
  const j = JSON.parse(fs.readFileSync(path.join(src, lieu + '.json'))), B = fs.readFileSync(path.join(src, lieu + '.bin')), pris = a => B.subarray(a[0], a[0] + a[1]);
  for (const n of noms.split(' ')) {
    const g = j.objets[n]; if (!g) { console.warn('absent :', lieu, n); continue; }
    const un = g => ({ v: met(pris(g.v)), nr: met(pris(g.nr)), uv: met(pris(g.uv)), c: met(pris(g.c)), x: met(pris(g.x)), f: met(pris(g.f)), g32: g.g32 ? 1 : 0, b: g.b });
    J[n] = un(g); if (g.verre) J[n].verre = un(g.verre);
  }
}
fs.writeFileSync(path.join(res, 'objets.bin'), Buffer.concat(out)); fs.writeFileSync(path.join(res, 'objets.json'), JSON.stringify(J)); console.log(Object.keys(J).length, 'objets', (o / 1e6).toFixed(1), 'Mo');
