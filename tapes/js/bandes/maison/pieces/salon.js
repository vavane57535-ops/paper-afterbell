// Le salon : canapé bleu tourné vers la télévision, fauteuils olive et lavande, table basse orangée, fusil au mur, lierre partout.
import * as K from './commun.js';
const D = Math.PI / 180;

// volume plein : contour P ([x, y], sens direct) poussé de z0 à z1 ; les arêtes de moins de « lisse » degrés sont fondues
function profil(c, f, P, z0, z1, mat, col, o = {}) {
  const n = P.length, { Vector2, ShapeUtils } = c.THREE, E = P.map((p, i) => { const q = P[(i + 1) % n], x = q[0] - p[0], y = q[1] - p[1], l = Math.hypot(x, y) || 1; return [y / l, -x / l, l]; }), s = Math.cos((o.lisse ?? 38) * D); let u = 0;
  const nor = (a, b) => { if (a[0] * b[0] + a[1] * b[1] < s) return [a[0], a[1], 0]; const x = a[0] + b[0], y = a[1] + b[1], l = Math.hypot(x, y); return [x / l, y / l, 0]; };
  P.forEach((p, i) => { const q = P[(i + 1) % n], a = nor(E[i], E[(i + n - 1) % n]), b = nor(E[i], E[(i + 1) % n]), v = u + E[i][2]; f.brut([[...p, z1], [...p, z0], [...q, z0], [...q, z1]], [a, a, b, b], [[z1, u], [z0, u], [z0, v], [z1, v]], [[0, 1, 2], [0, 2, 3]], mat, col); u = v; });
  const T = ShapeUtils.triangulateShape(P.map(p => new Vector2(...p)), []); if (o.bouts !== false) for (const [z, k] of [[z0, -1], [z1, 1]]) f.brut(P.map(p => [...p, z]), P.map(() => [0, 0, k]), P, T.map(t => k > 0 ? t : [t[0], t[2], t[1]]), mat, o.bout || col); return f;
}
const cote = (f, x, fn) => f.la([x, 0, 0], [0, -90, 0], fn);            // contour vu de côté : [z, y], poussé en largeur
const debout = (f, p, fn, r = 0) => f.la(p, [-90, r, 0], fn);           // contour vu de dessus : [x, −z], poussé vers le haut
const bois = (f, p, t, col, o = {}) => f.boite(p, t, 'veine', col, { fil: t[0] >= t[1] && t[0] >= t[2] ? 0 : t[2] >= t[1] ? 2 : 1, b: .006, ...o });
const plat = (f, L, y, col, mat = 'uni') => f.brut(L.map(([x, z]) => [x, y, z]), L.map(() => [0, 1, 0]), L, L.slice(2).map((_, i) => [0, i + 1, i + 2]), mat, col); // surface posée ; L tourne de +z vers +x
const montagnes = (cols, ciel, astre) => (x, W, H) => { const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, ciel[0]); g.addColorStop(1, ciel[1]); x.fillStyle = g; x.fillRect(0, 0, W, H); if (astre) { x.fillStyle = astre; x.beginPath(); x.arc(W * .68, H * .28, H * .09, 0, 7); x.fill(); } cols.forEach((c, i) => { const R = K.hasard(i * 31 + W * 3 + H), b = H * (.52 + i * .17), a = R() * 6, e = R() * 6; x.fillStyle = c; x.beginPath(); x.moveTo(0, H); for (let k = 0; k <= 26; k++) { const t = k / 26; x.lineTo(W * t, b - H * (.13 * Math.abs(Math.sin(t * 4.2 + a)) + .06 * Math.sin(t * 9 + e) + .035 * (R() - .5)) * (1.25 - i * .3)); } x.lineTo(W, H); x.fill(); }); };

export default c => {
  const { f } = c, lierre = (p, r, l, h, g) => K.lierre(c, p, r, l, h, g, { col: '#14343c', vigne: '#1a5a30' });
  tapisEtSieges(c); tableBasse(c); murOuest(c); fusil(c); bibliotheque(c); arbreAChat(c, [4.32, 0, -1.56], 14); murEst(c); television(c); platine(c);
  // topiaires des angles
  topiaire(c, [3.42, 0, 6.42], 90, 1.06); topiaire(c, [8.80, 0, -1.50], 0, 1);
  // lierre : pans du haut des murs
  lierre([3.08, 2.85, 6.02], 90, 1.15, 1.30, 3); lierre([3.08, 2.85, .62], 90, 1.30, 1.25, 8); lierre([3.08, 2.85, -1.02], 90, .95, .95, 5);
  lierre([4.66, 2.85, -1.92], 0, .85, 1.05, 7); lierre([8.05, 2.85, -1.92], 0, 1.25, 1.05, 12);
  lierre([9.25, 2.85, 6.02], -90, 1.45, 1.75, 4); lierre([9.25, 2.85, 2.06], -90, .40, 1.25, 9); lierre([9.25, 2.85, -1.12], -90, 1.10, 1.25, 11); lierre([9.25, 2.85, 3.52], -90, .24, .75, 14);
  lierre([4.12, 2.85, 6.85], 180, 1.30, 1.55, 6); lierre([8.45, 2.85, 6.85], 180, 1.35, 1.15, 13);
  // mur sud, de part et d'autre de la fenêtre
  K.cadre(c, [4.62, 1.36, 6.85], 180, .44, .32, montagnes(['#3b3a78', '#23234e', '#12122c'], ['#7a5a9a', '#c88a7a'], '#f0d8b0'), { bois: '#3c1f22' }); K.notes(c, [5.00, 1.52, 6.85], 180, [[0, 0, .13], [-.02, -.22, .12]], 4);
  K.cadre(c, [7.55, 1.50, 6.85], 180, .36, .46, montagnes(['#2f5a6a', '#1c3a4c', '#10202e'], ['#20305a', '#5a7a9a'], '#e8ecff'), { bois: '#3c1f22' }); K.cadre(c, [8.10, 1.36, 6.85], 180, .30, .24, montagnes(['#6a3a3a', '#40202c'], ['#c87a4a', '#e0b070']), { bois: '#5a2c22' });
  K.carton(c, [8.86, 0, 6.46], 8, [.50, .34, .42]); K.carton(c, [8.90, .345, 6.48], -9, [.38, .24, .32], { c: '#96683a', col: false }); K.pile(c, [8.32, 0, 6.62], 20, 5, 9);
};

