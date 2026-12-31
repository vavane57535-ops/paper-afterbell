// Usayuko, Lysia, Frigy et Simon : où ils sont, à chaque instant. RÈGLE : personne ne disparaît par script.
// On ne retire quelqu'un que s'il passe en « perdu », hors du champ, et il reste une trace à cet endroit. « porte » : c'est Porter (C) qui le montre, sur l'épaule.
// États : libre blesse porte pose suit fige cache scene refuge perdu sorti. Une scène (histoire.js, attaque.js, fins.js) prend quelqu'un avec tiens(nom), le rend avec rends(nom).
import * as THREE from 'three';
import { Personnage } from '../../noyau/personnage.js';
import { Forme } from '../../noyau/geo.js';
import { papier } from '../../noyau/papier.js';
import { Poseur, enVue, aLEcran, avance, ang } from './danse.js';
const V = THREE.Vector3, PI = Math.PI, hyp = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
export const NOMS = { usayuko: 'Usayuko', lysia: 'Lysia', frigy: 'Frigy', simon: 'Simon' };
const VOIX = { usayuko: 'usayuko', lysia: 'lysia', frigy: 'frigy', simon: 'simon_avant' }, ECH = { usayuko: 1, lysia: 1, frigy: 1, simon: 1.02 };
// au bal, puis après l'attaque : x, z, orientation, état
const BAL = { usayuko: [-1.62, -40.3, PI / 2, 'libre'], lysia: [2.6, -37.2, 0, 'libre'], frigy: [.95, -48.55, 0, 'libre'], simon: [-1.35, -41.5, PI / 2, 'libre'] };
const APRES = { usayuko: [-1.2, -38.9, PI / 2, 'blesse'], lysia: [-23, -16.4, PI / 2, 'fige'], frigy: [-16, -7.5, PI, 'cache'], simon: [-10, -44.4, PI / 2, 'libre'] };
const PIED = { usayuko: [-1.2, -38.9, PI / 2], lysia: [-1.35, -37.2, PI / 2], frigy: [-1.35, -40.7, PI / 2], simon: [-1.35, -42.2, PI / 2] }; // au pied de la scène, quand Alice rapporte quelqu'un
const REFUGE = { lysia: [18.7, -10.45, 0], frigy: [17.35, -10.4, .25] }, COUCHE = ['blesse', 'pose'], ICI = ['blesse', 'pose', 'fige', 'cache', 'scene'];
const NUIT = ['manche1', 'usayuko', 'viande', 'chaine', 'plan', 'collier', 'fuite', 'duel'];

