// « Lune de sang » — 27 au 30 mars 2025. Première nuit : les amis deviennent fous. Seconde nuit : le règlement a un œil.
import { emprunte, murePortes, poseEcole, lune as astre, eteintLune, habille, menage, veilleCiel, ciel, range, relaye, ecran, CLAIR, tic } from './lune_outils.js';
import { NUIT_B, IAS_B, CINES_B, QUAND_B, JEU_B, poseB } from './lune_nuit1b.js';
import { NUIT_DEUX, IAS_N2, CINES_N2, pose2, vuBon, vuPupi, vuCompte } from './lune_nuit2.js';
import { NUIT_UNE, IAS_UNE, CINES_UNE, QUAND_UNE, poseUne, vueUne } from './lune_nuit1.js';
const RAZ = ['main', 'sol', 'soin', 'passe', 'simon', 'lig', 'fin1', 'sac', 'fus', 'cib', 'dos', 'dd', 'cles', 'av', 'fx', 'puniB', 'trP', 'torche', 'gu', 'guet', 'depose'];
export const lune = {
  id: 'lune', titre: 'Lune de sang', date: '27 au 30 mars 2025', sous: 'Une nuit pour les amis, une nuit pour le règlement', lieu: 'ecole', lieux: { campagne: { brume: [.34, .165, .115, .011], air: 'poussiere', image: { bloom: .7 } } }, depart: [-3.2, 0, -8.8, 1.57], roles: ['simon', 'lysia', 'elly', 'raven'], renforts: ['ashura', 'shawn', 'locky', 'bleuette'],
  brume: [.012, .012, .030, .013], air: 'poussiere', echo: [9, .45], echec: 'La nuit a gagné. Encore une fois.',
  noms: { voix: '???', kyu: 'Kyu', aubrey: 'Aubrey', oliver: 'Oliver', grek: 'Grek', wood: 'Miss Wood', leiah: 'Leiah', yae: 'Yae', lisha: 'Lisha', eleve4: 'Lisha', eleve3: 'Leiah', lili: 'Lili', gadhis: 'Gadhis', loic: 'Loïc', belier: 'Bélier Noir', benjamin: 'Benjamin' },
  couls: { voix: '#ffd23a', kyu: '#d9c7ff', aubrey: '#ff6a5a', oliver: '#ff6a5a', grek: '#ff6a5a', wood: '#ff9a7a', leiah: '#ffb7cf', yae: '#cfd6ee', lisha: '#ffd9a0', eleve4: '#ffd9a0', eleve3: '#ffb7cf', lili: '#ff4a5a', gadhis: '#e6e8ff', loic: '#d8d0c0', belier: '#ffd23a', benjamin: '#ff6a5a' },
  ias: { ...IAS_UNE, ...IAS_B, ...IAS_N2 }, quand: { ...QUAND_UNE, ...QUAND_B }, cines: { ...CINES_UNE, ...CINES_B, ...CINES_N2 },
  async monte(S, n) { if (n !== 'ecole') return; await emprunte(S); if (S.mort) return; poseEcole(S); astre(S); ciel(S, CLAIR, 99); veilleCiel(S); poseUne(S); poseB(S); pose2(S); },
  surEvenement(S, t, d) { relaye(S, t, d) || vuBon(S, t, d) || vuPupi(S, t, d) || vuCompte(S, t, d); if (t === 'blancB') { S.jeu.rendu.r.blanc = 1; S.jeu.noirVers = 1; S.jeu.noirV = 1.4; tic(S, (dt, u) => { S.jeu.rendu.r.blanc = Math.max(0, 1 - u * 1.2); return u > 1; }); } }, surImpact(S, q) { JEU_B.impact(S, q); },
  surEtape(S, i) { const E = this.etapes[i]; if (i && E.cine && E.depart && S.jeu.joueur) S.place(E.depart); },
  surReprise(S) { for (const k of RAZ) S.mets(k, null); },
  apresCine(S) { S.lumC = { ...(S.v.lum || {}) }; },
  img(S, dt) { S.hud.e.jauge.style.bottom = '39%'; murePortes(S); habille(S); vueUne(S, dt); menage(S); },
  libere(S) { S.hud.e.jauge.style.bottom = ''; range(S); eteintLune(S); ecran(S); },
  etapes: [...NUIT_UNE, ...NUIT_B, ...NUIT_DEUX]
};