function topiaire(c, p, r, k) {
  const pot = '#b83a28', po2 = '#c84a2c';
  K.ici(c, p, r, g => g.la([0, 0, 0], null, k, f => {
    f.boite([0, .030, 0], [.47, .060, .47], 'faience', po2, { b: .014 }); f.boite([0, .27, 0], [.405, .46, .405], 'faience', pot, { b: .03 }); f.boite([0, .515, 0], [.50, .075, .50], 'faience', po2, { b: .014 }); f.boite([0, .548, 0], [.41, .016, .41], 'sol_terre', '#4a2820', { b: 0 });
    f.cyl([0, .54, 0], [.015, .84, 0], .030, .024, 'tronc', '#4a2418', { n: 7 }); for (const [x, z] of [[-.10, .04], [.09, -.05]]) f.cyl([.01, .70, 0], [x, .88, z], .013, .010, 'tronc', '#4a2418', { n: 5 });
    f.boite([0, 1.27, 0], [.42, .92, .38], 'feuillage', '#0a1517', { b: .012 }); const L = [[-.095, .33], [.095, .30], [-.005, .02], [.11, -.17], [-.09, -.35]]; for (const [a, d] of [[0, .19], [180, .19], [90, .21], [-90, .21]]) f.la([0, 1.27, 0], [0, a, 0], q => { for (const [x, y] of L) q.boite([x, y, d + .002], [.142, .108, .014], 'uni', '#ac7c18', { b: .003 }); });
  })); K.bloc(c, p, r, -.22 * k, 0, -.22 * k, .22 * k, 1.70 * k, .22 * k, { vue: true });
}

function tapisEtSieges(c) {
  const { f } = c; K.tapis(c, 4.58, -1.16, 8.20, 5.50, 0, '#a0b2b4', '#48697c', .24); for (const x of [4.82, 7.96]) f.boite([x, .0190, 2.17], [.012, .003, 6.19], 'uni', '#26385c', { b: 0 }); for (const z of [-.92, 5.26]) f.boite([6.39, .0190, z], [3.14, .003, .012], 'uni', '#26385c', { b: 0 });
  // canapé à quatre places : p au milieu du dos, tourné vers l'est
  const B = '#3a52a6', S = '#8ea69e', p = [4.80, 0, 1.40], DO = [[.18, .36], [.97, .36], [.995, .42], [.975, .480], [.90, .520], [.72, .548], [.46, .555], [.18, .545]];
  K.ici(c, p, 90, f => {
    for (const x of [-1.64, -.55, .55, 1.64]) for (const z of [.12, .925]) { bois(f, [x, .130, z], [.075, .225, .075], '#b8663a', { fil: 1 }); f.boite([x, .024, z], [.094, .014, .094], 'uni', '#e0a070', { b: .002 }); }
    f.boite([0, .305, .50], [3.46, .15, .95], 'tissu', '#28409a', { b: .012 }); bois(f, [0, .318, .982], [3.18, .024, .022], '#d89a78'); f.boite([0, .332, .986], [3.18, .006, .020], 'uni', '#f0d0c0', { b: 0 });
    cote(f, 0, g => profil(c, g, DO, -1.56, 1.56, 'tissu', S, { lisse: 60 }));
    for (const x of [-.78, 0, .78]) f.tube(DO.slice(2).map(([z, y]) => [x + .03 * Math.sin(z * 3), y + .001, z]), .008, 'uni', '#1b2f80', { n: 5 });
    for (const s of [-1, 1]) cote(f, s * 1.65, g => profil(c, g, [[.0, .225], [.985, .225], [1.0, .255], [1.0, .625], [.985, .645], [.80, .685], [.50, .705], [.20, .705], [0, .69]], -.10, .10, 'tissu', B, { lisse: 30 }));
    // quatre coussins de dossier bombés, un peu renversés
    f.la([0, .34, .10], [-7, 0, 0], g => { const w = 3.20 / 4; for (let i = 0; i < 4; i++) { const P = []; for (let k = 0; k <= 8; k++) { const t = k / 8 * 2 - 1; P.push([t * w / 2, -(.10 + .085 * Math.sqrt(1 - t * t * .98))]); } P.push([w / 2, .03], [-w / 2, .03]); debout(g, [(i - 1.5) * w, 0, 0], q => profil(c, q, P, 0, .665, 'tissu', '#4a69a4', { lisse: 50 })); } });
    f.boite([0, .46, .045], [3.20, .50, .05], 'tissu', B, { b: .01 });
  }); K.bloc(c, p, 90, -1.75, 0, 0, 1.75, .88, 1.0, { vue: false, son: 'canape' });
  // fauteuil olive au premier plan : large, dossier penché en arrière, coques bleu nuit, tourné vers la table et la télévision
  const O = '#7c7840', N = '#161a46', q = [6.42, .018, 4.62], a = 127;
  K.ici(c, q, a, f => {
    for (const x of [-.60, .60]) for (const z of [-.44, .44]) f.cyl([x, 0, z], [x, .09, z], .014, .024, 'metal_peint', '#10122a', { n: 6 }); f.boite([0, .225, 0], [1.26, .29, .97], 'tissu', N, { b: .008 });
    for (const s of [-1, 1]) { f.boite([s * .638, .365, 0], [.026, .59, 1.02], 'tissu', N, { b: .004 }); f.boite([s * .580, .47, .002], [.092, .42, 1.0], 'moquette', O, { b: .008 }); f.boite([s * .592, .698, 0], [.124, .070, 1.032], 'moquette', O, { b: .010 }); }
    f.boite([0, .365, -.500], [1.25, .59, .024], 'tissu', N, { b: .004 }); f.boite([0, .55, -.470], [1.10, .24, .05], 'moquette', O, { b: .01 });
    cote(f, 0, g => profil(c, g, [[-.46, .30], [.485, .30], [.500, .37], [.492, .455], [.42, .492], [.15, .505], [-.46, .500]], -.536, .536, 'moquette', O, { lisse: 60 }));
    cote(f, 0, g => profil(c, g, [[-.345, .49], [-.140, .49], [-.134, .60], [-.160, .735], [-.202, .845], [-.262, .935], [-.332, .990], [-.400, 1.005], [-.440, .985], [-.405, .76]], -.534, .534, 'moquette', O, { lisse: 30, bout: N }));
  }); K.bloc(c, q, a, -.65, 0, -.51, .65, .95, .51, { vue: false, son: 'canape' });
  // fauteuil lavande au fond : accoudoirs évasés qui descendent vers l'avant, dossier large, liseré clair
  const V = '#c6b6e0', W = [7.44, .018, -.62], e = 20;
  K.ici(c, W, e, f => {
    for (const x of [-.52, .52]) for (const z of [-.38, .42]) f.cyl([x, 0, z], [x, .09, z], .022, .030, 'plastique', '#1a1428', { n: 8 }); f.boite([0, .215, .02], [.86, .27, .95], 'moquette', V, { b: .012 });
    for (const s of [-1, 1]) f.la([0, .02, 0], [7, 0, 0], [s, 1, 1], g => profil(c, g, [[.40, .07], [.610, .07], [.668, .60], [.655, .625], [.605, .630], [.425, .37]], -.47, .49, 'moquette', V, { lisse: 5 }));
    f.boite([0, .372, .055], [.90, .075, .90], 'moquette', '#d4c8e2', { b: .022 });
    cote(f, 0, g => profil(c, g, [[-.46, .10], [-.27, .10], [-.255, .74], [-.272, .81], [-.315, .860], [-.375, .880], [-.455, .878], [-.480, .85]], -.455, .455, 'moquette', V, { lisse: 45 }));
    f.tube([[-.425, .200, .506], [-.30, .185, .508], [0, .180, .508], [.30, .185, .508], [.400, .200, .510], [.470, .245, .512], [.520, .33, .508], [.560, .45, .496], [.600, .575, .480]], .008, 'uni', '#f2e8f6', { n: 5 });
  }); K.bloc(c, W, e, -.65, 0, -.5, .65, .88, .5, { vue: false, son: 'canape' });
}