export class Allies {
  static SONS = ['pas_carrelage', 'toc_porte', 'moteur_lysia', 'main_simon', 'casier_coup'];
  constructor(F) { this.F = F; this.liste = Object.keys(NOMS).map(nom => ({ nom, etat: 'libre', p: new V(...[BAL[nom][0], 0, BAL[nom][1]]), ry: 0, prises: 0, bande: false, t: 0, acc: 0 })); this.w = new V(); this.piste = []; this.derniere = -9; }
  async monte() {
    const F = this.F; await Promise.all(this.liste.map(async a => {
      const c = a.c = new Personnage(F.scene, F.espace, F.lum, { nom: a.nom, modele: a.nom, base: F.base, ech: ECH[a.nom], allure: 'normal', visage: 'calme', etat: { visible: false, fin: 320 } }); a.p = c.p; c.voix = VOIX[a.nom]; await c.charge(); if (c.perso.contour) c.perso.contour.userData.sansOmbre = true; a.pose = new Poseur(F, c, a.nom);
      F.solide({ p: c.p, r: .4, si: () => c.visible && !a.fantome && !COUCHE.includes(a.etat) && !['suit', 'porte', 'perdu'].includes(a.etat) && !(a.etat === 'refuge' && a.lit) });
      const o = a.repere = new THREE.Object3D(); F.scene.add(o); F.inter.ajoute({ obj: o, c: [0, 0, 0], h: [.42, .5, .42], portee: 2.2, marge: .05, titre: () => NOMS[a.nom], actif: () => c.visible && a.etat !== 'porte' && !F.porter.qui && !!this.actions(a).length, actions: () => this.actions(a) });
    })); this.traces(); this.saut = F.ecoute('manche', d => { this.fige_ = false; this.manche(d?.n || 0); }); F.ecoute('nombre', d => { if (d.i >= 16) this.fige('compte'); }); F.ecoute('flash', d => this.flash(d)); F.ecoute('blesse', () => { const y = this.de('usayuko'); if (y.etat === 'porte') this.gemit(); });
    // Lysia se fige aussi quand Alice parle tout près
    F.ecoute('repere', () => { const f = this.de('frigy'); if (f.etat === 'suit') this.planque(f); });
  }
  // ce qui reste de quelqu'un qu'Alice a gardé
  traces() {
    const F = this.F, m = papier(), g = this.trace = {}, nouv = (nom, f) => { const o = g[nom] = f.mesh(m); o.visible = false; o.userData.sansOmbre = true; F.scene.add(o); return o; };
    { const f = new Forme(); f.tube([[-.32, .02, 0], [-.18, .035, .09], [.02, .02, .05], [.16, .05, -.06], [.31, .02, .02]], .026, 'tissu', '#4f9a52', { n: 6 }); f.tube([[.02, .02, .05], [.09, .02, .19], [.05, .015, .33]], .02, 'tissu', '#437f45', { n: 6 }); nouv('usayuko', f).position.set(-2.7, .905, -38.7); }
    { const f = new Forme(), b = '#b98a5c', k = '#4c4a49'; for (const [x, z, r, c] of [[0, 0, 14, 62], [.95, .28, -21, 84], [1.75, -.12, 34, 96]]) f.la([x, .34, z], [0, r, c], q => { q.boite([0, 0, 0], [.66, .035, .46], 'bois', b, { b: .006 }); for (const u of [-1, 1]) for (const w of [-1, 1]) q.cyl([u * .28, 0, w * .18], [u * .3, -.62, w * .2], .014, .014, 'metal', k, { n: 6 }); }); f.tube([[-.5, .015, .55], [-.36, .05, .5], [-.2, .015, .6], [-.02, .05, .52], [.16, .015, .62]], .017, 'tissu', '#d9577d', { n: 6 }); nouv('lysia', f); }
    { const f = new Forme(); f.la([0, .1, 0], [0, 20, 4], q => { q.boite([0, 0, 0], [.62, .17, .3], 'tissu', '#3c4a6b', { b: .06 }); q.boite([0, .08, .02], [.5, .02, .11], 'tissu', '#14161f', { b: .01 }); q.tube([[-.2, .09, .1], [-.12, .2, .24], [.12, .2, .24], [.2, .09, .1]], .014, 'tissu', '#c7b98a', { n: 6 }); }); nouv('frigy', f); }
    { const f = new Forme(), c = '#9aa0a8', s = '#5d636c'; f.boite([0, .045, 0], [.085, .045, .1], 'metal', c, { b: .014 }); f.cyl([0, .045, -.05], [0, .05, -.15], .034, .042, 'metal', s, { n: 10 }); for (let i = 0; i < 4; i++) f.tube([[-.032 + i * .021, .05, .05], [-.034 + i * .023, .085, .095], [-.034 + i * .024, .06, .14 - (i === 3 ? .02 : 0)]], .0095, 'metal', i % 2 ? c : s, { n: 6 }); f.tube([[.045, .04, .0], [.085, .055, .035], [.09, .035, .075]], .0105, 'metal', c, { n: 6 }); nouv('simon', f); }
  }
  de(nom) { return this.liste.find(a => a.nom === nom) || null; }
  get nuit() { return NUIT.includes(this.F.e.etape); }
  change(a, etat) { if (a.etat === etat) return; a.etat = etat; a.t = 0; a.r = null; if (etat !== 'refuge') { a.lit = null; for (const l of this.F.D.lits) if (l.pris === a.nom) l.pris = null; } this.habille(a); this.F.dit('allie', { nom: a.nom, etat }); }

