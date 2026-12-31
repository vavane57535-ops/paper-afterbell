// CE QU'ELLY A SUR LUI : l'appareil photo de Simon, le scalpel, la trousse, et les papiers à lire.
// Le flash : clic droit tenu pour viser puis clic gauche, ou la touche de la lampe. Le clic gauche seul ne fait jamais rien.
// F.objets.pret        l'appareil est rechargé        F.objets.vise  on tient le clic droit        F.objets.viseK  0 à 1
// F.objets.flash()     déclenche ; vrai si l'éclair est parti. Envoie « flash » { p, d, vise, rang }
// F.objets.tirage(o)   une vraie photo : { cam: [x,y,z], vers: [x,y,z], fov, l, h, avant(), apres() } rend une toile, à donner à F.lit({ photo })
// F.objets.prends(nom) 'appareil' 'trousse' 'scalpel' : l'objet passe dans la poche, bras et son compris. Envoie « objet » { nom }
import * as THREE from 'three';
import { Forme } from '../../noyau/geo.js';
import { papier } from '../../noyau/papier.js';
import { reglages as R } from '../../noyau/reglages.js';
const V = THREE.Vector3, DEG = Math.PI / 180, lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
// où se trouve chaque papier : place, [penché, tourné], largeur, hauteur
const PAPIERS = {
  frigo: { p: [14.205, 1.42, -7.32], r: [0, 90], l: .17, h: .22 }, dossier: { p: [15.17, .782, -4.46], r: [-90, 165], l: .22, h: .30 }, programme: { p: [4.0, 1.5, -32.165], r: [0, 0], l: .32, h: .42 },
  consigne: { p: [11.42, 1.55, -10.965], r: [0, 0], l: .24, h: .32 }, alice: { p: [-17, .80, -54], r: [-90, 15], l: .20, h: .27, table: true }, craie: { p: [-15.17, 1.35, -45.62], r: [0, 90], l: .52, h: .40, craie: true },
};
// main gauche, puis main droite, autour de l'appareil levé
const TIENT = { p: [-.088, -.185, -.262], f: [.30, .62, -.72], n: [.92, -.1, .25], d: [.55, .60, .66, .74], t: .45, c: .75, v: 20 };
export class Objets {
  static SONS = ['flash', 'flash_recharge', 'flash_pret', 'flash_vide', 'photo', 'photo_sort', 'papier', 'ramasse', 'tissu_frotte'];
  constructor(F) { this.F = F; this.zero(); }
  zero() { this.dit = false; this.t1 = -99; this.pretDit = true; this.rang = 0; this.tR = 0; this.vise = false; this.viseK = 0; this.leve = 0; this.eclairK = 0; this.recul = 0; this.demande = 0; this.sonR?.stop?.(.05); this.sonR = null; }
  monte() { this.monteAppareil(); this.montePapiers(); this.monteScalpel(); const F = this.F; F.ecoute('piece', d => { if (d.de === 'infirmerie' && !F.e.objets.trousse && F.e.etape !== 'fenetre') { F.e.objets.trousse = true; F.son('ramasse', { v: .6 }); F.son('tissu_frotte', { v: .5 }); F.dit('objet', { nom: 'trousse' }); } }); }
  regle() { } libere() { this.sonR?.stop?.(); for (const c of this.toiles || []) c.dispose(); }
  prend() { } // F.e.objets est tenu à jour sur place
  applique(e) { this.zero(); this.g.visible = false; this.eclair.niveau = 0; this.eclair.allumee = false; if (this.F.D.scalpel) this.F.D.scalpel.visible = !e.objets.scalpel; this.scal.visible = this.scalA && !e.objets.scalpel; }
  prends(nom) { const F = this.F, o = F.e.objets; if (o[nom]) return false; o[nom] = true; F.bras.geste('prend'); F.son('ramasse', { v: .8 }); F.secousse(F.joueur.p, .12); if (nom === 'scalpel') { F.D.scalpel.visible = false; this.scal.visible = false; } F.dit('objet', { nom }); return true; }

