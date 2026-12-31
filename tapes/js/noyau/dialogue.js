// Dialogues : une seule réplique à la fois, une seule conversation à la fois. Les voix sont des onomatopées (babil.js), le sous-titre s'écrit au même rythme.
/* Table : { ID : { v : gabarit de voix, q : qui parle, a : nom tant qu'on ne l'a pas reconnu, t : texte, canal, carnet : à garder dans le carnet, si : condition en clair } }
   canal : 'direct' | 'vitre' | 'combine' (dans l'oreille, privé) | 'hp' (haut-parleur ou répondeur, vient du poste) | 'moi' (le joueur)

   lance(nom, function* () { … }, { prio, fin }) démarre une conversation ; une plus importante remplace une moins importante, jamais l'inverse.
   Dans une conversation : const r = yield* D.dis('F10', { p, tant }) → { fini, ouie } ; ouie = part de la réplique que le joueur a vraiment pu entendre.
   Une réplique interrompue repart à son début si on la redemande. */
import { chronologie, VOIX } from './babil.js';
import { bip } from './parleurs.js';
const lim = (x, a, b) => x < a ? a : x > b ? b : x;
export class Dialogue {
  // F : { fils, sons, hud } ; nomme(replique) : nom à afficher ; surDite(id, ligne) : appelé quand une réplique est allée au bout
  constructor(F, table, o = {}) { Object.assign(this, { F, T: table, ligne: null, conv: null, n: 0, journal: [], total: 0, doubles: 0 }, o); }
  get occupe() { return !!this.conv || !!this.ligne; }
  lance(nom, g, { prio = 1, fin } = {}) {
    if (this.conv) { if (this.conv.prio >= prio) return false; this.arrete(); } const c = { nom, prio, fin, id: ++this.n }; this.F.fils.lance(this.suit(c, g), 'dialogue'); return true;
  }
  *suit(c, g) { this.conv = c; let ok = false; try { yield* g(); ok = true; } finally { if (this.conv === c) this.conv = null; if (this.ligne?.c === c) this.ote(); if (this.choisit === c) { this.choisit = null; this.F.hud.choix(null); } c.fin?.(ok); } }
  // coupe la conversation en cours (ou seulement celle qui porte ce nom)
  arrete(nom) { const c = this.conv; if (!c || nom && c.nom !== nom) return false; if (c.seul) { this.conv = null; this.ote(); } else { this.F.fils.stop('dialogue'); if (this.conv === c) this.conv = null; this.ote(); } return true; }
  // une réplique isolée, dite depuis un autre script : attend son tour, et se tait si quelqu'un d'autre tient la conversation
  *seul(id, o = {}) { let t = 0; yield dt => (t += dt, !this.occupe || t > (o.attente ?? 3)); if (this.occupe) return { fini: false, ouie: 0 }; const c = this.conv = { nom: id, prio: o.prio ?? 0, seul: true, id: ++this.n }; try { return yield* this.dis(id, o); } finally { if (this.conv === c) this.conv = null; } }
  ote() { this.ligne?.h?.stop(.04); this.ligne = null; this.F.hud.parole(null); }
  // le joueur peut-il entendre ce qui part de p ?
  portee(p, portee = 16) { if (!p) return 1; const t = this.F.sons.trajet(p); return Math.sqrt(t.g) * lim(1 - t.d / portee, 0, 1) * 1.6; }
  // o : { p : bouche (vecteur suivi), tel : filtre, v : volume, portee, tant : () => condition pour continuer, vite, canal }
  *dis(id, o = {}) {
    const r = this.T[id]; if (!r) { console.warn('réplique inconnue', id); return { fini: false, ouie: 0 }; } yield () => !this.ligne; if (o.tant && !o.tant()) return { fini: false, ouie: 0 };
    const canal = o.canal || r.canal || 'direct', tel = o.tel ?? (canal === 'combine' || canal === 'hp'), moi = r.v === (this.moi?.v || 'noa') && canal !== 'hp', P = chronologie(r.t, r.v, { vite: o.vite }), l = this.ligne = { id, c: this.conv, t: 0, i: 0, n: 0, ok: 0, tot: 0, coupee: false }, fin = Math.max(P.duree + .55, 1.05 + r.t.length / 21), dit = o.v ?? (moi ? .55 : 1); this.total++; let k = 1, te = 0;
    try { yield dt => { if (this.ligne !== l) { l.coupee = true; return true; } l.t += dt; if ((te -= dt) <= 0) { te = .1; k = this.portee(o.p, o.portee); if (l.t < P.duree) { l.tot++; if (k > .06) l.ok++; } }
        if (o.tant && !o.tant()) { l.coupee = true; return true; } let i = l.i; while (i < P.bips.length && P.bips[i].t <= l.t) i++; if (i > l.i) { const b = P.bips[i - 1]; if (!tel && !moi) bip(r.v, o.p, b.k, b.v); l.h = this.F.sons.joue(`babil_${r.v}_${b.k}`, { p: o.p, v: b.v * .5 * dit, r: b.r, clef: true, bus: 'voix', tel, portee: o.portee || 16 }); l.i = i; }
        while (l.n < r.t.length && P.lettres[l.n] <= l.t) l.n++; if (l.t > P.duree) l.n = r.t.length; this.F.hud.parole(k > .06 ? { qui: moi ? this.moi?.q || 'Noa' : this.nomme ? this.nomme(r, id) : r.q, t: r.t, n: l.n, moi } : null); return l.t >= fin; };
    } finally { if (this.ligne === l) this.ote(); }
    const ouie = l.tot ? l.ok / l.tot : 0; if (!l.coupee) { if (r.carnet && ouie > .6 && !this.journal.some(x => x.id === id)) this.journal.push({ id, q: r.q, t: r.t }); this.surDite?.(id, { ouie, canal, p: o.p }); yield o.apres ?? .22; } return { fini: !l.coupee, ouie };
  }
  // phrases proposées au joueur, sans rien bloquer. Rend l'indice choisi, -1 après « duree » secondes de silence, -2 si « tant » devient faux
  *choix(L, { duree = 12, tant } = {}) { const H = this.F.hud, c = this.conv; let r = null, t = 0; this.choisit = c; H.choix(L.map((x, i) => ({ l: x.l || x, fait: () => { r = i; } }))); yield dt => { t += dt; if (r !== null) return true; if (tant && !tant()) { r = -2; return true; } if (t > duree) { r = -1; return true; } return false; }; this.choisit = null; H.choix(null); return r; }
}
export { VOIX };