  // ── la pose et l'humeur qui vont avec l'état
  habille(a) {
    const c = a.c, F = this.F, e = a.etat; if (!c?.perso) return; const joue = (n, o) => { if (a.clip === n) return; if (a.clip) c.stop(a.clip, .3); a.clip = n; if (n) c.geste(n, { boucle: true, fondu: .35, ...o }); };
    c.montre(!['porte', 'perdu'].includes(e)); if (this.trace[a.nom]) this.trace[a.nom].visible = e === 'perdu'; c.allure = 'normal'; if (a.tenu) return; const couche = e === 'refuge' && a.lit;
    if (a.nom === 'usayuko') { if (!this.nuit) { joue('assis'); c.humeur('content'); } else if (COUCHE.includes(e) || e === 'scene' || couche) { joue('a_terre'); c.humeur(couche && a.bande ? 'fatigue' : 'mal'); } else { joue(null); c.allure = 'blesse'; c.humeur('mal'); } }
    if (a.nom === 'lysia') { if (['fige', 'scene', 'pose', 'blesse'].includes(e)) { joue(null); c.humeur('fixe'); } else if (e === 'refuge') { joue(null); c.humeur('triste'); } else { joue(null); c.humeur(this.nuit ? 'peur' : 'rire'); } if (this.nuit) c.allure = 'zombi'; }
    if (a.nom === 'frigy') { if (e === 'cache') { joue('cache'); c.humeur('pleure'); } else if (e === 'scene') { joue('a_genoux'); c.humeur('terreur'); } else if (e === 'refuge') { joue(a.r ? null : 'assis'); c.humeur('triste'); } else { joue(null); c.humeur(this.nuit ? 'peur' : 'doute'); if (this.nuit) c.allure = 'peur'; } }
    if (a.nom === 'simon') { if (COUCHE.includes(e) || couche || e === 'scene') { joue('a_terre'); c.humeur('dort'); } else if (this.nuit && e === 'libre') { joue(null); c.allure = 'accroupi'; c.humeur('serre'); } else { joue(null); c.humeur(this.nuit ? 'serre' : 'content'); } }
  }
  met(a, x, z, ry = a.ry, y) { const s = this.F.espace; a.c.place(x, z, ry, y ?? s.hauteur(x, z, 1.2)); if (y !== undefined) a.c.p.y = y; a.ry = a.c.ry; a.c.regard = null; a.r = null; this.repere(a); }
  repere(a) { const h = a.c.p.y + (COUCHE.includes(a.etat) || a.etat === 'cache' || a.lit || a.etat === 'refuge' && a.nom === 'frigy' || a.etat === 'scene' && a.nom !== 'lysia' ? .45 : 1.05); a.repere.position.set(a.c.p.x, h, a.c.p.z); a.repere.updateMatrixWorld(true); }
  // une scène prend la main sur quelqu'un, puis la rend
  tiens(nom) { const a = this.de(nom); a.tenu = true; if (a.clip) { a.c.stop(a.clip, .25); a.clip = null; } return a; }
  rends(nom) { const a = this.de(nom); a.tenu = false; a.pose.photo(false); a.pose.pont(0); this.habille(a); return a; }
  // marche jusqu'à un point ; fin(a) à l'arrivée. Vrai chemin, vraies portes : on peut le suivre et le croiser.
  mene(nom, x, z, vit = 1.6, fin, o = {}) { const a = this.de(nom); a.r = { x, z, vit, fin, ...o }; if (a.clip) { a.c.stop(a.clip, .25); a.clip = null; } return a.r; }
  // le même, à suivre dans un fil : yield* F.allies.va(…)
  *va(nom, x, z, vit, o = {}) { let ok = false; this.mene(nom, x, z, vit, () => { ok = true; }, o); let t = 0; yield dt => { t += dt; return ok || t > (o.max || 40); }; }

