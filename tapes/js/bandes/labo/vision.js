// Les yeux d'Ashura. Assistée : clair, contours, étiquettes, mécanismes… et Hyuto qui regarde par là. Brute : sombre, mais vraie.
import * as THREE from 'three';
import { reglages as R, nomTouche } from '../../noyau/reglages.js';
import { ETIQUETTES } from './textes.js';
const V = THREE.Vector3, P = new V(), Q = new V(), lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
export class Vision {
  constructor(F) {
    this.F = F; this.L = []; const e = this.e = document.createElement('div'); e.className = 'yeux'; e.innerHTML = '<i class="c1"></i><i class="c2"></i><i class="c3"></i><i class="c4"></i><b class="mode"></b><b class="touche"></b><div class="oeil"><s></s><span>PÈRE REGARDE</span></div><div class="etiq"></div>'; F.hud.r.append(e); this.mode = e.querySelector('.mode'); this.touche = e.querySelector('.touche'); this.oeil = e.querySelector('.oeil'); this.barre = this.oeil.querySelector('s'); this.zone = e.querySelector('.etiq'); this.remet();
  }
  remet() { this.oui = true; this.k = 1; this.vu = 0; this.bloque = null; this.cache_ = false; this.nb = 0; this.temps = 0; this.brut = 0; this.eclat = 0; }
  // f : { p : vecteur, k : clé d'étiquette ou texte, genre, portee, actif }
  ajoute(o) { const e = document.createElement('div'); e.className = 'et ' + (o.genre || ''); e.innerHTML = '<u></u><span></span>'; this.zone.append(e); o.e = e; this.L.push(o); return o; }
  bascule(oui = !this.oui, muet) { if (oui === this.oui) return; this.oui = oui; this.temps = 0; this.eclat = 1; if (!oui) this.nb++; if (!muet) this.F.son(oui ? 'l_tube' : 'l_tube_off', { v: .7, r: oui ? 1.5 : 1.3 }); this.F.surVision?.(oui); }
  maj(dt) {
    const F = this.F, c = F.cam, H = this.F.hud; this.temps += dt; this.brut = this.oui ? 0 : this.brut + dt; this.k += ((this.oui ? 1 : 0) - this.k) * Math.min(1, dt * 14); this.eclat = Math.max(0, this.eclat - dt * 3.2);
    const la = !this.cache_ && !F.plan && F.i.noir < .6 && F.i.blanc < .5; this.e.classList.toggle('oui', la); this.e.classList.toggle('brut', !this.oui); const m = this.oui ? 'VISION ASSISTÉE' : 'VISION BRUTE'; if (this.m !== m) { this.m = m; this.mode.textContent = m; } const t = this.bloque ? '' : nomTouche('lampe') + (this.oui ? ' : couper' : ' : rallumer'); if (this.t !== t) { this.t = t; this.touche.textContent = t; }
    this.oeil.classList.toggle('oui', this.vu > .04); this.oeil.classList.toggle('fort', this.vu > .7); this.barre.style.transform = `scaleX(${this.vu.toFixed(3)})`;
    const W = H.r.clientWidth || innerWidth, h = H.r.clientHeight || innerHeight; for (const o of this.L) { let v = la && this.oui && (!o.actif || o.actif()); if (v) { P.copy(o.p.isVector3 ? o.p : o.p()); const d = P.distanceTo(c.position); v = d < (o.portee || 6); if (v) { Q.copy(P).project(c); v = Q.z < 1 && Math.abs(Q.x) < .96 && Math.abs(Q.y) < .92 && (o.partout || F.espace.voit(c.position, P)); } if (v) { o.e.style.transform = `translate(${((Q.x + 1) / 2 * W).toFixed(1)}px,${((1 - Q.y) / 2 * h).toFixed(1)}px)`; const s = typeof o.k === 'function' ? o.k() : ETIQUETTES[o.k] || o.k; if (o.s !== s) { o.s = s; o.e.lastChild.textContent = s; } } } if (o.v !== v) { o.v = v; o.e.classList.toggle('oui', v); } }
  }
  libere() { this.e.remove(); this.L.length = 0; }
}
// les mains d'Ashura : métal sombre, articulations violettes, manche noire
export function mains(papier, Forme) {
  const une = s => { const f = new Forme(), G = '#8f949e', N = '#24252c', K = '#6a55a8'; f.boite([0, 0, 0], [.085, .040, .095], 'metal', G, { b: .014 }); f.boite([0, .022, .004], [.062, .010, .066], 'plastique', N, { b: .004 }); for (let i = 0; i < 4; i++) { const x = (-.031 + i * .0205) * s, l = [.040, .046, .043, .034][s > 0 ? i : i]; f.boule([x, .004, -.050], .0105, 'plastique', K, { n: 8 }); f.tube([[x, .004, -.052], [x * 1.05, .002, -.052 - l], [x * 1.08, -.016, -.060 - l * 1.55]], [.0098, .0090, .0070], 'metal', G, { n: 8 }); } f.boule([-s * .046, -.004, -.012], .013, 'plastique', K, { n: 8 }); f.tube([[-s * .046, -.004, -.014], [-s * .066, -.004, -.044], [-s * .060, -.010, -.070]], [.0118, .0105, .0085], 'metal', G, { n: 8 }); f.cyl([0, 0, .045], [0, -.006, .10], .030, .034, 'plastique', N, { n: 12 }); f.boule([0, -.004, .075], [.038, .036, .018], 'plastique', K, { n: 12 }); f.tube([[0, -.006, .10], [s * .01, -.03, .20], [s * .05, -.09, .40]], [.046, .058, .070], 'tissu', '#17171d', { n: 14 }); f.tube([[0, -.006, .10], [0, -.010, .118]], [.050, .052], 'tissu', '#2c2c36', { n: 14 }); const m = f.mesh(papier({ garde: 1 })); m.material.u.uDevant.value = 1; m.userData.sansOmbre = 1; return m; }; return { D: une(1), G: une(-1) };
}
export const jaugeVision = (F, dt) => { // il regarde par nos yeux : plus il est à ses écrans, plus il va vite
  const Y = F.yeux, H = F.hyuto, C = F.joueur.cache; if (Y.oui && !F.sauf && H.enChasse && H.m !== 'traque') Y.vu = lim(Y.vu + dt / ((H.m === 'ecran' ? 13 : 24) * (C ? .45 : 1) * (R.mode === 'histoire' ? 1.6 : 1) * (1 + .8 * (F.pitie || 0)))); else Y.vu = Math.max(0, Y.vu - dt / 5);
};