function tableBasse(c) {
  const X = 6.99, Z = 1.95, or = '#b44e1e', so = '#6c3024', Y = .468;
  c.f.la([X, .018, Z], [0, 0, 0], f => {
    const P = [[.80, .02], [.885, .02], [.945, .11], [.945, .29], [.885, .445], [.80, .445]], Q = P.map(([a, b]) => [-a, b]).reverse(); cote(f, 0, g => { profil(c, g, P, -.32, .32, 'veine', so, { lisse: 5 }); profil(c, g, Q, -.32, .32, 'veine', so, { lisse: 5 }); });
    for (const s of [-1, 1]) for (const k of [-1, 1]) f.tube([[.80, .445], [.885, .445], [.945, .29], [.945, .11], [.885, .02], [.80, .02]].map(([z, y]) => [s * .322, y, k * z]), .011, 'uni', '#cc5a20', { n: 5 });
    for (const s of [-1, 1]) { bois(f, [s * .295, .420, 0], [.065, .060, 1.70], or); bois(f, [s * .295, .050, 0], [.065, .065, 1.62], or); bois(f, [s * .290, .235, 0], [.055, .32, .13], or, { fil: 1 }); } for (const s of [-1, 1]) bois(f, [0, .428, s * .82], [.60, .046, .10], or);
    bois(f, [0, .070, 0], [.56, .026, 1.62], '#b8622e', { fil: 2 }); bois(f, [0, .235, 0], [.50, .32, .035], '#4a1c16', { fil: 1 }); bois(f, [0, .412, 0], [.54, .030, 1.56], '#7a3a1c', { fil: 2 }); f.boite([0, .432, 0], [.525, .012, 1.54], 'uni', '#c48a2c', { b: 0 });
    // reflets en triangles sur le dessus
    [[.42, .30, .20, '#d8bc62'], [.02, .26, .16, '#a8806a'], [-.34, .34, .22, '#d8bc62'], [.66, .16, .10, '#a8806a']].forEach(([z, l, h, col], i) => { plat(f, [[-.26, z + l / 2], [-.26 + h * 2.2, z - l / 2 + .02], [-.26, z - l / 2]], .4392 + i * .0006, col); plat(f, [[.26, z + .05], [.26, z - l], [.26 - h * 1.5, z - l * .5]], .4395 + i * .0006, col); });
  }); c.col(X - .33, 0, Z - .95, X + .33, .48, Z + .95, { vue: false, son: 'bois' });
  // boîte de carton : couvercle à gond, ruban blanc ; dedans, des bricoles
  const bp = [6.90, .458, 2.56], r = -13, L = .36, H = .135, E = .27, b1 = '#7a4a26', b2 = '#5c3218';
  K.ici(c, bp, r, f => { f.boite([0, .005, 0], [L, .010, E], 'papier', b2, { b: 0 }); for (const s of [-1, 1]) { f.boite([s * (L / 2 - .004), H / 2, 0], [.008, H, E], 'papier', b1, { b: .001 }); f.boite([0, H / 2, s * (E / 2 - .004)], [L, H, .008], 'papier', b1, { b: .001 }); }
    f.boite([-.06, .045, .02], [.15, .06, .11], 'plastique', '#2b2f52', { r: [0, 18, 0] }); f.tube([[.02, .02, -.06], [.09, .035, -.03], [.13, .02, .04], [.07, .03, .08], [.03, .02, .03]], .006, 'plastique', '#c8bcd0', { n: 5 }); f.boite([.10, .02, -.07], [.10, .02, .07], 'papier', '#d8cfd8', { r: [0, -25, 0], b: .002 }); });
  { const g = c.objet('couvercle-salon', K.vers(bp, r, -L / 2 - .006, H - .030, 0), 0, f => f.la([0, 0, 0], [0, 0, r], g => g.la([0, 0, 0], [-90, 0, 0], h => h.la([0, 0, 0], [0, r, 0], k => { const l = L + .020, e = E + .020, x = L / 2 + .006; k.boite([x, .040, 0], [l, .008, e], 'papier', '#8a5630', { b: .002 }); for (const s of [-1, 1]) { k.boite([x + s * (l / 2 - .003), .020, 0], [.006, .044, e], 'papier', b2, { b: .001 }); k.boite([x, .020, s * (e / 2 - .003)], [l, .044, .006], 'papier', b2, { b: .001 }); } k.boite([x, .046, .01], [l + .004, .004, .036], 'papier', '#efe8f0', { b: 0 }); for (const s of [-1, 1]) k.boite([x + s * (l / 2 + .002), .015, .01], [.003, .062, .034], 'papier', '#cfc4e8', { b: 0 }); })))); g.rotation.order = 'XZY'; g.rotation.set(90 * D, 0, -r * D); }
  c.fouille('boite-salon', [6.90, .60, 2.56], 'Boîte', { objet: 'couvercle-salon', type: 'porte', sens: 1.9, texte: 'Un vieux réveil arrêté, un bout de ficelle, un carnet de timbres entamé.' });
  // cadre sur son chevalet noir, dos à la télévision
  K.ici(c, [6.93, Y - .008, 2.06], -72, f => { f.la([0, .125, 0], [-14, 0, 0], g => { for (const s of [-1, 1]) { bois(g, [s * .082, 0, 0], [.016, .245, .016], '#b8803a'); bois(g, [0, s * .115, 0], [.18, .016, .016], '#b8803a'); } g.boite([0, 0, -.004], [.155, .22, .006], 'papier', '#3a2418', { b: 0 }); }); for (const s of [-1, 1]) f.cyl([s * .05, .20, -.05], [s * .10, .005, -.16], .009, .008, 'plastique', '#14101c', { n: 6 }); }); c.image(K.vers([6.93, Y - .008, 2.06], -72, 0, .125, .0015), -72, .152, .216, montagnes(['#c89a4a', '#8a5a2a', '#4a2c1c'], ['#e8d090', '#d8a850'], '#fff2c8'), { rx: -14, px: 128 });
  // carnet à spirale, stylos, livres
  K.ici(c, [7.03, Y - .008, 1.60], -24, f => { f.boite([0, .006, .078], [.23, .010, .15], 'papier', '#efe8ee', { b: .002 }); f.boite([0, .008, -.078], [.23, .014, .15], 'papier', '#e2d8e4', { b: .002 }); for (let i = 0; i < 13; i++) f.boite([-.105 + i * .0175, .014, 0], [.008, .012, .034], 'plastique', '#14101c', { b: .002 }); for (let i = 0; i < 6; i++) f.boite([-.02 * (i % 3), .0115, .030 + i * .02], [.17 - .03 * (i % 3), .001, .003], 'uni', '#7a7290', { b: 0 }); });
  c.f.cyl([7.06, Y + .002, 1.86], [7.16, Y + .002, 1.72], .008, .008, 'plastique', '#14101c', { n: 7 }); c.f.cyl([7.16, Y + .002, 1.72], [7.205, Y + .002, 1.657], .0105, .0105, 'plastique', '#2f7ad0', { n: 7 }); c.f.cyl([6.83, Y + .001, 1.90], [6.80, Y + .001, 1.76], .007, .007, 'plastique', '#e8dce0', { n: 6 }); c.f.cyl([7.17, Y + .001, 2.20], [7.12, Y + .001, 2.32], .006, .006, 'plastique', '#c83a30', { n: 6 });
  const livre = (p, r, l, e, d, col, fn) => K.ici(c, p, r, f => { f.boite([0, e / 2, 0], [l, e, d], 'papier', col, { b: .004 }); f.boite([.006, e / 2, .003], [l - .004, e - .014, d + .001], 'papier', '#e6dccb', { b: 0 }); fn?.(f, e); });
  livre([6.86, Y - .010, 1.16], -18, .24, .050, .18, '#1f6a2c', (f, e) => { plat(f, [[-.055, .03], [.02, .055], [.075, .0], [.03, -.05], [-.04, -.04]], e + .0015, '#5a2418'); f.boite([-.105, e + .001, 0], [.012, .002, .18], 'uni', '#174f20', { b: 0 }); });
  livre([7.12, Y - .010, 1.33], 14, .25, .034, .18, '#b02c34', (f, e) => { f.boite([-.02, e + .001, .0], [.15, .002, .13], 'uni', '#e0682c', { b: 0 }); f.boite([-.03, e + .002, .01], [.09, .002, .07], 'uni', '#7a3ac0', { b: 0 }); f.boite([-.03, e + .003, -.03], [.11, .002, .018], 'uni', '#f0b83a', { b: 0 }); });
}