  // ── l'appareil
  monteAppareil() {
    const F = this.F, g = this.g = new THREE.Group(), f = new Forme(), n = '#24222a', c = '#c9bfae'; f.boite([0, 0, 0], [.150, .088, .062], 'metal', n, { b: .010 }); f.boite([0, .012, -.002], [.152, .030, .063], 'tissu', '#5a2f3a', { b: .004 }); f.boite([0, .052, 0], [.060, .026, .050], 'metal', c, { b: .006 }); f.cyl([0, -.004, -.030], [0, -.004, -.066], .031, .029, 'metal', c, { n: 20 }); f.cyl([0, -.004, -.064], [0, -.004, -.070], .023, .021, 'metal', '#0d0d12', { n: 20 }); f.boite([.052, .058, -.004], [.042, .040, .034], 'metal', n, { b: .005 }); f.boite([.052, .058, -.022], [.036, .032, .004], 'glace', '#f2efe4', { b: .001 }); f.cyl([-.052, .044, 0], [-.052, .054, 0], .011, .011, 'metal', '#b23a2e', { n: 12 });
    f.boite([0, .010, .032], [.040, .030, .006], 'metal', '#3a3842', { b: .002 }); f.boite([0, .010, .0355], [.030, .021, .002], 'glace', '#0c1220', { b: 0 }); f.boite([0, -.024, .032], [.112, .010, .003], 'metal', '#15141a', { b: .001 }); f.cyl([.052, -.002, .031], [.052, -.002, .037], .010, .010, 'metal', '#8f8a80', { n: 14 }); for (const s of [-1, 1]) f.boite([s * .077, .022, 0], [.006, .012, .016], 'metal', '#a9a294', { b: .001 });
    const mat = papier(), m = f.mesh(mat), v = new Forme(), w = new Forme(); v.boule([-.052, .020, .034], .0052, 'metal', '#ff5a3a', { n: 8 }); w.boule([-.052, .020, .034], .0052, 'metal', '#6fe08a', { n: 8 }); this.rouge = v.mesh(mat); this.vert = w.mesh(mat); for (const o of [m, this.rouge, this.vert]) { o.userData.sansOmbre = 1; o.frustumCulled = false; g.add(o); } g.visible = false; g.scale.setScalar(.74); g.rotation.order = 'YXZ'; F.main.add(g);
    this.eclair = F.lum.ajoute({ nom: 'eclair', type: 'point', p: new V(), couleur: new THREE.Color('#f3f1ff'), force: 13, portee: 15, ombre: false, dyn: true, prio: 9, niveau: 0, allumee: false }); this.poseG = { ...TIENT, p: [...TIENT.p] }; this.poseD = { ...TIENT, p: [...TIENT.p] };
  }
  get pret() { return this.F.t - this.t1 >= this.F.V.flash.recharge; }
  // la main qui le tient : la gauche si la droite est prise par quelqu'un ou par le scalpel
  get seule() { const F = this.F; return !!F.porter.qui || !!F.bras.objet; }
  get peut() { const F = this.F; return !!F.e.objets.appareil && F.libre && !F.mourant && !F.gestes.soinOu && !F.porter.t && F.porter.main === null && !F.vue; }
  flash() {
    const F = this.F, J = F.joueur; if (!this.peut) return false; if (!this.pret) { if (F.t - (this.tV || -9) > .25) { this.tV = F.t; F.son('flash_vide', { v: .8 }); this.recul = .35; this.leve = Math.max(this.leve, .5); } return false; }
    const C = F.V.flash; if (this.rang > 0 && F.t - this.tR > C.cran) { const n = Math.floor((F.t - this.tR) / C.cran); this.rang = Math.max(0, this.rang - n); } const d = new V(0, 0, -1).applyQuaternion(F.cam.quaternion), p = F.cam.position.clone(), rang = this.rang; this.t1 = this.tR = F.t; this.rang++; this.pretDit = false; this.leve = 1.1; this.recul = 1; F.uni.fois('geste-viser');
    F.son('flash', { v: 1 }); this.eclairK = 1; this.pE = null; F.peur.eclair(.8); F.secousse(J.p, .3); const moi = this, r = 12 / C.recharge; F.fils.lance((function* () { yield .5; moi.sonR = F.son('flash_recharge', { v: .8, r }); for (let i = 0; i < 3 && !moi.pret; i++) { F.bruit(J.p, F.V.bruit.recharge, 'l’appareil qui siffle', 'joueur'); yield C.recharge / 3.2; } })(), 'recharge');
    F.bruit(J.p, F.V.bruit.flash, 'un flash', 'joueur'); const vu = F.alice.flash(p, d, rang); F.dit('flash', { p, d, vise: this.vise, rang, vu: !!vu }); return true;
  }
  // un éclair ailleurs que dans nos mains
  eclat(v = 1, p = null, force = 13) { this.F.peur.eclair(v); this.pE = p; this.eclair.force = force; this.eclairK = 1; }
  maj(dt) {
    const F = this.F, E = F.ent, J = F.joueur, ok = this.peut; if (ok && !this.dit) { this.dit = true; if (F.e.etape === 'bal') F.gestes.montre('viser'); } const veut = ok && !!E.clic[2]; if (veut && !this.vise) F.son('tissu_frotte', { v: .3, r: 1.3 }); this.vise = veut; J.zoom = false;
    if (ok) { if (E.clicNeuf[0]) { if (this.vise || this.viseK > .35) { E.clicNeuf[0] = false; this.flash(); } } if (E.presse('lampe')) { E.mange('lampe'); this.flash(); } } if (!this.pretDit && this.pret) { this.pretDit = true; if (F.e.objets.appareil) F.son('flash_pret', { v: .8 }); }
    const L = this.eclair; this.eclairK = Math.max(0, this.eclairK - dt * 4.2); L.niveau = this.eclairK ** 2; L.allumee = L.niveau > .01; if (L.allumee) L.p.copy(this.pE || F.cam.position); else { L.force = 13; }
    // levé tant que l'on vise, et un instant après l'éclair
    this.leve = Math.max(0, this.leve - dt); this.recul = Math.max(0, this.recul - dt * 3.4); const but = this.vise || this.leve > 0 && ok ? 1 : 0; this.viseK += (but - this.viseK) * (1 - Math.exp(-dt * (but ? 19 : 11))); const k = this.viseK, g = this.g, B = F.bras.app; g.visible = k > .03 && !!F.e.objets.appareil; if (!g.visible) { B.G = B.D = null; return; }
    const s = this.seule ? 1 : 0, b = J.bob * .5, v = Math.min(1, (J.vit || 0) / 3), x = (s ? -.075 : 0) + Math.sin(b) * .006 * v, y = -.128 - (1 - k) * .26 + Math.abs(Math.cos(b)) * .007 * v + .003 * Math.sin(F.t * 1.3) + .012 * this.recul, z = -.300 + .034 * this.recul; g.position.set(x, y, z); g.rotation.set(.10 + .20 * this.recul - (1 - k) * .5, s ? .10 : 0, s ? .05 : 0); this.rouge.visible = !this.pret; this.vert.visible = this.pret;
    const P = this.poseG, D = this.poseD; P.p[0] = x + TIENT.p[0]; P.p[1] = y + TIENT.p[1] + .128; P.p[2] = z + TIENT.p[2] + .300; D.p[0] = -x + TIENT.p[0]; D.p[1] = P.p[1]; D.p[2] = P.p[2]; const tient = but || k > .25; B.G = tient ? P : null; B.D = tient && !s ? D : null; this.main = s ? 'G' : 'D';
  }
  /* Une vraie photo, prise d'un vrai point de vue. avant() place les gens, apres() les remet : la partie ne voit rien. */
  tirage(o) {
    const F = this.F, l = o.l || 768, h = o.h || 576, c = new THREE.PerspectiveCamera(o.fov || 46, l / h, .05, 60), rt = new THREE.WebGLRenderTarget(l, h, { depthBuffer: false }), L = this.eclair, s = [L.niveau, L.allumee, L.p.clone(), L.force], mv = F.main.visible, cv = document.createElement('canvas'); cv.width = l; cv.height = h; c.position.set(...o.cam); c.lookAt(...o.vers); c.updateMatrixWorld(true);
    try { o.avant?.(); F.main.visible = false; L.p.copy(c.position).add(new V(.1, .25, 0)); L.niveau = 1; L.allumee = true; L.force = o.force || 7; F.D.maj(0, c); F.scene.updateMatrixWorld(); for (let i = 0; i < 2; i++) F.rendu.image(F.scene, c, 0, { lum: F.lum, i: { ...F.i0, noir: 0, blanc: 0, accroc: 0, vignette: .55, bande: .12, expo: F.i0.expo * .95 }, adapt: 1, vers: rt, aspect: l / h }); const px = new Uint8Array(l * h * 4), x = cv.getContext('2d'), im = x.createImageData(l, h); F.rendu.R.readRenderTargetPixels(rt, 0, 0, l, h, px); for (let y = 0; y < h; y++) im.data.set(px.subarray((h - 1 - y) * l * 4, (h - y) * l * 4), y * l * 4); for (let i = 3; i < im.data.length; i += 4) im.data[i] = 255; x.putImageData(im, 0, 0); }
    finally { [L.niveau, L.allumee, , L.force] = s; L.p.copy(s[2]); F.main.visible = mv; o.apres?.(); rt.dispose(); F.rendu.R.setRenderTarget(null); F.D.maj(0, F.cam); } return cv;
  }

