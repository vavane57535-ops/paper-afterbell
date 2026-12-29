// CASSETTE 01 — la ferme de Daniel. Cette classe assemble la scène et garde l'état ; l'histoire est dans deroule.js, Simon dans simon.js.
import * as THREE from 'three';
import { Espace } from '../../noyau/espace.js';
import { Acoustique } from '../../noyau/acoustique.js';
import { Interactions } from '../../noyau/interaction.js';
import { Joueur } from '../../noyau/joueur.js';
import { Fils, Uniques } from '../../noyau/fils.js';
import { chargeObjets } from '../../noyau/objets.js';
import { commun } from '../../noyau/lumiere.js';
import { partage } from '../../noyau/papier.js';
import { reglages as R, nomTouche } from '../../noyau/reglages.js';
import { surface, TERRAIN, PIECES, PORTES, FENETRES, NOMS } from './plan.js';
import { construit } from './maison.js';
import { construitDehors } from './dehors.js';
import { construitLampes, majLampes, LAMPES } from './lampes.js';
import { Objets } from './objets.js';
import { installeAcces, gestes } from './acces.js';
import { valeurs } from './valeurs.js';
import { REPLIQUES, INDICES, OBJECTIFS, TACHES } from './textes.js';
import { Simon } from './simon.js';
import { Daniel } from './daniel.js';
import { Deroule } from './deroule.js';
import { Peur } from './peur.js';
const V = THREE.Vector3;

export const etatNeuf = () => ({
  phase: 'depart', etape: 0, temps: 0, tv: 0, objectif: 'depart', pluie: 0, courant: true, tele: true, volet: 0, mains: null, photo: 'cadre', photoHaute: false, torcheOn: false,
  lampes: { cuisine: true, sejour: true, bureau: false, chambre: false, buanderie: true, couloir: false }, objets: { bas: 'plan', haut: 'plan2', torche: 'tiroir', coince: false }, tiroirs: { haut: 0, bas: 0 }, chaise: { x: .55, z: -1.35, r: 2.6, cale: null, main: false },
  portes: { entree: [0, 'libre'], service: [0, 'libre'], cuisine: [1.45, null], couloir: [0, null], bureau: [1.3, null], chambre: [0, null], placard: [0, null] }, tel: { sonne: false }, message: { enregistre: false, neuf: false, entendu: false, ecoutes: 0, apresPanne: 0 },
  traces: [], faits: {}, taches: {}, indices: {}, releve: [], uniques: [], joueur: { x: -.95, z: -2.30, l: -.50, t: -.26 },
});

