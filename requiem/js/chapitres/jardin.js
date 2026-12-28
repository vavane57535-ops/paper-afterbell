// Chapitre 14 — « La chute d'Alice » (octobre 2025 à janvier 2026).
import { TROUPE, distribue, majDangers, surDanger, videDangers, AMI, brume, info } from './jardin_outils.js';
import { monteJardin, E_AGENTS, E_PIQUES, E_PAROLE, CINES_NUIT, IA_ALICE } from './jardin_nuit.js';
import { monteEcole, emprunte, E_EVAC, CINES_ECOLE, IAS_ECOLE } from './jardin_ecole.js';
import { monteRuine, E_FUSION, CINES_ROYAUME } from './jardin_royaume.js';
import { monteCasino, E_UNDER, CINES_CABARET, IAS_CABARET } from './jardin_cabaret.js';
import { monteVille, surBras, E_RETENUE, E_REGARD, CINES_VILLE, IAS_VILLE } from './jardin_ville.js';
import { E_TITAN, E_COLLIER, CINES_TITAN, IAS_TITAN } from './jardin_titan.js';
const ETAPES = [E_AGENTS, E_PIQUES, E_PAROLE, E_EVAC, E_FUSION, E_UNDER, E_RETENUE, E_REGARD, E_TITAN, E_COLLIER];
export const jardin = {
  id: 'jardin', titre: 'La chute d\'Alice', date: 'Octobre 2025 à janvier 2026', sous: 'Quand tout devient silencieux', lieu: 'jardin', depart: 'depart',
  roles: ['simon', 'bleuette', 'shoda', 'usayuko', 'ashura', 'raven'], renforts: ['grace', 'tirlot', 'miller', 'fen', 'claire', 'elly', 'lun', 'locky'],
  regles: { agonie: 45 }, echec: 'Le silence retombe.',
  noms: { voix: 'Les voix', illusion: 'L\'illusion', ancetre: 'L\'ancêtre', alice: 'Alice', nicolas: 'Nicolas', metal: 'Métal', west: 'Mister West', shark: 'Miss Shark', riyu: 'Riyu', horus: 'Mister Horus', korac: 'Korac', miller: 'Miller', crazie: 'Crazie', skary: 'Skary', agetha: 'Agetha', tele: 'La télévision', frigy: 'Frigy', fusion: 'Alice et les voix', ombre: 'Les voix', fantome: 'Une voix' }, couls: { voix: '#ff8a9a', ombre: '#ff8a9a', fusion: '#ff4a5e', illusion: '#cbbdf0', ancetre: '#ffffff', alice: '#ff5a5a', nicolas: '#9fe8ff', metal: '#9fe8ff', west: '#a8c890', shark: '#dfe8f6', korac: '#c9b8a8', miller: '#7fb8ff', crazie: '#ffc8a0' },
  lieux: { jardin: { brume: [.02, .02, .05, .014], air: 'poussiere', image: { sat: 1.02, contraste: 1.04 }, echo: [10, .35] }, ecole: { brume: [.016, .02, .042, .014], air: 'poussiere', image: { sat: 1, contraste: 1.04 }, echo: [14, .4] }, ruine: { brume: [.018, .02, .046, .014], air: 'poussiere', image: { sat: 1.02, contraste: 1.04 }, echo: [22, .5] }, casino: { brume: [.03, .025, .055, .013], air: 'poussiere', image: { sat: 1, contraste: 1.04 }, echo: [18, .45] }, ville: { brume: [.075, .036, .062, .0095], air: 'cendre', image: { sat: 1.02, contraste: 1.05, bloom: .44 }, echo: [34, .4] } },
  ias: { ami: AMI, alice: IA_ALICE, ...IAS_ECOLE, ...IAS_CABARET, ...IAS_VILLE, ...IAS_TITAN },
  cines: { ...CINES_NUIT, ...CINES_ECOLE, ...CINES_ROYAUME, ...CINES_CABARET, ...CINES_VILLE, ...CINES_TITAN },
  brumeCine(b) { brume(...b); },
  async monte(S, lieu) { S.dg = []; S.mOeil = null; if (lieu === 'jardin') monteJardin(S); if (lieu === 'ecole') { await emprunte(S); monteEcole(S); } if (lieu === 'ruine') monteRuine(S); if (lieu === 'casino') await monteCasino(S); if (lieu === 'ville') await monteVille(S); },
  surEtape(S, i) { videDangers(S); distribue(S, TROUPE[S.etape.id]); },
  surEvenement(S, t, d, e) { switch (t) { case 'dang': surDanger(S, d); break; case 'place': S.place(d.n); break; case 'bras': surBras(S, d); break; case 'pare': S.jeu.effets.etincelles(e?.centre() || S.moi.p, 10, '#ff5a6a'); S.jeu.son.joue('impact', { p: e?.p, v: .5 }); break; } S.etape?.surEv?.(S, t, d, e); },
  img(S, dt) { majDangers(S, dt); },
  apresCine(S) { const B = S.ch.lieux[S.lieu]?.brume; if (B) brume(...B); Object.assign(S.jeu.rendu.r, { bloom: .55, sat: 1, ...(S.ch.lieux[S.lieu]?.image || {}) }); const m = S.objets.get('panmur')?.m; if (m) m.visible = S.etape?.id !== 'parole'; },
  surReprise(S, k) { S.mets('oeil', null); S.mets('mot', null); },
  etapes: ETAPES.map(E => ({ ...E, local(S) { const e = S.jeu.joueur?.e; if (e) e.pv = e.pvMax; E.local?.(S); } }))
};