  // ── les papiers
  boites(p, r) { return [...this.F.espace.boites].filter(b => b.corps !== undefined && !['mur', 'vitre', 'porte', 'sol'].includes(b.son) && Math.abs(b.c[1] - p[1]) < b.h[1] + .8 && Math.hypot(Math.max(0, Math.abs(b.c[0] - p[0]) - Math.max(b.h[0], b.h[2])), Math.max(0, Math.abs(b.c[2] - p[2]) - Math.max(b.h[0], b.h[2]))) < r); }
  montePapiers() {
    const F = this.F, T = F.TEXTES.FEUILLES; this.toiles = []; for (const [k, o] of Object.entries(PAPIERS)) { if (!T[k]) continue; const q = o.table && F.D.places?.table, p = [...(F.D.papiers?.[k] || (q ? [q[0] + .22, o.p[1], q[2] + .1] : o.p))]; if (!o.r[0] && k !== 'frigo') { const a = o.r[1] * DEG, n = new V(Math.sin(a), 0, Math.cos(a)), h = F.espace.rayon(new V(...p).addScaledVector(n, .95), n.clone().negate(), 1.2, 'corps'); if (h) { const d = .95 - h.d + .022; p[0] += n.x * d; p[2] += n.z * d; } } const f = new Forme(); f.image([0, 0, .002], o.l, o.h); const t = new THREE.CanvasTexture(this.feuille(k, o, 384)); t.anisotropy = 4; this.toiles.push(t); const m = f.mesh(papier({ image: t })); m.userData.sansOmbre = 1; m.position.set(...p); m.rotation.set(o.r[0] * DEG, o.r[1] * DEG, 0, 'YXZ'); F.scene.add(m); m.updateMatrixWorld(true);
      F.inter.ajoute({ obj: m, c: [0, 0, .01], h: [o.l / 2 + .03, o.h / 2 + .03, .04], b: this.boites(p, .7), portee: 2, marge: .06, recule: .06, titre: () => T[k].titre, actif: () => !F.porter.qui, actions: () => [{ l: 'Lire', fait: () => this.litFeuille(k, o) }] }); }
  }
  litFeuille(k, o) { const F = this.F, T = F.TEXTES.FEUILLES[k]; F.bras.geste('prend'); F.lit({ recto: this.feuille(k, o, 640), texte: T.l.filter(Boolean).join(' ') }); F.son('papier', { v: .7 }); F.indice(k); F.dit('feuille', { nom: k }); }
  feuille(k, o, px) {
    const c = document.createElement('canvas'), L = this.F.TEXTES.FEUILLES[k].l, r = o.h / o.l; c.width = px; c.height = Math.round(px * r); const x = c.getContext('2d'), h = c.height, cr = o.craie; x.fillStyle = cr ? '#262a2c' : k === 'alice' ? '#f1e4e2' : '#efe6d2'; x.fillRect(0, 0, px, h); let g = 7 + k.length * 31; const al = () => (g = (g * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 90; i++) { x.fillStyle = cr ? `rgba(220,225,225,${.02 + .03 * al()})` : `rgba(120,90,60,${.02 + .03 * al()})`; x.beginPath(); x.ellipse(al() * px, al() * h, (cr ? 60 : 14) * al() + 3, 5 * al() + 1, al() * 3, 0, 7); x.fill(); } if (cr) { x.strokeStyle = '#6b4a34'; x.lineWidth = px * .035; x.strokeRect(0, 0, px, h); } else { x.strokeStyle = 'rgba(90,60,40,.25)'; x.lineWidth = px * .006; x.strokeRect(0, 0, px, h); }
    const m = px * .08, y0 = h * .08, pas = (h * .95 - y0) / L.length; x.font = '400 100px Kalam, cursive'; const Q = Math.min(pas * .68, 100 * (px - 2 * m) / Math.max(...L.map(t => x.measureText(t).width))); L.forEach((t, i) => { const gros = !i && t === t.toUpperCase() && !cr; let q = gros ? Q * 1.15 : Q; x.font = `${gros ? 700 : 400} ${q}px Kalam, cursive`; const w = x.measureText(t).width, max = px - 2 * m; if (w > max) { q *= max / w; x.font = `${gros ? 700 : 400} ${q}px Kalam, cursive`; } x.fillStyle = cr ? '#e9ebe6' : gros ? '#7a2632' : k === 'alice' ? '#30243c' : '#26305a'; const y = y0 + i * pas + pas * .62, dx = cr ? (px - Math.min(w, max)) / 2 : m + (k === 'alice' ? 0 : (al() - .5) * px * .012); x.fillText(t, dx, y); if (cr && al() > .3) { x.globalAlpha = .25; x.fillText(t, dx + 2, y + 1); x.globalAlpha = 1; } }); return c;
  }

  // ── le scalpel, sur le plateau de l'infirmerie. Dessiné ici si le décor ne le fait pas.
  monteScalpel() {
    const F = this.F, S = F.D.scalpel, p = S.p, f = new Forme(); f.boite([0, .004, 0], [.30, .008, .19], 'metal', '#aeb4bc', { b: .003 }); f.la([0, .013, .01], [0, 64, 0], q => { q.boite([0, 0, .02], [.010, .005, .100], 'metal', '#c4c9d2', { b: .001 }); q.boite([0, 0, -.052], [.009, .002, .045], 'metal', '#eef2f8', { b: 0 }); }); this.scal = f.mesh(papier()); this.scal.position.copy(p); this.scal.userData.sansOmbre = 1; this.scalA = !S.obj && !S.dessine; this.scal.visible = this.scalA; F.scene.add(this.scal); this.scal.updateMatrixWorld(true);
    const a = new THREE.Object3D(); a.position.copy(p); F.scene.add(a); a.updateMatrixWorld(true); const apres = () => F.ETAPES.indexOf(F.e.etape) >= F.ETAPES.indexOf('manche1');
    F.inter.ajoute({ obj: a, c: [0, .02, 0], h: [.16, .06, .12], b: this.boites(p.toArray(), .7), portee: 2, marge: .07, recule: .05, titre: () => 'Le scalpel', actif: () => !F.e.objets.scalpel, actions: () => [apres() ? { l: 'Prendre', fait: () => this.prends('scalpel') } : { l: 'Toucher', fait: () => { F.bras.geste('touche', { p }); F.fils.lance(F.X.dis('E17'), 'e17'); } }] });
    const e = F.D.places?.etui; if (e) { const o = new THREE.Object3D(); o.position.set(...e); F.scene.add(o); o.updateMatrixWorld(true); F.inter.ajoute({ obj: o, c: [0, 0, 0], h: [.4, .12, .2], b: this.boites(e, .7), portee: 2, marge: .06, titre: () => 'Un étui vide', actions: () => [{ l: 'Regarder', fait: () => { F.bras.geste('touche'); F.fils.lance(F.X.dis('E16'), 'e16'); } }] }); }
  }
}
