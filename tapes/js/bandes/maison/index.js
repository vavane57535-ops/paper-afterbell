// CASSETTE 01, la maison de Daniel. Cette classe assemble la scène et garde l'état.
// L'histoire est dans histoire.js, Simon dans simon.js, le téléphone dans telephone.js, ce que l'on peut toucher dans acces.js et objets.js, les ajouts de la nuit dans ajouts.js, la peur dans peur.js.
import * as THREE from 'three';
import { Acoustique } from '../../noyau/acoustique.js';
import { Interactions } from '../../noyau/interaction.js';
import { Joueur } from '../../noyau/joueur.js';
import { Fils, Uniques } from '../../noyau/fils.js';
import { Dialogue } from '../../noyau/dialogue.js';
import { installe as installeBabil } from '../../noyau/babil.js';
import { chargeObjets } from '../../noyau/objets.js';
import { partage } from '../../noyau/papier.js';
import { IMAGE } from '../../noyau/rendu.js';
import { reglages as R, nomTouche } from '../../noyau/reglages.js';
import { construitMaison, STYLE } from './maison.js';
import { OUVERTURES, OUV, PIECES, NOMS, LAMPES, LANTERNES, CACHETTES, TERRAIN, E1, E2, nomDe } from './plan.js';
import { Objets, AUTO } from './objets.js';
import { Ajouts } from './ajouts.js';
import { installeAcces, gestes } from './acces.js';
import { Telephone } from './telephone.js';
import { valeurs } from './valeurs.js';
import { REPLIQUES, INDICES, OBJECTIFS, GESTES } from './textes.js';
import { Simon, face } from './simon.js';
import { Daniel } from './daniel.js';
import { Histoire } from './histoire.js';
import { Peur } from './peur.js';
const V = THREE.Vector3;
export const VERSION = 3;
export const etatNeuf = () => ({
  v: VERSION, etape: 'depart', temps: 0, pluie: 0, courant: true, torcheOn: false, rep: 'branche',
  lampes: Object.fromEntries([...new Set(LAMPES.map(l => l.g))].map(g => [g, ['hall', 'cuisine', 'salon', 'cagibi', 'hobby', 'mezzanine', 'couloirG'].includes(g)])), lanternes: Object.fromEntries(LANTERNES.map(l => [l.id, true])), mortes: [],
  portes: {}, objets: { bas: 'plan', haut: 'plan', torche: 'daniel' }, A: { rideaux: {}, chaines: {}, maillons: {}, entailles: {}, cassees: [], meubles: {}, lit: false, mur: false, pince: null, cles: 'tiroir', bache: 0, pare: 0 }, sources: {}, traces: [], faits: {}, indices: {}, releve: [], uniques: [], journal: [], simon: null, joueur: { x: -.35, y: 0, z: 2.55, l: Math.PI, t: 0 },
});
// les premiers montages racontaient autre chose : leurs points de reprise ne veulent plus rien dire ici
export const compatible = s => !!s && s.v === VERSION;

