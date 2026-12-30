// CASSETTE 02, « La dernière danse ». Cette classe assemble la scène et garde l'état.
// L'histoire est dans histoire.js et fins.js, Alice dans alice.js, les amis et les élèves dans figurants.js, les couples d'ombres dans ombres.js,
// la valse dans musique.js, ce que l'on peut toucher dans objets.js, la peur dans peur.js, le décor dans decor.js.
import * as THREE from 'three';
import { Acoustique } from '../../noyau/acoustique.js';
import { Interactions } from '../../noyau/interaction.js';
import { Joueur } from '../../noyau/joueur.js';
import { Fils, Uniques } from '../../noyau/fils.js';
import { Dialogue } from '../../noyau/dialogue.js';
import { Personnage } from '../../noyau/personnage.js';
import { installe as installeBabil } from '../../noyau/babil.js';
import { partage } from '../../noyau/papier.js';
import { commun } from '../../noyau/lumiere.js';
import { IMAGE } from '../../noyau/rendu.js';
import { reglages as R, nomTouche } from '../../noyau/reglages.js';
import { PIECES, OUVERTURES } from '../ecole/index.js';
import { construitBal } from './decor.js';
import { Alice } from './alice.js';
import { Ombres } from './ombres.js';
import { Figurants } from './figurants.js';
import { Musique } from './musique.js';
import { Peur } from './peur.js';
import { Histoire } from './histoire.js';
import { formeFen } from './fen_forme.js';
import { installeObjets, gestes } from './objets.js';
import { valeurs } from './valeurs.js';
import { REPLIQUES, INDICES } from './textes.js';
const V = THREE.Vector3, STYLE = { expo: 3.2, encre: .22, vignette: .42, bande: .5, cv: 1, hache: 0, halo: .6, seuil: 1.4, sature: 1.04 }, PETITE = .15; // Bleuette mesure 1 m 45 : ses yeux sont plus bas
// la nuit : part de lumière de fond retirée, force de la lueur, ouverture de l'image dans chaque pièce
const NUIT = { fond: .62, aura: 1.1, lueur: { alice: 3.2, couloir_alice: 2.6, coulisses: 3.2, musique: 2.6, gym: 1.9, infirmerie: .9, autre: 1.7 }, expo: { alice: 2.1, couloir_alice: 1.9, coulisses: 1.9, musique: 1.8, gym: 1.4, infirmerie: 1.1, autre: 1.35 } };
// des battants qui, grands ouverts, enfermeraient le joueur contre un meuble : ils s’arrêtent un peu avant
const BUTOIRS = { gym_coulisses: 1.25, toilettes: 1.2 };
export const VERSION = 1;
export const etatNeuf = () => ({ v: VERSION, etape: 'simon', temps: 0, portes: {}, objets: { appareil: false, invitation: 'stand' }, faits: {}, indices: {}, releve: [], uniques: [], journal: [], joueur: { x: 1.6, y: 0, z: -29.7, l: 0, t: 0 } });
export const compatible = s => !!s && s.v === VERSION;