  // ── ce que C appelle
  porte(nom) { const a = this.de(nom); if (!a || nom === 'lysia' || nom === 'frigy' || ['porte', 'perdu', 'sorti', 'libre', 'suit'].includes(a.etat)) return false; this.change(a, 'porte'); if (nom === 'usayuko') this.parleUsa(); if (nom === 'simon') this.cause('S25', ['S25', 'E58'], nom); return true; }
  pose(nom, p, ry = 0, raison = 'geste') {
    const a = this.de(nom), F = this.F; if (!a) return; const l = F.D.lits.find(l => (!l.pris || l.pris === nom) && Math.hypot(l.p.x - p.x, l.p.z - p.z) < 1), jambes = nom === 'usayuko' || nom === 'simon';
    if (l && jambes && raison === 'geste') { this.met(a, l.p.x, l.p.z, l.ry, l.p.y); a.etat = 'pose'; a.lit = l; this.changeLit(a, l); return; } this.met(a, p.x, p.z, ry, undefined); this.change(a, nom === 'lysia' ? 'fige' : 'pose'); if (jambes) this.met(a, p.x, p.z, ry); if (nom === 'usayuko' && !F.mourant) this.cause('E24', ['E24', 'U06'], nom);
  }
  changeLit(a, l) { a.etat = 'refuge'; a.t = 0; a.r = null; l.pris = a.nom; a.lit = l; a.bande = true; this.habille(a); this.repere(a); this.F.dit('allie', { nom: a.nom, etat: 'refuge' }); if (a.nom === 'usayuko') this.cause('E25', ['E25', 'U07', this.F.e.faits.chaineVue ? 'E26' : 'E26b'], a.nom); }
  main(nom, oui) { const a = this.de(nom); if (!a || nom !== 'lysia') return; if (oui) { if (!ICI.includes(a.etat) && a.etat !== 'suit') return; const etait = a.fg; a.fg = false; this.change(a, 'suit'); this.cause(etait ? 'E54' : 'E52', [etait ? 'E54' : 'E52'], nom); if (!etait) this.plus('L11', 9, ['L11', 'E53'], nom); } else if (a.etat === 'suit') { this.met(a, a.p.x, a.p.z, a.c.ry); this.change(a, 'fige'); } }
  prendsMain(nom) { const P = this.F.porter; if (P.prendsMain) return P.prendsMain(nom); if (P.main || P.qui) return false; P.main = nom; this.main(nom, true); return true; }
  actions(a) {
    const F = this.F, T = F.V.tient, e = a.etat; if (a.propre) return a.propre(a) || []; if (a.tenu || F.histoire.sceneTient?.()) return [];
    if (a.nom === 'usayuko' && this.nuit && (COUCHE.includes(e) || e === 'scene')) { if (F.alice.enChasse && F.alice.dj < 10) return [{ l: 'Porter', fait: () => F.annonce('Pas maintenant : elle est sur toi.', 2.5) }]; /* on ne le ramasse pas sous ses griffes : il faut d'abord la semer */ const L = [{ l: 'Porter', maintien: T.prendre, fait: () => F.porter.prends(a.nom) }]; if (!a.bande) L.push({ t: 'objet', l: 'Bander', maintien: T.bander, fait: () => { a.bande = true; F.son('tissu_frotte', a.p, { v: .7 }); a.c.humeur('fatigue'); F.dit('bande', { nom: a.nom }); } }); return L; }
    if (a.nom === 'simon' && (COUCHE.includes(e) || e === 'scene')) return [{ l: 'Porter', maintien: T.prendre, fait: () => F.porter.prends(a.nom) }];
    if (a.nom === 'lysia' && ['fige', 'scene'].includes(e)) { const L = [{ l: 'Prendre sa main', maintien: T.main, fait: () => this.prendsMain('lysia') }]; if (!F.uni.a('soulever')) L.push({ t: 'objet', l: 'La soulever', maintien: .6, fait: () => { F.uni.fois('soulever'); F.son('marche_grince', a.p, { v: .9 }); this.cause('E51', ['E51'], a.nom); } }); return L; }
    return [{ l: e === 'suit' && a.nom === 'frigy' && a.question && !a.repondu ? 'Lui répondre' : 'Parler', fait: () => this.parle(a.nom) }];
  }
  // E sur quelqu'un
  parle(nom) {
    const F = this.F, a = this.de(nom); if (!a || F.X.occupe && a.etat !== 'cache') return; a.c.regard = F.cam.position; if (!this.nuit) { const r = { usayuko: ['U01'], lysia: ['L01'], frigy: ['Y01'], simon: ['S01'] }[nom]; this.cause('bal ' + nom, r, nom, true); return; }
    if (nom === 'frigy' && ['cache', 'scene', 'pose'].includes(a.etat)) { this.change(a, 'suit'); F.indice('frigy'); F.e.faits.aveu = true; this.cause('Y10', ['Y10', 'Y11', 'E55'], nom); this.plus('Y12', 8, ['Y12'], nom, () => { a.question = true; }); return; }
    if (nom === 'frigy' && a.etat === 'suit' && a.question && !a.repondu) { a.repondu = true; F.e.faits.repondu = true; this.cause('E56', ['E56'], nom); return; }
    if (nom === 'lysia' && a.etat === 'fige') { this.cause('E50', ['E50', 'L10'], nom); return; } if (nom === 'usayuko' && a.etat === 'refuge') { this.cause('U07', ['U07', F.e.faits.chaineVue ? 'E26' : 'E26b'], nom, true); return; } if (nom === 'lysia' && a.etat === 'refuge') { this.cause('L13', ['L13'], nom, true); return; } if (nom === 'frigy' && a.etat === 'refuge') { this.cause('Y13', ['Y13'], nom, true); return; }
    if (nom === 'simon' && a.etat === 'libre') this.cause('simon court', [hyp(a.p, { x: 1.6, z: -40 }) < 25 && a.r ? 'S05' : 'S15'], nom, true);
  }
  // une petite conversation, une fois par partie (sauf encore) ; ne coupe jamais une scène
  cause(cle, L, nom, encore, prio = 1) { const F = this.F; if (!encore && !F.uni.fois('dit:' + cle)) return false; if (encore && F.t - (this['c_' + cle] ?? -99) < 8) return false; this['c_' + cle] = F.t; const o = id => { const v = F.TEXTES.REPLIQUES[id]?.v; if (v === 'elly') return {}; const n = Object.keys(VOIX).find(k => VOIX[k] === v), a = this.de(n || nom); return { p: a.etat === 'porte' ? F.cam.position : a.repere.position, portee: 18 }; }; return F.X.lance('ami ' + cle, function* () { for (const id of L) yield* F.X.dis(id, o(id)); }, { prio }); }
  plus(cle, s, L, nom, fin) { const F = this.F, H = this; F.fils.lance((function* () { let t = 0; yield dt => { t += dt; const a = H.de(nom); if (!['suit', 'porte'].includes(a.etat)) t = Math.min(t, s - 1); return t > s && !F.X.occupe && !F.alice.enChasse && !F.cachettes.dans; }; if (H.cause(cle, L, nom)) fin?.(); else fin?.(); })(), 'plus ' + cle); }
  parleUsa() { const F = this.F; this.cause('E22', ['E22'], 'usayuko'); this.plus('U04', 7, ['U04', 'E23'], 'usayuko'); if (F.manches.n >= 2) this.plus('U05', 3, ['U05'], 'usayuko'); }
  gemit() { const F = this.F, a = this.de('usayuko'); if (F.t - (this.gemitT ?? -9) < 2) return; this.gemitT = F.t; F.son('usayuko_gemit', a.etat === 'porte' ? F.joueur.p : a.p, { v: .8 }); F.bruit(a.etat === 'porte' ? F.joueur.p : a.p, F.V.bruit.gemit, 'un gémissement', 'allie'); }

