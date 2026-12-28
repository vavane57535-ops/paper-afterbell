// Une seule nuit, continue. Chaque mission est un module ; tout ce qu'elles changent reste dans l'état commun.
import { CHASSE } from '../monstres.js';
import { emprunte, majPapier, finBoucles } from './outils.js';
import { couvrefeu } from './couvrefeu.js';
import { vallee } from './vallee.js';
const VEH = ['monteV', 'descendV', 'poseV', 'placeV', 'pleinV', 'chocV'];
const M = [couvrefeu, vallee], de = S => M.find(m => m.id === S.etape?.mission) || M[0];
// ce qui ne se garde jamais
const TR = new Set(['graine', 'essai', 'etape', 'cine', 'ouv', 'feu', 'lum', 'mus', 'amb', 'obj', 'tDiff']), garde = k => !TR.has(k) && !/^(c|bar|mort|_)\./.test(k), copie = x => JSON.parse(JSON.stringify(x));
export const FRAGMENTS = ['hopital', 'ferme', 'foret', 'montagne', 'labo', 'abysses'], nb = S => FRAGMENTS.filter(f => S.v.frag?.[f]).length;
export const nuit = {
  id: 'nuit', titre: 'Le 5 du mois', date: '22 h 48', sous: 'Sa porte est ouverte.', lieu: 'ecole', roles: ['simon', 'usayuko', 'ashura', 'lysia', 'silva', 'daniel', 'lun'], echec: 'Personne ne viendra vous chercher.', brume: [.004, .0045, .006, .03],
  ias: Object.assign({}, CHASSE, ...M.map(m => m.ias || {})), noms: Object.assign({}, ...M.map(m => m.noms || {})), couls: Object.assign({ grace: '#b9c0ae' }, ...M.map(m => m.couls || {})), quand: Object.assign(Object.fromEntries(VEH.map(k => [k, (S, d, de) => S.parc?.quand(k, d, de)])), ...M.map(m => m.quand || {})), cines: Object.assign({}, ...M.map(m => m.cines || {})), lieux: Object.assign({}, ...M.map(m => m.lieux || {})),
  etapes: M.flatMap(m => m.etapes.map(e => ({ ...e, mission: m.id }))), epilogue: 'La porte est refermée. Vous n\'entendez plus rien. C\'est bien ce qui vous inquiète.',
  // les fiches de chasse d'une mission ne servent qu'à elle
  async monte(S, l) { const m = de(S); for (const q of M) q.libereLieu?.(S); finBoucles(S); S.lu = null; this.ias = { ...CHASSE, ...m.ias }; if (S.hote && S.v.mis !== m.id) { for (const k in S.v) if (k.startsWith('o.') && !k.startsWith('o.V')) S.mets(k, null); S.mets('mis', m.id); } await emprunte(S); await m.monte?.(S, l); },
  debutPartie(S) { const n = S.jeu.salon.nuit; if (n) for (const k in n) S.mets(k, copie(n[k])); }, sauvegarde(S) { return { frag: nb(S), nuit: Object.fromEntries(Object.entries(S.v).filter(([k, x]) => garde(k) && x !== null && x !== undefined)) }; }, surSauve(S) { if (S.hote) S.photoV = copie(Object.fromEntries(Object.entries(S.v).filter(([k]) => garde(k)))); },
  // tout le monde est mort : le monde redevient exactement ce qu'il était au dernier abri
  surReprise(S, i) { finBoucles(S); const P = S.photoV || {}; for (const k of Object.keys(S.v)) { if (!garde(k)) continue; if (k.startsWith('o.')) { const o = S.objets.get(k.slice(2)), e = S.v[k]; if (!e && !P[k]) continue; const nu = Object.fromEntries(Object.keys(e || {}).map(q => [q, null])); S.mets(k, { ...nu, ...o?.e0, ...P[k] }); } else S.mets(k, k in P ? copie(P[k]) : null); } de(S).surReprise?.(S, i); },
  surVar(S, k, x, av) { if (k.startsWith('V.')) S.parc?.change(k.slice(2), x); if (S.lieu) de(S).surVar?.(S, k, x, av); }, surEvenement(S, t, d, e) { de(S).surEvenement?.(S, t, d, e); }, surCache(S, o, j, oui) { de(S).surCache?.(S, o, j, oui); }, surFlash(S, p, x) { de(S).surFlash?.(S, p, x); }, surPercute(S, c, x) { return de(S).ch?.surPercute?.(S, c, x); }, carte(S) { de(S).carte?.(S); }, surEtape(S, i) { de(S).surEtape?.(S, i); }, surDepart(S, n) { de(S).surDepart?.(S, n); }, clignote(S, c, x, t) { return de(S).clignote?.(S, c, x, t); }, echecDe(S) { return de(S).echecDe?.(S); },
  img(S, dt) { majPapier(S); de(S).img?.(S, dt); }, libere(S) { finBoucles(S); }
};
