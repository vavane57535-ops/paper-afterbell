// Une seule nuit, continue. Chaque mission est un module ; tout ce qu'elles changent reste dans l'état commun.
import { CHASSE } from '../monstres.js';
import { emprunte, majPapier, finBoucles, finGouffres, finNoirs, enVue } from './outils.js';
import { couvrefeu } from './couvrefeu.js';
import { vallee } from './vallee.js';
import { hopital } from './hopital.js';
import { ferme } from './ferme.js';
import { foret } from './foret.js';
import { montagne } from './montagne.js';
import { labo } from './labo.js';
import { abysses } from './abysses.js';
import { finale } from './finale.js';
const VEH = ['monteV', 'descendV', 'poseV', 'placeV', 'pleinV', 'chocV'];
const M = [couvrefeu, vallee, hopital, ferme, foret, montagne, labo, abysses, finale], de = S => M.find(m => m.id === S.etape?.mission) || M[0];
// ce qui ne se garde jamais
const TR = new Set(['graine', 'essai', 'etape', 'cine', 'ouv', 'feu', 'lum', 'mus', 'amb', 'obj', 'tDiff']), garde = k => !TR.has(k) && !/^(c|bar|mort|_)\./.test(k), su = k => /^[rmp]\./.test(k) || k === 'rN' || k === 'pN' || k === 'talkie', copie = x => JSON.parse(JSON.stringify(x));
export const FRAGMENTS = ['hopital', 'ferme', 'foret', 'montagne', 'labo', 'abysses'], nb = S => FRAGMENTS.filter(f => S.v.frag?.[f]).length;
export const nuit = {
  id: 'nuit', titre: 'Le 5 du mois', date: '22 h 48', sous: 'La porte d\'Alice est ouverte.', lieu: 'ecole', roles: ['simon', 'usayuko', 'ashura', 'lysia', 'silva', 'daniel', 'lun'], echec: '{Tu n\'as pas survécu|Vous n\'avez pas survécu}.', brume: [.004, .0045, .006, .03],
  ias: Object.assign({}, CHASSE, ...M.map(m => m.ias || {})), noms: Object.assign({ alice: 'Alice', belier: 'Le Bélier Noir', sourire: 'Le Sourire', yiero: 'Yiero', grace: 'Haut-parleur' }, ...M.map(m => m.noms || {})), couls: Object.assign({ grace: '#b9c0ae' }, ...M.map(m => m.couls || {})), quand: Object.assign(Object.fromEntries(VEH.map(k => [k, (S, d, de) => S.parc?.quand(k, d, de)])), ...M.map(m => m.quand || {})), cines: Object.assign({}, ...M.map(m => m.cines || {})), lieux: Object.assign({}, ...M.map(m => m.lieux || {})),
  etapes: M.flatMap(m => m.etapes.map(e => ({ ...e, mission: m.id }))), epilogue: 'Alice est libre. Les six fragments sont détruits. Mais le collier a disparu… et dans les Abysses, Yiero cherche déjà quelqu\'un d\'autre.',
  // les fiches de chasse d'une mission ne servent qu'à elle
  async monte(S, l) { const m = de(S); for (const q of M) q.libereLieu?.(S); finBoucles(S); finGouffres(S); finNoirs(S); enVue(S, null); S.lu = null; this.ias = { ...CHASSE, ...m.ias }; if (S.hote && S.v.mis !== m.id) { for (const k in S.v) if (k.startsWith('o.') && !k.startsWith('o.V')) S.mets(k, null); for (const k of m.vars || []) S.mets(k, null); S.mets('mis', m.id); } await emprunte(S); await m.monte?.(S, l); },
  debutPartie(S) { const n = S.jeu.salon.nuit; if (n) for (const k in n) S.mets(k, copie(n[k])); }, sauvegarde(S) { return { frag: nb(S), nuit: Object.fromEntries(Object.entries(S.v).filter(([k, x]) => garde(k) && x !== null && x !== undefined)) }; }, surSauve(S) { if (S.hote) S.photoV = copie(Object.fromEntries(Object.entries(S.v).filter(([k]) => garde(k)))); },
  // tout le monde est mort : le monde redevient exactement ce qu'il était au dernier abri
  surReprise(S, i) { finBoucles(S); const P = S.photoV || {}; for (const k of Object.keys(S.v)) { if (!garde(k) || su(k)) continue; /* ce qu'on a appris, on le sait encore */ if (k.startsWith('o.')) { const o = S.objets.get(k.slice(2)), e = S.v[k]; if (!e && !P[k]) continue; const nu = Object.fromEntries(Object.keys(e || {}).map(q => [q, null])); S.mets(k, { ...nu, ...o?.e0, ...P[k] }); } else S.mets(k, k in P ? copie(P[k]) : null); } de(S).surReprise?.(S, i); },
  surVar(S, k, x, av) { if (k.startsWith('V.')) S.parc?.change(k.slice(2), x); if (S.lieu) de(S).surVar?.(S, k, x, av); }, surEvenement(S, t, d, e) { if (t === 'reprise' && de(S).id !== 'vallee') S.charge = null; /* le lieu est reposé à neuf */ if (t === 'sauve') { S.sauve(true); if (S.jeu.joueur?.mort) S.revientJ(); } if (t === 'fragment') { const J = S.jeu; J.son.joue('fragment', { v: 1 }); J.son.joue('alice_rage', { v: .55, r: .8 }); J.secoue(.6); J.peur.choc(.8); J.glitch = .5; const n = nb(S); S.hud.annonce('Fragment ' + n + ' sur 6', ['', 'Alice l\'a senti. Elle marche plus vite, maintenant.', 'Alice connaît maintenant {ton prénom|vos prénoms}.', 'Alice peut courir.', 'Les lampes ne l\'arrêtent presque plus.', 'Alice ne {te|vous} lâchera plus.', 'C\'était le dernier. Alice {t\'|vous }attend dans sa chambre.'][n]); } de(S).surEvenement?.(S, t, d, e); }, surCache(S, o, j, oui) { de(S).surCache?.(S, o, j, oui); }, surFlash(S, p, x) { de(S).surFlash?.(S, p, x); }, surPercute(S, c, x) { return de(S).ch?.surPercute?.(S, c, x); }, carte(S) { de(S).carte?.(S); }, surEtape(S, i) { de(S).surEtape?.(S, i); }, surDepart(S, n) { de(S).surDepart?.(S, n); }, clignote(S, c, x, t) { return de(S).clignote?.(S, c, x, t); }, echecDe(S) { return de(S).echecDe?.(S); },
  choisit(S, i) { de(S).choisit?.(S, i); }, plan(S) { return de(S).plan?.(S); },
  img(S, dt) { majPapier(S); de(S).img?.(S, dt); }, libere(S) { finBoucles(S); finGouffres(S); finNoirs(S); enVue(S, null); }
};