function murOuest(c) {
  const { f } = c;
  // écriteau sous le fusil, papier punaisé
  K.cadre(c, [3.08, 1.035, 4.72], 90, .98, .155, (x, W, H) => { const R = K.hasard(5); x.fillStyle = '#9a7068'; x.fillRect(0, 0, W, H); for (let i = 0; i < 60; i++) { x.fillStyle = `rgba(60,26,30,${.05 + R() * .12})`; x.fillRect(R() * W, R() * H, W * (.1 + R() * .4), 1 + R() * 2); } x.fillStyle = '#1c1018'; x.font = `bold ${H * .62 | 0}px "Arial Narrow", "Liberation Sans Narrow", Impact, sans-serif`; x.textAlign = 'center'; x.textBaseline = 'middle'; const t = 'SEULEMENT EN CAS D’URGENCE', k = Math.min(1, W * .94 / x.measureText(t).width); x.setTransform(k, 0, 0, 1, W / 2, H * .54); x.fillText(t, 0, 0); }, { b: .030, bois: '#35161a', px: 1024 });
  for (const s of [-1, 1]) bois(f, [3.10, 1.035, 4.72 + s * .510], [.042, .220, .052], '#35161a');
  K.ici(c, [3.08, 1.27, 3.955], 90, f => { f.boite([0, 0, .006], [.145, .190, .004], 'papier', '#d8a890', { b: 0 }); f.boite([0, .088, .010], [.048, .034, .008], 'papier', '#c84a2c', { b: .002 }); for (const [y, l] of [[.045, .105], [.020, .060], [-.005, .105], [-.030, .070], [-.055, .040]]) f.boite([(l - .105) / 2, y, .009], [l, .010, .002], 'uni', '#1c1420', { b: 0 }); });
  // corbeille grise à coins coupés, entre l'arche et la tablette
  const o = (a, k) => [[-a + k, -a], [a - k, -a], [a, -a + k], [a, a - k], [a - k, a], [-a + k, a], [-a, a - k], [-a, -a + k]], co = [3.31, 0, 1.06];
  debout(f, co, g => { profil(c, g, o(.135, .035), 0, .44, 'metal_peint', '#6c6684', { lisse: 10 }); profil(c, g, o(.150, .040), .44, .475, 'plastique', '#b89c88', { lisse: 10 }); }); f.boite([co[0], .4765, co[2]], [.20, .003, .20], 'uni', '#2c2836', { b: 0 }); c.col(3.16, 0, .91, 3.46, .47, 1.21, { vue: false, son: 'poubelle' });
  // tablette orangée, taillée en biseau par-dessous ; cadre appuyé
  K.ici(c, [3.08, .99, .545], 90, f => { cote(f, 0, g => profil(c, g, [[0, -.115], [.06, -.115], [.185, -.05], [.185, 0], [0, 0]], -.375, .375, 'veine', '#b04a20', { lisse: 5 })); f.la([-.10, .002, .10], [-13, 5, 0], g => { for (const s of [-1, 1]) { bois(g, [s * .170, .135, 0], [.026, .27, .022], '#241722'); bois(g, [0, .135 + s * .122, 0], [.366, .026, .022], '#241722'); } g.boite([0, .135, -.004], [.33, .23, .008], 'papier', '#1c1626', { b: 0 }); }); f.cyl([.16, .010, .10], [.33, .010, .13], .009, .009, 'plastique', '#c83a2c', { n: 7 }); f.boite([.27, .012, .06], [.09, .022, .05], 'plastique', '#3a2a52', { r: [0, 24, 0] }); });
  { const a = K.vers([3.08, .99, .545], 90, -.10, .002, .10), n = 13 * D; c.image([a[0] - Math.sin(n) * .133 + .004, a[1] + Math.cos(n) * .135, a[2]], 95, .315, .218, montagnes(['#8a88c8', '#4a4880', '#201e40'], ['#1c1a38', '#34305c'], '#b8b4e8'), { rx: -13, px: 256 }); }
  K.notes(c, [3.08, 1.47, .36], 90, [[-.05, .02, .12], [.12, -.06, .11]], 11);
}

