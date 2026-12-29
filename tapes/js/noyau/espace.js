// Espace physique d'une scène : obstacles, sols, lignes de vue, pièces et chemins. Aucune connaissance de l'histoire.
// Un obstacle est une boîte tournée autour de Y : { c:[x,y,z], h:[demi-tailles], r, corps, vue, son }.
import * as THREE from 'three';
const V = THREE.Vector3, D = new V();

export class Espace {
  constructor(o = {}) { this.boites = new Set(); this.sols = []; this.pieces = []; this.passages = []; this.surf = o.surface || (() => 'herbe'); this.bas = o.bas ?? 0; }
  boite(o) { const b = { r: 0, corps: true, vue: true, actif: true, ...o }; b.co = Math.cos(b.r); b.si = Math.sin(b.r); this.boites.add(b); return b; }
  tourne(b, r) { b.r = r; b.co = Math.cos(r); b.si = Math.sin(r); }
  retire(b) { this.boites.delete(b); }
  // ── sols : rectangles [x0, z0, x1, z1, hauteur, matière], le dernier posé gagne à hauteur égale
  hauteur(x, z, y = 9) { let h = this.bas; for (const s of this.sols) if (x > s[0] && x < s[2] && z > s[1] && z < s[3] && s[4] > h && s[4] < y + .45) h = s[4]; return h; }
  matiere(x, z) { let m = null, h = -9; for (const s of this.sols) if (x > s[0] && x < s[2] && z > s[1] && z < s[3] && s[4] >= h) { h = s[4]; m = s[5]; } return m || this.surf(x, z); }
  piece(x, z) { for (const p of this.pieces) if (x > p.x0 && x < p.x1 && z > p.z0 && z < p.z1) return p.nom; return 'dehors'; }
  // ── rayons
  coupe(b, o, d, max) {
    const x = o.x - b.c[0], z = o.z - b.c[2], ox = x * b.co - z * b.si, oz = x * b.si + z * b.co, oy = o.y - b.c[1], dx = d.x * b.co - d.z * b.si, dz = d.x * b.si + d.z * b.co; let t0 = 0, t1 = max;
    for (const [p, v, h] of [[ox, dx, b.h[0]], [oy, d.y, b.h[1]], [oz, dz, b.h[2]]]) { if (Math.abs(v) < 1e-8) { if (Math.abs(p) > h) return -1; continue; } let a = (-h - p) / v, c = (h - p) / v; if (a > c) [a, c] = [c, a]; if (a > t0) t0 = a; if (c < t1) t1 = c; if (t0 > t1) return -1; } return t0;
  }
  rayon(o, d, max = 50, cle = 'vue', saute = null) { let r = null, m = max; for (const b of this.boites) { if (!b.actif || !b[cle] || b === saute || saute?.includes?.(b)) continue; const t = this.coupe(b, o, d, m); if (t >= 0 && t < m) { m = t; r = b; } } return r && { d: m, b: r }; }
  // vrai si rien d'opaque entre p et q (une vitre laisse voir, un volet fermé non)
  voit(p, q, saute) { D.copy(q).sub(p); const l = D.length(); if (l < .02) return true; D.multiplyScalar(1 / l); return !this.rayon(p, D, l - .02, 'vue', saute); }
  // vrai si rien n'arrête un corps entre p et q (sert aux contacts et aux interactions)
  touche(p, q, saute) { D.copy(q).sub(p); const l = D.length(); if (l < .02) return true; D.multiplyScalar(1 / l); return !this.rayon(p, D, l - .02, 'corps', saute); }
  // ── déplacement d'un corps debout : glisse le long des obstacles, suit les sols
  bouge(e, dt, moi = null) {
    const n = Math.max(1, Math.ceil(Math.hypot(e.v.x, e.v.z) * dt / (e.r * .4))); e.bute = null;
    for (let s = 0; s < n; s++) { e.p.x += e.v.x * dt / n; e.p.z += e.v.z * dt / n; for (let k = 0; k < 3; k++) if (!this.degage(e, moi)) break; }
    const h = this.hauteur(e.p.x, e.p.z, e.p.y), dy = h - e.p.y; e.p.y += Math.abs(dy) < .003 ? dy : dy * Math.min(1, dt * (dy > 0 ? 12 : 9)); e.sol = this.matiere(e.p.x, e.p.z);
  }
  degage(e, moi) {
    let bouge = false; for (const b of this.boites) { if (!b.actif || !b.corps || b === moi || e.passe?.(b)) continue; if (e.p.y + (e.H || 1.6) < b.c[1] - b.h[1] || e.p.y + .22 > b.c[1] + b.h[1]) continue;
      const x = e.p.x - b.c[0], z = e.p.z - b.c[2], lx = x * b.co - z * b.si, lz = x * b.si + z * b.co, cx = Math.max(-b.h[0], Math.min(b.h[0], lx)), cz = Math.max(-b.h[2], Math.min(b.h[2], lz)); let dx = lx - cx, dz = lz - cz; const l = Math.hypot(dx, dz); if (l >= e.r) continue;
      if (l < 1e-5) { const ex = b.h[0] - Math.abs(lx), ez = b.h[2] - Math.abs(lz); if (ex < ez) { dx = (Math.sign(lx) || 1) * (ex + e.r); dz = 0; } else { dz = (Math.sign(lz) || 1) * (ez + e.r); dx = 0; } } else { const k = (e.r - l) / l; dx *= k; dz *= k; }
      e.p.x += dx * b.co + dz * b.si; e.p.z += -dx * b.si + dz * b.co; bouge = true; e.bute = b; } return bouge;
  }
  // ── chemins : une grille pour le dedans et une pour le dehors, reliées seulement par des passages (portes, fenêtres)
  // passages : { nom, r:[x0, z0, x1, z1], ouvert:() => bool }
  grille(x0, z0, x1, z1, pas = .18, rayon = .27) {
    const nx = Math.ceil((x1 - x0) / pas), nz = Math.ceil((z1 - z0) / pas), G = this.G = { x0, z0, pas, nx, nz, libre: new Uint8Array(nx * nz), pass: new Uint8Array(nx * nz), bat: new Uint8Array(nx * nz), cout: new Float32Array(nx * nz), vu: new Int32Array(nx * nz), pere: new Int32Array(nx * nz), gen: 0 }; this.rayonN = rayon; this.refait();
  }
  refait() {
    const G = this.G; if (!G) return; const e = { r: this.rayonN, H: 1.6 }; for (let i = 0; i < G.nx; i++) for (let k = 0; k < G.nz; k++) { const x = G.x0 + (i + .5) * G.pas, z = G.z0 + (k + .5) * G.pas, y = this.hauteur(x, z); let ok = 1; for (const b of this.boites) { if (!b.actif || !b.corps || b.mobile || b.porte) continue; if (y + e.H < b.c[1] - b.h[1] || y + .22 > b.c[1] + b.h[1]) continue; const X = x - b.c[0], Z = z - b.c[2], lx = X * b.co - Z * b.si, lz = X * b.si + Z * b.co, dx = Math.max(0, Math.abs(lx) - b.h[0]), dz = Math.max(0, Math.abs(lz) - b.h[2]); if (dx * dx + dz * dz < e.r * e.r) { ok = 0; break; } } const n = i * G.nz + k; G.libre[n] = ok; G.pass[n] = 0; G.bat[n] = 0; this.passages.forEach((p, j) => { const d = p.porte; if (d) { const r = d.dir + d.max * d.sens, l = d.l / 2, X = x - d.x - Math.cos(r) * l, Z = z - d.z + Math.sin(r) * l, lx = X * Math.cos(r) - Z * Math.sin(r), lz = X * Math.sin(r) + Z * Math.cos(r); if (Math.hypot(Math.max(0, Math.abs(lx) - l), lz) < .18) G.bat[n] = j + 1; } if (x > p.r[0] && x < p.r[2] && z > p.r[1] && z < p.r[3]) { G.pass[n] = j + 1; } }); }
  }
  case(x, z, large = 12) { const G = this.G, i = Math.floor((x - G.x0) / G.pas), k = Math.floor((z - G.z0) / G.pas); let m = -1, s = 1e9; for (let R = 0; R <= large && m < 0; R++) for (let a = -R; a <= R; a++) for (let b = -R; b <= R; b++) { if (Math.max(Math.abs(a), Math.abs(b)) !== R) continue; const I = i + a, K = k + b; if (I < 0 || K < 0 || I >= G.nx || K >= G.nz || !G.libre[I * G.nz + K]) continue; const d = a * a + b * b; if (d < s) { s = d; m = I * G.nz + K; } } return m; }
  // points de p à q ; passe(passage) dit s'il est franchissable et coûte combien (0 = fermé)
  chemin(p, q, passe = a => a.ouvert() ? 1 : 0) {
    const G = this.G, a = this.case(p.x, p.z), b = this.case(q.x, q.z); if (a < 0 || b < 0) return null; const n = G.nz, bx = b / n | 0, bz = b % n, g = ++G.gen, H = i => { const x = Math.abs((i / n | 0) - bx), z = Math.abs(i % n - bz); return Math.max(x, z) + .414 * Math.min(x, z); }, co = [0, ...this.passages.map(passe)], ob = [0, ...this.passages.map(p => p.porte?.grande ? 1 : 0)], T = [];
    const met = (i, f) => { T.push([f, i]); let k = T.length - 1; while (k) { const u = (k - 1) >> 1; if (T[u][0] <= T[k][0]) break; [T[u], T[k]] = [T[k], T[u]]; k = u; } }, ote = () => { const r = T[0], e = T.pop(); if (T.length) { T[0] = e; let k = 0; for (; ;) { let l = 2 * k + 1; if (l >= T.length) break; if (l + 1 < T.length && T[l + 1][0] < T[l][0]) l++; if (T[l][0] >= T[k][0]) break; [T[l], T[k]] = [T[k], T[l]]; k = l; } } return r[1]; };
    G.cout[a] = 0; G.vu[a] = g; G.pere[a] = -1; met(a, H(a)); let ok = false; while (T.length) { const i = ote(); if (i === b) { ok = true; break; } const x = i / n | 0, z = i % n; for (let u = -1; u <= 1; u++) for (let v = -1; v <= 1; v++) { if (!u && !v) continue; const X = x + u, Z = z + v; if (X < 0 || Z < 0 || X >= G.nx || Z >= n) continue; const j = X * n + Z; if (!G.libre[j] || (ob[G.bat[j]] && j !== b)) continue; const pa = G.pass[j]; if (pa && !co[pa] && j !== b) continue; if (u && v && (!G.libre[x * n + Z] || !G.libre[X * n + z])) continue; const c = G.cout[i] + (u && v ? 1.414 : 1) * (pa ? co[pa] : 1); if (G.vu[j] !== g || c < G.cout[j] - 1e-4) { G.vu[j] = g; G.cout[j] = c; G.pere[j] = i; met(j, c + H(j)); } } }
    if (!ok) return null; const L = []; for (let i = b; i >= 0; i = G.pere[i]) L.push(i); L.reverse(); const P = L.map(i => new V(G.x0 + ((i / n | 0) + .5) * G.pas, 0, G.z0 + (i % n + .5) * G.pas)), R = [P[0]]; let i = 0; while (i < P.length - 1) { let j = Math.min(P.length - 1, i + 40); while (j > i + 1 && !this.droit(P[i], P[j], co, ob)) j--; R.push(P[j]); i = j; } R.shift(); if (!R.length) R.push(P[0]); if (G.libre[b] && Math.hypot(q.x - P[P.length - 1].x, q.z - P[P.length - 1].z) < G.pas * 1.5) R[R.length - 1] = new V(q.x, 0, q.z); R.long = G.cout[b] * G.pas; return R;
  }
  // le même chemin, en contournant un corps immobile en o
  contourne(p, q, passe, o, r = .62) { const G = this.G, S = []; for (let i = 0; i < G.nx; i++) { const x = G.x0 + (i + .5) * G.pas; if (Math.abs(x - o.x) > r) continue; for (let k = 0; k < G.nz; k++) { const z = G.z0 + (k + .5) * G.pas, n = i * G.nz + k; if (G.libre[n] && Math.hypot(x - o.x, z - o.z) < r) { S.push(n); G.libre[n] = 0; } } } const C = this.chemin(p, q, passe); for (const n of S) G.libre[n] = 1; return C; }
  droit(a, b, co, ob) { const G = this.G, l = Math.hypot(b.x - a.x, b.z - a.z), n = Math.ceil(l / (G.pas * .5)); for (let i = 1; i < n; i++) { const x = Math.floor((a.x + (b.x - a.x) * i / n - G.x0) / G.pas), z = Math.floor((a.z + (b.z - a.z) * i / n - G.z0) / G.pas), k = x * G.nz + z; if (ob[G.bat[k]]) return false; if (!G.libre[k] || G.pass[k]) { if (!G.libre[k] || !co[G.pass[k]] || l > 1.2) return false; } } return true; }
}