export class Bal {
  constructor(ctx) { Object.assign(this, ctx); this.lum = this.rendu.nouvLum(); this.scene = new THREE.Scene(); this.t = 0; this.main = new THREE.Group(); this.cam.add(this.main); this.scene.add(this.cam); this.V = valeurs(R.mode); this.fils = new Fils(); this.uni = new Uniques(); this.noir = 1; this.i = { ...IMAGE, ...STYLE, noir: 1 }; this.i0 = { ...this.i }; this.rec = '▶'; this.expoP = 1; this.interdites = []; this.e = etatNeuf(); }
  async charge() {
    const D = this.D = await construitBal({ scene: this.scene, lum: this.lum, rendu: this.rendu, base: this.base, i: this.i }), B = this.B = D.B; this.espace = D.espace; for (const k of B.cachettes) if (k.id === 'table-cantine') { k.ry += 180; k.sortie = [2 * k.p[0] - k.sortie[0], 2 * k.p[1] - k.sortie[1]]; } // elle regardait le mur
    this.voisines = {}; for (const k in B.voisines) this.voisines[k] = [...new Set(B.voisines[k].filter(v => v.t.type !== 'fenetre').map(v => v.vers))]; this.inter = new Interactions(this.espace); const J = this.joueur = new Joueur(this.cam, this.espace, this.ent); this.acoustique();
    J.H = 1.5; { const maj = J.maj.bind(J); J.maj = dt => { maj(dt); if (!J.cache) { this.cam.position.y -= J.oeil * PETITE; this.cam.updateMatrixWorld(); } }; } J.surPas = (a, s) => this.pas(a, s); this.X = new Dialogue(this, REPLIQUES, { nomme: r => r.q }); this.X.moi = { v: 'bleuette', q: 'Bleuette' };
    // on lit, ou on écoute, jamais les deux : une feuille en main fait taire la réplique, qui reprend à son début une fois la feuille reposée
    { const X = this.X, dis = X.dis.bind(X), lu = () => !!this.hud.lecture || !!this.hud.carnetOuvert; X.dis = function* (id, o = {}) { for (;;) { yield () => !lu(); let coupe = false; const q = yield* dis(id, { ...o, tant: () => { if (lu()) { coupe = true; return false; } return !o.tant || o.tant(); } }); if (!coupe) return q; } }; }
    this.musique = new Musique(this); this.alice = new Alice(this); this.ombres = new Ombres(this, { max: 10 }); this.gens = new Figurants(this); const mk = (nom, ech, H) => new Personnage(this.scene, this.espace, this.lum, { nom, ech, base: this.base, allure: 'normal', visage: 'calme', etat: { visible: false, H } }); this.elly = mk('elly', 1.03, 1.65); this.fen = mk('fen', 1.03, 1.85); this.frigy = mk('frigy', 1, 1.65);
    await Promise.all([this.alice.charge(), this.gens.charge(), this.elly.charge(), this.fen.charge(), this.frigy.charge()]); D.facettes(); this.nuitLisible();
    // accroupi, l'œil est à 78 cm : l'école cherche la pièce 1,20 m plus bas, donc sous le sol, se croit dehors et efface les murs et les portes. Ici tout est de plain-pied.
    { const E = this.espace, piece = E.piece.bind(E); E.piece = (x, z, y) => piece(x, z, y === undefined ? y : Math.max(0, y)); } for (const [n, a] of Object.entries(BUTOIRS)) if (B.portes[n]) B.portes[n].max = a; installeObjets(this); { const m = this.scene.getObjectByName('fenetres_rouges')?.material; if (m) { m.fragmentShader = m.fragmentShader.replace('sn = vec4(normalize(', 'sn = vec4(2. * normalize('); m.needsUpdate = true; } } // comme Alice : elles restent rouges dans le noir et blanc
    this.histoire = new Histoire(this); this.peur = new Peur(this); if (this.sons.ctx) { installeBabil(this.sons); await this.sons.precharge(SONS_URGENTS); }
  }
  // en noir et blanc, tout se vaut : la nuit, on baisse la lumière de fond et on ouvre l'image, pièce par pièce. Il reste de vrais noirs, et de vraies lumières.
  // Le voyant de l'appareil photo éclaire à trois pas : juste de quoi voir où l'on pose les pieds.
  nuitLisible() {
    const D = this.D, p = D.pieces; this.nuitK = 0; D.pieces = () => { p(); const k = this.nuitK * NUIT.fond; if (k > 0) for (const v of commun.uPAmb.value) v.set(v.x * (1 - k), v.y * (1 - k), v.z * (1 - k), v.w); };
    this.lueur = this.lum.ajoute({ nom: 'lueur', type: 'point', p: new V(), couleur: new THREE.Color('#dfe4ff'), force: NUIT.lueur.autre, portee: 7.5, ombre: false, dyn: true, prio: 8, niveau: 0, allumee: false });
    this.aura = this.lum.ajoute({ nom: 'aura', type: 'point', p: new V(), couleur: new THREE.Color('#f4ecf2'), force: NUIT.aura, portee: 4.2, ombre: false, dyn: true, prio: 8, niveau: 0, allumee: false }); } // elle garde ses couleurs : il faut la voir venir de loin
  majNuit(dt) {
    const H = this.histoire, n = H.nuit && H.f.nuit && !(H.fini && this.vue) ? 1 : 0, l = this.lueur, c = this.cam; this.nuitK += (n - this.nuitK) * Math.min(1, dt * 1.5); const e = 1 + ((NUIT.expo[this.zoneCam] ?? NUIT.expo.autre) - 1) * this.nuitK + (H.fini && this.vue ? .35 : 0); this.expoN = (this.expoN || 1) + (e - (this.expoN || 1)) * Math.min(1, dt * 2.5);
    l.niveau = this.nuitK * (this.joueur.cache || !this.e.objets.appareil ? .0 : 1); { const D = (this.tmpD ||= new V(0, 0, -1)).set(0, 0, -1).applyQuaternion(c.quaternion), mu = Math.min(this.espace.rayon(c.position, D, 2, 'corps')?.d ?? 2, D.y < -.1 ? c.position.y / -D.y : 2); this.pres_ = (this.pres_ ?? 1) + (Math.max(.38, Math.min(1, mu / 2)) - (this.pres_ ?? 1)) * Math.min(1, dt * 7); } // tout près d'un mur ou d'une feuille, elle baisse : le papier ne brûle pas
    this.lueurF = (this.lueurF ?? l.force) + ((NUIT.lueur[this.zoneCam] ?? NUIT.lueur.autre) - (this.lueurF ?? l.force)) * Math.min(1, dt * 2.5); l.force = this.lueurF * this.pres_; l.allumee = l.niveau > .02; if (l.allumee) { const d = this.tmpL ||= new V(); d.set(-.7, 0, .9).applyQuaternion(c.quaternion).setY(.75); l.p.copy(c.position).add(d); }
    const A = this.alice, a = this.aura, w = A.w.visible; a.niveau = A.actif && !w ? Math.max(this.nuitK, this.histoire.lueurA || 0) : 0; a.allumee = a.niveau > .02; if (a.allumee) { const x = c.position.x - A.tp.x, z = c.position.z - A.tp.z, m = Math.hypot(x, z) || 1, k = Math.min(1.1, m * .4); a.p.set(A.tp.x + x / m * k, A.tp.y - .15, A.tp.z + z / m * k); } }
  acoustique() {
    const Z = { dehors: { t: 14, dur: 0 }, cour: { t: 14, dur: 0 }, patio: { t: 10, dur: .3 }, toits: { t: 14, dur: 0 } }; for (const k in PIECES) { const b = PIECES[k].b; Z[k] = { t: Math.min(13, Math.sqrt((b[2] - b[0]) * (b[3] - b[1])) * .8), dur: { gym: .95, hall: .85, alice: .35, biblio: .35, musique: .45, coulisses: .5 }[k] ?? .75 }; }
    const P = OUVERTURES.map(t => { const p = this.B.portes[t.id], q = { a: t.a, b: t.b, x: t.axe === 'x' ? t.pos : t.c, z: t.axe === 'x' ? t.c : t.pos, y: t.y + 1.2 }, libre = { g: .9, lp: 11000 }, vitre = { g: .4, lp: 1900 }; q.passe = p ? () => { const k = Math.min(1, Math.max(p.a, p.autre?.a || 0) / .9); return { g: .36 + .6 * k, lp: 900 + 13000 * k * k }; } : t.type === 'fenetre' ? () => vitre : () => libre; return q; }); this.acou = this.sons.acou = new Acoustique(this.espace, { zones: Z, passages: P });
  }