function fusil(c) {
  const p = [3.08, 1.375, 4.80], an = 10, bo = '#4e2a28', cu = '#94401e', me = '#262232';
  K.ici(c, p, 90, f => f.la([0, 0, 0], [0, 0, an], g => { for (const x of [-.42, .33]) { bois(g, [x, -.02, .010], [.045, .13, .020], '#3a1c1c'); g.tube([[x, -.075, .015], [x, -.080, .080], [x, -.045, .098]], .008, 'metal', '#4a4458', { n: 6 }); } }));
  c.objet('fusil', p, 90, f => f.la([0, 0, .055], [0, 0, an], g => {
    profil(c, g, [[-.775, -.125], [-.755, -.142], [-.58, -.088], [-.44, -.062], [-.405, -.080], [-.375, -.108], [-.325, -.105], [-.315, -.060], [-.285, -.040], [-.06, -.036], [.28, -.020], [.335, -.004], [.340, .018], [-.24, .024], [-.33, .012], [-.42, .018], [-.52, .034], [-.765, .036]], -.023, .023, 'veine', bo, { lisse: 30 });
    g.boite([-.785, -.050, 0], [.028, .180, .052], 'cuir', '#c08632', { b: .006 }); g.boite([-.565, -.028, 0], [.105, .132, .056], 'cuir', cu, { b: .008 }); for (let i = 0; i < 5; i++) g.cyl([-.602 + i * .0185, -.055, .031], [-.602 + i * .0185, .010, .031], .0075, .0075, 'metal', '#c89a3e', { n: 6 }); g.boite([.215, .002, 0], [.075, .068, .056], 'cuir', cu, { b: .008 });
    g.cyl([-.30, .034, 0], [.02, .034, 0], .021, .019, 'metal', me, { n: 10 }); g.cyl([.02, .034, 0], [.775, .034, 0], .0145, .0095, 'metal', me, { n: 9 }); g.boite([.745, .049, 0], [.018, .016, .005], 'metal', me, { b: .001 }); g.boite([-.13, -.045, 0], [.13, .026, .030], 'metal', me, { b: .004 });
    g.boite([-.155, .040, .016], [.095, .020, .012], 'metal', '#a8a2b4', { b: .003 }); g.tube([[-.235, .034, .015], [-.245, .012, .045], [-.250, -.004, .054]], .006, 'metal', '#a8a2b4', { n: 6 }); g.boule([-.252, -.010, .056], .012, 'metal', '#a8a2b4', { n: 8 });
    g.tube([[-.325, -.055, 0], [-.300, -.088, 0], [-.245, -.090, 0], [-.215, -.045, 0]], .0045, 'metal', me, { n: 5 }); g.tube([[-.272, -.040, 0], [-.268, -.060, 0], [-.276, -.075, 0]], .004, 'metal', '#8a8498', { n: 5 });
    // lunette et ses colliers
    g.cyl([-.265, .096, 0], [.015, .096, 0], .0165, .0165, 'metal', '#322c42', { n: 12 }); g.cyl([-.345, .096, 0], [-.265, .096, 0], .0245, .0225, 'metal', '#322c42', { n: 12 }); g.cyl([.015, .096, 0], [.060, .096, 0], .0165, .028, 'metal', '#322c42', { n: 12 }); g.cyl([.060, .096, 0], [.115, .096, 0], .028, .028, 'metal', '#322c42', { n: 12 }); g.cyl([.1155, .096, 0], [.117, .096, 0], .022, .022, 'uni', '#5a6ab0', { n: 12 }); g.cyl([-.125, .096, 0], [-.125, .126, 0], .013, .012, 'metal', '#322c42', { n: 8 }); g.cyl([-.125, .096, 0], [-.125, .096, .030], .012, .012, 'metal', '#322c42', { n: 8 });
    for (const x of [-.215, -.035]) g.boite([x, .076, 0], [.026, .060, .044], 'metal_peint', '#7a4c34', { b: .006 });
  })); c.prise('fusil', [3.16, 1.36, 4.80], 'Fusil');
}

function bibliotheque(c) {
  const p = [3.08, 0, -.66], r = 90, l = 1.52, h = 1.74, d = .42, A = '#5e4468', B = '#7a4c50', e = .034, y0 = .50, X = [-l / 2 + .017, -.37, .36, l / 2 - .017];
  K.ici(c, p, r, f => {
    for (const x of [X[0], X[3]]) bois(f, [x, h / 2, d / 2], [e, h, d], A, { fil: 1 }); for (const x of [X[1], X[2]]) bois(f, [x, h / 2, d / 2 - .004], [e, h - .04, d - .01], A, { fil: 1 }); bois(f, [0, h - .02, d / 2 + .006], [l + .03, .045, d + .022], '#7c4e46'); bois(f, [0, .035, d / 2 - .01], [l - .04, .07, d - .03], '#241620'); bois(f, [0, h / 2, .010], [l - .02, h - .02, .016], B, { fil: 1 });
    const pl = (x0, x1, y, z = d - .012) => bois(f, [(x0 + x1) / 2, y, z / 2 + .008], [x1 - x0 - e, .026, z], '#8a5a50', { fil: 0 }); pl(X[0], X[1], y0); pl(X[1], X[2], y0); pl(X[2], X[3], y0); pl(X[0], X[1], .90); pl(X[0], X[1], 1.30); pl(X[2], X[3], .86); pl(X[2], X[3], 1.24); pl(X[1], X[2], .72);
    // étagères décalées du milieu
    const m = .02; bois(f, [m, 1.45, d / 2], [.026, .54, d - .02], A, { fil: 1 }); pl(X[1], m, 1.34); pl(m, X[2], 1.20); bois(f, [(X[1] + X[2]) / 2, .61, .10], [.69, .20, .02], '#1c121c', { fil: 0 });
    // bas : quatre portes, dont une qui s'ouvre
    const porte = (x, w) => { bois(f, [x, .285, d - .004], [w - .012, .40, .020], A, { fil: 1 }); f.boite([x + (x < 0 ? 1 : -1) * (w / 2 - .035), .33, d + .012], [.016, .07, .014], 'metal', '#7a7088', { b: .003 }); }; porte((X[0] + X[1]) / 2, X[1] - X[0] - .02); porte((X[2] + X[3]) / 2, X[3] - X[2] - .02); porte(.178, .345); bois(f, [-.003, .285, d / 2 - .02], [.020, .40, d - .05], '#241620', { fil: 1 });
    // pot à crayons sur sa soucoupe, feuilles
    f.cyl([.10, .733, .24], [.10, .740, .24], .060, .064, 'faience', '#c8a898', { n: 14 }); f.cyl([.10, .740, .24], [.10, .845, .24], .036, .038, 'plastique', '#2e2c48', { n: 12 }); for (const [x, z, a, b, k] of [[.09, .235, -.03, .02, '#e8dcd8'], [.11, .245, .025, .02, '#d8c8e0'], [.105, .23, .0, -.03, '#e0b0a0'], [.095, .25, -.015, .03, '#8a9ad8']]) f.cyl([x, .80, z], [x + a, .905, z + b], .005, .005, 'plastique', k, { n: 5 }); f.la([-.14, .735, .25], [0, 12, 0], g => g.boite([0, .004, 0], [.24, .006, .20], 'papier', '#ddd0dc', { b: 0 })); f.la([-.18, .741, .22], [0, -9, 0], g => g.boite([0, .003, 0], [.20, .004, .18], 'papier', '#c8b8d0', { b: 0 }));
    f.boite([-.10, .555, .28], [.34, .07, .20], 'plastique', '#14101c', { b: .008 });
    // livres appuyés du milieu : un bleu couché contre le montant, un bleu et blanc penché
    f.la([-.27, 1.353, .20], [0, 0, 10], g => g.boite([0, .125, 0], [.026, .25, .19], 'papier', '#2f6ac0', { b: .003 })); f.la([-.225, 1.353, .20], [0, 0, 16], g => g.boite([0, .11, 0], [.018, .22, .17], 'papier', '#7ab0e0', { b: .003 })); f.la([.17, 1.213, .20], [0, 0, -19], g => { g.boite([0, .15, 0], [.030, .30, .19], 'papier', '#2c4a94', { b: .003 }); g.boite([.003, .15, .002], [.018, .29, .19], 'papier', '#e8e0ec', { b: 0 }); });
  });
  const C = ['#e0c4b4', '#b85a30', '#c8b0c0', '#8a2c34', '#d89a70', '#5a4a9a'], L = (x, y, w, h, g, o) => K.livres(c, K.vers(p, r, x, y, .20), r, w, h, g, { dos: C, d: .19, trous: 0, ...o });
  L(-.73, 1.313, .15, .33, 3); L(-.73, .913, .17, .30, 6); L(-.72, .513, .24, .30, 9); L(.40, 1.253, .11, .32, 12); L(.40, .873, .13, .29, 15); L(.58, .513, .15, .28, 18); K.pile(c, K.vers(p, r, .60, .873, .22), 80, 3, 7);
  // dedans, derrière la porte : une boîte à chaussures et une pile de jeux
  K.ici(c, p, r, f => { f.boite([-.20, .135, .20], [.26, .12, .22], 'papier', '#7a5a48', { b: .004 }); f.boite([-.20, .20, .20], [.27, .02, .23], 'papier', '#5a3c34', { b: .004 }); f.boite([-.19, .235, .21], [.22, .045, .17], 'papier', '#3a5a8a', { r: [0, 8, 0] }); f.boite([-.19, .272, .20], [.20, .028, .15], 'papier', '#a8483a', { r: [0, -6, 0] }); });
  c.objet('porte-biblio', K.vers(p, r, -.353, .085, d + .006), r, f => { bois(f, [.170, .20, 0], [.336, .40, .020], A, { fil: 1 }); f.boite([.300, .245, .016], [.016, .07, .014], 'metal', '#7a7088', { b: .003 }); });
  c.fouille('biblio-salon', K.vers(p, r, -.18, .30, d + .03), 'Bibliothèque', { objet: 'porte-biblio', type: 'porte', sens: -1.6, texte: 'Des jeux de société, une boîte à chaussures pleine de photos sans date.' }); K.bloc(c, p, r, -l / 2, 0, 0, l / 2, h, d, { vue: true });
}

