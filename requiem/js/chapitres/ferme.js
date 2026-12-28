// « La ferme » — juillet à septembre 2026. Le dernier chapitre : ce que Simon devient, et ceux qui l'attendent.
import { V3, emprunte, habille, menage, range, souvenir, trace, anneau, ciel, suitCiel, distribue, pouvoirs, ouieFin, finCalque, cadre, pnj, vueChoix, repondu } from './ferme_outils.js';
import { ECOLE, IAS_ECOLE, CINES_ECOLE, QUAND_ECOLE, evtEcole, poseEcole, objPorte } from './ferme_ecole.js';
import { CHARIOT, IAS_CHARIOT, CINES_CHARIOT, poseAtelier, evtChariot } from './ferme_chariot.js';
import { COURS, IAS_COURS, CINES_COURS, evtCours } from './ferme_cours.js';
import { MAISON, IAS_MAISON, CINES_MAISON, evtMaison } from './ferme_maison.js';
import { FIN, IAS_FIN, CINES_FIN, evtFin } from './ferme_fin.js';
import { VILLE, CINES_VILLE, QUAND_VILLE, evtVille, poseRue } from './ferme_ville.js';
const RAZ = ['las', 'calme', 'fin1', 'som', 'dort', 'app', 'ph', 'choix', 'go', 'bloc', 'lance', 'tendue', 'coupes', 'laevK', 'nT', 'fier', 'coup', 'arr', 'crs', 'tient', 'b', 'pince', 'cale', 'plante', 'hisse', 'cha', 'verre', 'rage', 'lec', 'pts', 'cer', 'colr', 'repas', 'mange', 'corv', 'pou', 'nP', 'rid', 'lz', 'tou', 'hl', 'fo', 'imob', 'hac', 'ouv8', 'mains', 'main8', 'lache8', 'fait8', 'monte', 'nerf', 'at'], CIEL = { rue: 'soir', campagne: 'crepuscule', ecole: 'nuit' };
/* après le mouvement de chacun : les souvenirs restent transparents, même en cinématique */
const apresEtres = S => { if (S.etape?.souvenirs) for (const j of S.joueurs()) if (!S.etape?.souvenirs.includes(j.heros) && j.perso) souvenir(j.perso, S.v['dis.' + j.id] ? 1.5 : 1); for (const e of S.ias.values()) if (e.d.souvenir && e.perso) souvenir(e.perso, e.d.souvenir); if (S.enCine) for (const x of S.enCine.act.values()) if (x.souv) { x.P.u.uAlpha.value = Math.min(x.P.u.uAlpha.value, 1 - .38 * x.souv); } };
export const ferme = {
  id: 'ferme', titre: 'La ferme', date: 'Juillet à septembre 2026', sous: 'Parfois, les démons ne sont pas ceux qu\'on croit', lieu: 'rue', depart: 'depart', roles: ['simon', 'ashura', 'daniel', 'alice'], renforts: ['usayuko', 'lysia', 'silva', 'bleuette'],
  lieux: { rue: { brume: [.15, .066, .062, .010], air: 'poussiere', echo: [8, .35] }, ecole: { brume: [.012, .013, .032, .014], air: 'poussiere', echo: [9, .45] }, casino: { brume: [.012, .007, .02, .012], air: 'poussiere', echo: [7, .5] }, campagne: { brume: [.19, .08, .11, .007], air: 'poussiere', echo: [2, .08] } },
  brume: [.012, .013, .032, .014], echec: 'Pas encore.', regles: { camera: (C, dt, S) => { S.etape?.camera?.(C, dt, S); if (S.etape) apresEtres(S); } },
  noms: { voix: 'La voix', homme: 'L\'homme', blue: 'Blue', colt: 'Colt', eleve2: 'Blue', eleve3: 'Colt', voltage: 'Voltage', herisson: 'Hedgehog', eddie: 'Eddie', disco: 'Disco', laev: 'Lævateinn', miller: 'Miller', agetha: 'Agetha', colere: 'Les voix', vivian: 'Vivian', skary: 'Skary', surv: 'Surveillant', surv1: 'Surveillant', personne: '???', m0: 'Un soldat', m1: 'Un soldat', neuf: 'Ashura', voix0: 'Une voix', voix1: 'Une voix' },
  couls: { voix: '#ff5a5a', homme: '#c9cfe0', blue: '#8fc4ff', colt: '#ffb070', voltage: '#ff9a4a', herisson: '#ff5a4a', eddie: '#ffb0a0', disco: '#ffe04a', laev: '#b8c8f0', miller: '#5a9cff', agetha: '#3ff0ff', colere: '#ff3446', vivian: '#ff9ac8', skary: '#b8b0c8', surv: '#b0b4d0', surv1: '#b0b4d0', personne: '#e9e2f5' },
  ias: { fige: { ouie: 0, decide: () => true }, pnj, ...IAS_ECOLE, ...IAS_CHARIOT, ...IAS_COURS, ...IAS_MAISON, ...IAS_FIN }, quand: { choisi: repondu, ...QUAND_VILLE, ...QUAND_ECOLE }, cines: { ...CINES_VILLE, ...CINES_ECOLE, ...CINES_CHARIOT, ...CINES_COURS, ...CINES_MAISON, ...CINES_FIN },
  async monte(S, n) { await emprunte(S); if (S.mort) return; if (n === 'rue') poseRue(S); if (n === 'ecole') { poseEcole(S); objPorte(S); poseAtelier(S); } ciel(S, CIEL[n] && n !== 'ecole' ? CIEL[n] : null); },
  surEtape(S) { const E = S.etape; if (S.hote) distribue(S, E.roles, E.garde); const J = S.jeu.joueur; J.kit0 = null; },
  surEvenement(S, t, d) { if (t === 'place') S.place(d.n); else if (t === 'ligne') trace(S, d.a, d.b, d.l, d.d, d.c); else if (t === 'rond') anneau(S, new V3(...d.p), d.r, d.d, d.c); else evtEcole(S, t, d) || evtChariot(S, t, d) || evtCours(S, t, d) || evtMaison(S, t, d) || evtFin(S, t, d) || evtVille(S, t, d); },
  surFlash(S) { S.demande('eblouis', {}); }, surReprise(S) { for (const k of RAZ) S.mets(k, null); },
  img(S, dt) { const J = S.jeu.joueur, k = S.etape?.id + J.heros; if (J.kit0 !== k) { J.kit0 = k; pouvoirs(S, S.etape?.kit?.(S, J.heros)); } vueChoix(S, dt); habille(S); suitCiel(S, dt); menage(S); },
  apresCine(S) { S.lumC = { ...(S.v.lum || {}) }; S.etape?.apresCine?.(S); if (S.hote && S.loc?.finCine) { S.loc.finCine = 0; S.suite(); } },
  libere(S) { range(S); ciel(S, null); ouieFin(S); finCalque(); cadre.uMouille && (cadre.uMouille.value = 0); },
  etapes: [...VILLE, ...ECOLE, ...CHARIOT, ...COURS, ...MAISON, ...FIN]
};