export class Maison {
  constructor(ctx) { Object.assign(this, ctx); this.lum = this.rendu.nouvLum(); this.scene = new THREE.Scene(); this.t = 0; this.images = {}; this.main = new THREE.Group(); this.cam.add(this.main); this.scene.add(this.cam); this.V = valeurs(R.mode); this.fils = new Fils(); this.uni = new Uniques(); this.noir = 1; this.i = { ...IMAGE, ...STYLE, noir: 1 }; this.i0 = { ...this.i }; this.sources = {}; this.tiroirs = {}; this.cachK = {}; this.cachOuv = {}; this.rec = '▶'; this.adapt = 1; }
  async charge() {
    await chargeObjets(this.base); this.e = etatNeuf(); const M = this.M = await construitMaison(this.scene, this.lum, { base: this.base }); this.espace = M.espace; this.inter = new Interactions(this.espace); this.joueur = new Joueur(this.cam, this.espace, this.ent); this.acoustique(); this.tel = new Telephone(this); this.O = new Objets(this); this.A = new Ajouts(this); await this.A.charge(); installeAcces(this);
    this.D = new Dialogue(this, REPLIQUES, { nomme: r => r.q, surDite: () => {} }); this.D.moi = { v: 'claire', q: 'Claire' }; this.eclair = this.lum.ajoute({ nom: 'eclair', type: 'lune', d: new V(-.35, -.62, -.70).normalize(), couleur: new THREE.Color('#c9d4ff'), force: 3.2, taille: 2, etendue: 20, prio: 6, centre: new V(0, 0, 10), niveau: 0, allumee: false }); this.pluie = pluie(this.scene);
    const J = [-20, -17.5, 20, 27]; this.espace.grille(...J, .2, .27); this.joueur.surPas = (a, s) => this.pas(a, s); this.simon = new Simon(this); this.daniel = new Daniel(this); await Promise.all([this.simon.charge?.(), this.daniel.charge()]); this.histoire = new Histoire(this); this.peur = new Peur(this); this.A.Me.tout(); this.simon.cercle.objet(); if (this.sons.ctx) { installeBabil(this.sons); await this.sons.precharge(SONS_URGENTS); }
  }
  acoustique() {
    const Z = {}; for (const k of NOMS) if (PIECES[k].zone) Z[nomDe(k)] = { t: PIECES[k].zone[0], dur: PIECES[k].zone[1] }; Z.dehors = { t: 14, dur: 0 }; const M = this.M, arche = { g: .72, lp: 5200 }, P = OUVERTURES.map(t => { const po = M.portes[t.id], q = { a: nomDe(t.a), b: nomDe(t.b), x: t.axe === 'x' ? t.pos : t.c, z: t.axe === 'x' ? t.c : t.pos, y: t.y + 1.2 }; q.passe = po && !po.perles ? () => { const k = Math.min(1, po.a / .9); return { g: .34 + .66 * k, lp: 850 + 14000 * k * k }; } : po ? () => { const k = Math.min(1, po.a / .9); return { g: .40 + .5 * k, lp: 1200 + 9000 * k * k }; } : t.type === 'fenetre' || t.type === 'bow' ? () => { const k = M.vitres[t.id]?.haut || 0; return { g: .42 + .5 * k, lp: 2000 + 9000 * k }; } : () => arche; return q; });
    const libre = { g: .95, lp: 12000 }, trou = { g: .7, lp: 4500 }; P.push({ a: 'hall', b: 'mezzanine', x: 0, z: .9, y: 3.4, passe: () => libre }, { a: 'mezzanine', b: 'grenier', x: -2.44, z: 3, y: 5.9, passe: () => trou }); this.acou = this.sons.acou = new Acoustique(this.espace, { zones: Z, passages: P });
  }