function arbreAChat(c, p, r) {
  const b = '#c49a72', t = '#c8a282'; K.ici(c, p, r, f => {
    bois(f, [0, .035, 0], [.74, .07, .48], b); f.boite([0, .073, 0], [.70, .008, .44], 'boucle', '#b89078', { b: .002 }); f.cyl([-.20, .07, .02], [-.20, .80, .02], .050, .050, 'paille', t, { n: 12 }); f.cyl([.16, .07, 0], [.16, .33, 0], .165, .165, 'boucle', '#c0a090', { n: 18 }); f.cyl([.16, .33, 0], [.16, .355, 0], .180, .176, 'veine', '#c08a4a', { n: 18 }); f.cyl([.12, .355, -.03], [.12, .97, -.03], .050, .050, 'paille', t, { n: 12 });
    // entrée en demi-lune rouge
    f.la([.16, .21, .167], [0, 0, 0], g => { const P = []; for (let i = 0; i <= 8; i++) { const a = Math.PI + i / 8 * Math.PI; P.push([Math.cos(a) * .065, Math.sin(a) * .065, 0]); } g.brut(P, P.map(() => [0, 0, 1]), P.map(q => [q[0], q[1]]), P.slice(2).map((_, i) => [0, i + 1, i + 2]), 'uni', '#a8302c'); });
    f.la([-.36, .775, .04], [0, 6, 4], g => { g.boite([0, 0, 0], [.50, .022, .26], 'boucle', '#5a5560', { b: .004 }); bois(g, [0, -.018, 0], [.52, .016, .28], b); g.tube([[-.25, .012, .13], [.25, .012, .13]], .010, 'veine', t, { n: 5 }); g.tube([[-.25, .012, -.13], [.25, .012, -.13]], .010, 'veine', t, { n: 5 }); });
    // plateau du haut : barreaux et coussin bleu
    const n = 8, R = .235, o = k => { const a = (k + .5) / n * Math.PI * 2; return [.0 + Math.cos(a) * R * 1.12, Math.sin(a) * R]; }; f.la([0, .97, 0], null, 1, g => { debout(g, [0, 0, 0], q => profil(c, q, Array.from({ length: n }, (_, k) => o(k)), 0, .03, 'veine', b, { lisse: 5 })); g.cyl([0, .03, 0], [0, .062, 0], .205, .19, 'velours', '#2f5a9c', { n: 16 }); const L = []; for (let k = 0; k <= n; k++) { const [x, z] = o(k); L.push([x, .135, z]); if (k < n) { g.cyl([x, .03, z], [x, .135, z], .010, .010, 'veine', t, { n: 5 }); const [x2, z2] = o(k + 1); g.cyl([(x + x2) / 2, .03, (z + z2) / 2], [(x + x2) / 2, .135, (z + z2) / 2], .007, .007, 'veine', t, { n: 5 }); } } g.tube(L, .013, 'veine', b, { n: 5 }); });
    // jouet pendu
    f.tube([[-.02, .97, .20], [-.02, .78, .21]], .003, 'uni', '#c8342c', { n: 4 }); f.boule([-.02, .755, .21], .026, 'velours', '#2c8a4a', { n: 8 });
  }); K.bloc(c, p, r, -.37, 0, -.24, .37, 1.08, .24, { vue: false });
}

