// Trajet d'un bruit entre deux points, de pièce en pièce. Sert à la fois au son entendu par le joueur et à l'ouïe des personnages.
/* zones : { nom : { t : taille, dur : 0…1 } } ; passages : [{ a, b, x, z, y?, passe : () => ({ g : gain, lp : coupure }) }]
   Les hauteurs comptent : un bruit de l'étage passe par l'escalier, ou étouffé à travers le plancher. */
export class Acoustique {
  constructor(espace, o) { this.espace = espace; this.zones = o.zones; this.passages = o.passages; this.murExt = o.murExt || { g: .16, lp: 420 }; this.murInt = o.murInt || { g: .24, lp: 620 }; this.plancher = o.plancher || { g: .22, lp: 340 }; }
  zone(x, z, y = 1) { return this.espace.piece(x, z, y - .3); }
  // rend { g : gain, lp : coupure des aigus, d : distance parcourue, p : point d'où le bruit semble venir }
  trajet(p, zp, o, zo, ecoute = 0) {
    const S = zp || this.zone(p.x, p.z, p.y), L = zo || this.zone(o.x, o.z, o.y), droit = Math.hypot(p.x - o.x, (p.y ?? 1) - (o.y ?? 1), p.z - o.z); if (S === L) return { g: 1, lp: 16000, d: droit, p };
    const F = (g, d) => g / (1 + d * .22), vu = {}, file = [{ z: L, x: o.x, zz: o.z, y: o.y ?? 1, d: 0, g: 1, lp: 16000, pr: null }]; let r = null, tours = 0;
    while (file.length && tours++ < 400) {
      let k = 0; for (let i = 1; i < file.length; i++) if (F(file[i].g, file[i].d) > F(file[k].g, file[k].d)) k = i; const n = file.splice(k, 1)[0]; if (n.z === S) { const d = n.d + Math.hypot(p.x - n.x, (p.y ?? 1) - n.y, p.z - n.zz); if (!r || F(n.g, d) > F(r.g, r.d)) r = { g: n.g, lp: n.lp, d, p: n.pr }; continue; } if (vu[n.z] >= F(n.g, n.d) || n.d > 45) continue; vu[n.z] = F(n.g, n.d);
      for (const q of this.passages) { const v = q.a === n.z ? q.b : q.b === n.z ? q.a : null; if (!v || q === n.q) continue; const t = q.passe(); if (n.g * t.g < .015) continue; const y = q.y ?? 1; file.push({ z: v, x: q.x, zz: q.z, y, d: n.d + Math.hypot(q.x - n.x, y - n.y, q.z - n.zz), g: n.g * t.g, lp: Math.min(n.lp, t.lp), pr: n.pr || q, q }); }
    }
    const m = S === 'dehors' || L === 'dehors' ? this.murExt : Math.abs((p.y ?? 1) - (o.y ?? 1)) > 2 ? this.plancher : this.murInt; if (!r || F(m.g, droit) > F(r.g, r.d)) r = { g: m.g, lp: m.lp, d: droit, p }; if (ecoute > 0) { r.g = Math.min(1, r.g * (1 + 1.8 * ecoute)); r.lp = Math.min(16000, r.lp * (1 + 1.4 * ecoute)); } return r;
  }
  // un bruit de rayon R fait en p est-il entendu en o ? Les cloisons réduisent le rayon.
  entendu(p, R, o) { const t = this.trajet(p, null, o, null); return t.d < R * (.35 + .65 * t.g) ? t : null; }
}
