// Bac à sable pour les essais : ?ch=essai&lieu=ecole
import { CHASSE, CORPS, lache } from '../monstres.js';
import { Parc } from '../vehicules.js';
import { emprunte } from '../nuit/outils.js';
const Q = new URLSearchParams(location.search);
export const essai = {
  id: 'essai', titre: 'Essai', date: '', sous: '', lieu: Q.get('lieu') || 'ecole', depart: Q.get('dep') || 'depart', roles: ['simon', 'usayuko', 'ashura', 'lysia', 'silva', 'daniel', 'lun'], brume: [.004, .0045, .006, .03], regles: { frayeurs: Q.has('calme') ? 0 : 1 },
  quand: Object.fromEntries(['monteV', 'descendV', 'poseV', 'placeV', 'pleinV', 'chocV'].map(k => [k, (S, d, de) => S.parc?.quand(k, d, de)])), surVar(S, k, x) { if (k.startsWith('V.')) S.parc?.change(k.slice(2), x); },
  async monte(S) { await emprunte(S); S.parc = new Parc(S); S.jeu.peur.prepare(['alice', 'eleve', 'soldat']); window.essaiM = { parc: S.parc, lache: (...a) => lache(S, ...a), CORPS }; }, ias: CHASSE,
  etapes: [{ id: 'a', nom: 'Essai', debut(S) { S.objectif('Essai'); } }]
};