function murEst(c) {
  const { f } = c, S = '#4c2e3e';
  // longue étagère épaisse au-dessus des meubles
  bois(f, [9.095, 1.435, 2.36], [.31, .062, 2.30], S); bois(f, [8.944, 1.436, 2.36], [.010, .066, 2.30], '#5a3024'); for (const z of [1.42, 3.30]) { bois(f, [9.235, 1.33, z], [.028, .20, .05], S); f.la([9.13, 1.35, z], [0, 0, 40], g => bois(g, [0, 0, 0], [.24, .03, .035], S)); }
  // au bout sud : pochette bleue debout, carnet à spirale derrière
  f.la([9.09, 1.467, 3.335], [-11, 6, 3], g => { g.boite([0, .135, 0], [.275, .27, .020], 'papier', '#1f5ad8', { b: .003 }); g.boite([.01, .245, .0115], [.23, .030, .002], 'uni', '#8a8ae0', { b: 0 }); }); f.la([9.07, 1.467, 3.235], [-7, -5, 0], g => { g.boite([.01, .14, 0], [.23, .28, .014], 'papier', '#b8622e', { b: .002 }); for (let i = 0; i < 14; i++) g.boite([-.108, .015 + i * .0192, 0], [.030, .008, .022], 'plastique', '#14101c', { b: .002 }); }); f.boite([9.06, 1.476, 3.42], [.20, .010, .045], 'plastique', '#6a6a98', { r: [0, 14, 0], b: .003 });
  // au bout nord : casier bleu, livres rose et magenta
  K.ici(c, [9.10, 1.467, 1.40], 0, f => { f.boite([0, .006, 0], [.25, .012, .22], 'plastique', '#2f3f9a', { b: .002 }); for (const s of [-1, 1]) f.boite([s * .121, .11, 0], [.010, .22, .22], 'plastique', '#3f5ac8', { b: .002 }); f.boite([0, .065, .106], [.24, .13, .010], 'plastique', '#2f3f9a', { b: .002 }); f.boite([0, .13, .070], [.215, .24, .030], 'papier', '#d8508a', { b: .003 }); f.boite([0, .145, .030], [.215, .27, .034], 'papier', '#c030b8', { b: .003 }); f.boite([0, .13, -.015], [.215, .24, .036], 'papier', '#e07aa0', { b: .003 }); f.boite([0, .14, -.06], [.21, .26, .030], 'papier', '#5a4ab0', { b: .003 }); });
  f.cyl([9.02, 1.473, 1.86], [9.05, 1.473, 1.98], .006, .006, 'plastique', '#e8e0f0', { n: 6 }); K.pile(c, [9.10, 1.467, 1.72], 84, 2, 33); f.boite([9.14, 1.505, 2.66], [.08, .076, .11], 'veine', '#5a3a4a', { b: .01 });
  // cadres : la grande image bleue, puis deux cadres étroits
  K.cadre(c, [9.25, 1.985, 2.80], -90, .42, .46, montagnes(['#4a5ac0', '#2c3684', '#161c4c'], ['#1a2050', '#5a6ac8'], '#a8b4f0'), { b: .070, bois: '#2c1a20' }); K.cadre(c, [9.25, 1.96, 1.62], -90, .22, .44, montagnes(['#5a3a70', '#2a1c40'], ['#241a3c', '#6a4a7a']), { b: .050, bois: '#2c1a20' }); K.cadre(c, [9.25, 1.98, 1.22], -90, .20, .40, montagnes(['#3a5a5a', '#1c2c38'], ['#1a2438', '#4a6a7a']), { b: .045, bois: '#3a2024' });
  f.tube([[9.24, 2.06, 3.30], [9.225, 2.07, 3.33]], .006, 'metal', '#a89ab8', { n: 5 }); f.tube([[9.232, 2.06, 3.325], [9.235, 1.86, 3.35], [9.236, 1.70, 3.31], [9.236, 1.62, 3.345]], .004, 'uni', '#4a4a90', { n: 4 });
  // meuble de la télévision : magnétoscope, cassettes, télécommande
  K.meuble(c, [9.25, 0, 1.96], -90, [1.52, .75, .61], { c: '#3c1f24', face: '#55292a', n: [3, 2], poignee: '#7a6a58' });
  K.ici(c, [8.92, .78, 1.62], -90, f => { f.boite([0, .050, 0], [.42, .09, .32], 'plastique', '#1a1826', { b: .006 }); f.boite([-.06, .066, .161], [.20, .030, .004], 'plastique', '#0a0a12', { b: .001 }); f.boite([.13, .058, .161], [.09, .022, .004], 'uni', '#20303a', { b: 0 }); for (let i = 0; i < 4; i++) f.boite([-.14 + i * .035, .026, .161], [.022, .010, .006], 'plastique', '#5a566a', { b: .001 }); for (let i = 0; i < 4; i++) f.la([-.05 + (i % 2) * .012, .108 + i * .026, .02], [0, i * 9 - 12, 0], g => { g.boite([0, 0, 0], [.19, .025, .105], 'plastique', '#14131e', { b: .003 }); g.boite([0, 0, .053], [.15, .017, .002], 'papier', ['#e6dccb', '#d8a04a', '#c8d0e0', '#d87a6a'][i], { b: 0 }); }); });
  f.la([8.72, .79, 1.98], [0, -70, 0], g => { g.boite([0, .008, 0], [.05, .020, .16], 'plastique', '#1a1826', { b: .005 }); for (let i = 0; i < 6; i++) g.boite([(i % 2 - .5) * .020, .019, -.05 + (i >> 1) * .024], [.012, .004, .012], 'plastique', i ? '#8a86a0' : '#c83a30', { b: .001 }); });
}

function television(c) {
  const p = [8.88, .78, 2.35], r = -90, N = '#161628', B = '#7a3826', h = .555; K.ici(c, p, r, f => {
    for (const x of [-.28, .28]) for (const z of [-.16, .19]) f.cyl([x, 0, z], [x, .022, z], .018, .018, 'plastique', '#0c0c14', { n: 8 });
    // caisse noire bombée, joues de bois
    cote(f, 0, g => profil(c, g, [[-.25, .022], [.22, .022], [.22, h - .015], [.17, h + .004], [.08, h + .008], [-.03, h - .012], [-.13, h - .055], [-.21, h - .13], [-.25, h - .22]], -.325, .325, 'plastique', N, { lisse: 45 })); for (const s of [-1, 1]) cote(f, s * .331, g => profil(c, g, [[-.225, .040], [.185, .040], [.185, .40], [.155, .455], [.09, .490], [.0, .488], [-.10, .450], [-.18, .385], [-.225, .30]], -.008, .008, 'veine', B, { lisse: 40 }));
    // façade : cadre épais autour du verre, colonne de réglages
    const z = .235; f.boite([0, .040, z], [.70, .046, .070], 'plastique', N, { b: .012 }); f.boite([0, .527, z], [.70, .076, .070], 'plastique', N, { b: .022 }); f.boite([-.330, .28, z], [.040, .47, .070], 'plastique', N, { b: .012 }); f.boite([.284, .28, z], [.132, .47, .070], 'plastique', N, { b: .012 }); f.boite([-.05, .278, .222], [.55, .44, .010], 'plastique', '#07070c', { b: 0 });
    f.boite([.284, .278, .2715], [.104, .41, .004], 'veine', '#6a3a26', { b: .001, fil: 1 }); for (const y of [.42, .325]) { f.cyl([.284, y, .272], [.284, y, .292], .030, .026, 'plastique', '#1c1a28', { n: 16 }); f.boite([.284, y, .294], [.007, .044, .010], 'metal', '#b8b0c0', { b: .002 }); } for (let i = 0; i < 6; i++) f.boite([.284, .235 - i * .024, .274], [.080, .009, .005], 'plastique', '#0c0c14', { b: .001 }); f.boite([-.05, .034, .271], [.09, .012, .003], 'metal', '#8a8498', { b: .001 });
  });
  c.image(K.vers(p, r, -.05, .278, .2305), r, .52, .39, (x, W, H) => { const g = x.createRadialGradient(W * .5, H * .5, H * .1, W * .5, H * .5, W * .62); g.addColorStop(0, '#0d0e18'); g.addColorStop(1, '#030308'); x.fillStyle = g; x.fillRect(0, 0, W, H); }, { nom: 'ecran-tele', emis: .02, px: 512 }); c.prise('tele', K.vers(p, r, -.05, .28, .25), 'Télévision');
}