  // ── ce qu'Alice prend. Depuis ce point : un élève derrière sa porte, ou, à partir de la manche 3, un ami encore dehors s'il est plus près. Applique l'état.
  prenable(a, p) {
    const F = this.F, n = F.manches.n, H = F.V.mode === 'histoire'; if (!this.nuit || a.tenu || a.nom === 'simon' || !ICI.includes(a.etat) || hyp(a.p, F.joueur.p) < 6 || a.nom !== 'usayuko' && n < (H ? 5 : 3) || H && n - this.derniere < 2 || a.etat === 'scene' && F.t - a.t0 < 20) return false;
    if (a.nom === 'usayuko' && (a.etat !== 'pose' || p && (hyp(a.p, p) > 5 || !F.alice.vue(this.w.copy(a.p).setY(.5))))) return false; const q = PIED[a.nom]; return !enVue(F, a.p) && (a.prises > 0 || !enVue(F, { x: q[0], y: 0, z: q[1] }));
  }
  emporte(p, qui) {
    const F = this.F; let ami = null, d = 1e9; for (const a of this.liste) { if (qui && a.nom !== qui) continue; const l = hyp(a.p, p); if (l < d && this.prenable(a, p)) { ami = a; d = l; } }
    if (!qui) { let k = -1, m = 1e9; for (const o of this.occupees()) { const l = hyp(o.p, p); if (l < m) { m = l; k = o.i; } } if (k >= 0 && m <= d) { F.e.eleves[k]--; F.figurants.pris?.(k, F.e.eleves[k]); return { nom: 'eleve', premiere: false }; } }
    if (!ami) return null; const premiere = ami.prises === 0; ami.prises++; this.derniere = F.manches.n; F.journal('emporte', { nom: ami.nom, premiere, x: +ami.p.x.toFixed(1), z: +ami.p.z.toFixed(1) }); if (F.porter.main === ami.nom) F.porter.lache('prise');
    if (premiere) { const q = PIED[ami.nom]; this.met(ami, q[0], q[1], q[2]); this.change(ami, 'scene'); ami.t0 = F.t; } else { this.laisse(ami); this.change(ami, 'perdu'); } return { nom: ami.nom, premiere };
  }
  // la trace, là où il était
  laisse(a) { const o = this.trace[a.nom], x = a.p.x, z = a.p.z; if (a.nom === 'usayuko') o.position.set(-2.7, .905, -38.7); else o.position.set(x, this.F.espace.hauteur(x, z, 1.2) + .005, z); o.updateMatrixWorld(true); }
  occupees() { const e = this.F.e.eleves, D = this.F.D.portes; return ['maths', 'biblio_s', 'info'].map((id, i) => ({ id, i, p: D.get(id).milieu().clone(), eleves: e[i] })).filter(o => o.eleves > 0); }
  portes() { const F = this.F, L = this.occupees(); for (const a of this.liste) if (a.nom !== 'usayuko' && this.prenable(a)) L.push({ id: { classe: 'classe', toilettes: 'toilettes' }[F.espace.piece(a.p.x, a.p.z, 0)] || 'gym', p: a.p.clone(), eleves: 1, ami: a.nom }); return L; }
  // Usayuko posé dans un couloir : si elle passe à moins de cinq mètres et le voit, elle le ramasse
  guette(dt) { const F = this.F, a = this.de('usayuko'); if (a.etat !== 'pose' || F.manches.phase !== 'cherche' || F.alice.enChasse || hyp(F.alice.p, a.p) > 5) { this.vuU = 0; return; } this.vuU = F.alice.vue(this.w.copy(a.p).setY(a.p.y + .5)) ? (this.vuU || 0) + dt : 0; if (this.vuU > .6) { this.vuU = 0; const r = this.emporte(F.alice.p, 'usayuko'); if (r) F.dit('trouve', r); } }