  // ── état : tout ce qu'il faut pour reprendre la bande
  prend() { const e = this.e, J = this.joueur, n = x => +x.toFixed(2), p = J.cache ? J.cache.sortie : J.p; e.uniques = this.uni.liste(); e.joueur = { x: n(p.x), y: n(p.y), z: n(p.z), l: n(J.lacet), t: n(J.tangage) }; for (const k in this.B.portes) { const p = this.B.portes[k]; if (p.ouv.id !== 'secours') e.portes[k] = n(p.cible); } e.journal = this.X.journal.slice(); return structuredClone(e); }
  applique(s) {
    this.raz = true; this.fils.vide(); this.alice.fils.vide(); this.X.conv = null; this.X.ote(); this.raz = false; const n = etatNeuf(), e = this.e = { ...n, ...structuredClone(s) }; e.objets = { ...n.objets, ...e.objets }; Object.assign(this, { vue: null, force: null, flashT: null, pretDit: false, sansMain: false, cleBloque: false, eclairK: 0, tourS: null }); this.hud.vide(); this.X.journal = e.journal.slice(); this.inter.lache(); this.uni = new Uniques(e.uniques); const J = this.joueur, B = this.B, D = this.D;
    this.joueur.cache = null; this.majFente(); Object.assign(J, { cache: null, fige: false, yeux: false, bas: false, lent: false, zoom: false, secoue: 0 }); J.place(e.joueur.x, e.joueur.z, e.joueur.l, e.joueur.t, e.joueur.y || 0); J.oeil = 1.6; J.maj(0);
    for (const k in B.portes) { const p = B.portes[k], a = p.ouv.id === 'secours' ? 0 : e.portes[k] || 0; Object.assign(p, { calee: null, verrou: null, cible: a, a, fort: false, qui: null }); p.pose(); } for (const c of B.cachettes) if (c.type === 'casier') c.porte(0);
    { const o = D.invitation.obj, q = D.invitation.p; if (o.parent === this.scene) { B.groupes.gym.add(o); o.position.copy(q); o.rotation.y = Math.PI + .25; o.updateMatrixWorld(true); } } D.invitation.obj.scale.setScalar(1); D.invitation(e.objets.invitation === 'stand'); if (e.faits.posee) this.cartePosee(); D.cle(false); D.fenetresRouges(0); D.poursuite(0); for (const L of Object.values(B.lampes)) for (const q of L) q.nerf = 0;
    this.ombres.vide(); this.gens.fige([]); this.gens.libre(); this.gens.montre('tous', false); this.gens.photo(null, 0, false); this.gens.pont(0); this.elly.montre(false); this.fen.montre(false); this.frigy.montre(false); formeFen(this.fen, 0); this.fen.perso.u.uEncre.value = 0; this.musique.remet(); this.peur.remet(); this.alice.remet(); this.dernierBruit = null; this.lum.liste.forEach(l => l.salit());
  }
  get titre() { return 'LA DERNIÈRE DANSE'; }
  // après une mort : on revient au début de l'objectif, sans rien perdre de ce que l'on a trouvé, et sans revoir deux fois le même sursaut
  reprend(r) { const e = this.e; r.indices = { ...r.indices, ...e.indices }; r.faits = { ...r.faits, ...e.faits }; if (r.faits.tours > 2) r.faits.tours = 2; if (e.objets.invitation !== 'stand') r.objets.invitation = e.objets.invitation; r.uniques = [...new Set([...r.uniques, ...this.uni.liste()])]; r.releve = e.releve; r.temps = Math.max(r.temps, e.temps); return r; }
  debut(s) { if (!s) { this.V = valeurs(R.mode); this.alice.regle(); } const ok = compatible(s); this.applique(ok ? s : etatNeuf()); const J = this.joueur; this.zoneCam = this.zone = this.espace.piece(J.p.x, J.p.z, J.p.y); this.fond(); this.i.noir = 1; this.i.accroc = 0; this.histoire.debut(); this.hud.montre(true); if (s && !ok) this.annonce('La cassette a changé : elle repart du début.', 9); if (this.conseil) { this.annonce(this.conseil, 8); this.conseil = null; } }