export class Ferme {
  constructor(ctx) { Object.assign(this, ctx); this.lum = this.rendu.nouvLum(); this.scene = new THREE.Scene(); this.t = 0; this.images = {}; this.main = new THREE.Group(); this.cam.add(this.main); this.scene.add(this.cam); this.V = valeurs(R.mode); this.fils = new Fils(); this.uni = new Uniques(); this.noir = 1; }
  async charge() {
    await chargeObjets(this.base); const im = await image(this.base + 'photo.webp'); this.images.photo = im; const E = this.espace = new Espace({ surface }); this.e = etatNeuf(); this.M = construit(this.scene, E); this.D = construitDehors(this.scene, E); this.L = construitLampes(this.scene, this.lum); this.inter = new Interactions(E); this.joueur = new Joueur(this.cam, E, this.ent); this.O = new Objets(this); installeAcces(this); this.acoustique();
    this.lune = this.lum.ajoute({ nom: 'lune', type: 'lune', d: new V(.42, -.66, .62).normalize(), couleur: new THREE.Color('#8fa3c4'), force: .16, taille: 2, etendue: 17, prio: 1, centre: new V() }); E.grille(TERRAIN.x0, TERRAIN.z0, TERRAIN.x1, TERRAIN.z1); this.joueur.surPas = (a, s) => this.pas(a, s);
    this.simon = new Simon(this); this.daniel = new Daniel(this); await Promise.all([this.simon.charge(), this.daniel.charge()]); this.histoire = new Deroule(this); this.peur = new Peur(this); await this.sons.precharge(SONS_URGENTS);
  }
  acoustique() {
    const z = Object.fromEntries(PIECES.map(p => [p.nom, { t: p.t, dur: p.dur }])); z.dehors = { t: 14, dur: 0 }; const P = [], libre = { g: 1, lp: 15000 }; for (const n in PORTES) { const o = PORTES[n], p = this.M.portes[n], c = p.milieu(); P.push({ a: o.a, b: o.b, x: c.x, z: c.z, y: 1.1, passe: () => { const k = Math.min(1, p.a / .9); return { g: .34 + .66 * k, lp: 850 + 14000 * k * k }; } }); }
    P.push({ a: 'cuisine', b: 'sejour', x: -.5, z: -1.1, passe: () => libre }, { a: 'bureau', b: 'sejour', x: -4.2, z: -1.1, passe: () => libre }, { a: 'buanderie', b: 'couloir', x: 2.28, z: -1.5, passe: () => libre });
    for (const n in FENETRES) { const w = FENETRES[n]; P.push({ a: w.piece, b: 'dehors', x: w.x, z: w.z, y: 1.4, passe: () => n === 'salon' ? (this.e.faits.fenetre ? { g: .9, lp: 12000 } : this.e.volet > .9 ? { g: .24, lp: 900 } : { g: .42, lp: 2000 }) : { g: n === 'vasistas' ? .5 : .42, lp: n === 'vasistas' ? 3200 : 2000 } }); }
    this.acou = this.sons.acou = new Acoustique(this.espace, { zones: z, passages: P });
  }
  // ── état : tout ce qu'il faut pour reprendre la bande exactement
  prend() { const e = this.e, J = this.joueur; e.uniques = this.uni.liste(); e.joueur = { x: +J.p.x.toFixed(2), z: +J.p.z.toFixed(2), l: +J.lacet.toFixed(2), t: +J.tangage.toFixed(2) }; for (const n in this.M.portes) { const p = this.M.portes[n]; e.portes[n] = [+p.cible.toFixed(2), p.verrou]; } e.simon = this.simon.resume(); return structuredClone(e); }
  applique(s) {
    const e = this.e = { ...etatNeuf(), ...structuredClone(s) }; this.fils.vide(); this.inter.lache(); this.uni = new Uniques(e.uniques); e.tel.sonne = false; e.photoHaute = false; const O = this.O, J = this.joueur; J.cache = null; J.fige = false; J.bas = false; J.lent = false; J.place(e.joueur.x, e.joueur.z, e.joueur.l, e.joueur.t);
    if (e.mains) { e.mains = null; if (e.chaise.main) { e.chaise.main = false; e.chaise.x = .55; e.chaise.z = -1.35; } if (e.objets.bas === 'main') e.objets.bas = 'frigo'; } for (const n in this.M.portes) { const p = this.M.portes[n], [a, v] = e.portes[n]; p.calee = null; p.a = p.cible = a; p.verrou = v; p.vb = undefined; p.pose(); } O.poseChaise(e.chaise.x, e.chaise.z, e.chaise.r, { cale: e.chaise.cale }); if (e.objets.bas !== 'plan') O.emballe('bas'); if (e.objets.haut !== 'plan2') O.emballe('haut'); O.placeAssiette('bas', e.objets.bas); O.placeAssiette('haut', e.objets.haut); O.reposeComb(); O.reglVolet(e.volet); O.force = null; O.metPhoto(e.photo); O.refaitTraces(); O.vieille.visible = false; O.cles.visible = e.phase === 'depart'; O.gvo.visible = e.phase === 'depart'; O.traj = null; O.placeAuto(4.4, 9.6, Math.PI + .28, 0); for (const n in this.L) { this.L[n].actif = e.lampes[n]; this.L[n].niv = undefined; } for (const n in this.M.fenetres) { this.M.fenetres[n].efface(); this.M.fenetres[n].buee = 0; } this.fenetreSalon(0); this.peur.remet(); this.simon.remet(e.simon); this.daniel.remet(); this.lum.liste.forEach(l => l.salit());
  }
  debut(s) { this.applique(s || etatNeuf()); this.fond(); this.histoire.debut(); this.hud.montre(true); }
  // ── sons, paroles, carnet
  son(n, o) { return this.sons.joue(n, o); }
  legende(t, p, d) { this.hud.legende(t, p, d); }
  annonce(t, d) { this.hud.annonce(t, d); }
  // bruit fait dans la maison : Simon peut l'entendre
  bruit(p, r, quoi) { this.dernierBruit = { quoi, r, t: this.t }; this.simon?.entend(p, r, quoi); }
  dit(id, o = {}) { const r = REPLIQUES[id], n = 'v_' + id, connu = o.connu ?? !!this.e.faits['connu_' + r.v], d = Math.max(1.6, this.sons.table[n]?.d || r.t.length * .065 + .9); let h = null; if (this.sons.table[n]) h = this.son(o.tel && this.sons.table[n + '_t'] ? n + '_t' : n, { p: o.p, v: o.v ?? 1, bus: 'voix', portee: o.portee || 18, clef: o.clef }); const l = this.hud.dit(connu || !r.a ? r.q : r.a, r.t, d + 1.1); this.coupeVoix = () => { h?.stop(.05); if (l && this.hud.lignes.includes(l)) this.hud.ote(this.hud.lignes, l); }; return d; }
  indice(k) { if (this.e.indices[k]) return; this.e.indices[k] = true; this.surIndice?.(k); this.annonce(`Noté dans le carnet (${nomTouche('carnet')}).`, 3); }
  objectif(k) { if (this.e.objectif === k) return; this.e.objectif = k; this.annonce(OBJECTIFS[k], 5.5); }
  // événement factuel, gardé pour le relevé de fin et le dernier épisode
  note(t, k) { this.e.releve.push([Math.round(this.e.temps), t]); if (k) this.e.faits[k] = this.e.faits[k] ?? true; }
  evt(n, d) { this.histoire.evt(n, d); }
  lit(o) { this.hud.lit(o); this.joueur.fige = true; this.lisait = 0; }
  carnet() { const e = this.e, t = Object.entries(TACHES).map(([k, x]) => ({ t: x, fait: !!e.taches[k] })); this.hud.carnet({ titre: 'Chez Daniel', objectif: OBJECTIFS[e.objectif], pages: [{ t: 'Avant la coupure', l: e.phase === 'depart' ? [] : t }, { t: 'Ce que je sais', l: Object.keys(e.indices).map(k => INDICES[k]) }, { t: 'Sur moi', l: [e.photo === 'joueur' && `La photo (${nomTouche('objet')} ou clic gauche pour la lever)`, e.objets.torche === 'joueur' && `La lampe de poche (${nomTouche('lampe')})`, e.mains === 'chaise' && 'La chaise', e.objets.bas === 'main' && 'Ma part'].filter(Boolean) }] }); }
  courant(oui, qui) { this.histoire.courant(oui, qui); }
  telephone() { return this.histoire.telephone(); } repondeur() { return this.histoire.repondeur(); }
  vitreActive(n) { return this.histoire.vitreActive(n); } surVitre(n) { return this.histoire.surVitre(n); }
  // ce qui est tenu en main se dessine devant le décor ; ce qui est reposé redevient un objet comme les autres
  enMain() { const A = this.tenus ||= new Set(), B = this.tenus2 ||= new Set(); B.clear(); this.main.traverse(o => { const u = o.material?.u; if (u?.uDevant) { B.add(u); u.uDevant.value = 1; } }); for (const u of A) if (!B.has(u)) u.uDevant.value = 0; this.tenus = B; this.tenus2 = A; }
  salit(o, r = .7) { const p = this.tmp ||= new V(); o.getWorldPosition(p); this.lum.bouge(p, r); }
  // ── fenêtre à guillotine du séjour (k : 0 fermée, 1 ouverte)
  fenetreSalon(k) { const w = this.M.fenetres.salon; w.g.position.y = (w.y0 + w.y1) / 2 + k * (w.y1 - w.y0) * .82; w.b.actif = k < .5; w.g.updateMatrixWorld(true); this.salit(w.g, 1); }
  // sa respiration se dépose sur la vitre, à hauteur de bouche
  souffleVitre(n, q, k = 1) { const w = this.M.fenetres[n]; w.g.worldToLocal(q); w.trace((x, L, H, m) => { const a = L / 2 + q.x * m, b = H / 2 - (q.y - .13) * m, r = (.09 + .03 * k) * m, g = x.createRadialGradient(a, b, 0, a, b, r); g.addColorStop(0, 'rgba(0,255,0,.34)'); g.addColorStop(.6, 'rgba(0,255,0,.20)'); g.addColorStop(1, 'rgba(0,255,0,0)'); x.save(); x.globalCompositeOperation = 'lighter'; x.fillStyle = g; x.fillRect(a - r, b - r, 2 * r, 2 * r); x.restore(); }); }
  pas(al, sol, qui) { const n = { gravier: 'pas_gravier', terre: 'pas_terre', herbe: 'pas_herbe', planches: 'pas_planches', bois: 'pas_planches', parquet: 'pas_parquet', carrelage: 'pas_carrelage', pierre: 'pas_carrelage' }[sol] || 'pas_parquet', v = { accroupi: .16, marche: .42, course: .9 }[al]; this.son(n, { v }); const f = { gravier: 1.35, planches: 1.2, bois: 1.1, herbe: .8 }[sol] || 1; this.bruit(this.joueur.p, this.V.bruit[al] * f, 'des pas'); }
  cache(n) { const J = this.joueur; J.vuEntrer = this.simon.voitVraiment(); if (n === 'lit') { J.cache = { nom: 'lit', p: new V(5.25, 0, 3.55), lacet: Math.PI / 2, large: 1.15, y: .085, sortie: [4.45, 3.2] }; J.bas = true; J.tangage = .10; J.lacet = 1.40; this.son('sous_lit', { v: .6 }); this.annonce(`${nomTouche('agir')} pour sortir de là.`, 3); this.bruit(J.p, 2, 'un froissement'); this.evt('cachette', n); } }
  sortCache() { const J = this.joueur, c = J.cache; if (!c) return; J.cache = null; J.p.set(c.sortie[0], 0, c.sortie[1]); J.bas = true; this.son('sous_lit', { v: .5 }); }
  // le joueur est-il éclairé ? 0…1, d'après les lampes qui l'atteignent vraiment
  clarte(p) { let m = 0; const a = this.tmp2 ||= new V(); a.copy(p).setY(p.y + .8); for (const l of this.lum.liste) { if (!l.actif || l.nom === 'torche') continue; const f = l.force * l.niveau; if (l.type === 'lune') { m = Math.max(m, this.espace.piece(p.x, p.z) === 'dehors' ? .25 : .05); continue; } const d = l.p.distanceTo(a); if (d > l.portee) continue; if (l.type === 'cone') { const q = this.tmp3 ||= new V(); q.copy(a).sub(l.p).normalize(); if (q.dot(l.d) < Math.cos(l.cone * Math.PI / 360)) continue; } const k = f * Math.pow(1 - d / l.portee, 2) * 2.4; if (k > m && this.espace.voit(l.p, a)) m = k; } return Math.min(1, m); }
  // ── ambiance continue
  fond() { const S = this; this.sons.vide(.1); this.amb = { vent: this.son('nuit_dehors', { v: .5, boucle: true, bus: 'ambiance' }), piece: this.son('fond_maison', { v: .5, boucle: true, bus: 'ambiance' }), pluie: this.son('pluie_dehors', { v: 0, boucle: true, bus: 'ambiance' }), toit: this.son('pluie_toit', { v: 0, boucle: true, bus: 'ambiance' }), tic: this.son('horloge_tic', { p: this.O.p.horloge, v: .35, boucle: true, portee: 8, bus: 'ambiance' }) }; this.O.rr = this.O.stv = null; if (!this.e.faits.frigoArret && this.e.courant) this.O.ronron(true); }
  majFond(dt) { const z = this.espace.piece(this.cam.position.x, this.cam.position.z), o = z === 'dehors' ? 1 : 0, e = this.e; const ouvre = o || ['entree', 'service'].reduce((m, n) => Math.max(m, this.M.portes[n].a * .4), 0) + (e.faits.fenetre ? .4 : 0), ec = 1 + this.sons.ecoute * .8, a = this.amb; if (!a) return; a.vent.vol((.10 + .5 * ouvre) * ec, .4); a.piece.vol(o ? 0 : (e.courant ? .45 : .16), .5); a.pluie.vol(e.pluie * (.10 + .75 * ouvre) * ec, .4); a.toit.vol(o ? 0 : e.pluie * .42, .5); }
  // ── une image de jeu
  maj(dt) {
    const E = this.ent, J = this.joueur, e = this.e, H = this.hud; this.t += dt; e.temps += dt; const lecture = !!H.lecture; if (H.carnetOuvert) { if (E.presse('carnet') || E.presse('pause')) { E.mange('carnet'); E.mange('pause'); H.carnet(null); } } else if (E.presse('carnet') && !lecture) { E.mange('carnet'); this.carnet(); this.son('papier', { v: .4 }); }
    if (lecture) { this.lisait += dt; if (this.lisait > .15) { if (E.presse('agir') && H.lecture.verso) { E.mange('agir'); H.retourne(); } else if (E.presse('agir') || E.presse('carnet') || E.presse('pause') || E.clicNeuf[2] || E.clicNeuf[0] || Math.abs(E.axe()[0]) + Math.abs(E.axe()[1]) > 0 && this.lisait > .6) { for (const a of ['carnet', 'agir', 'pause']) E.mange(a); H.lit(null); J.fige = this.fige || false; this.son('papier', { v: .4 }); } } }
    if (E.presse('lampe')) this.O.basculeTorche(); if (!lecture && (E.presse('objet') && !this.inter.vise?.actions().some(a => a.t === 'objet') || E.clicNeuf[0])) { if (e.photo === 'joueur') { e.photoHaute = !e.photoHaute; this.son('photo', { v: .5 }); } } if (e.mains === 'chaise' && !this.inter.vise && E.presse('agir')) { E.mange('agir'); this.O.lacheChaise(); } if (J.cache && !this.fige && (E.presse('agir') || E.presse('accroupi') || E.axe()[1] > .5 && E.tenu('courir'))) { E.mange('agir'); E.mange('accroupi'); this.sortCache(); }
    J.zoom = E.clic[2] && !lecture; J.lent = e.mains === 'chaise'; const pr = J.zoom && this.pretOreille(); this.sons.ecoute += ((pr ? 1 : 0) - this.sons.ecoute) * Math.min(1, dt * 5); if (pr && !this.oreille) this.legende('Oreille contre la porte', null, 2); this.oreille = pr;
    this.fils.maj(dt); this.histoire.maj(dt); this.simon.maj(dt); this.daniel.maj(dt); J.maj(dt); for (const n in this.M.portes) { const r = this.M.portes[n].maj(dt, p => this.gene(p)); if (r) { this.lum.bouge(this.M.portes[n].milieu(), 1.1); if (r === 'ferme') this.porteFermee(n); } }
    this.O.maj(dt); this.enMain(); this.peur.maj(dt); this.image(dt); this.inter.maj(this.cam, E, dt, lecture || H.carnetOuvert || !!J.cache || this.fige || this.noir > .5 || (this.histoire.fini && this.daniel.c.visible && this.daniel.proche(2.6))); let v = this.inter.tient?.c || this.inter.vise; if (v && e.photoHaute && !v.actions().length) v = null; H.vise(v, this.inter.k, v && this.ecranDe(v)); H.majChoix(E); H.maj(dt, this.cam); H.temps(e.temps + 312 - (this.recul || 0), this.rec || '▶'); this.majFond(dt); this.sons.maj(this.cam, this.espace.piece(this.cam.position.x, this.cam.position.z), dt); if (this.test) H.diag(this.diagnostic());
  }
  pretOreille() { const p = this.cam.position; for (const n in this.M.portes) { const d = this.M.portes[n]; if (d.a < .3 && Math.hypot(d.milieu().x - p.x, d.milieu().z - p.z) < 1.15) return n; } for (const n in this.M.fenetres) { const w = this.M.fenetres[n]; if (Math.abs(w.x - p.x) < w.l / 2 + .3 && Math.abs(w.z - p.z) < 1.3 || Math.abs(w.z - p.z) < w.l / 2 + .3 && Math.abs(w.x - p.x) < 1.3) return n; } return null; }
  gene(p) { const J = this.joueur, x = J.p.x - p.b.c[0], z = J.p.z - p.b.c[2], lx = x * p.b.co - z * p.b.si, lz = x * p.b.si + z * p.b.co; if (J.cache) return false; const dx = Math.max(0, Math.abs(lx) - p.b.h[0]), dz = Math.max(0, Math.abs(lz) - p.b.h[2]); const pris = Math.hypot(dx, dz) < J.r - (p.cible > p.a ? .13 : .01);
    if (pris && p.cible < p.a) { const gx = J.p.x - p.x, gz = J.p.z - p.z, g = Math.hypot(gx, gz) || 1, c = p.cote(J.p) > 0 ? 1 : -1, n = p.vers, d = .024; J.p.x += (gx / g * .85 + n.x * c * .5) * d; J.p.z += (gz / g * .85 + n.z * c * .5) * d; this.espace.degage(J); } return pris; } // une porte pousse doucement le joueur, sans jamais se refermer sur lui
  ecranDe(c) { const p = this.inter.point(c); if (!p) return null; const q = (this.tmp4 ||= new V()).copy(p).project(this.cam); if (q.z > 1) return null; const t = this.rendu.R.domElement; return { x: parseFloat(t.style.left) + (q.x + 1) / 2 * this.rendu.l, y: parseFloat(t.style.top) + (1 - q.y) / 2 * this.rendu.h }; }
  image(dt) {
    this.kc = (this.kc || 0) + ((this.joueur.cache ? 1 : 0) - (this.kc || 0)) * Math.min(1, dt * .8); const e = this.e, kc = 1 + 1.3 * this.kc, base = { r: .0060 * kc, g: .0070 * kc, b: .0096 * kc }, X = {}; const tv = this.O.ntv || 0; X.sejour = [.010 * tv, .012 * tv, .015 * tv]; X.tension = this.tension; if (this.O.lf.allumee) X.cuisine = [.010, .012, .013]; majLampes(this.L, dt, e.courant, base, X); commun.uPAmb.value[10].set(.020, .024, .033, 1); this.pl = (this.pl ?? e.pluie) + (e.pluie - (this.pl ?? 0)) * Math.min(1, dt * .5); partage.uMouil.value = this.pl * .8; partage.uVent.value = .12 + .5 * this.pl; this.D.pluie?.regle(this.pl, dt, this.cam); for (const n in this.M.fenetres) { const w = this.M.fenetres[n]; w.b2 = (w.b2 || 0) + ((w.buee || 0) - (w.b2 || 0)) * Math.min(1, dt * 1.2); w.m.u.uBuee.value = w.b2; w.m.u.uGoutte.value = this.pl; }
    const z = this.espace.piece(this.cam.position.x, this.cam.position.z), noir = this.clarteOeil(); this.rendu.adapt += ((1 + .9 * (1 - noir)) - this.rendu.adapt) * Math.min(1, dt * (noir > .5 ? 3 : .55)); this.rendu.i.noir += (this.noir - this.rendu.i.noir) * Math.min(1, dt * 2.2); this.zone = z;
  }
  clarteOeil() { this.tc = (this.tc || 0) - 1; if (this.tc <= 0) { this.tc = 8; this.cl = Math.min(1, this.clarte(this.joueur.p) * 1.6 + (this.O.lt.allumee ? .5 : 0)); } return this.cl; }
  diagnostic() { const e = this.e, s = this.simon, b = this.dernierBruit; return `phase ${e.phase} · ${e.etape} · visite ${e.tv.toFixed(0)} s / ${this.V.retour}\nSimon : ${s.etat} (${s.c.p.x.toFixed(1)}, ${s.c.p.z.toFixed(1)}) ${this.espace.piece(s.c.p.x, s.c.p.z)} · jauge ${s.jauge.toFixed(2)} · tour ${s.tours} · cible ${s.but || '—'}\ndernier son entendu : ${s.ouie ? s.ouie.quoi + ' (' + s.ouie.r + ' m)' : '—'} · dernier bruit : ${b ? b.quoi : '—'}\nclarté joueur ${(this.cl || 0).toFixed(2)} · pièce ${this.zone} · volet ${e.volet.toFixed(2)} · photo ${e.photo}\nverrous : entrée ${this.M.portes.entree.verrou}, service ${this.M.portes.service.verrou}, chaise ${e.chaise.cale || '—'}\nfins : 1 photo montrée ${!!e.faits.photoMontree} + message ${e.message.entendu} / 2 dehors ${!e.faits.intrusion} / 3 intrusion ${!!e.faits.intrusion} / bonus ${e.message.apresPanne > 0 && e.message.ecoutes > 1}\n${this.rendu.tris} tri · ${this.rendu.appels} appels · ${this.ips || 0} i/s`; }
  libere() { this.fils.vide(); Object.assign(this.rendu.i, { vignette: .5, expo: 3.2, accroc: 0 }); this.rendu.u.grain.value = 1; this.sons.vide(.2); this.sons.acou = null; this.main.removeFromParent(); this.cam.removeFromParent(); this.simon.c.libere(); this.daniel.c.libere(); this.lum.libere(); this.scene.traverse(o => { o.geometry?.dispose?.(); }); this.hud.vide(); this.hud.montre(false); this.rendu.adapt = 1; partage.uMouil.value = 0; }
}
Object.assign(Ferme.prototype, gestes);
const SONS_URGENTS = ['porte_ouvre', 'porte_ferme', 'porte_claque', 'pas_parquet', 'pas_carrelage', 'pas_planches', 'pas_gravier', 'pas_terre', 'pas_herbe', 'toc_vitre', 'tel_sonne', 'interrupteur', 'poignee', 'poignee_resiste', 'verrou_leve', 'verrou_clac', 'frigo_ronron', 'frigo_stop', 'nuit_dehors', 'fond_maison', 'horloge_tic'];
async function image(u) { const i = new Image(); i.src = u; const c = document.createElement('canvas'); try { await i.decode(); c.width = i.naturalWidth; c.height = i.naturalHeight; c.getContext('2d').drawImage(i, 0, 0); } catch { c.width = 512; c.height = 400; const x = c.getContext('2d'); x.fillStyle = '#b9a88c'; x.fillRect(0, 0, 512, 400); } const t = new THREE.CanvasTexture(c); t.anisotropy = 8; t.colorSpace = THREE.NoColorSpace; return t; }