  // ── réactions
  manche(n) { const F = this.F, s = this.de('simon'); this.compteS = n; if (n === 2) F.uni.fois('craie'); if (s.etat === 'libre' && !s.r && !s.tenu && this.nuit) this.habille(s); }
  fige(quoi) { const F = this.F, a = this.de('lysia'); if (a.etat !== 'suit' || this.fige_ || F.zone === 'infirmerie') return; this.fige_ = true; a.fg = true; F.porter.lache?.('fige'); if (a.etat === 'suit') { this.met(a, a.p.x, a.p.z, a.c.ry); this.change(a, 'fige'); } F.porter.main = null; F.journal('lysia se fige', { quoi }); this.cause('L12', ['L12'], 'lysia', true, 2); }
  // Frigy se cache où elle peut quand on nous court après, et nous attend là
  planque(a) { const F = this.F; if (F.zone === 'infirmerie') return; this.change(a, 'cache'); a.attend = true; a.c.humeur('terreur'); }
  flash() { const F = this.F, c = F.cam.position, d = new V(0, 0, -1).applyQuaternion(F.cam.quaternion); for (const a of this.liste) { if (!a.c.visible || hyp(a.p, c) > F.V.flash.portee) continue; this.w.copy(a.repere.position).sub(c).normalize(); if (this.w.dot(d) < .8 || !enVue(F, a.p)) continue; if (F.t - (a.flT ?? -99) < 15) continue; a.flT = F.t; if (!a.tenu && !this.dort(a)) { a.c.geste('sursaut', { masque: 'haut', fondu: .08, sortie: .4 }); } if (a.nom === 'usayuko' && this.nuit) this.gemit(); if (a.nom === 'simon' && !this.dort(a) && !a.tenu) this.cause('S flash', [this.nuit ? 'S08' : 'S18'], 'simon', true, 2); F.journal('flash ami', { nom: a.nom }); } }
  dort(a) { return a.nom === 'simon' && (COUCHE.includes(a.etat) || a.lit); }

  // ── le grand départ : ceux de l'infirmerie se lèvent et marchent vraiment jusqu'à la porte est du gymnase, Frigy devant, Lysia qui soutient Usayuko
  fuite() {
    const F = this.F, L = this.liste.filter(a => a.etat === 'refuge' && a.nom !== 'simon'); if (!L.length || this.enFuite) return; this.enFuite = true; const seul = L.length === 1 && L[0].nom === 'usayuko'; for (const [i, a] of ['frigy', 'lysia', 'usayuko'].map(n => L.find(a => a.nom === n)).entries()) if (a) { a.dep = { x: a.p.x, z: a.p.z, ry: a.c.ry }; if (a.lit) { a.lit.pris = null; a.lit = null; const j = F.espace.case(a.p.x - 1.2, a.p.z, 0, 8, 1), q = F.espace.point(j); this.met(a, q.x, q.z, -PI / 2); } a.fuit = true; a.tenu = true; if (a.clip) { a.c.stop(a.clip, .3); a.clip = null; } a.c.allure = a.nom === 'usayuko' ? 'blesse' : 'peur'; a.c.humeur('peur'); a.r = { x: [11.2, 12.6, 11.9][i], z: [-31.3, -31.2, -30.6][i], vit: seul ? 1.4 : 2.2, fin: b => { b.c.regard = null; b.arrive = true; } }; }
    F.journal('le refuge se vide', { qui: L.map(a => a.nom) });
  }
  // ils entrent au gymnase et sortent par la porte de secours, dans l'herbe
  *sort(noms, porte = { x: .4, z: -49.2 }) { const F = this.F, H = this; let i = 0; for (const n of noms) { const a = this.de(n), k = i++; a.tenu = true; a.r = { x: porte.x + (k % 2 ? .35 : -.35), z: porte.z + 1.6, vit: n === 'usayuko' && noms.length === 1 ? 1.4 : 2.3, fin: b => { b.r = { x: porte.x - 2.2 + k * 1.5, z: porte.z - 6 - (k % 2) * .8, vit: 2.2, fin: c => { c.c.ry = 0; H.change(c, 'sorti'); c.c.allure = 'normal'; } }; } }; yield .5; } F.journal('ils sortent', { noms }); }