  // ── sons, textes, carnet
  son(n, o) { return this.sons.joue(n, o); }
  legende(t, p, d) { this.hud.legende(t, p, d); }
  annonce(t, d) { this.hud.annonce(t, d); }
  bruit(p, r, quoi, src) { this.dernierBruit = { quoi, r, t: this.t }; this.alice?.entend(p, r, quoi, src); }
  indice(k) { if (this.e.indices[k] || !INDICES[k]) return; this.e.indices[k] = true; this.surIndice?.(k); if (this.uni.fois('carnet')) this.annonce(`Carnet : ${nomTouche('carnet')}.`, 3); }
  note(t) { this.e.releve.push([Math.round(this.e.temps), t]); }
  evt(n, d) { if (!this.raz) this.histoire?.evt(n, d); }
  lit(o) { this.hud.lit(o); this.joueur.fige = true; this.lisait = 0; }
  // la musique vient de repartir, ou de se taire : tout le monde obéit
  surMusique(oui) { this.alice.musique(oui); this.ombres.musique(oui); this.evt('musique', oui); }
  anime(d, f) { let t = 0; this.fils.lance((function* () { yield dt => { t = Math.min(d, t + dt); const k = t / d; f(k * k * (3 - 2 * k)); return t >= d; }; })(), 'anime' + (this.nAnime = (this.nAnime || 0) + 1)); }
  secousse(p, k = 1) { if (!R.secousses) return; const J = this.joueur, d = J.p.distanceTo(p); J.secoue = Math.max(J.secoue || 0, k * Math.max(0, 1 - d / 13)); }
  enMain() { this.main.traverse(o => { const u = o.material?.u; if (u?.uDevant) u.uDevant.value = 1; }); }
  pas(al, sol) { const v = { accroupi: .16, marche: .38, course: .8 }[al]; this.son(SOLS[sol] || (this.zone === 'dehors' || this.zone === 'cour' || this.zone === 'patio' ? 'pas_herbe' : 'pas_carrelage'), { v }); this.bruit(this.joueur.p, this.V.bruit[al], 'des pas', 'pas'); }

