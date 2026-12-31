// LES GESTES NERVEUX : ouvrir, fermer, claquer en courant, caler avec une chaise, se bander. Les autres vivent dans porter.js, cachettes.js et objets.js.
// F.gestes.montre(cle)      affiche un geste une seule fois dans la partie
// F.gestes.cede(id, f)      B, D : ma cible sur cette porte se tait quand f() rend vrai (sortie de secours, chaîne…)
// F.gestes.occupe           nom du geste tenu en ce moment, ou null : jamais deux à la fois
import * as THREE from 'three';
const V = THREE.Vector3, lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
const LAVABO = [18.2, .95, -10.7];
export class Gestes {
  static SONS = ['porte_claque', 'porte_coup', 'chaise_racle', 'bois_craque', 'robinet', 'film_papier', 'tissu_frotte', 'poignee', 'poignee_resiste'];
  constructor(F) { this.F = F; this.cibles = new Map(); this.muettes = new Map(); this.claquees = new Map(); this.zero(); }
  zero() { this.seuil = null; this.cotes = new Map(); this.claquees.clear(); this.couru = 0; this.soin = 0; this.soinOu = null; this.verifie = new Map(); this.sonS?.stop?.(.1); this.sonS = null; }
  monte() {
    const F = this.F, vus = new Set(); for (const n in F.B.portes) { const p = F.B.portes[n], id = p.ouv.id, c = { obj: p.g, c: [p.l * .55, 1.02, 0], h: [p.l * .42, .5, .06], b: p.autre ? [p.b, p.autre.b] : p.b, titre: () => F.NOMS_PORTES[id] || 'La porte', actif: () => !p.casse && !this.muettes.get(id)?.(), actions: () => this.actions(p, id) }; F.inter.ajoute(c); if (!vus.has(id)) { vus.add(id); this.cibles.set(id, []); } this.cibles.get(id).push(c); }
    { const q = F.D.lavabo?.p || new V(...LAVABO), a = new THREE.Object3D(); a.position.copy(q); F.scene.add(a); a.updateMatrixWorld(true); this.lavabo = a.position; const b = [...F.espace.boites].filter(b => b.corps !== undefined && !['mur', 'vitre', 'porte', 'sol'].includes(b.son) && Math.hypot(b.c[0] - q.x, b.c[2] - q.z) < .7);
      F.inter.ajoute({ obj: a, c: [0, 0, 0], h: [.30, .22, .28], b, portee: 2, marge: .06, titre: () => F.e.vie.blesse ? 'Le lavabo' : null, actif: () => !F.porter.qui && !F.porter.main, actions: () => [{ l: 'Soigner la blessure', maintien: F.V.soin, debut: () => this.soinDebut('lavabo'), pendant: k => this.soinPendant(k), lache: () => this.soinLache(), fait: () => this.soinFait(false) }] }); }
    F.ecoute('perdu', () => this.claquees.clear()); F.ecoute('repere', () => this.montrePlusTard = F.t + 1.2); F.ecoute('blesse', () => { this.F.e.vie.bande = false; this.seaider = F.t + 5; });
  }
  regle() { } prend() { } libere() { this.sonS?.stop?.(); }
  applique() { this.zero(); this.montrePlusTard = this.seaider = 0; }
  cede(id, f) { this.muettes.set(id, f); }
  montre(cle) { const F = this.F, t = F.TEXTES.GESTES[cle]; if (!t || F.mourant || F.fini || !F.uni.fois('geste-' + cle)) return false; F.journal('geste montré', { cle }); F.annonce(t, 4.5); return true; }
  get occupe() { const F = this.F, i = F.inter.tient; return this.soin > 0 ? 'soin' : F.cachettes.po ? 'poignee' : F.cachettes.retient ? 'souffle' : F.porter.t > 0 ? 'poser' : F.objets.vise ? 'viser' : i ? i.a.l : null; }