  regle() { }
  applique(e) {
    const F = this.F, nuit = NUIT.includes(e.etape); this.enFuite = false; this.piste.length = 0; this.fige_ = false; this.vuU = 0; this.derniere = e.faits.derniereprise ?? -9; for (const l of F.D.lits) l.pris = null;
    for (const a of this.liste) {
      const s = nuit ? e.allies[a.nom] : null, q = (nuit ? APRES : BAL)[a.nom]; Object.assign(a, { tenu: false, r: null, lit: null, fuit: false, arrive: false, fg: false, clip: null, propre: null, fantome: false, attend: false, t: 0, t0: -99, flT: -99, bande: !!s?.bande, prises: s?.prises || 0, question: !!e.uniques.includes('dit:Y12'), repondu: !!e.faits.repondu }); a.c.stop(undefined, 0); if (a.c.perso) a.c.perso.anim.gestes.length = 0; a.pose.photo(false); a.pose.pont(0); a.pose.k = a.pose.pontK = 0;
      let etat = s?.etat || q[3], x = s?.x ?? q[0], z = s?.z ?? q[1], ry = s?.ry ?? q[2]; if (etat === 'porte') etat = 'pose'; if (a.nom === 'lysia' && etat === 'suit') { etat = 'fige'; a.fg = true; } if (etat === 'sorti' && e.etape !== 'duel') etat = 'refuge'; if (nuit && etat === 'libre' && a.nom !== 'simon') [x, z, ry, etat] = q; if (nuit && a.nom === 'simon' && etat === 'libre') [x, z, ry] = q;
      if (e.mort?.porte === a.nom) { [x, z, ry] = PIED[a.nom]; etat = 'pose'; } /* « la mort ne rapporte rien » : elle l'a remis au pied de la scène. À mi-chemin, comme prévu d'abord, mourir près de l'infirmerie suffisait à raccourcir le trajet */
      a.etat = etat; if (etat === 'refuge') { const l = ['usayuko', 'simon'].includes(a.nom) && (F.D.lits.find(l => !l.pris && Math.hypot(l.p.x - x, l.p.z - z) < 1) || F.D.lits.find(l => !l.pris)); if (l) { l.pris = a.nom; a.lit = l; this.met(a, l.p.x, l.p.z, l.ry, l.p.y); } else { const w = REFUGE[a.nom] || [x, z, ry]; this.met(a, ...w); } }
      else if (etat === 'libre' && a.nom === 'usayuko' && !nuit) this.met(a, x, z, ry, .52); else this.met(a, x, z, ry, F.espace.hauteur(x, z, 1.2)); if (etat === 'perdu') { a.p.set(x, 0, z); this.laisse(a); } this.habille(a); this.repere(a);
    }
    if (e.mort) for (const a of this.liste) if (a.nom === 'frigy' && a.etat === 'suit') { a.etat = 'cache'; this.habille(a); this.repere(a); }
  }
  prend(e) { for (const a of this.liste) { const q = a.fuit && a.dep || { x: a.p.x, z: a.p.z, ry: a.c.ry || 0 }; e.allies[a.nom] = { etat: a.etat, x: +q.x.toFixed(2), z: +q.z.toFixed(2), ry: +q.ry.toFixed(3), prises: a.prises, bande: a.bande }; } e.faits.derniereprise = this.derniere; }