  // ── ambiance continue
  fond() { this.sons.vide(.1); const b = (n, v = 0) => this.son(n, { v, boucle: true, bus: 'ambiance' }); this.amb = { vent: b('nuit_dehors'), piece: b('fond_maison', .3) }; this.foule = null; }
  majFond(dt) {
    const o = ['dehors', 'cour', 'patio', 'toits'].includes(this.zoneCam) ? 1 : 0, s = this.peur.silence ? .08 : 1, a = this.amb, H = this.histoire; if (!a) return; const sec = this.B.portes.secours.a; a.vent.vol((.05 + .5 * o + (this.zone === 'gym' ? sec * .3 : 0)) * s, .4); a.piece.vol((o ? 0 : H.nuit ? .10 : .30) * s, .5);
    const f = H.fete ? 1 : 0; if (f && (!this.foule || this.foule.mort)) this.foule = this.son('foule_bal', { p: this.fouleP ||= new V(5, 1.4, -40.5), v: 1.2, portee: 44, boucle: true, bus: 'ambiance' }); else if (!f && this.foule) { this.foule.stop(.15); this.foule = null; }
  }

  // ── une image de jeu
  maj(dt) {
    const E = this.ent, J = this.joueur, e = this.e, H = this.hud, B = this.B, Hi = this.histoire; this.t += dt; e.temps += dt; const c = this.cam.position; this.zoneCam = this.zone = this.espace.piece(c.x, c.z, Math.max(.1, c.y - 1)); const lecture = !!H.lecture;
    if (H.carnetOuvert) { if (E.presse('carnet') || E.presse('pause')) { E.mange('carnet'); E.mange('pause'); H.carnet(null); } } else if (E.presse('carnet') && !lecture) { E.mange('carnet'); this.carnet(); this.son('papier', { v: .4 }); }
    if (lecture) { this.lisait += dt; if (this.lisait > .15 && (E.presse('agir') || E.presse('carnet') || E.presse('pause') || E.clicNeuf[2] || E.clicNeuf[0] || Math.abs(E.axe()[0]) + Math.abs(E.axe()[1]) > 0 && this.lisait > .8)) { for (const a of ['carnet', 'agir', 'pause']) E.mange(a); H.lit(null); J.fige = false; this.son('papier', { v: .4 }); this.evt('lu'); } }
    if ((E.presse('lampe') || E.clicNeuf[0]) && !lecture && !H.carnetOuvert) { E.mange('lampe'); this.flash(); }
    if (J.cache && !Hi.pris && this.t - (J.cacheT || 0) > .5 && (E.presse('agir') || E.presse('accroupi'))) { E.mange('agir'); E.mange('accroupi'); this.sortCache(); } J.zoom = E.clic[2] && !lecture && !this.vue;
    this.fils.maj(dt); Hi.maj(dt); this.musique.maj(dt); this.alice.maj(dt); this.corps(); J.maj(dt); if (this.vue) { this.vue(this.cam, dt); this.cam.updateMatrixWorld(true); } this.gens.maj(dt); for (const p of [this.elly, this.fen, this.frigy]) if (p.visible) p.maj(dt); this.ombres.maj(dt);
    for (const n in B.portes) { const p = B.portes[n], r = p.maj(dt, q => this.gene(q)); if (r) { this.lum.bouge(p.milieu(this.tmp1 ||= new V()), 1.1); if (r === 'ferme') this.porteFermee(n); } }
    this.majObjets(dt); this.enMain(); this.main.visible = !this.vue; this.peur.maj(dt); this.majNuit(dt); this.image(dt); this.D.maj(dt, this.cam); this.inter.maj(this.cam, E, dt, lecture || H.carnetOuvert || !!J.cache || J.fige || Hi.pris || this.noir > .5); const v = this.inter.tient?.c || this.inter.vise; H.vise(v, this.inter.k, v && this.ecranDe(v)); H.maj(dt, this.cam); H.temps(e.temps + 2712, this.rec); this.majFond(dt); this.sons.maj(this.cam, this.zoneCam, dt); if (this.test) H.diag(this.diagnostic());
  }
  // on ne passe pas à travers les gens
  corps() { const J = this.joueur; if (J.cache || this.vue) return; const L = this.gensL ||= [this.elly, this.fen, this.frigy]; for (const n in this.gens.G) { const g = this.gens.G[n]; if (g.visible && !g.pris) this.pousse(g.c, .42); } for (const c of L) if (c.visible) this.pousse(c, .44); if (this.alice.actif && this.alice.scene && this.alice.c.visible && !this.alice.enTour) this.pousse(this.alice.c, .5); }
  pousse(c, r) { const J = this.joueur, x = J.p.x - c.p.x, z = J.p.z - c.p.z, d = Math.hypot(x, z); if (d > r || Math.abs(c.p.y - J.p.y) > 1) return; const k = d > .02 ? (r - d) / d : 0; J.p.x += k ? x * k : Math.sin(c.ry) * r; J.p.z += k ? z * k : Math.cos(c.ry) * r; this.espace.degage(J); }
  // une porte pousse doucement le joueur, sans jamais se refermer sur lui
  gene(p) { const J = this.joueur; if (J.cache) return false; const x = J.p.x - p.b.c[0], z = J.p.z - p.b.c[2], lx = x * p.b.co - z * p.b.si, lz = x * p.b.si + z * p.b.co, dx = Math.max(0, Math.abs(lx) - p.b.h[0]), dz = Math.max(0, Math.abs(lz) - p.b.h[2]), pris = Math.hypot(dx, dz) < J.r - (p.cible > p.a ? .13 : .01); if (pris && p.cible < p.a) { const gx = J.p.x - p.x, gz = J.p.z - p.z, g = Math.hypot(gx, gz) || 1, c = p.cote(J.p) > 0 ? 1 : -1, n = p.vers, d = .024; J.p.x += (gx / g * .85 + n.x * c * .5) * d; J.p.z += (gz / g * .85 + n.z * c * .5) * d; this.espace.degage(J); } return pris; }
  ecranDe(c) { const p = this.inter.point(c); if (!p) return null; const q = (this.tmp4 ||= new V()).copy(p).project(this.cam); if (q.z > 1) return null; const t = this.rendu.R.domElement; return { x: parseFloat(t.style.left) + (q.x + 1) / 2 * this.rendu.l, y: parseFloat(t.style.top) + (1 - q.y) / 2 * this.rendu.h }; }
  image(dt) { const I = this.i; I.expo = this.i0.expo * this.expoP * (this.expoN || 1); I.bande = this.i0.bande * R.bande; partage.uVent.value = .16; if (this.histoire.fini) I.accroc = this.histoire.accrocFin || 0; I.noir += (this.noir - I.noir) * Math.min(1, dt * 2.2); }
  diagnostic() { const e = this.e, a = this.alice, b = this.dernierBruit, X = this.X, M = this.musique; return `étape ${e.etape} · objectif ${this.histoire.objV || '—'} · ${e.temps.toFixed(0)} s · pièce ${this.zone}\nmusique : ${M.phase} (${M.source}) ${M.t.toFixed(1)} / ${(M.T || 0).toFixed(0)} s\nAlice : ${a.actif ? '' : '(absente) '}${a.scene ? 'scène ' : ''}${a.tache?.nom || '—'} [${a.tache?.prio ?? '-'}] « ${a.tache?.raison || ''} » (${a.p.x.toFixed(1)}, ${a.p.z.toFixed(1)}) ${a.piece} · distance ${(a.dj ?? 0).toFixed(1)} · voit ${a.voit ? 'oui' : 'non'} · jauge ${(a.jauge || 0).toFixed(2)} · pression ${a.bal.M.toFixed(0)}${a.bal.absent ? ' · loin' : ''}\ndernier bruit : ${b ? b.quoi + ' ' + b.r.toFixed(1) + ' m' : '—'} · ombres ${this.ombres.nombre} · flash ${this.pret ? 'prêt' : (this.flashT - this.t).toFixed(0) + ' s'}\nconversation ${X.conv?.nom || '—'} · réplique ${X.ligne?.id || '—'}${this.histoire.blesse ? ' · blessée' : ''} · ${this.rendu.tris} tri · ${this.rendu.appels} appels · ${this.ips || 0} i/s`; }
  libere() { this.fils.vide(); this.alice.fils.vide(); this.X.ote(); this.rendu.u.grain.value = 1; this.musique.arrete(); this.sons.vide(.2); this.sons.acou = null; this.main.traverse(o => o.geometry?.dispose?.()); this.main.removeFromParent(); this.cam.removeFromParent(); this.alice.c.libere(); this.alice.w.libere(); this.gens.libere(); this.ombres.libere(); this.elly.libere(); this.fen.libere(); this.frigy.libere(); this.D.libere(); this.lum.libere(); this.scene.traverse(o => { o.geometry?.dispose?.(); }); this.hud.vide(); this.hud.montre(false); partage.uVent.value = .25; }
}
Object.defineProperties(Bal.prototype, Object.getOwnPropertyDescriptors(gestes));
const SOLS = { parquet: 'pas_parquet', planches: 'pas_planches', veine: 'pas_planches', damier: 'pas_carrelage', carrelage: 'pas_carrelage', carreaux: 'pas_carrelage', faience: 'pas_carrelage', lino: 'pas_carrelage', beton: 'pas_carrelage', dalle: 'pas_carrelage', moquette: 'pas_moquette', tapis: 'pas_moquette', boucle: 'pas_moquette', herbe: 'pas_herbe', sol_herbe: 'pas_herbe', gravier: 'pas_gravier', escalier: 'pas_escalier' };
const SONS_URGENTS = ['valse', 'valse_loin', 'valse_coupe', 'valse_frein', 'valse_bal', 'bal_loin', 'bal_coupe', 'platine_relance', 'alice_vue', 'alice_cri', 'alice_deux_notes', 'alice_glisse', 'alice_fredonne', 'alice_robe', 'alice_craque', 'alice_apparait', 'poursuite_bal', 'poursuite_fin', 'flash', 'flash_recharge', 'flash_pret', 'flash_vide', 'flashbang', 'danse_prise', 'danse_mort', 'avale_noir', 'foule_bal', 'foule_rit', 'foule_tait', 'hp_clic', 'hp_coupe', 'neon_meurt', 'courant_coupe', 'porte_ouvre', 'porte_ferme', 'porte_claque', 'porte_grince', 'poignee_resiste', 'pas_parquet', 'pas_carrelage', 'pas_planches', 'pas_herbe', 'casier_ouvre', 'casier_ferme', 'casier_coup', 'sursaut_1', 'sursaut_2', 'sursaut_3', 'sursaut_4', 'sursaute', 'cle_tour', 'cle_racle', 'secours_barre', 'secours_coups', 'secours_ouvre', 'minuit', 'fen_bond', 'ombre_frole', 'ombre_efface', 'ombres_valsent', 'coeur_vite', 'halete', 'drone_bas', 'couloir_vide', 'chambre_alice', 'bande_saute', 'rembobine', 'clefs_prises', 'photo_sort'];
