/* Les démons de la Lune de sang : on ne voit d'eux qu'une silhouette noire et deux yeux. Ils foncent ; la fléchette n'endort qu'à bout portant. */
import * as THREE from 'three';
import { Personnage } from '../../noyau/personnage.js';
import { Forme } from '../../noyau/geo.js';
import { papier } from '../../noyau/papier.js';
const V = THREE.Vector3;
export class Ombre extends Personnage {
  constructor(F, modele, ech) { super(F.scene, F.espace, F.lum, { nom: 'ombre_' + modele, modele, base: F.base, ech, etat: { visible: false, fin: 256 } }); this.F = F; this.m = 'rien'; this.v_ = 3.5; }
  async charge() { await super.charge(); const P = this.perso; P.u.uTeinte.value.setRGB(.010, .006, .010); const f = new Forme(); for (const s of [-1, 1]) f.boule([s * .075, .155, .205], [.026, .020, .014], 'uni', '#ff2a18', { n: 10, lueur: 1 }); this.oeil = f.mesh(papier({ emis: 2.6 })); this.oeil.userData.sansOmbre = 1; P.os.get('tete').add(this.oeil); this.pasDeRegard = true; this.surPas = () => { if (this.m === 'court') this.F.son('pas_tueur_dur', { p: this.p, v: .6, r: 1.25, portee: 24 }); }; }
  guette(x, z, ry, g) { this.place(x, z, ry); this.stop(); this.m = 'guet'; this.montre(true); this.oeil.visible = true; this.allure = 'normal'; if (g) this.geste(g, { boucle: true, tenir: true, fondu: .05 }); }
  lance(v = 3.5) { this.stop(); this.m = 'court'; this.v_ = v; this.allure = 'sprint'; this.tR = 0; this.esq = 0; this.d = 99; this.F.son('hurle', { p: this.p, v: .7, r: 1.15 + Math.random() * .2, portee: 40 }); }
  dort() { this.m = 'dort'; this.chemin = null; this.vit = 0; this.stop(); this.geste('chute_avant', { tenir: true, fondu: .08, vitesse: 1.3 }); this.oeil.visible = false; this.F.son('corps_tombe', { p: this.p, v: .9 }); }
  esquive() { const J = this.F.joueur, x = J.p.x - this.p.x, z = J.p.z - this.p.z, l = Math.hypot(x, z) || 1, s = Math.random() < .5 ? -1 : 1; this.esq = .6; this.ex = -z / l * s * 2.4 - x / l * 1.3; this.ez = x / l * s * 2.4 - z / l * 1.3; this.F.son('tissu_frotte', { p: this.p, v: .8, r: .8 }); }
  range() { this.m = 'rien'; this.stop(); this.montre(false); }
  pense(dt) {
    if (this.m === 'rien') return; const F = this.F, J = F.joueur; if (this.m === 'court' && !F.mort && !F.sauf) { const d = Math.hypot(J.p.x - this.p.x, J.p.z - this.p.z); this.d = d; if (this.esq > 0) { this.esq -= dt; this.v.set(this.ex, 0, this.ez); this.espace.bouge(this, dt); } else { if ((this.tR -= dt) < 0 || !this.chemin?.length) { this.tR = .25; this.chemin = d < 5 && F.espace.voit(new V(this.p.x, 1, this.p.z), new V(J.p.x, 1, J.p.z)) ? [new V(J.p.x, 0, J.p.z)] : this.espace.chemin(this.p, J.p, a => a.porteC && !a.porteC.ouverte && !a.porteC.casse ? 0 : 1); } this.suit(dt, this.v_, .2); } if (d < .95) { this.m = 'prend'; F.meurt('ombre', this); } } else if (this.m === 'guet' && this.chemin?.length) this.suit(dt, this.v_); this.maj(dt);
  }
}
