// Petits outils de géométrie de l'école : nappes découpées en mailles (ombre des coins, saleté), quadrilatères toujours tournés du bon côté, hasard et bruit reproductibles.
export const lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, doux = (x, a, b) => { x = lim((x - a) / (b - a)); return x * x * (3 - 2 * x); };
export const hasard = g => () => (g = g * 16807 % 2147483647) / 2147483647;
const h2 = (i, k, g) => { let n = Math.imul(i, 374761393) + Math.imul(k, 668265263) + Math.imul(g, 144665); n = Math.imul(n ^ (n >>> 13), 1274126177); return ((n ^ (n >>> 16)) >>> 0) / 4294967295; };
// bruit lisse de 0 à 1
export function bruit(x, y, g = 1) { const i = Math.floor(x), k = Math.floor(y); let u = x - i, v = y - k; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); const a = h2(i, k, g), b = h2(i + 1, k, g), c = h2(i, k + 1, g), d = h2(i + 1, k + 1, g); return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v; }
export const nuage = (x, y, g) => bruit(x, y, g) * .6 + bruit(x * 2.3, y * 2.3, g + 7) * .28 + bruit(x * 5, y * 5, g + 13) * .12;
export const melange = (c, d, k) => { const p = s => [1, 3, 5].map(i => parseInt(s.slice(i, i + 2), 16)), a = p(c), b = p(d); return '#' + a.map((v, i) => Math.round(v + (b[i] - v) * k).toString(16).padStart(2, '0')).join(''); };

// quadrilatère dont la face regarde vers n
export function pan(f, a, b, c, d, n, mat, col, o = {}) {
  const u = [0, 1, 2].map(i => b[i] - a[i]), v = [0, 1, 2].map(i => d[i] - a[i]), k = (u[1] * v[2] - u[2] * v[1]) * n[0] + (u[2] * v[0] - u[0] * v[2]) * n[1] + (u[0] * v[1] - u[1] * v[0]) * n[2];
  if (k >= 0) return f.quad(a, b, c, d, mat, col, o); return f.quad(b, a, d, c, mat, col, o.uv ? { ...o, uv: [o.uv[1], o.uv[0], o.uv[3], o.uv[2]] } : o);
}
// lignes de coupe : les bornes imposées, puis des divisions régulières entre elles
export function lignes(L, pas) { const S = [...new Set(L.map(x => +x.toFixed(5)))].sort((a, b) => a - b), R = []; for (let i = 0; i < S.length - 1; i++) { const a = S[i], d = S[i + 1] - a; if (d < 1e-4) continue; const n = Math.max(1, Math.round(d / pas)); for (let k = 0; k < n; k++) R.push(a + d * k / n); } R.push(S[S.length - 1]); return R; }
/* nappe : mailles U × V d'un même plan. pt(u, v) → point, n normale, uv(u, v), plein(u, v) faux pour un trou, ombre(u, v) → [r, v, b] qui multiplie la couleur */
export function nappe(f, U, W, { pt, n, uv, plein, ombre, mat, col }) {
  const P = [], T = [], F = [], K = [], M = new Map(), nb = W.length, som = (i, k) => { const c = i * nb + k; let s = M.get(c); if (s === undefined) { M.set(c, s = P.length); P.push(pt(U[i], W[k])); T.push(uv(U[i], W[k])); K.push(ombre ? ombre(U[i], W[k]) : null); } return s; };
  const a = pt(U[0], W[0]), b = pt(U[1], W[0]), d = pt(U[0], W[1]), u = [0, 1, 2].map(i => b[i] - a[i]), v = [0, 1, 2].map(i => d[i] - a[i]), inv = (u[1] * v[2] - u[2] * v[1]) * n[0] + (u[2] * v[0] - u[0] * v[2]) * n[1] + (u[0] * v[1] - u[1] * v[0]) * n[2] < 0;
  for (let i = 0; i < U.length - 1; i++) for (let k = 0; k < nb - 1; k++) { if (plein && !plein((U[i] + U[i + 1]) / 2, (W[k] + W[k + 1]) / 2)) continue; const q = [som(i, k), som(i + 1, k), som(i + 1, k + 1), som(i, k + 1)]; F.push(...(inv ? [[q[0], q[2], q[1]], [q[0], q[3], q[2]]] : [[q[0], q[1], q[2]], [q[0], q[2], q[3]]])); }
  if (!F.length) return; f.brut(P, P.map(() => n), T, F, mat, col); const d0 = f.K.length - P.length * 4; K.forEach((k, i) => { if (k) for (let j = 0; j < 3; j++) f.K[d0 + i * 4 + j] = Math.min(255, f.K[d0 + i * 4 + j] * k[j]); });
}