  // ── chaque image
  maj(dt) {
    const F = this.F, J = F.joueur.p; { const L = this.piste, d = L[L.length - 1]; if (!d || hyp(d, J) > .4) { L.push(J.clone()); if (L.length > 90) L.shift(); } } if (this.nuit && !F.mourant) this.guette(dt); if (!F.X.occupe || F.X.ligne?.id[0] !== 'A') this.parA = 0; else if (hyp(F.alice.p, this.de('lysia').p) < 15 && (this.parA += dt) > .2) this.fige('voix');
    for (const a of this.liste) { const c = a.c; a.t += dt; if (!c.visible) { if (a.etat === 'porte') { c.p.copy(J); this.repere(a); } continue; }
      if (a.r) { if (avance(F, c, a.r, dt)) { const f = a.r.fin; a.r = null; f?.(a); if (!a.r) this.habille(a); } } else if (!a.tenu) this.vit(a, dt); else if (!a.fige && c.vit) c.freine(dt);
      if (a.nom === 'usayuko' && a.fuit) this.soutient(a); a.ry = c.ry; const vu = aLEcran(F, c.p) || hyp(c.p, F.cam.position) < 2.5; c.perso.racine.visible = vu; if (c.perso.contour && !c.perso.x?.vivant) c.perso.contour.visible = vu && hyp(c.p, F.cam.position) < 20; a.acc += dt; if (vu || a.acc > .5) { a.pose.maj(Math.min(a.acc, .1)); c.maj(Math.min(a.acc, .1)); a.acc = 0; } this.repere(a); }
  }
  // Lysia le tient sous le bras : ils vont ensemble
  soutient(a) { const l = this.de('lysia'); if (!l.fuit || !a.r || !l.r || a.t < 1.5) return; if (hyp(a.p, l.p) > 1.1) a.r.vit = 2.7; else a.r.vit = 2.2; }
  vit(a, dt) {
    const F = this.F, c = a.c, J = F.joueur.p, d = hyp(c.p, J), oeil = F.cam.position, e = a.etat, pres = d < 5 && Math.abs(ang(Math.atan2(J.x - c.p.x, J.z - c.p.z) - c.ry)) < 1.7; c.regard = pres && !(a.nom === 'lysia' && e === 'fige') && !this.dort(a) ? oeil : null;
    if (e === 'suit') { this.suitJ(a, dt, d); return; } if (c.vit) c.freine(dt); if (!this.nuit) return;
    if (a.nom === 'lysia' && ['fige', 'scene'].includes(e) && d < 6 && F.t - (a.mot ?? -9) > 4) { a.mot = F.t; F.son('moteur_lysia', c.p, { v: .35, portee: 7 }); } if (a.nom === 'lysia' && e === 'fige' && !a.fg && d < 2.6 && !F.alice.enChasse && enVue(F, c.p)) this.cause('E50', ['E50', 'L10'], 'lysia');
    if (a.nom === 'simon' && e === 'libre' && d < 7 && F.t - (a.mot ?? -9) > 7) { a.mot = F.t; F.son('main_simon', c.p, { v: .4, portee: 8 }); } if (a.nom === 'frigy' && e === 'cache') { if (d < 11 && F.t - (a.mot ?? -9) > 6) { a.mot = F.t; F.son('frigy_pleure', c.p, { v: .5, portee: 12 }); } if (a.attend && !F.alice.enChasse && d < 4 && a.t > 4) { a.attend = false; this.change(a, 'suit'); } }
  }
  // suivre : elle vise notre dernière trace, à deux mètres. Coincée à plus de cinq mètres et hors de vue, elle la rejoint.
  suitJ(a, dt, d) {
    const F = this.F, c = a.c, L = this.piste, main = a.nom === 'lysia', ecart = main ? 1 : 2, vit = main ? 1.9 : 2.1; if (main && F.porter.main !== 'lysia') { this.main('lysia', false); return; }
    if (F.espace.piece(c.p.x, c.p.z, 0) === 'infirmerie' && F.zone === 'infirmerie') { const q = REFUGE[a.nom]; if (main) { F.porter.main = null; F.porter.lache?.('refuge'); } a.fg = false; this.change(a, 'refuge'); this.mene(a.nom, q[0], q[1], 1.2, b => { b.c.ry = q[2]; }, { max: 9 }); this.cause(main ? 'L13' : 'Y13', [main ? 'L13' : 'Y13'], a.nom); return; }
    if (d > 5 && !enVue(F, c.p)) { for (let i = L.length - 1; i >= 0; i--) { const q = L[i]; if (hyp(q, F.joueur.p) < ecart + .6 || enVue(F, q)) continue; if (hyp(q, F.joueur.p) < 5) { c.p.copy(q); a.rs = null; break; } } }
    c.allure = F.joueur.bas ? 'furtif' : main ? 'zombi' : 'peur'; if (d < ecart) { c.freine(dt); c.face(F.joueur.p, dt, 3); a.rs = null; } else { const r = a.rs ||= { refait: .7 }, J = F.joueur.p; r.x = J.x; r.z = J.z; r.vit = Math.min(vit + Math.max(0, d - ecart - .5) * .9, 3.4); r.arret = ecart * .8; avance(F, c, r, dt); }
    if (!main && !a.repondu && F.t - (a.mot ?? F.t - 3) > 6) { a.mot = F.t; F.son('frigy_renifle', c.p, { v: .5, portee: 9 }); F.bruit(c.p, F.V.bruit.frigy, 'un reniflement', 'allie'); } else a.mot ??= F.t;
  }
  libere() { for (const a of this.liste) a.c?.libere(); for (const k in this.trace || {}) this.trace[k].geometry.dispose(); }
}