function platine(c) {
  // buffet sombre : tiroir qui s'ouvre en haut, deux portes en bas ; caisson du tourne-disque dessus
  const p = [9.25, 0, 3.19], r = -90, l = .84, d = .58, A = '#643430', T = '#6a382c', b = '#84452a'; K.ici(c, p, r, f => {
    for (const x of [-.34, .34]) for (const z of [.08, .50]) { f.boite([x, .062, z], [.075, .124, .075], 'veine', '#1e1016', { b: .004, fil: 1 }); f.boite([x, .006, z], [.092, .012, .092], 'uni', '#8a5a40', { b: .002 }); }
    for (const s of [-1, 1]) bois(f, [s * (l / 2 - .012), .40, d / 2 - .01], [.024, .54, d - .03], A, { fil: 1 }); bois(f, [0, .40, .012], [l, .54, .02], A); bois(f, [0, .142, d / 2 - .005], [l + .03, .036, d], b); bois(f, [0, .455, d / 2 - .02], [l - .04, .018, d - .05], A); for (const s of [-1, 1]) { bois(f, [s * .200, .300, d - .030], [.392, .270, .022], T, { fil: 1 }); bois(f, [s * .200, .300, d - .017], [.31, .19, .008], A, { fil: 1 }); f.boite([s * .035, .33, d - .008], [.014, .06, .014], 'metal', '#a8804a', { b: .003 }); }
    // caisson : dessus de bois plus clair, façades, fente et plaque sur le côté
    bois(f, [0, .733, d / 2 + .002], [l + .02, .126, d + .012], T, { fil: 0, b: .010 }); bois(f, [0, .795, d / 2 + .002], [l + .036, .014, d + .028], '#8e563c', { fil: 0 }); f.boite([l / 2 + .011, .728, .30], [.004, .082, .46], 'uni', '#1c0e14', { b: 0 }); f.boite([l / 2 + .014, .728, .42], [.006, .062, .19], 'metal_peint', '#1f2450', { b: .002 }); for (const z of [.335, .505]) for (const y of [.708, .748]) f.boite([l / 2 + .018, y, z], [.003, .007, .007], 'metal', '#c8b8e8', { b: 0 });
    f.boite([-.16, .730, d + .010], [.40, .070, .006], 'toile', '#2a1c26', { b: .002 }); for (const x of [.16, .24, .32]) { f.cyl([x, .730, d + .008], [x, .730, d + .030], .020, .017, 'plastique', '#20182a', { n: 14 }); f.boite([x, .738, d + .031], [.004, .018, .003], 'uni', '#e0d0e0', { b: 0 }); }
    // plateau et touches
    f.cyl([.16, .802, .35], [.16, .814, .35], .178, .174, 'plastique', '#25222e', { n: 32 }); f.cyl([.16, .814, .35], [.16, .819, .35], .164, .164, 'cuir', '#3a3a48', { n: 32 }); f.boite([.355, .806, .32], [.070, .008, .26], 'plastique', '#1c1a26', { b: .003 }); for (let i = 0; i < 3; i++) f.boite([.355, .814, .235 + i * .062], [.050, .010, .036], 'plastique', '#b09ab8', { b: .003 });
    f.cyl([.345, .802, .115], [.345, .835, .115], .026, .022, 'metal', '#5a5668', { n: 14 });
    // deux pochettes debout à gauche du plateau
    f.la([-.36, .803, .20], [0, 0, 9], g => { g.boite([0, .125, 0], [.010, .25, .25], 'papier', '#2c4a9c', { b: .001 }); g.boite([-.016, .125, .01], [.010, .25, .25], 'papier', '#8a3a4a', { b: .001 }); });
  }); K.bloc(c, p, r, -l / 2, 0, 0, l / 2, .80, d, { vue: false });
  // tiroir : bac de bois, piles, tournevis, ticket
  c.objet('tiroir-buffet', K.vers(p, r, 0, .555, d - .030), r, f => { bois(f, [0, .008, 0], [l - .054, .176, .024], T); bois(f, [0, .008, .013], [l - .13, .11, .006], A); for (const s of [-1, 1]) f.cyl([s * .20, .008, .014], [s * .20, .008, .040], .013, .017, 'metal', '#a8804a', { n: 10 }); bois(f, [0, -.076, -.235], [l - .09, .010, .45], '#4a2c24'); for (const s of [-1, 1]) bois(f, [s * (l / 2 - .048), -.02, -.235], [.012, .115, .45], '#4a2c24'); bois(f, [0, -.02, -.455], [l - .09, .115, .012], '#4a2c24');
    for (let i = 0; i < 3; i++) f.cyl([-.24 + i * .035, -.061, -.14], [-.225 + i * .035, -.061, -.09], .009, .009, 'plastique', i ? '#c89a3e' : '#3a5a8a', { n: 8 }); f.cyl([-.06, -.060, -.17], [.02, -.060, -.11], .011, .011, 'plastique', '#c8342c', { n: 8 }); f.cyl([.02, -.060, -.11], [.10, -.060, -.05], .004, .004, 'metal', '#a8a2b4', { n: 6 }); f.la([.20, -.069, -.15], [0, 20, 0], g => g.boite([0, 0, 0], [.08, .002, .17], 'papier', '#e8dce0', { b: 0 })); f.la([-.10, -.058, -.32], [0, -8, 0], g => g.boite([0, 0, 0], [.20, .026, .15], 'papier', '#5a4a8a', { b: .003 })); });
  c.fouille('buffet-salon', K.vers(p, r, 0, .565, d + .02), 'Tiroir du buffet', { objet: 'tiroir-buffet', type: 'tiroir', sens: .30, texte: 'Des piles, un tournevis, un ticket de caisse illisible.' });
  // disque : sillons, étiquette rouge et repère pour voir tourner ; bras posé au bord
  const q = K.vers(p, r, .16, .820, .35); c.objet('disque', q, 0, f => { f.cyl([0, 0, 0], [0, .003, 0], .150, .150, 'plastique', '#0d0c14', { n: 36 }); for (const R of [.138, .118, .098, .080]) f.tour([0, .0030, 0], [[R + .003, 0], [R, .0008], [R - .003, 0]], 'plastique', '#2a2838', { n: 32 }); f.cyl([0, .003, 0], [0, .0042, 0], .056, .056, 'papier', '#b8341c', { n: 24 }); f.cyl([0, .0042, 0], [0, .0048, 0], .026, .026, 'papier', '#e0a04a', { n: 18 }); f.boite([.040, .0048, 0], [.018, .001, .012], 'uni', '#f0dcc0', { b: 0 }); f.boite([0, .0048, .041], [.026, .001, .005], 'uni', '#f0dcc0', { b: 0 }); f.cyl([0, .003, 0], [0, .016, 0], .0045, .0035, 'metal', '#c8c0d0', { n: 8 }); });
  c.objet('bras-platine', K.vers(p, r, .345, .840, .115), r, f => f.la([0, 0, 0], [0, -12, 0], g => { g.cyl([0, -.006, 0], [0, .010, 0], .016, .016, 'metal', '#a89ab0', { n: 12 }); g.tube([[0, .006, -.045], [0, .006, 0], [0, .005, .15], [-.018, .000, .205]], .0052, 'metal', '#c8bccc', { n: 7 }); g.cyl([0, .006, -.055], [0, .006, -.028], .013, .013, 'metal', '#5a5668', { n: 10 }); g.la([-.024, -.004, .222], [0, -18, 0], h => h.boite([0, 0, 0], [.018, .010, .040], 'plastique', '#d8d0dc', { b: .002 })); }));
  c.prise('platine', K.vers(p, r, .16, .84, .35), 'Tourne-disque');
}
