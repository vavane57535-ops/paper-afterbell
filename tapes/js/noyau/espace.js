// Espace physique d'une scène : obstacles, sols, lignes de vue, pièces et chemins. Aucune connaissance de l'histoire.
// Un obstacle est une boîte tournée autour de Y : { c:[x,y,z], h:[demi-tailles], r, corps, vue, son }.
import * as THREE from 'three';
const V = THREE.Vector3, D = new V();

export class Espace {
  constructor(o = {}) { this.boites = new Set(); this.sols = []; this.pieces = []; this.passages = []; this.trous = []; this.surf = o.surface || (() => 'herbe'); this.bas = o.bas ?? 0; }
  boite(o) { const b = { r: 0, corps: true, vue: true, actif: true, ...o }; b.co = Math.cos(b.r); b.si = Math.sin(b.r); this.boites.add(b); return b; }
  tourne(b, r) { b.r = r; b.co = Math.cos(r); b.si = Math.sin(r); }
  retire(b) { this.boites.delete(b); }
  // ── sols : rectangles [x0, z0, x1, z1, hauteur, matière], le plus haut sous les pieds gagne ; y = hauteur des pieds (absente : le sol le plus haut)
  hauteur(x, z, y = 99) { let h = this.bas; for (const s of this.sols) if (x > s[0] && x < s[2] && z > s[1] && z < s[3] && s[4] > h && s[4] < y + .45 && !this.troue(s[4], x, z)) h = s[4]; return h; }
  matiere(x, z, y = 99) { let m = null, h = -9; for (const s of this.sols) if (x > s[0] && x < s[2] && z > s[1] && z < s[3] && s[4] >= h && s[4] < y + .45 && !this.troue(s[4], x, z)) { h = s[4]; m = s[5]; } return m || this.surf(x, z); }
  // trous percés dans un sol : { x, z, y : le sol percé, b : le plafond dessous, bas : le sol d'en dessous, r : rayon où l'on tombe, nav : rayon que les chemins évitent, a, c : bord et point de chute, monte, tombe : ce que coûte le passage, en cases }
  troue(y, x, z, r = 0) { for (const t of this.trous) if (t.y === y && (x - t.x) ** 2 + (z - t.z) ** 2 < (r < 0 ? t.nav : t.r) ** 2) return true; return false; }
  // vrai si la ligne p + D·k passe par un trou de ce sol, sur toute son épaisseur
  jour(y, p) { for (const t of this.trous) if (t.y === y && [t.y, t.b].every(h => { const k = (h - p.y) / D.y; return k <= 0 || k >= 1 || (p.x + D.x * k - t.x) ** 2 + (p.z + D.z * k - t.z) ** 2 < (t.r + .05) ** 2; })) return true; return false; }
  // pièces : { nom, x0, z0, x1, z1, y0, y1 } ; une même pièce peut être faite de plusieurs boîtes. y : hauteur d'un point (les pieds conviennent)
  piece(x, z, y) { for (const p of this.pieces) if (x > p.x0 && x < p.x1 && z > p.z0 && z < p.z1 && (y === undefined || p.y0 === undefined || (y > p.y0 - .3 && y < p.y1 - .3))) return p.nom; return 'dehors'; }
  // obstacles proches d'un point : les boîtes fixes sont rangées dans des cases d'un mètre
  range() { const C = this.cases = new Map(); for (const b of this.boites) if (!b.mobile) { const R = Math.hypot(b.h[0], b.h[2]) + .6; for (let i = Math.floor(b.c[0] - R); i <= b.c[0] + R; i++) for (let k = Math.floor(b.c[2] - R); k <= b.c[2] + R; k++) { const n = i * 4096 + k; let L = C.get(n); if (!L) C.set(n, L = []); L.push(b); } } this.mobiles = [...this.boites].filter(b => b.mobile); this.vu = this.boites.size; }
  *pres(x, z) { if (!this.cases || this.vu !== this.boites.size) this.range(); const L = this.cases.get(Math.floor(x) * 4096 + Math.floor(z)); if (L) yield* L; yield* this.mobiles; }
  // ── rayons
  coupe(b, o, d, max) {
    const x = o.x - b.c[0], z = o.z - b.c[2], ox = x * b.co - z * b.si, oz = x * b.si + z * b.co, oy = o.y - b.c[1], dx = d.x * b.co - d.z * b.si, dz = d.x * b.si + d.z * b.co; let t0 = 0, t1 = max;
    for (const [p, v, h] of [[ox, dx, b.h[0]], [oy, d.y, b.h[1]], [oz, dz, b.h[2]]]) { if (Math.abs(v) < 1e-8) { if (Math.abs(p) > h) return -1; continue; } let a = (-h - p) / v, c = (h - p) / v; if (a > c) [a, c] = [c, a]; if (a > t0) t0 = a; if (c < t1) t1 = c; if (t0 > t1) return -1; } return t0;
  }
  rayon(o, d, max = 50, cle = 'vue', saute = null) { let r = null, m = max; for (const b of this.boites) { if (!b.actif || !b[cle] || b === saute || saute?.includes?.(b)) continue; const t = this.coupe(b, o, d, m); if (t >= 0 && t < m) { m = t; r = b; } } return r && { d: m, b: r }; }
  // vrai si rien d'opaque entre p et q (une vitre laisse voir, un volet fermé non)
  voit(p, q, saute) { D.copy(q).sub(p); const l = D.length(); if (l < .02) return true; if (Math.abs(D.y) > .3) for (const s of this.sols) { const h = s[4]; if (h < 3 || (p.y - h) * (q.y - h) >= 0) continue; const k = (h - p.y) / D.y, x = p.x + D.x * k, z = p.z + D.z * k; if (x > s[0] && x < s[2] && z > s[1] && z < s[3] && !(this.trous.length && this.jour(h, p))) return false; } D.multiplyScalar(1 / l); return !this.rayon(p, D, l - .02, 'vue', saute); }
  // vrai si rien n'arrête un corps entre p et q (sert aux contacts et aux interactions)
  touche(p, q, saute) { D.copy(q).sub(p); const l = D.length(); if (l < .02) return true; D.multiplyScalar(1 / l); return !this.rayon(p, D, l - .02, 'corps', saute); }
  // ── déplacement d'un corps debout : glisse le long des obstacles, suit les sols
  bouge(e, dt, moi = null) {
    if (e.vol) return; const n = Math.max(1, Math.ceil(Math.hypot(e.v.x, e.v.z) * dt / (e.r * .4))); e.bute = null;
    for (let s = 0; s < n; s++) { e.p.x += e.v.x * dt / n; e.p.z += e.v.z * dt / n; for (let k = 0; k < 3; k++) if (!this.degage(e, moi)) break; }
    if (this.trous.length && this.chute(e, dt)) return; const h = this.hauteur(e.p.x, e.p.z, e.p.y), dy = h - e.p.y; e.p.y += Math.abs(dy) < .003 ? dy : dy * Math.min(1, dt * (dy > 0 ? 12 : 9)); e.sol = this.matiere(e.p.x, e.p.z, e.p.y);
  }
  // au-dessus d'un trou, on tombe pour de bon : le corps reste dans l'ouverture tant que la tête n'est pas passée. e.surChute(vitesse, hauteur) à l'arrivée.
  chute(e, dt) {
    const h = this.hauteur(e.p.x, e.p.z, e.p.y); if (!e.vy && e.p.y - h < .9) return false; e.y0 ??= e.p.y; e.vy = Math.max(-9, (e.vy || 0) - 9.8 * dt); e.p.y += e.vy * dt; for (const t of this.trous) if (e.p.y < t.y + .01 && e.p.y + (e.H || 1.6) + .1 > t.b) { if ((e.p.x - t.x) ** 2 + (e.p.z - t.z) ** 2 > (t.r + .3) ** 2) continue; const x = e.p.x - t.c.x, z = e.p.z - t.c.z, l = Math.hypot(x, z), m = Math.max(.05, t.r - e.r - Math.hypot(t.c.x - t.x, t.c.z - t.z)); if (l > m) { const k = m + (l - m) * Math.exp(-14 * dt); e.p.x = t.c.x + x / l * k; e.p.z = t.c.z + z / l * k; } }
    if (e.p.y > h) return true; e.p.y = h; const v = e.vy, H = e.y0 - h; e.vy = 0; e.y0 = undefined; e.sol = this.matiere(e.p.x, e.p.z, h); e.surChute?.(v, H); return true;
  }
  degage(e, moi) {
    let bouge = false; for (const b of this.pres(e.p.x, e.p.z)) { if (!b.actif || !b.corps || b === moi || e.passe?.(b)) continue; if (e.p.y + (e.H || 1.6) < b.c[1] - b.h[1] || e.p.y + .22 > b.c[1] + b.h[1]) continue;
      const x = e.p.x - b.c[0], z = e.p.z - b.c[2], lx = x * b.co - z * b.si, lz = x * b.si + z * b.co, cx = Math.max(-b.h[0], Math.min(b.h[0], lx)), cz = Math.max(-b.h[2], Math.min(b.h[2], lz)); let dx = lx - cx, dz = lz - cz; const l = Math.hypot(dx, dz); if (l >= e.r) continue;
      if (l < 1e-5) { const ex = b.h[0] - Math.abs(lx), ez = b.h[2] - Math.abs(lz); if (ex < ez) { dx = (Math.sign(lx) || 1) * (ex + e.r); dz = 0; } else { dz = (Math.sign(lz) || 1) * (ez + e.r); dx = 0; } } else { const k = (e.r - l) / l; dx *= k; dz *= k; }
      e.p.x += dx * b.co + dz * b.si; e.p.z += -dx * b.si + dz * b.co; bouge = true; e.bute = b; } return bouge;
  }
  // ── chemins : une grille à étages. Chaque colonne garde jusqu'à NC sols praticables ; on passe d'une case à l'autre si les sols sont à moins d'une marche.
  // Le dedans et le dehors, ou deux pièces, ne se rejoignent que par des passages (portes, fenêtres) : { nom, r:[x0, z0, x1, z1], y, ouvert:() => bool, porte }
  grille(x0, z0, x1, z1, pas = .2, rayon = .27) {
    const nx = Math.ceil((x1 - x0) / pas), nz = Math.ceil((z1 - z0) / pas), n = nx * nz * NC; this.G = { x0, z0, pas, nx, nz, h: new Float32Array(n), libre: new Uint8Array(n), pass: new Uint8Array(n), bat: new Uint8Array(n), cout: new Float32Array(n), vu: new Int32Array(n), pere: new Int32Array(n), gen: 0 }; this.rayonN = rayon; this.refait();
  }
  // recalcule tout, ou seulement autour d'un point (un meuble déplacé, une chaise calée)
  refait(p, R = 1.6) {
    const G = this.G; if (!G) return; G.neuf = (G.neuf || 0) + 1; const i0 = p ? Math.max(0, Math.floor((p.x - R - G.x0) / G.pas)) : 0, i1 = p ? Math.min(G.nx, Math.ceil((p.x + R - G.x0) / G.pas)) : G.nx, k0 = p ? Math.max(0, Math.floor((p.z - R - G.z0) / G.pas)) : 0, k1 = p ? Math.min(G.nz, Math.ceil((p.z + R - G.z0) / G.pas)) : G.nz, r2 = this.rayonN ** 2, HA = 1.6, S = []; if (!p) this.range();
    for (let i = i0; i < i1; i++) for (let k = k0; k < k1; k++) { const x = G.x0 + (i + .5) * G.pas, z = G.z0 + (k + .5) * G.pas, m = (i * G.nz + k) * NC; S.length = 0; S.push(this.bas); for (const s of this.sols) if (x > s[0] && x < s[2] && z > s[1] && z < s[3] && !S.includes(s[4]) && !this.troue(s[4], x, z)) S.push(s[4]); S.sort((a, b) => a - b); for (let c = 0; c < NC; c++) { G.libre[m + c] = 0; G.pass[m + c] = 0; G.bat[m + c] = 0; G.h[m + c] = -99; }
      let c = 0; for (let q = 0; q < S.length && c < NC; q++) { const y = S[q]; if (q + 1 < S.length && S[q + 1] < y + HA) continue; let ok = this.trous.length && this.troue(y, x, z, -1) || this.dedans && !this.dedans(x, z) ? 0 : 1; for (const b of this.pres(x, z)) { if (!b.actif || !b.corps || b.mobile || b.porte || b.leger) continue; if (y + HA < b.c[1] - b.h[1] || y + .22 > b.c[1] + b.h[1]) continue; const X = x - b.c[0], Z = z - b.c[2], dx = Math.max(0, Math.abs(X * b.co - Z * b.si) - b.h[0]), dz = Math.max(0, Math.abs(X * b.si + Z * b.co) - b.h[2]); if (dx * dx + dz * dz < r2) { ok = 0; break; } }
        const n = m + c++; G.h[n] = y; G.libre[n] = ok; this.passages.forEach((p, j) => { const py = p.y ?? p.porte?.y ?? 0; if (Math.abs(y - py) > .7) return; const d = p.porte; if (d) { const r = d.dir + d.max * d.sens, l = d.l / 2, X = x - d.x - Math.cos(r) * l, Z = z - d.z + Math.sin(r) * l, lx = X * Math.cos(r) - Z * Math.sin(r), lz = X * Math.sin(r) + Z * Math.cos(r); if (Math.hypot(Math.max(0, Math.abs(lx) - l), lz) < .18) G.bat[n] = j + 1; } if (x > p.r[0] && x < p.r[2] && z > p.r[1] && z < p.r[3]) G.pass[n] = j + 1; }); } }
  }
  // case praticable la plus proche d'un point, sur le même niveau de préférence
  case(x, z, y = 0, large = 12, ile = 0) { const G = this.G, I0 = ile ? this.iles() : null, i = Math.floor((x - G.x0) / G.pas), k = Math.floor((z - G.z0) / G.pas); let m = -1, s = 1e9; for (let R = 0; R <= large; R++) { if (m >= 0 && R * R > s) break; for (let a = -R; a <= R; a++) for (let b = -R; b <= R; b++) { if (Math.max(Math.abs(a), Math.abs(b)) !== R) continue; const I = i + a, K = k + b; if (I < 0 || K < 0 || I >= G.nx || K >= G.nz) continue; for (let c = 0; c < NC; c++) { const n = (I * G.nz + K) * NC + c; if (!G.libre[n] || I0 && I0[n] !== G.grand) continue; const e = Math.abs(G.h[n] - y), d = a * a + b * b + (e > .5 ? e * e * 60 : 0); if (d < s) { s = d; m = n; } } } } return m; }
  point(n) { const G = this.G, c = n / NC | 0; return new V(G.x0 + ((c / G.nz | 0) + .5) * G.pas, G.h[n], G.z0 + (c % G.nz + .5) * G.pas); }
  // la case du niveau voisin la plus proche en hauteur, ou -1
  voisin(col, h) { const G = this.G; for (let c = 0; c < NC; c++) { const n = col * NC + c; if (G.libre[n] && Math.abs(G.h[n] - h) < .5) return n; } return -1; }
  // numéro de l'îlot de chaque case ; G.grand est celui où l'on circule. Un recoin fermé par des meubles forme un îlot à part.
  iles() {
    const G = this.G; if (G.ile && G.ileGen === G.neuf) return G.ile; G.ileGen = G.neuf; const n = G.libre.length, I = G.ile ||= new Int32Array(n), P = G.pile ||= new Int32Array(n), nz = G.nz; I.fill(0); let id = 0, max = 0; for (let i = 0; i < n; i++) { if (!G.libre[i] || I[i]) continue; id++; let t = 0, nb = 0; P[t++] = i; I[i] = id; while (t) { const a = P[--t], c = a / NC | 0, x = c / nz | 0, z = c % nz, h = G.h[a]; nb++; for (const [u, v] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const X = x + u, Z = z + v; if (X < 0 || Z < 0 || X >= G.nx || Z >= nz) continue; const j = this.voisin(X * nz + Z, h); if (j >= 0 && !I[j]) { I[j] = id; P[t++] = j; } } } if (nb > max) { max = nb; G.grand = id; } } return I;
  }
  // points de p à q ; passe(passage) dit s'il est franchissable et coûte combien (0 = fermé). Rend null si aucun chemin.
  chemin(p, q, passe = a => a.ouvert() ? 1 : 0, o = {}) {
    const G = this.G, a = this.case(p.x, p.z, p.y ?? 0, 12, 1), b = this.case(q.x, q.z, q.y ?? p.y ?? 0, 12, 1); if (a < 0 || b < 0) return null; const nz = G.nz, cb = b / NC | 0, bx = cb / nz | 0, bz = cb % nz, hb = G.h[b], g = ++G.gen, H = n => { const c = n / NC | 0, x = Math.abs((c / nz | 0) - bx), z = Math.abs(c % nz - bz), y = Math.abs(G.h[n] - hb); return Math.max(x, z) + .414 * Math.min(x, z) + (y > 1 ? y * 2 : 0); }, co = [0, ...this.passages.map(passe)], ob = [0, ...this.passages.map(p => p.porte?.grande ? 1 : 0)], T = tas(), SA = this.sauts(passe);
    G.cout[a] = 0; G.vu[a] = g; G.pere[a] = -1; T.met(a, H(a)); let ok = false, tours = 0; while (T.n) { const i = T.ote(); if (i === b) { ok = true; break; } if (++tours > 160000) break; for (const s of SA) if (s.i === i) { const c = G.cout[i] + s.c; if (G.vu[s.j] !== g || c < G.cout[s.j] - 1e-4) { G.vu[s.j] = g; G.cout[s.j] = c; G.pere[s.j] = i; T.met(s.j, c + H(s.j)); } } const c0 = i / NC | 0, x = c0 / nz | 0, z = c0 % nz, h = G.h[i]; for (let u = -1; u <= 1; u++) for (let v = -1; v <= 1; v++) { if (!u && !v) continue; const X = x + u, Z = z + v; if (X < 0 || Z < 0 || X >= G.nx || Z >= nz) continue; const j = this.voisin(X * nz + Z, h); if (j < 0 || (ob[G.bat[j]] && G.bat[j] !== G.bat[i] && j !== b)) continue; // qui se trouve déjà dans l'arc d'une porte ouverte doit pouvoir en sortir
      const pa = G.pass[j]; if (pa && !co[pa] && j !== b) continue; if (u && v && (this.voisin(x * nz + Z, h) < 0 || this.voisin(X * nz + z, h) < 0)) continue; const c = G.cout[i] + (u && v ? 1.414 : 1) * (pa ? co[pa] : 1) * (o.poids ? o.poids(G.x0 + (X + .5) * G.pas, G.z0 + (Z + .5) * G.pas, G.h[j]) : 1); if (G.vu[j] !== g || c < G.cout[j] - 1e-4) { G.vu[j] = g; G.cout[j] = c; G.pere[j] = i; T.met(j, c + H(j)); } } }
    if (!ok) return null; const L = []; for (let i = b; i >= 0; i = G.pere[i]) L.push(i); L.reverse(); const P = L.map(i => this.point(i)), R = [P[0]]; for (const s of SA) for (let k = 1; k < L.length; k++) if (L[k] === s.j && L[k - 1] === s.i) P[k].saut = s; let i = 0; while (i < P.length - 1) { let j = Math.min(P.length - 1, i + 40); while (j > i + 1 && !this.droit(P[i], P[j], co, ob)) j--; R.push(P[j]); i = j; } R.shift(); if (!R.length) R.push(P[0]); const f = P[P.length - 1]; if (Math.hypot(q.x - f.x, q.z - f.z) < G.pas * 1.5) { const s = R[R.length - 1].saut; (R[R.length - 1] = new V(q.x, f.y, q.z)).saut = s; } R.long = G.cout[b] * G.pas; return R;
  }
  // passer par un trou : seulement ceux que « passe » accepte (par défaut, personne). { i, j : cases de départ et d'arrivée, c : coût, t : le trou, sens }. Le point d'arrivée porte « saut ».
  sauts(passe) { const G = this.G, L = []; for (const t of this.trous) { if (!t.a) continue; const k = passe({ nom: 'trou', trou: t, ouvert: () => false }); if (!k) continue; if (t.gen !== G.neuf) { t.gen = G.neuf; t.ia = this.case(t.a.x, t.a.z, t.a.y, 5, 1); t.ic = this.case(t.c.x, t.c.z, t.c.y, 5, 1); } if (t.ia < 0 || t.ic < 0 || Math.abs(G.h[t.ia] - t.y) > .3 || Math.abs(G.h[t.ic] - t.bas) > .3) continue; L.push({ i: t.ia, j: t.ic, c: t.tombe * k, t, sens: 'bas' }, { i: t.ic, j: t.ia, c: t.monte * k, t, sens: 'haut' }); } return L; }
  // le même chemin, en contournant un corps immobile en o
  contourne(p, q, passe, o, r = .62) { const G = this.G, S = [], N = Math.ceil(r / G.pas), I = Math.floor((o.x - G.x0) / G.pas), K = Math.floor((o.z - G.z0) / G.pas); for (let i = Math.max(0, I - N); i <= Math.min(G.nx - 1, I + N); i++) for (let k = Math.max(0, K - N); k <= Math.min(G.nz - 1, K + N); k++) for (let c = 0; c < NC; c++) { const n = (i * G.nz + k) * NC + c; if (G.libre[n] && Math.abs(G.h[n] - (o.y || 0)) < 1 && Math.hypot(G.x0 + (i + .5) * G.pas - o.x, G.z0 + (k + .5) * G.pas - o.z) < r) { S.push(n); G.libre[n] = 0; } } const C = this.chemin(p, q, passe); for (const n of S) G.libre[n] = 1; return C; }
  droit(a, b, co, ob) { const G = this.G, l = Math.hypot(b.x - a.x, b.z - a.z), n = Math.ceil(l / (G.pas * .5)); let h = a.y; for (let i = 1; i < n; i++) { const x = Math.floor((a.x + (b.x - a.x) * i / n - G.x0) / G.pas), z = Math.floor((a.z + (b.z - a.z) * i / n - G.z0) / G.pas), k = this.voisin(x * G.nz + z, h); if (k < 0 || ob[G.bat[k]]) return false; if (G.pass[k] && (!co[G.pass[k]] || l > 1.2)) return false; h = G.h[k]; } return Math.abs(h - b.y) < .5; }
  // case praticable au hasard dans une pièce (hasard : fonction 0…1), à r mètres au moins des murs
  hasard(nom, hasard = Math.random) { const P = this.pieces.filter(p => p.nom === nom); if (!P.length) return null; for (let e = 0; e < 40; e++) { const p = P[hasard() * P.length | 0], x = p.x0 + .4 + hasard() * (p.x1 - p.x0 - .8), z = p.z0 + .4 + hasard() * (p.z1 - p.z0 - .8), n = this.case(x, z, (p.y0 ?? 0) + .05, 2, 1); if (n >= 0 && Math.abs(this.G.h[n] - (p.y0 ?? 0)) < .6) return this.point(n); } return null; }
}
// tas binaire sur tableaux typés, réutilisé d'une recherche à l'autre
const NC = 4; let TF = new Float32Array(1 << 16), TI = new Int32Array(1 << 16);
const tas = () => ({ n: 0,
  met(i, f) { if (this.n >= TF.length) { const a = new Float32Array(TF.length * 2), b = new Int32Array(TF.length * 2); a.set(TF); b.set(TI); TF = a; TI = b; } let k = this.n++; while (k) { const u = (k - 1) >> 1; if (TF[u] <= f) break; TF[k] = TF[u]; TI[k] = TI[u]; k = u; } TF[k] = f; TI[k] = i; },
  ote() { const r = TI[0], n = --this.n, f = TF[n], i = TI[n]; let k = 0; for (; ;) { let l = 2 * k + 1; if (l >= n) break; if (l + 1 < n && TF[l + 1] < TF[l]) l++; if (TF[l] >= f) break; TF[k] = TF[l]; TI[k] = TI[l]; k = l; } TF[k] = f; TI[k] = i; return r; } });