  // ── état : tout ce qu'il faut pour reprendre la bande
  prend() {
    const e = this.e, J = this.joueur, n2 = x => +x.toFixed(2), p = J.cache ? J.cache.sortie : J.p; e.uniques = this.uni.liste(); e.joueur = { x: n2(p.x), y: n2(p.y), z: n2(p.z), l: n2(J.lacet), t: n2(J.tangage) }; for (const n in this.M.portes) { const p = this.M.portes[n]; e.portes[n] = [n2(p.cible), p.verrou]; } for (const n in this.M.lampes.groupes) e.lampes[n] = this.M.lampes.groupes[n].actif; for (const n in this.M.lampes.lanternes) e.lanternes[n] = this.M.lampes.lanternes[n].actif; e.simon = this.simon.resume(); e.journal = this.D.journal.slice(); return structuredClone(e);
  }
  applique(s) {
    this.raz = true; this.fils.vide(); this.simon.fils.vide(); this.D.conv = null; this.D.ote(); this.raz = false; // tout s'arrête d'abord : l'ancienne partie n'écrit rien dans la nouvelle
    const n = etatNeuf(), e = this.e = { ...n, ...structuredClone(s) }; for (const k of ['lampes', 'lanternes', 'objets', 'A']) e[k] = { ...n[k], ...e[k] }; this.vue = this.force = null; this.pinceK = 0; this.hud.vide(); this.D.journal = e.journal.slice(); this.inter.lache(); this.uni = new Uniques(e.uniques); const O = this.O, J = this.joueur, M = this.M; for (const k in this.sources) { this.sources[k].h?.stop(.02); Object.assign(this.sources[k], { on: false, h: null }); }
    Object.assign(J, { cache: null, fige: false, yeux: false, bas: false, lent: false, zoom: false, vuEntrer: false, secoue: 0 }); J.v.set(0, 0, 0); J.place(e.joueur.x, e.joueur.z, e.joueur.l, e.joueur.t, e.joueur.y || 0);
    for (const k in M.portes) { const p = M.portes[k], o = p.ouv, [a, v] = e.portes[k] || [0, o.verrou || null]; Object.assign(p, { calee: null, cible: a, a, verrou: v, garde: null, vb: undefined, main: false }); if (p.barre) p.barre.position.x = v === 'mis' ? .045 : 0; this.reparePorte(k); p.pose(); } this.A.applique(e.A); for (const k in e.A.maillons) if (e.A.chaines[k] === 'mise' && e.A.maillons[k]) this.A.maillon(k, e.A.maillons[k]); for (const k of e.A.cassees) this.brisePorte(k, true); for (const k in M.lampes.groupes) Object.assign(M.lampes.groupes[k], { actif: !!e.lampes[k], mort: e.mortes.includes(k), scint: 0 }); for (const k in M.lampes.lanternes) M.lampes.lanternes[k].actif = e.lanternes[k] !== false; M.courant = e.courant; M.tension = 1; if (M.O['tableau-levier']) M.O['tableau-levier'].rotation.x = e.courant ? -1.25 : .6;
    for (const k in M.vitres) { const w = M.vitres[k]; w.doigts = false; w.buee = 0; w.u.uBuee.value = 0; if (w.ctx) { w.ctx.fillStyle = '#000'; w.ctx.fillRect(0, 0, w.ctx.canvas.width, w.ctx.canvas.height); w.tex.needsUpdate = true; } if (w.chassis) this.fenetre(k, e.faits.fenetre ? 1 : 0); } for (const id in this.cachK) { this.cachK[id].k = this.cachK[id].but = 0; this.poseCachette(id, 0); } this.cachOuv = {}; for (const k in this.tiroirs) this.tiroirs[k].but = 0;
    O.traj = null; O.placeAssiette('bas', e.objets.bas); O.placeAssiette('haut', e.objets.haut); if (e.objets.torche === 'sol') O.poseTorche(null); O.refaitTraces(); { const parti = e.etape !== 'depart'; O.gvo.visible = !parti; O.placeAuto(...AUTO, 0); this.daniel.remet(parti ? 'route' : 'maison'); } this.tel.remet(); this.peur.remet(); this.simon.remet(); this.dernierBruit = null; this.lum.liste.forEach(l => l.salit());
  }
  get titre() { return 'DANIEL N’EST PAS LÀ'; }
  // après une mort : on revient au début de l'objectif, sans rien perdre de ce que l'on a trouvé, et sans revoir deux fois le même sursaut
  reprend(r) { const e = this.e, A = r.A, B = e.A; r.indices = { ...r.indices, ...e.indices }; r.faits = { ...r.faits, ...e.faits }; delete r.faits.auto; r.uniques = [...new Set([...r.uniques, ...this.uni.liste()])]; r.releve = e.releve; r.temps = Math.max(r.temps, e.temps); if (B.cles === null) A.cles = null; if (B.pince === 'main') A.pince = 'main'; for (const n in B.maillons) if ((B.maillons[n] || 0) > (A.maillons[n] || 0)) { A.maillons[n] = B.maillons[n]; A.chaines[n] = B.chaines[n]; } return r; }
  debut(s) { if (!s) this.V = valeurs(R.mode); const ok = compatible(s); this.applique(ok ? s : etatNeuf()); { const J = this.joueur; this.zoneCam = this.zone = this.espace.piece(J.p.x, J.p.z, J.p.y); } this.fond(); this.i.noir = 1; this.i.accroc = 0; this.histoire.debut(); this.hud.montre(true); if (s && !ok) this.annonce('La cassette a changé : elle repart du début.', 9); if (this.conseil) { this.annonce(this.conseil, 8); this.conseil = null; } }
  // ── sons, textes, carnet
  son(n, o) { return this.sons.joue(n, o); }
  legende(t, p, d) { this.hud.legende(t, p, d); }
  annonce(t, d) { this.hud.annonce(t, d); }
  // bruit fait dans la maison : Simon peut l'entendre
  bruit(p, r, quoi, src) { this.dernierBruit = { quoi, r, t: this.t }; this.simon?.entend(p, r, quoi, src); }
  indice(k) { if (this.e.indices[k] || !INDICES[k]) return; this.e.indices[k] = true; this.surIndice?.(k); if (!this.uni.a('carnet')) { this.uni.fois('carnet'); this.annonce(`Carnet : ${nomTouche('carnet')}.`, 3); } }
  note(t) { this.e.releve.push([Math.round(this.e.temps), t]); }
  evt(n, d) { if (!this.raz) this.histoire?.evt(n, d); }
  lit(o) { this.hud.lit(o); this.joueur.fige = true; this.lisait = 0; }
  carnet() {
    const e = this.e, f = e.faits, H = this.histoire, k = H.objV;
    this.hud.carnet({ titre: 'Chez Daniel', objectif: OBJECTIFS[k] || '', pages: [{ t: 'Ce que je sais', l: Object.keys(e.indices).map(k => INDICES[k]).filter(Boolean) }, { t: 'Ce qu’on m’a dit', l: this.D.journal.slice(-5).map(x => `${x.q} : « ${x.t} »`) }, { t: 'Ce que je peux faire', l: H.gestes().map(k => typeof GESTES[k] === 'function' ? GESTES[k](nomTouche('courir')) : GESTES[k]).filter(Boolean) }, { t: 'Sur moi', l: [e.objets.torche === 'joueur' && `Une lampe de poche (${nomTouche('lampe')})`, f.cles && 'Les clés de la vieille voiture', e.A.pince === 'main' && 'Une grosse pince coupante'].filter(Boolean) }].filter(p => p.l.length) });
  }
  // petits gestes : une valeur qui va de 0 à 1 en d secondes ; un choc qui se sent d'autant plus qu'il est près
  anime(d, f) { let t = 0; this.fils.lance((function* () { yield dt => { t = Math.min(d, t + dt); const k = t / d; f(k * k * (3 - 2 * k)); return t >= d; }; })(), 'anime' + (this.nAnime = (this.nAnime || 0) + 1)); }
  secousse(p, k = 1) { if (!R.secousses) return; const J = this.joueur, d = J.p.distanceTo(p); J.secoue = Math.max(J.secoue || 0, k * Math.max(0, 1 - d / 13)); }
  // ses pas mouillés : de la porte de derrière à la cuisine, puis l'escalier et l'échelle du grenier. Aucun ne redescend.
  traces() { const E = this.espace, L = [[-6.3, -7.6, 0], [-4.4, 5.6, 0], [-2.44, 4.9, E1], [-2.44, 2.2, E2 - 1]].map(([x, z, y]) => new V(x, y, z)); let c = 1; this.e.traces = []; for (let i = 0; i < L.length - 1; i++) { const q = L[i + 1].clone(); q.y = E.hauteur(q.x, q.z, q.y + .3); const C = E.chemin(L[i], q, p => p.porte?.dehors ? 0 : 1); if (!C) continue; let a = L[i], reste = .3; for (const b of C) { const d = Math.hypot(b.x - a.x, b.z - a.z); let u = reste; for (; u < d; u += .66) { const k = u / d; this.e.traces.push([+(a.x + (b.x - a.x) * k).toFixed(2), +(a.z + (b.z - a.z) * k).toFixed(2), +Math.atan2(b.x - a.x, b.z - a.z).toFixed(2), c, +(a.y + (b.y - a.y) * k).toFixed(2)]); c = -c; } reste = u - d; a = b; } } this.O.refaitTraces(); }
  // ce qui est tenu en main se dessine devant le décor
  enMain() { const A = this.tenus ||= new Set(), B = this.tenus2 ||= new Set(); B.clear(); this.main.traverse(o => { const u = o.material?.u; if (u?.uDevant) { B.add(u); u.uDevant.value = 1; } }); for (const u of A) if (!B.has(u)) u.uDevant.value = 0; this.tenus = B; this.tenus2 = A; }
  salit(o, r = .7) { const p = this.tmp ||= new V(); o.getWorldPosition(p); this.lum.bouge(p, r); }
  // ── vitres : fenêtre à guillotine du bureau, buée, doigts
  // un meuble cède sous la hache : visible, et retenu dans la sauvegarde
  brise(id, i, o) { this.e.A.meubles[id] = i; this.A.meuble(id, i, o); }
  fenetre(n, k) { const w = this.M.vitres[n]; if (!w?.chassis) return; w.haut = k; w.chassis.position.y = k * w.course; w.b.actif = k < .6; w.m.position.y = 0; this.e.faits.fenetre = k > .9 || undefined; w.chassis.updateMatrixWorld(true); this.salit(w.chassis, 1); if (k > .9 && !w.vb || k < .1 && w.vb) { w.vb = k > .9; this.espace.refait?.(face(n, 1), 1.2); } }
  // ── pas
  pas(al, sol) { const n = SOLS[sol] || 'pas_parquet', v = { accroupi: .16, marche: .40, course: .82 }[al]; this.son(n, { v }); const f = { gravier: 1.35, sol_terre: 1.2, planches: 1.1, escalier: 1.25, damier: 1.1, carreaux: 1.1, boucle: .55, sol_herbe: .8 }[sol] || 1; this.bruit(this.joueur.p, this.V.bruit[al] * f, 'des pas', 'pas'); }
  pasEtage(p) { return Math.abs(p.y - this.joueur.p.y) > 1.8; }
  // le joueur est-il éclairé ? 0 à 1, d'après les lampes qui l'atteignent vraiment
  clarte(p) { let m = 0; const a = this.tmp2 ||= new V(); a.copy(p).setY(p.y + .9); for (const l of this.lum.liste) { if (!l.allumee || l.nom === 'torche' || l.nom === 'eclair' || l.nom === 'voyant') continue; const f = l.force * l.niveau; if (f < .02 || l.type === 'lune') continue; const d = l.p.distanceTo(a); if (d > l.portee) continue; if (l.type === 'cone') { const q = this.tmp3 ||= new V(); q.copy(a).sub(l.p).normalize(); if (q.dot(l.d) < Math.cos(l.cone * Math.PI / 360)) continue; } const k = f * Math.pow(1 - d / l.portee, 2) * 3.2; if (k > m && this.espace.voit(l.p, a)) m = k; } return Math.min(1, m); }
  // les grillons se taisent là où quelqu'un marche, et reprennent quand il s'éloigne. Jusqu'à la pluie.
  grillons(dt, s) {
    const S = this.simon, J = this.joueur, sec = Math.max(0, 1 - this.e.pluie / .5); for (const g of this.gri) { const la = S.actif && !S.dedans && Math.hypot(S.c.p.x - g.p.x, S.c.p.z - g.p.z) < 9.5 && S.c.vit > .1, moi = this.zone === 'dehors' && Math.hypot(J.p.x - g.p.x, J.p.z - g.p.z) < 6 && J.vit > .3, tait = la || moi;
      if (tait) { g.k = Math.max(0, g.k - dt / .8); g.att = 6; } else if ((g.att = (g.att || 0) - dt) < 0) g.k = Math.min(1, g.k + dt / 3); g.h?.vol(g.k * sec * s * (this.zoneCam === 'dehors' ? .5 : .32), .15); }
  }
  // ── ambiance continue
  fond() { this.sons.vide(.1); const b = (n, v = 0) => this.son(n, { v, boucle: true, bus: 'ambiance' }); this.amb = { vent: b('nuit_dehors', .5), piece: b('fond_maison', .5), pluie: b('pluie_dehors'), toit: b('pluie_toit'), vitre: b('pluie_vitre'), grenier: b('vent_toit') }; this.gri = [['nord', -2, -13.5, 'derrière'], ['ouest', -13.5, -1, 'côté cuisine'], ['sud', 0, 13.5, 'devant la maison'], ['est', 13.5, -1, 'côté bureau']].map(([n, x, z, ou]) => { const p = new V(x, 0, z); return { n, p, ou, k: 1, h: this.son('grillons', { p, v: 0, boucle: true, portee: 30, bus: 'ambiance' }) }; }); this.frigo = null; const h = this.M.prises.reveil?.p || new V(-3.2, 1.9, 1); this.son('horloge_tic', { p: new V(-.9, 1.7, 1), v: .30, boucle: true, portee: 8, bus: 'ambiance' }); }
  majFond(dt) {
    const z = this.zoneCam, o = z === 'dehors' ? 1 : 0, e = this.e, a = this.amb; if (!a) return; const P = this.M.portes, ouvre = o || ['entree', 'derriere', 'rouge', 'balcon'].reduce((m, n) => Math.max(m, P[n].a * .4), 0) + (e.faits.fenetre ? .35 : 0), ec = 1 + this.sons.ecoute * .8, s = this.peur.silence ? .06 : 1, haut = this.cam.position.y > E2 ? 1 : 0; a.vent.vol((.08 + .5 * ouvre) * ec * s, .4); a.piece.vol((o ? 0 : e.courant ? .42 : .14) * s, .5); a.pluie.vol(e.pluie * (.10 + .72 * ouvre) * ec * s, .4); a.toit.vol((o ? 0 : e.pluie * (haut ? .8 : .28)) * s, .5); a.vitre.vol((o ? 0 : e.pluie * .22) * s, .5); a.grenier.vol(haut * .4 * s, .6); this.grillons(dt, s);
    if (e.courant && (!this.frigo || this.frigo.mort)) this.frigo = this.son('frigo_ronron', { p: this.M.prises.frigo?.p || this.M.fouilles.frigo?.p || new V(-8.8, 1, -1), v: .45, boucle: true, portee: 9, bus: 'ambiance' }); else if (!e.courant && this.frigo) { this.frigo.stop(.1); this.son('frigo_stop', { p: this.frigo.p, v: .6 }); this.frigo = null; }
  }

