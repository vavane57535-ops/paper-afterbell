// Petits scripts qui avancent avec le temps du jeu (donc arrêtés en pause).
// Dans une fonction* : yield 2 attend deux secondes, yield () => condition attend qu'elle soit vraie, yield* enchaîne.
export class Fils {
  constructor() { this.L = new Map(); this.n = 0; }
  lance(g, nom = 'f' + this.n++) { this.stop(nom); const f = { g: typeof g === 'function' ? g() : g, att: 0, cond: null }; this.L.set(nom, f); this.avance(nom, f, 0); return nom; }
  actif(nom) { return this.L.has(nom); } stop(nom) { const f = this.L.get(nom); if (f) { this.L.delete(nom); f.mort = true; if (!f.cours) f.g.return?.(); } } vide() { for (const n of [...this.L.keys()]) this.stop(n); }
  avance(nom, f, dt) { if (f.cours) return; if (f.att > 0 && (f.att -= dt) > 0) return; if (f.cond) { const ok = f.cond(dt); if (f.mort || !ok) return; f.cond = null; } for (let k = 0; k < 50; k++) { f.cours = true; let r; try { r = f.g.next(); } finally { f.cours = false; } if (f.mort) { if (!r?.done) f.g.return?.(); return; } if (r.done) { if (this.L.get(nom) === f) this.L.delete(nom); return; } if (typeof r.value === 'number') { f.att += r.value; if (f.att > 0) return; } else if (typeof r.value === 'function') { f.cond = r.value; return; } else return; } }
  maj(dt) { for (const [n, f] of [...this.L]) if (!f.mort) this.avance(n, f, dt); }
}
// événements à déclenchement unique
export class Uniques { constructor(d = []) { this.s = new Set(d); } fois(n) { if (this.s.has(n)) return false; this.s.add(n); return true; } a(n) { return this.s.has(n); } liste() { return [...this.s]; } }