  // ── ce que l'on peut faire d'une porte
  chaise(p, id) { const c = this.F.D.chaise(id); return c && !c.cassee && c.prise !== true && (!c.p || p.cote(c.p) === p.cote(this.F.joueur.p)) ? c : null; }
  actions(p, id) {
    const F = this.F, m = () => p.milieu().setY(1.1); if (p.calee) return [{ l: 'Retirer la chaise', maintien: F.V.tient.poser, debut: () => { F.bras.pose('GD', 'cale'); F.son('chaise_racle', m(), { v: .5 }); }, lache: () => F.bras.pose('GD', null), fait: () => { F.bras.pose('GD', null); this.decale(p, id); } }];
    if (p.bloquee) return [{ l: 'Pousser', fait: () => { for (const q of [p, p.autre]) q?.remue(.5); F.bras.geste('loquet', { p: m() }); F.son('poignee_resiste', m(), { v: .8 }); F.bruit(m(), F.V.bruit.poignee, 'une poignée'); F.secousse(F.joueur.p, .12); if (!this.verifie.has(id)) { this.verifie.set(id, 1); F.annonce('Fermée à clé.', 2); } F.dit('pousse', { id }); } }];
    if (p.ouverte || p.autre?.ouverte) return [{ l: F.ent.tenu('courir') ? 'Claquer' : 'Fermer', fait: () => { if (F.ent.tenu('courir')) this.claque(p, id); else { F.bras.geste('ferme', { p: m() }); F.fermePorte(id, false, 'joueur'); } } }];
    const ouvre = () => { F.bras.geste('pousse', { p: m() }); F.ouvrePorte(id, 'joueur', F.ent.tenu('courir') ? 4.6 : 2.6); }, c = this.chaise(p, id); if (!c) return [{ l: 'Ouvrir', fait: ouvre }];
    // la même touche : un appui ouvre, la tenir cale. Le second libellé n'est là que pour l'écran.
    return [{ l: 'Caler avec la chaise', maintien: F.V.tient.caler, debut: () => { this.t0 = F.t; F.bras.pose('GD', 'cale'); F.son('chaise_racle', m(), { v: .7 }); }, pendant: k => { F.bras.pose('GD', k > .55 ? 'calefort' : 'cale'); F.secousse(F.joueur.p, .10); }, lache: () => { F.bras.pose('GD', null); if (!F.ent.tenu('agir') && F.t - this.t0 < .32) ouvre(); }, fait: () => { F.bras.pose('GD', null); this.cale(p, id, c); } }, { l: 'Ouvrir', fait: ouvre }];
  }
  cale(p, id, c) { const F = this.F, q = p.milieu().setY(.9); c.prise = true; for (const x of [p, p.autre]) if (x) { x.calee = c; x.remue(.4); } F.bras.geste('pousse', { p: q }); F.son('porte_coup', q, { v: .55 }); F.bruit(q, F.V.bruit.caler, 'une chaise contre une porte'); F.secousse(F.joueur.p, .35); F.dit('cale', { id }); }
  decale(p, id) { const F = this.F, c = p.calee; if (c && typeof c === 'object') c.prise = false; for (const x of [p, p.autre]) if (x) x.calee = null; F.son('chaise_racle', p.milieu().setY(.4), { v: .8 }); F.bruit(p.milieu(), F.V.bruit.poignee, 'une chaise'); F.dit('decale', { id }); }
  // claquer : la porte est fermée en 0,2 s et l'image encaisse. La même porte, deux fois dans la même poursuite, sort de ses gonds.
  claque(p, id) {
    const F = this.F, fois = (this.claquees.get(id) || 0) + 1, q = p.milieu().setY(1.2); if (!F.fermePorte(id, true, 'joueur')) return false; if (F.alice.enChasse) this.claquees.set(id, fois); this.seuil = null; const dos = this.dos(q); F.bras.geste(F.porter.qui || dos && F.objets.main === 'D' ? 'claqueG' : 'claque', dos ? {} : { p: q }); F.journal('bras claque', { id }); F.secousse(F.joueur.p, .55); F.peur.coup?.(.35); F.uni.fois('geste-claquer');
    F.dit('claque', { id, fois }); if (fois > 1) F.fils.lance((function* () { let t = 0; yield dt => p.fermee || (t += dt) > .8; if (!p.casse) { F.D.casse(id, { x: -p.vers.x, z: -p.vers.z }); F.bruit(q, F.V.bruit.claque, 'une porte arrachée'); } })(), 'casse-' + id); return true;
  }
  dos(q) { const F = this.F, c = F.cam.position, a = F.joueur.lacet; return (q.x - c.x) * -Math.sin(a) + (q.z - c.z) * -Math.cos(a) < 0; }
  // on vient de passer un seuil ? { id, p, t }
  passages() {
    const F = this.F, P = F.joueur.p; for (const [id, p] of F.D.portes) { if (p.casse) { this.cotes.delete(id); continue; } const w = p.autre ? p.l * 2 : p.l, c = Math.cos(p.dir), s = -Math.sin(p.dir), dx = P.x - p.x, dz = P.z - p.z, u = dx * c + dz * s, d = Math.abs(dx * p.vers.x + dz * p.vers.z); if (d > 1.7 || u < -.25 || u > w + .25) { this.cotes.delete(id); continue; }
      const k = p.cote(P), a = this.cotes.get(id); if (a !== undefined && a !== k) { this.seuil = { id, p, t: F.t }; F.journal('seuil', { id }); if (F.alice.enChasse) this.montre('claquer'); } this.cotes.set(id, k); }
  }
  maj(dt) {
    const F = this.F, E = F.ent, J = F.joueur; if (F.mourant || F.fini) { this.soinLache(); return; } if (!J.cache && !F.vue) this.passages(); if (J.allure === 'course' && J.vit > 2.3) this.couru = F.t;
    // claquer sans viser : dans les 0,7 s après le seuil, en courant, sauf si autre chose est sous le regard
    const s = this.seuil; if (s && F.t - s.t > F.V.claque.delai) this.seuil = null; else if (s && F.libre && E.presse('agir') && F.t - this.couru < .35 && !F.inter.tient && !F.porter.qui && (s.p.cible > 0 || s.p.a > .1) && !s.p.casse) { const v = F.inter.vise; if (!v || this.cibles.get(s.id)?.includes(v)) { E.mange('agir'); this.claque(s.p, s.id); } }
    if (!F.nuit) { /* rien à expliquer pendant la fête */ } else if (F.t > (this.tCale || 0)) { this.tCale = F.t + .5; const v = F.inter.vise; if (v && F.libre) for (const [id, L] of this.cibles) if (L.includes(v)) { const p = F.D.portes.get(id); if (p.fermee && !p.bloquee && this.chaise(p, id)) this.montre('caler'); } if (this.seaider && F.t > this.seaider && F.e.vie.blesse && F.e.vie.bandages > 0 && !F.alice.enChasse) { this.seaider = 0; F.annonce('Maintiens {objet} : bander ta blessure.', 5); } }
    // se bander : G tenu trois secondes, les mains vides
    if (this.soinOu === 'poche' || !this.soinOu && E.tenu('objet')) this.poche(dt);
  }
  poche(dt) {
    const F = this.F, v = F.e.vie; if (!this.soinOu && F.inter.vise?.actions().some(a => a.t === 'objet')) return; const ok = F.ent.tenu('objet') && F.libre && !F.porter.qui && !F.porter.main && !F.porter.t && F.t > (F.porter.tLache || 0) + .3 && v.blesse > 0 && !F.inter.tient; if (!ok) { if (this.soinOu) this.soinLache(); return; } if (v.bandages <= 0) { if (F.ent.presse('objet')) { F.ent.mange('objet'); F.annonce('Plus de bandage. Il reste le lavabo de l’infirmerie.', 3); } return; }
    if (!this.soinOu) { this.soinDebut('poche'); F.limite = F.V.enSoignant; } this.soin = lim(this.soin + dt / F.V.soin); this.soinPendant(this.soin); if (this.soin >= 1) this.soinFait(true);
  }
  soinDebut(ou) { const F = this.F; this.soinOu = ou; this.soin = .001; F.bras.pose('G', 'bande'); F.bras.pose('D', 'enroule', { tourne: 1 }); this.sonS = F.son(ou === 'lavabo' ? 'robinet' : 'film_papier', ou === 'lavabo' ? this.lavabo : F.joueur.p, { v: .5, boucle: ou === 'lavabo' }); F.son('tissu_frotte', { v: .5 }); this.tTissu = 0; }
  soinPendant(k) { const F = this.F; this.soin = Math.max(.001, k); F.bras.soin(Math.max(.02, k)); if (Math.floor(k * 5) !== this.tTissu) { this.tTissu = Math.floor(k * 5); F.son('tissu_frotte', { v: .35, r: 1.1 + k * .2 }); } }
  soinLache() { if (!this.soinOu) return; const F = this.F; if (this.soinOu === 'poche' && !F.porter.qui && !F.porter.main) F.limite = null; this.soinOu = null; this.soin = 0; F.bras.pose('GD', null); F.bras.soin(0); this.sonS?.stop?.(.15); this.sonS = null; }
  soinFait(poche) { const F = this.F, v = F.e.vie; if (poche) v.bandages--; v.bande = true; F.ent.mange('objet'); this.soinLache(); F.soigne(1); F.son('souffle_relache', { v: .5 }); F.journal('bandé', { reste: v.bandages, poche }); if (poche) this.main_ = F.t; }
  // l'anneau de progression quand le geste n'a pas de cible sous le regard : index.js l'affiche
  jauge() { const F = this.F, o = (this.jo ||= { bas: true, titre: () => this.jt, actions: () => this.ja }); if (this.soinOu === 'poche') { this.jt = 'Bander la blessure'; this.ja = [{ t: 'objet', l: 'Maintenir' }]; return { c: o, k: this.soin }; } const p = F.cachettes.po; if (p) { this.jt = p.pris ? 'Tiens bon' : 'La poignée bouge'; this.ja = p.pris ? [] : [{ l: 'Maintenir la poignée' }]; return { c: o, k: p.pris ? lim(p.k) : 0 }; } return null; }
}