  // ── une image de jeu
  maj(dt) {
    const E = this.ent, J = this.joueur, e = this.e, H = this.hud, M = this.M; this.t += dt; e.temps += dt; const c = this.cam.position; M.yBas = c.y >= J.p.y && c.y < J.p.y + 1.35 ? J.p.y + .3 : -9; this.zoneCam = this.zone = this.espace.piece(c.x, c.z, Math.max(c.y - 1, M.yBas)); const lecture = !!H.lecture;
    if (H.carnetOuvert) { if (E.presse('carnet') || E.presse('pause')) { E.mange('carnet'); E.mange('pause'); H.carnet(null); } } else if (E.presse('carnet') && !lecture) { E.mange('carnet'); this.carnet(); this.son('papier', { v: .4 }); }
    if (lecture) { this.lisait += dt; if (this.lisait > .15) { if (E.presse('agir') && H.lecture.verso) { E.mange('agir'); H.retourne(); } else if (E.presse('agir') || E.presse('carnet') || E.presse('pause') || E.clicNeuf[2] || E.clicNeuf[0] || Math.abs(E.axe()[0]) + Math.abs(E.axe()[1]) > 0 && this.lisait > .6) { for (const a of ['carnet', 'agir', 'pause']) E.mange(a); H.lit(null); J.fige = false; this.son('papier', { v: .4 }); } } }
    if (E.presse('lampe')) this.O.basculeTorche();
    if (J.cache && !J.cache.fixe && !this.histoire.pris && (E.presse('agir') || E.presse('accroupi'))) { E.mange('agir'); E.mange('accroupi'); this.sortCache(); } J.zoom = E.clic[2] && !lecture && !this.vue; J.lent = false; const pr = J.zoom && this.pretOreille(); this.sons.ecoute += ((pr ? 1 : 0) - this.sons.ecoute) * Math.min(1, dt * 5); this.oreille = pr || null;
    this.fils.maj(dt); this.histoire.maj(dt); this.simon.maj(dt); this.daniel.maj(dt); this.tel.maj(dt); if (!J.cache) this.corps(); J.maj(dt); if (this.vue) this.vue(this.cam, dt); this.main.visible = !this.vue; for (const n in M.portes) { const p = M.portes[n], r = p.maj(dt, q => this.gene(q)); if (r) { this.lum.bouge(p.milieu(), 1.1); if (r === 'ferme') this.porteFermee(n); } if (p.perles) this.perles(p); } this.majTiroirs(dt);
    this.O.maj(dt); this.A.maj(dt); this.enMain(); this.peur.maj(dt); this.image(dt); this.inter.maj(this.cam, E, dt, lecture || H.carnetOuvert || !!J.cache || J.fige || this.noir > .5); const v = this.force || this.inter.tient?.c || this.inter.vise; H.vise(v, this.force ? this.force.k : this.inter.k, v && !this.force && this.ecranDe(v)); H.souffle?.(this.histoire.jaugeV); H.maj(dt, this.cam); H.temps(e.temps + 312, this.rec); this.majFond(dt); this.sons.maj(this.cam, this.zoneCam, dt); if (this.test) H.diag(this.diagnostic());
  }
  // on ne passe pas à travers les gens
  corps() { const J = this.joueur; for (const c of [this.simon.c, this.daniel.c]) { if (!c.visible || Math.abs(c.p.y - J.p.y) > 1.2) continue; const x = J.p.x - c.p.x, z = J.p.z - c.p.z, d = Math.hypot(x, z); if (d > .48) continue; const k = d > .02 ? (.48 - d) / d : 0; J.p.x += k ? x * k : Math.sin(c.ry) * .48; J.p.z += k ? z * k : Math.cos(c.ry) * .48; this.espace.degage(J); } }
  // les rideaux de perles bougent quand quelqu'un passe
  perles(p) { for (const q of [this.joueur, this.simon.c, this.daniel.c]) { const o = q === this.joueur ? q.vit : q.visible ? q.vit : 0; if (!o || Math.abs(q.p.y - p.y) > 1) continue; const m = p.milieu(this.tmp5 ||= new V()), dx = q.p.x - m.x, dz = q.p.z - m.z; if (Math.abs(dx) < .28 && Math.abs(dz) < p.l / 2) { p.perles.pousse(.5 * Math.sign(q.v.x || 1), dz / p.l + .5); if (this.t - (p.tPerles || -9) > 1.6) { p.tPerles = this.t; const c = m.clone().setY(p.y + 1.2); this.son('perles', { p: c, v: q === this.joueur ? .5 : .8, portee: 16 }); if (q === this.joueur) this.bruit(c, 4, 'un rideau de perles', 'pas'); } } } }
  pretOreille() { const c = this.cam.position; for (const n in this.M.portes) { const d = this.M.portes[n], m = d.milieu(this.tmp5 ||= new V()); if (d.a < .3 && Math.abs(d.y + 1.4 - c.y) < 1.3 && Math.hypot(m.x - c.x, m.z - c.z) < 1.25) return n; } for (const n in this.M.vitres) { const t = OUV[n]; if (Math.abs(t.y + t.h / 2 - c.y) > 1.4) continue; const u = t.axe === 'x' ? c.z - t.c : c.x - t.c, w = t.axe === 'x' ? c.x - t.pos : c.z - t.pos; if (Math.abs(u) < t.l / 2 + .3 && Math.abs(w) < 1.35) return n; } return null; }
  // quelqu'un est-il dans le passage de la porte ? Une porte pousse doucement le joueur, sans jamais se refermer sur lui
  gene(p) { const J = this.joueur; if (J.cache || Math.abs(J.p.y - p.y) > 1.2) return false; const x = J.p.x - p.b.c[0], z = J.p.z - p.b.c[2], lx = x * p.b.co - z * p.b.si, lz = x * p.b.si + z * p.b.co, dx = Math.max(0, Math.abs(lx) - p.b.h[0]), dz = Math.max(0, Math.abs(lz) - p.b.h[2]), pris = Math.hypot(dx, dz) < J.r - (p.cible > p.a ? .13 : .01); if (pris && p.cible < p.a) { const gx = J.p.x - p.x, gz = J.p.z - p.z, g = Math.hypot(gx, gz) || 1, c = p.cote(J.p) > 0 ? 1 : -1, n = p.vers, d = .024; J.p.x += (gx / g * .85 + n.x * c * .5) * d; J.p.z += (gz / g * .85 + n.z * c * .5) * d; this.espace.degage(J); } return pris; }
  ecranDe(c) { const p = this.inter.point(c); if (!p) return null; const q = (this.tmp4 ||= new V()).copy(p).project(this.cam); if (q.z > 1) return null; const t = this.rendu.R.domElement; return { x: parseFloat(t.style.left) + (q.x + 1) / 2 * this.rendu.l, y: parseFloat(t.style.top) + (1 - q.y) / 2 * this.rendu.h }; }
  image(dt) {
    const e = this.e, M = this.M; this.pl = (this.pl ?? e.pluie) + (e.pluie - (this.pl ?? 0)) * Math.min(1, dt * .5); partage.uMouil.value = this.pl * .8; partage.uVent.value = .12 + .5 * this.pl; this.pluie.regle(this.pl, this.cam); const tv = this.sources.tele?.on ? .8 + .2 * Math.sin(this.t * 9.7) * Math.sin(this.t * 4.1) : 0; M.ajoute.salon = tv ? [.010 * tv, .013 * tv, .030 * tv] : [0, 0, 0]; M.nuit = this.peur.sombre * (1 + 2.4 * this.peur.flash / this.peur.sombre); M.nuitDehors = this.peur.sombreD + 2.4 * this.peur.flash; partage.uNuit.value = Math.min(1, this.peur.sombreD / .8) ** 1.25 + .9 * this.peur.flash; // la clarté propre du jardin baisse avec la nuit
    M.maj(dt, this.cam); for (const n in M.vitres) { const w = M.vitres[n], b = w.buee || 0; w.u.uBuee.value += (b - w.u.uBuee.value) * Math.min(1, dt * 1.2); w.u.uGoutte.value = this.pl; }
    if (this.fils.actif('fin') || this.histoire.fini) this.i.accroc = 0; const cl = this.clarteOeil(), ad = 1 + .42 * (1 - cl); this.adapt += (ad - this.adapt) * Math.min(1, dt * (cl > .5 ? 3 : .55)); this.i.expo *= this.adapt; this.i.bande = this.i0.bande * R.bande; this.i.noir += (this.noir - this.i.noir) * Math.min(1, dt * 2.2);
  }
  clarteOeil() { this.tc = (this.tc || 0) - 1; if (this.tc <= 0) { this.tc = 8; this.cl = Math.min(1, this.clarte(this.joueur.p) * 1.5 + (this.O.lt.allumee ? .5 : 0)); } return this.cl; }
  diagnostic() {
    const e = this.e, s = this.simon, b = this.dernierBruit, D = this.D, a = s.mem, S = x => x ? `${x.quoi || 'vu'} (${x.p.x.toFixed(0)}, ${x.p.z.toFixed(0)}) il y a ${(this.t - x.t).toFixed(0)} s` : '—'; return `étape ${e.etape} · objectif ${this.histoire.objV || '—'} · ${e.temps.toFixed(0)} s · pièce ${this.zone}\nSimon : ${s.actif ? '' : '(absent) '}${s.but || '—'} [${s.tache?.prio ?? '-'}] « ${s.tache?.raison || ''} » (${s.c.p.x.toFixed(1)}, ${s.c.p.y.toFixed(1)}, ${s.c.p.z.toFixed(1)}) ${s.piece} · distance ${(s.dj ?? 0).toFixed(1)}\n  il croit : vu ${S(a.vu)} · entendu ${S(a.ouie)} · jauge ${(s.jauge || 0).toFixed(2)} · menace ${s.dir.M.toFixed(0)}${s.dir.absent ? ' · il est loin' : ''}\ndernier bruit : ${b ? b.quoi + ' ' + b.r.toFixed(1) + ' m' : '—'}\nconversation ${D.conv?.nom || '—'} · réplique ${D.ligne?.id || '—'} · téléphone ${this.tel.sonne ? 'sonne' : this.tel.combine ? 'combiné' : this.tel.mort ? 'coupé' : 'libre'} · courant ${e.courant ? 'oui' : 'non'}${this.histoire.blesse ? ' · blessée' : ''}\nderniers signes : ${(this.t - this.peur.dernier).toFixed(0)} s · clarté ${(this.cl || 0).toFixed(2)} · ${this.rendu.tris} tri · ${this.rendu.appels} appels · ${this.ips || 0} i/s`;
  }
  libere() { this.fils.vide(); this.D.ote(); this.rendu.u.grain.value = 1; this.sons.vide(.2); this.sons.acou = null; this.sons.ecoute = 0; this.main.removeFromParent(); this.cam.removeFromParent(); this.simon.c.libere(); this.daniel.c.libere(); this.lum.libere(); this.scene.traverse(o => { o.geometry?.dispose?.(); }); this.hud.vide(); this.hud.montre(false); partage.uMouil.value = 0; partage.uVent.value = .25; }
}
Object.assign(Maison.prototype, gestes);
const SOLS = { gravier: 'pas_gravier', sol_terre: 'pas_gravier', sol_herbe: 'pas_herbe', planches: 'pas_parquet', damier: 'pas_carrelage', carreaux: 'pas_carrelage', boucle: 'pas_moquette', veine: 'pas_planches', escalier: 'pas_escalier', porche: 'pas_planches' };
const SONS_URGENTS = ['porte_ouvre', 'porte_ferme', 'porte_claque', 'pas_parquet', 'pas_carrelage', 'pas_planches', 'pas_moquette', 'pas_escalier', 'pas_gravier', 'pas_herbe', 'tel_sonne', 'interrupteur', 'poignee_resiste', 'verrou_clac', 'verrou_ouvre', 'nuit_dehors', 'fond_maison', 'horloge_tic', 'presence', 'piqure', 'sursaut_1', 'sursaut_2', 'sursaut_3', 'sursaut_4', 'hache_mur', 'hache_porte', 'hache_siffle', 'hache_touche', 'hache_traine', 'porte_eclate', 'poursuite', 'poursuite_fin', 'mort', 'pas_tueur_bois', 'pas_tueur_dur', 'pas_tueur_mou', 'pas_tueur_dehors', 'plafond_pas', 'halete', 'coeur_vite', 'sursaute', 'grille_pain_saute', 'pare_brise', 'main_abat', 'metal_force', 'metal_lache', 'lame_bois', 'lame_mur', 'bois_craque', 'chute_objet', 'tueur_expire', 'tissu_frotte', 'main_agrippe'];
// pluie : traits fins autour de l'œil, jamais sous le toit
function pluie(scene) {
  const N = 1500, pp = new Float32Array(N * 6), pb = new Float32Array(N * 2); let g = 7; const h = () => (g = (g * 16807) % 2147483647) / 2147483647; for (let i = 0; i < N; i++) { const x = h(), y = h(), z = h(); for (let k = 0; k < 2; k++) { pp.set([x, y, z], (i * 2 + k) * 3); pb[i * 2 + k] = k; } } const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pp, 3)); pg.setAttribute('b', new THREE.BufferAttribute(pb, 1));
  const pm = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, transparent: true, depthWrite: false, uniforms: { uT: partage.uT, uF: { value: 0 }, uO: { value: new V() } }, vertexShader: 'in float b; uniform float uT, uF; uniform vec3 uO; out float a; out vec3 w; void main(){ vec3 T = vec3(26., 13., 26.), p = position * T; p.y -= uT * (8.5 + 2.5 * fract(position.x * 91.)); p.x += uT * .5; p = mod(p - uO + T * .5, T) - T * .5 + uO; p.y += b * .34; p.x -= b * .02; w = p; a = fract(position.z * 57.) < uF ? 1. : 0.; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }', fragmentShader: `precision highp float; in float a; in vec3 w; layout(location = 0) out vec4 s; layout(location = 1) out vec4 sn; void main(){ if (a < .5 || (abs(w.x) < 9.6 && w.z > -8.7 && w.z < 7.1) || (abs(w.x) < 2.9 && w.z > 0. && w.z < 9.2 && w.y < 5.8) || w.y < ${TERRAIN.toFixed(2)}) discard; s = vec4(.075, .080, .130, .34); sn = vec4(0.); }` }); const pl = new THREE.LineSegments(pg, pm); pl.frustumCulled = false; pl.renderOrder = 3; pl.userData.sansOmbre = 1; scene.add(pl); return { regle(k, cam) { pl.visible = k > .02; pm.uniforms.uF.value = k; pm.uniforms.uO.value.copy(cam.position); } };
}
