// Retouches des visages : mêmes têtes, mais une bouche assez grande pour parler et des traits qui bougent. Clé : « trait peau » du modèle.
/* Les dessins d'origine avaient la tête penchée et le regard de côté. On remet l'œil et la bouche d'aplomb, la pupille au milieu : c'est la tête du modèle qui penche, et le regard qui bouge.
   a : pente voulue (degrés, − = coin de la tempe plus haut) ; vers : [x, y] centre de l'œil ; ech : taille ; bas : où s'arrête la pupille, de 0 (paupière) à 1 (bas de l'œil) */
const tourne = (P, c, a, k = 1, d = [0, 0]) => { const s = Math.sin(a) * k, q = Math.cos(a) * k; return P.map(([x, y]) => { const u = x - c[0], v = y - c[1]; return [c[0] + u * q - v * s + d[0], c[1] + u * s + v * q + d[1]]; }); };
const range = P => { const R = [P[0]]; for (const p of P) if (p[0] > R[R.length - 1][0] + 1e-4) R.push(p); return R; }, lit = (P, x) => { for (let i = 0; i < P.length - 1; i++) if (P[i + 1][0] >= x) return P[i][1] + (P[i + 1][1] - P[i][1]) * (x - P[i][0]) / Math.max(1e-6, P[i + 1][0] - P[i][0]); return P[P.length - 1][1]; };
const pente = P => Math.atan2(P[P.length - 1][1] - P[0][1], P[P.length - 1][0] - P[0][0]);
function droit(T, o) {
  const H = T.haut, a = o.a * Math.PI / 180 - pente(H), c = [(H[0][0] + H[H.length - 1][0]) / 2, (H[0][1] + H[H.length - 1][1]) / 2], d = o.vers ? [o.vers[0] - c[0], o.vers[1] - c[1]] : [0, 0], k = o.ech || 1, t = P => tourne(P, c, a, k, d), L = l => (l || []).map(q => ({ ...q, p: t(q.p) })), haut = range(t(H)), bas = range(t(T.bas)), x = c[0] + d[0], h = lit(haut, x), b = lit(bas, x);
  const tous = T.pup.flatMap(q => q.p), x0 = Math.min(...tous.map(p => p[0])), x1 = Math.max(...tous.map(p => p[0])), y0 = Math.min(...tous.map(p => p[1])), y1 = Math.max(...tous.map(p => p[1])), e = o.pup || k, cy = T.pend ? h + (b - h) * o.bas - (y1 - T.c[1]) * e : (h + b) / 2 + (T.c[1] - (y0 + y1) / 2) * e, m = p => [x + (p[0] - (x0 + x1) / 2) * e, cy + (p[1] - T.c[1]) * e];
  return { ...T, haut, bas, masque: L(T.masque), fond: L(T.fond), dans: o.sansDans ? [] : L(T.dans), sur: L(T.sur), pup: T.pup.map(q => ({ ...q, p: q.p.map(m) })), c: [x, cy] };
}
const miroir = T => { const m = P => P.map(p => [1 - p[0], p[1]]), L = l => (l || []).map(q => ({ ...q, p: m(q.p) })); return { ...T, haut: m(T.haut).reverse(), bas: m(T.bas).reverse(), ph: [...T.ph].reverse(), pb: [...T.pb].reverse(), masque: L(T.masque), fond: L(T.fond), dans: L(T.dans), sur: L(T.sur), pup: L(T.pup), c: [1 - T.c[0], T.c[1]] }; };
const oeil = (G, o) => { G.oeil = { ...G.oeil, trace: droit(G.oeil.trace, { a: 0, ...o }) }; };
const suit = (G, h) => { const t = G.oeil.trace = { ...G.oeil.trace }; t.masque = t.masque.map(q => ({ ...q, h })); return t; };
export const PLAT = { queue: .30, rot: 0, inc: 0, vers: 0 }; // œil dessiné : les deux coins à la même hauteur, la pupille au milieu
// Tous les visages sont droits au repos : œil horizontal, pupille au centre, bouche symétrique (sans tracé). Seules les humeurs penchent quelque chose.
export const RETOUCHES = {
  // Daniel : l'œil droit reste fermé, toujours
  '#0d090d #b3978d': { bouche: { x: 0, y: .885, l: .062, t: .015, trace: null, hm: .085 }, sourcil: { y: .03, l: .85, t: .026 }, base: { c: .35, w: 1 }, fait: G => { oeil(G, { bas: .8 }); const T = G.oeilD.trace; G.oeilD = { ...G.oeilD, trace: droit(T, { a: 0 }) }; } },
  '#2c1650 #ab8ae4': { bouche: { x: 0, y: .81, l: .15, t: .03, trace: null, hm: .14, monte: .55 }, base: { c: .75, w: 1 }, fait: G => { oeil(G, { vers: [.64, .50], bas: .74, pup: 1.15 }); G.marques = G.marques.map((m, i) => i > 2 && i < 7 ? { ...m, souc: [.52, .30] } : m); } },
  '#221935 #ddd0f0': { bouche: { x: .02, y: .79, l: .15, t: .02, trace: null, hm: .15 }, base: { ouv: 1.12, c: .8, w: 1 }, fait: G => { oeil(G, { vers: [.66, .47], ech: 1.08 }); G.marques = []; suit(G, .9); } },
  '#33293b #f8f7f0': { bouche: { x: 0, y: .885, l: .075, t: .016, hm: .09 }, oeil: PLAT, base: { c: 0, w: 1, iris: 1.35, inc: 0 } },
  '#17111f #e4dfe4': { bouche: { x: 0, y: .90, l: .1, t: .018, trace: null, hm: .12 }, base: { c: .5, w: 1 }, sourcil: { y: .028, l: .7, t: .024 }, fait: G => { oeil(G, { vers: [.705, .66], ech: .8, bas: .78, pup: .95, sansDans: 1 }); G.oeilD = { ...G.oeil, trace: miroir(G.oeil.trace) }; } },
  '#1a1424 #d2b0b0': { bouche: { x: 0, y: .86, l: .07, t: .02, hm: .11 }, base: { c: 0, w: 1, dx: 0 }, oeil: { ...PLAT, x: .13 }, sourcil: { y: .04, l: .8, t: .022 } },
  // Alice : la bouche ne se voit que quand elle sourit ou qu'elle parle
  '#f37485 #ffc3b0': { bouche: { non: 0, x: 0, y: .85, l: .11, t: .012, fond: '#3a0f18', dents: '#ffe6dc', dent: 1, hm: .09 }, trait: '#5a2430', oeil: PLAT, fait: G => { G.oeil = { ...G.oeil, trait: '#f37485' }; } },
};
