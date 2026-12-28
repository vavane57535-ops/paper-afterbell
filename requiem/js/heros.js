// Les personnages jouables : personne ici ne sait se battre contre ça. Chacun a un seul don, pour survivre.
import * as THREE from 'three';
const V3 = THREE.Vector3, w = new V3();
export const CAP = {
  flash: { nom: 'Flashbang', ic: 'flash', recharge: 50, charges: 2, aide: 'Aveugle ce qui regarde et le fait fuir quelques secondes. Ferme les yeux.', fait(J, S) { J.bras.forceG = 'tend'; J.occupe(.4); J.apres(.2, () => { const d = J.dirCam(new V3()); S.projectile({ m: 'flash', p: J.main().toArray(), v: d.multiplyScalar(10).add(w.set(0, 2.6, 0)).toArray(), g: 14, reb: .4, vie: 1.1, de: J.e.id, fin: 'flash' }); J.bras.forceG = null; }); } },
  scan: { nom: 'Balayage', ic: 'oeil', recharge: 38, aide: 'Ses yeux d\'androïde voient à travers les murs pendant cinq secondes. Elle ne saigne pas.', fait(J, S) { S.revele(34, 5); J.jeu.glitch = .35; J.jeu.son.joue('robot_bip', { v: .6 }); } },
  coup: { nom: 'Dropkick', ic: 'pied', recharge: 55, aide: 'Deux pieds joints : jette la chose au sol, une fois. Après, cours.', fait(J, S) { const c = J.cibles(2.6, 1)[0]; if (!c) return J.rate('Rien à portée.'); J.geste('dropkick', { vitesse: 1.4 }); J.elan(new V3(Math.sin(J.yaw), 0, Math.cos(J.yaw)).multiplyScalar(6), .22); J.occupe(.7); J.jeu.secoue(.7); J.jeu.son.joue('coup_fort', { p: c.p }); S.demande('_repousse', { id: c.id, t: 4 }); S.bruit(J.e.p, 16, J.e); } },
  ombre: { nom: 'Dans l\'ombre', ic: 'ombre', recharge: 48, aide: 'Disparaît aux yeux de tout, sept secondes. Les pas s\'entendent encore.', fait(J, S) { J.invisible(7); S.effet('ombre', { p: J.e.p.toArray() }); J.jeu.son.joue('ombre', { v: .6 }); } },
  flair: { nom: 'Flair', ic: 'patte', recharge: 30, aide: 'Sent ce qui est passé là, et de quel côté se trouve ce que vous cherchez.', fait(J, S) { J.jeu.son.joue('flaire', { v: .8 }); S.revele(18, 4); J.jeu.hud.cap?.(8); } },
  ecoute: { nom: 'Écoute', ic: 'oreille', recharge: 24, aide: 'Ferme les yeux. Chaque pas, chaque souffle devient une lueur.', fait(J, S) { J.ecoute = 6; } },
  nuit: { nom: 'Yeux de nuit', ic: 'lune', recharge: 40, aide: 'Voit sans lampe et marche sans bruit pendant douze secondes.', fait(J, S) { J.nyct = 12; J.bonus('bruit', .15, 12); J.jeu.son.joue('ombre', { v: .3, r: 1.4 }); } }
};
const H = (nom, titre, coul, o) => ({ nom, titre, coul, vit: 1, pv: 100, bruit: 1, ...o });
export const HEROS = {
  simon: H('Simon', 'Agile et malin', '#cbbdf0', { vit: 1.05, bruit: .7, cap: [CAP.flash] }),
  usayuko: H('Usayuko', 'N\'a peur de rien, d\'habitude', '#a58be0', { cap: [CAP.coup] }),
  ashura: H('Ashura', 'L\'ombre en rollers', '#b48cff', { vit: 1.07, bruit: .85, cap: [CAP.ombre] }),
  lysia: H('Lysia', 'Androïde sous une peau humaine', '#ff9ac4', { sansFatigue: 1, sansSang: 1, vit: .96, bruit: 1.1, cap: [CAP.scan] }),
  silva: H('Silva', 'Sang-froid', '#dfe6ff', { cap: [CAP.flair] }),
  daniel: H('Daniel', 'Vient du monde en couleur', '#ffc861', { bruit: .9, cap: [CAP.ecoute] }),
  lun: H('Lun', 'Deux queues, mille sourires', '#c7ccff', { bruit: .5, cap: [CAP.nuit] })
};
