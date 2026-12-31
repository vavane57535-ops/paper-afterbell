// Réglages globaux, partagés par le local et toutes les bandes. Les touches sont des positions physiques : ZQSD et WASD marchent sans rien changer.
import { lis, garde } from './sauvegarde.js';
export const DEFAUT = {
  volGeneral: .9, volAmbiance: .85, volEffets: 1, volVoix: .9, volMusique: .7,
  sens: 1, inverseY: false, fov: 70, balance: .5, secousses: true, clignote: true, sursauts: .7,
  texte: 1, contraste: 0, lumi: 1, soustitres: true, legendes: false, bande: 1, timecode: true, cadre43: false, qualite: 'normal',
  mode: 'normal', gesteSimple: false, maintenir: false, violenceReduite: false, indications: true, accroupiBascule: true,
  touches: { avant: 'KeyW', arriere: 'KeyS', gauche: 'KeyA', droite: 'KeyD', courir: 'ShiftLeft', accroupi: 'KeyC', accroupi2: 'ControlLeft', agir: 'KeyE', lampe: 'KeyF', carnet: 'Tab', pause: 'Escape', objet: 'KeyG' },
};
export const NOMS_TOUCHES = { avant: 'Avancer', arriere: 'Reculer', gauche: 'Aller à gauche', droite: 'Aller à droite', courir: 'Courir', accroupi: 'S’accroupir', accroupi2: 'S’accroupir (2)', agir: 'Agir', lampe: 'Lampe', carnet: 'Carnet', pause: 'Pause', objet: 'Lancer / autre action' };
const S = lis('prefs', {}), ecoute = new Set(); if (S.d.rev !== 3) { delete S.d.legendes; delete S.d.mode; } // jusqu'à la 0.2 les bruits étaient écrits d'office : ce choix-là ne se garde pas
export const reglages = { ...DEFAUT, ...S.d, rev: 3, touches: { ...DEFAUT.touches, ...(S.d.touches || {}) } }; export const reglagesAbimes = !S.ok;
export const surReglage = f => { ecoute.add(f); return () => ecoute.delete(f); };
export function regle(k, v) { reglages[k] = v; garde('prefs', reglages); ecoute.forEach(f => f(k, v)); }
export function regleTouche(a, code) { for (const k in reglages.touches) if (reglages.touches[k] === code) reglages.touches[k] = reglages.touches[a]; reglages.touches[a] = code; garde('prefs', reglages); ecoute.forEach(f => f('touches', a)); }
export function remetTouches() { reglages.touches = { ...DEFAUT.touches }; garde('prefs', reglages); ecoute.forEach(f => f('touches')); }
// nom affiché d'une touche : celui du vrai clavier si le navigateur le donne, sinon un clavier français
const AZERTY = { KeyQ: 'A', KeyW: 'Z', KeyA: 'Q', KeyZ: 'W', KeyM: ',', Semicolon: 'M' }, FIXES = { ShiftLeft: 'Maj', ShiftRight: 'Maj droite', ControlLeft: 'Ctrl', ControlRight: 'Ctrl droite', AltLeft: 'Alt', Space: 'Espace', Tab: 'Tab', Escape: 'Échap', Enter: 'Entrée', ArrowUp: '↑', ArrowDown: '↓', ArrowLeft: '←', ArrowRight: '→', Backspace: 'Retour' };
let carte = null; navigator.keyboard?.getLayoutMap?.().then(m => { carte = m; ecoute.forEach(f => f('touches')); }).catch(() => {});
export const nomTouche = c => { const k = reglages.touches[c] || c; return FIXES[k] || carte?.get(k)?.toUpperCase() || AZERTY[k] || k.replace(/^(Key|Digit|Numpad)/, ''); };
