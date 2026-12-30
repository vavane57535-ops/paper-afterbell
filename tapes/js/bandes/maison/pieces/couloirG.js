// Le couloir de gauche (Daniel, Claire, Engel), et ce que les deux couloirs ont en commun : tapis rouge, tablettes à joues, écriteaux, tables étroites.
// Deux des quatre cubes du plafond ne font que briller : leur lumière est calculée ici sur chaque sommet (cuit) et suit l'interrupteur du couloir.
import * as K from './commun.js';
import { papier, feuille, MATS } from '../../../noyau/papier.js';
import { face, trousDe, segments, contour } from '../coque.js';
import { E1 as Y } from '../plan.js';
import { cuit, decoupe, livres } from './grenier.js';

const B = (f, p, t, col, o = {}) => f.boite(p, t, o.m || 'veine', col, { fil: t[1] >= t[0] && t[1] >= t[2] ? 1 : t[0] >= t[2] ? 0 : 2, b: .004, ...o });
const PL = 1024, MUR = '#7c4a3e', LAM = '#70432f', CREPI = MATS.indexOf('crepi');

/* ── images : une planche par couloir ; IM : { nom: [x, y, largeur, hauteur, dessin] } */
export const monts = (ciel, cols, astre, g = 1) => (x, l, h) => { const R = K.hasard(g * 37), G = x.createLinearGradient(0, 0, 0, h); G.addColorStop(0, ciel[0]); G.addColorStop(1, ciel[1]); x.fillStyle = G; x.fillRect(0, 0, l, h); if (astre) { x.fillStyle = astre; x.beginPath(); x.arc(l * (.25 + .5 * R()), h * .27, h * .09, 0, 7); x.fill(); } cols.forEach((c, i) => { const b = h * (.50 + i * .18), a = R() * 6, e = R() * 6; x.fillStyle = c; x.beginPath(); x.moveTo(0, h); for (let k = 0; k <= 26; k++) { const t = k / 26; x.lineTo(l * t, b - h * (.15 * Math.abs(Math.sin(t * 4 + a)) + .05 * Math.sin(t * 9 + e) + .03 * (R() - .5)) * (1.2 - i * .3)); } x.lineTo(l, h); x.fill(); }); };
export const bouquet = (fond, cols, g = 1) => (x, l, h) => { const R = K.hasard(g * 41); x.fillStyle = fond; x.fillRect(0, 0, l, h); x.strokeStyle = '#2f5a3c'; x.lineWidth = l * .014; for (let i = 0; i < 11; i++) { const a = l * (.18 + .64 * R()), b = h * (.16 + .36 * R()); x.beginPath(); x.moveTo(l * .5, h * .72); x.quadraticCurveTo(l * .5, h * .5, a, b); x.stroke(); x.fillStyle = cols[i % cols.length]; for (let k = 0; k < 6; k++) { x.beginPath(); x.arc(a + Math.cos(k * 1.05) * l * .042, b + Math.sin(k * 1.05) * l * .042, l * .036, 0, 7); x.fill(); } x.fillStyle = '#e8c65a'; x.beginPath(); x.arc(a, b, l * .026, 0, 7); x.fill(); } x.fillStyle = '#6a3a2a'; x.beginPath(); x.moveTo(l * .38, h * .66); x.lineTo(l * .62, h * .66); x.lineTo(l * .58, h * .92); x.lineTo(l * .42, h * .92); x.fill(); };
// écriteau : « Chambre » et le nom, lettres blanches tracées à la main sur le bois
const nomme = t => (x, l, h) => { x.clearRect(0, 0, l, h); x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineJoin = 'round'; ['Chambre', t].forEach((m, i) => { x.font = `400 ${h * .40}px Kalam, "Comic Sans MS", sans-serif`; const k = Math.min(1, l * .90 / x.measureText(m).width); x.save(); x.translate(l / 2, h * (.29 + i * .45)); x.scale(k, 1); x.strokeStyle = '#160a0a'; x.lineWidth = h * .055; x.strokeText(m, 0, 0); x.fillStyle = '#efe6e2'; x.fillText(m, 0, 0); x.restore(); }); };

/* ── tout ce que les deux couloirs partagent */
export function equiper(c, noms, IM, tapis) {
  const [x0, z0, x1, z1] = c.P.b, xm = (x0 + x1) / 2, IMG = [], L = [[xm, Y + 2.20, -6.4, .86, 4.4], [xm, Y + 2.20, 1.2, .74, 4.2], ...[-6.4, -2.4, 1.2, 4.9].map((z, i) => [xm, Y + 2.20, z, i % 2 ? .8 : 1.7, 3.1, [.72, .99]])], mat = papier({ emis: .02 });
  noms.forEach((n, i) => { IM['nom' + i] = [i * 256, 0, 256, 200, nomme(n)]; });
  const peint = x => { for (const k in IM) { const [a, b, l, h, fn] = IM[k]; x.save(); x.beginPath(); x.rect(a, b, l, h); x.clip(); x.translate(a, b); fn(x, l, h); x.restore(); } }, T = feuille(1, 1, peint, PL), matI = papier({ image: T, emis: .02 });
  globalThis.document?.fonts?.load?.('40px Kalam').then(() => { peint(T.image.getContext('2d')); T.needsUpdate = true; }).catch(() => { });
  // peau du sol et des murs, quadrillée pour bien prendre la lumière cuite ; mêmes matières que la coque
  const feu = c.brille(f => {
    for (const [k, w] of Object.entries({ o: { axe: 'x', pos: x0 + .004, n: 1 }, e: { axe: 'x', pos: x1 - .004, n: -1 }, n: { axe: 'z', pos: z0 + .004, n: 1 }, s: { axe: 'z', pos: z1 - .004, n: -1 } })) { const [d, a] = w.axe === 'x' ? [z0, z1] : [x0, x1], trous = trousDe(c.piece, k); for (let i = 0, N = Math.round((a - d) / .46); i < N; i++) face(f, { ...w, de: d + (a - d) * i / N, a: d + (a - d) * (i + 1) / N, y0: Y + .15, y1: Y + 2.65, base: Y, trous, bandes: [[.55, 'veine', LAM], [1.02, 'veine', LAM], [1.45, 'crepi', MUR], [1.95, 'crepi', MUR], [2.66, 'crepi', MUR]] });
      for (const [u, v] of segments({ de: d, a }, trous.filter(t => t.y - Y < .3))) for (let i = 0, N = Math.ceil((v - u) / .7), e = (v - u) / N; i < N; i++) for (const [y, h, ep, col] of [[.081, .166, .030, '#bd7f42'], [1.03, .046, .036, '#a3653f']]) { const m = u + e * (i + .5), sa = w.axe + (w.n > 0 ? '-' : '+'); if (w.axe === 'x') f.boite([w.pos + w.n * ep / 2, Y + y, m], [ep, h, e], 'veine', col, { fil: 2, b: 0, sauf: [sa, 'z-', 'z+'] }); else f.boite([m, Y + y, w.pos + w.n * ep / 2], [e, h, ep], 'veine', col, { fil: 0, b: 0, sauf: [sa, 'x-', 'x+'] }); }
      for (const t of trous) if (t.type === 'porte') contour(f, { ...t, l: t.l - .006, h: t.h - .003 }, w.n * ((t.ep || .16) / 2 + .016), '#d4c9de', .156, .032); }
    const [a, b, t0, t1] = tapis, X = [x0, a, (a + b) / 2, b, x1]; for (let i = 0, N = 46; i < N; i++) { const u = z0 + (z1 - z0) * i / N, v = z0 + (z1 - z0) * (i + 1) / N; for (let k = 0; k < 4; k++) f.quad([X[k], Y + .003, v], [X[k + 1], Y + .003, v], [X[k + 1], Y + .003, u], [X[k], Y + .003, u], 'planches', '#6e4030', { uv: [[X[k], v], [X[k + 1], v], [X[k + 1], u], [X[k], u]] }); }
    for (let i = 0, N = 46; i < N; i++) { const u = t0 + (t1 - t0) * i / N, v = t0 + (t1 - t0) * (i + 1) / N; for (let k = 1; k < 3; k++) f.quad([X[k], Y + .016, v], [X[k + 1], Y + .016, v], [X[k + 1], Y + .016, u], [X[k], Y + .016, u], 'boucle', '#78260f', { uv: [[X[k], v], [X[k + 1], v], [X[k + 1], u], [X[k], u]] }); }
    for (const [p, t] of [[[a, Y + .009, (t0 + t1) / 2], [.012, .015, t1 - t0]], [[b, Y + .009, (t0 + t1) / 2], [.012, .015, t1 - t0]], [[(a + b) / 2, Y + .009, t0], [b - a, .015, .012]], [[(a + b) / 2, Y + .009, t1], [b - a, .015, .012]]]) f.boite(p, t, 'boucle', '#54180b', { b: 0, sauf: ['y-'] });
    // murs : bruns et chauds à hauteur d'yeux, violets et presque noirs sous le plafond ; moucheture plus serrée
    for (let i = 0; i < f.n; i++) if (f.X[i * 4] === CREPI) { f.U[i * 2] *= 2.1; f.U[i * 2 + 1] *= 2.1; const t = Math.max(0, Math.min(1, (f.P[i * 3 + 1] - Y - 1.05) / 1.5)), k = t * t * (3 - 2 * t); [[134, 32], [75, 20], [55, 44]].forEach(([u, v], j) => { f.K[i * 4 + j] = u + (v - u) * k; }); }
    // sol et tapis : plus sombres entre deux lampes, comme des flaques de lumière qui se suivent
    for (let i = 0; i < f.n; i++) if (f.P[i * 3 + 1] < Y + .02 && f.N[i * 3 + 1] > .9) { const z = f.P[i * 3 + 2], d = Math.min(...[-6.4, -2.4, 1.2, 4.9].map(v => Math.abs(z - v))), k = 1.08 - .62 * Math.min(1, Math.max(0, (d - .5) / 1.2)); for (let j = 0; j < 3; j++) f.K[i * 4 + j] *= k; }
    cuit(f, [0, 0, 0], 0, 1, L);
  }, 1.2);
  c.anime(() => { mat.u.uEmis.value = matI.u.uEmis.value = feu.u.uEmis.value; });
  const o = {
    decor: fn => c.objet(c.piece + '-decor', [0, 0, 0], 0, q => { fn({ ...c, f: q }, q); cuit(q, [0, 0, 0], 0, 1, L); }, { mat }),
    mobile: (n, p, r, fn) => c.objet(n, p, r, q => { fn(q); cuit(q, p, r, 1, L); }, { mat }),
    plaque: (n, p, r, l, h) => IMG.push([n, p, r, l, h]),
    images() { c.objet(c.piece + '-images', [0, 0, 0], 0, q => { for (const [n, p, r, l, h] of IMG) { const [a, b, w, k] = IM[n], x = l / 2, y = h / 2, u = (s, t) => [(a + s * w) / PL, 1 - (b + (1 - t) * k) / PL]; q.la(p, Array.isArray(r) ? r : [0, r, 0], f => f.quad([-x, -y, 0], [x, -y, 0], [x, y, 0], [-x, y, 0], 'uni', '#d8c8a8', { uv: [u(0, 0), u(1, 0), u(1, 1), u(0, 1)] })); } cuit(q, [0, 0, 0], 0, 1, L); }, { mat: matI }).userData.m.userData.sansOmbre = 1; },
    // tablette murale à joues ; p au milieu, contre le mur, dessus de la planche
    tablette: (q, p, r, l, d = .21, col = '#94502a') => q.la(p, [0, r, 0], f => { B(f, [0, -.016, d / 2], [l, .032, d], col); for (const s of [-1, 1]) f.la([s * (l / 2 - .015), 0, 0], [0, -90, 0], g => decoupe(g, [[0, -.036], [d + .004, -.036], [d + .004, .006], [.04, .165], [0, .165]], .034, 'veine', col, { chant: '#a85c30' })); }),
    // écriteau de bois au nom de la chambre i ; p au milieu, contre le mur
    ecriteau(q, i, p, r) { q.la(p, [0, r, 0], f => { for (const s of [-1, 0, 1]) B(f, [0, s * .096, .014], [.35, .094, .022], ['#6e2a18', '#74301c', '#682614'][s + 1], { fil: 0 }); for (const s of [-1, 1]) B(f, [s * .165, 0, .020], [.036, .325, .032], '#8a3a1e'); }); o.plaque('nom' + i, K.vers(p, r, 0, 0, .0275), r, .29, .235); },
    // cadre au mur (ou penché sur une tablette : r = [bascule, angle, 0])
    cadre(q, n, p, r, l, h, col = '#6b3524') { const R = Array.isArray(r) ? r : [0, r, 0]; q.la(p, R, f => { for (const s of [-1, 1]) { B(f, [0, s * (h / 2 + .018), .014], [l + .072, .036, .028], col, { fil: 0 }); B(f, [s * (l / 2 + .018), 0, .014], [.036, h, .028], col, { fil: 1 }); } B(f, [0, 0, .004], [l, h, .008], '#2a1a16', { b: 0 }); }); const a = R[0] * Math.PI / 180; o.plaque(n, K.vers(p, R[1], 0, -Math.sin(a) * .010, Math.cos(a) * .010), R, l, h); },
    // petites feuilles punaisées, jaunies
    notes: (a, p, r, L, g) => K.notes(a, p, r, L.map(([x, y, t], i) => [x, y, t, undefined, ['#cfb184', '#d9c197', '#c89a54', '#bd9476', '#c7bfa0'][(i * 3 + g) % 5]]), g),
    // livre à plat
    livre: (q, p, r, col, t = [.20, .035, .27]) => q.la(p, [0, r, 0], f => { f.boite([0, t[1] / 2, 0], t, 'papier', col, { b: .003 }); f.boite([.006, t[1] / 2, .004], [t[0] - .006, t[1] * .72, t[2]], 'papier', '#ddd4c4', { b: 0 }); }),
    bouteille: (q, p, col, h = .27) => { q.tour(p, [[0, 0], [.034, 0], [.036, .01], [.036, h * .58], [.030, h * .68], [.014, h * .78], [.014, h * .9]], 'plastique', col, { n: 12 }); q.cyl([p[0], p[1] + h * .88, p[2]], [p[0], p[1] + h, p[2]], .017, .017, 'plastique', '#e8e2ea', { n: 10 }); },
    // carton : ruban blanc sur le dessus
    carton: (q, p, r, [l, h, d], col = '#b0783e') => q.la(p, [0, r, 0], f => { f.boite([0, h / 2, 0], [l, h, d], 'papier', col, { b: .004 }); f.boite([0, h - .022, 0], [l + .012, .044, d + .012], 'papier', '#9a6430', { b: .003 }); f.boite([0, h + .002, 0], [l + .016, .004, .045], 'papier', '#e2dad0', { b: 0 }); for (const s of [-1, 1]) f.boite([s * (l / 2 + .008), h - .05, 0], [.002, .10, .045], 'papier', '#e2dad0', { b: 0 }); }),
    // caisse à claire-voie, posée au sol : lattes debout, fond de planches et têtes de clou
    caisse(q, p, r, [l, h, d], col = '#8c4220') {
      q.la(p, [0, r, 0], f => {
        const n = 5; for (let i = 0; i < n; i++) B(f, [0, .035, -d / 2 + d / n * (i + .5)], [l - .03, .022, d / n - .008], i % 2 ? '#9a4c26' : '#8a4120', { fil: 0 });
        for (const x of [-.32, 0, .32]) for (const z of [-.30, .02, .32]) f.cyl([x * l + z * .04, .046, z * d], [x * l + z * .04, .051, z * d], .011, .009, 'metal', '#b8a49a', { n: 8 });
        for (const s of [-1, 1]) { for (let i = 0; i < 3; i++) B(f, [l * (i - 1) * .325, h / 2, s * d / 2], [l * .27, h - (i === 1 ? .012 : 0), .020], i % 2 ? col : '#7c3819', { fil: 1 }); for (let i = 0; i < 6; i++) B(f, [s * l / 2, h / 2, -d / 2 + d / 6 * (i + .5)], [.020, h - (i % 3 ? 0 : .014), d / 6 - .020], i % 2 ? '#7c3819' : col, { fil: 1 }); for (const y of [.07, h - .07]) { B(f, [0, y, s * (d / 2 - .018)], [l - .03, .035, .016], '#6e3014', { fil: 0 }); B(f, [s * (l / 2 - .018), y, 0], [.016, .035, d - .05], '#6e3014', { fil: 2 }); } }
      }); K.bloc(c, p, r, -l / 2, 0, -d / 2, l / 2, h, d / 2, { vue: false });
    },
    // table étroite contre le mur, bandeau plein sur le devant ; ouv [x, largeur, hauteur] : logement d'un tiroir
    table(q, p, r, [l, h, d], col, ouv) {
      q.la(p, [0, r, 0], f => {
        B(f, [0, h - .018, d / 2], [l + .03, .036, d + .012], col); for (const s of [-1, 1]) for (const z of [.03, d - .03]) B(f, [s * (l / 2 - .03), (h - .036) / 2, z], [.05, h - .036, .05], col, { fil: 1 }); const e = [[-l / 2 + .05, l / 2 - .05]]; if (ouv) { const [x, w, t] = ouv; e.splice(0, 1, [-l / 2 + .05, x - w / 2], [x + w / 2, l / 2 - .05]); B(f, [x, h - .056 - t, d / 2], [w + .03, .016, d - .02], '#4a2414', { fil: 0 }); for (const s of [-1, 1]) B(f, [x + s * (w / 2 + .008), h - .040 - t / 2, d / 2], [.016, t, d - .02], '#4a2414', { fil: 2 }); f.boite([x, h - .040 - t / 2, .012], [w, t, .010], 'uni', '#140c10', { b: 0 }); }
        for (const [a, b] of e) B(f, [(a + b) / 2, h - .115, d - .02], [b - a, .155, .020], col, { fil: 0 }); B(f, [0, h - .115, .012], [l - .10, .155, .016], col, { fil: 0 }); for (const s of [-1, 1]) B(f, [s * (l / 2 - .03), h - .115, d / 2], [.020, .155, d - .10], col, { fil: 2 });
      }); K.bloc(c, p, r, -l / 2, 0, 0, l / 2, h, d, { vue: false });
    },
    // tiroir mobile et sa fouille
    tiroir(nom, p, r, [l, h, d], col, titre, texte, contenu) { o.mobile(nom, p, r, f => { B(f, [0, 0, .009], [l - .006, h - .006, .018], col, { fil: 0 }); f.boite([0, 0, .026], [.11, .020, .018], 'metal', '#c8b088', { b: .005 }); const y = -h / 2 + .014; B(f, [0, y, -d / 2], [l - .03, .008, d], '#5a3020', { fil: 0, b: 0 }); for (const s of [-1, 1]) B(f, [s * (l / 2 - .020), y + h * .30, -d / 2], [.010, h * .60, d], '#5a3020', { fil: 2, b: 0 }); B(f, [0, y + h * .30, -d], [l - .03, h * .60, .010], '#5a3020', { fil: 0, b: 0 }); contenu(f, y + .005, -d / 2); }); c.fouille(nom, K.vers(p, r, 0, 0, .06), titre, { objet: nom, type: 'tiroir', sens: d - .05, texte }); },
  }; return o;
}

/* ── le couloir de gauche : on y entre par l'escalier ou la mezzanine (à l'est), les chambres sont à l'ouest */
export default c => {
  const [xo, zn, xe] = c.P.b, o = equiper(c, ['de Daniel', 'de Claire', 'd’Engel'], {
    lac: [0, 200, 320, 240, monts(['#2a3a78', '#d8804a'], ['#4a3a6a', '#2c3a52', '#1c2a34'], '#f0d8a0', 3)], bois: [320, 200, 240, 320, monts(['#1c4a5a', '#8ab8a0'], ['#3a6a5a', '#24503e', '#163428'], null, 8)], fleurs: [560, 200, 240, 300, bouquet('#cbb38a', ['#c23a34', '#d8d0e0', '#d8843a'], 2)], nuit: [0, 440, 320, 220, monts(['#141a44', '#3a4a8a'], ['#2a2a5a', '#1c1e40'], '#e8e4d0', 5)], soir: [800, 200, 200, 260, monts(['#6a2a4a', '#e8a050'], ['#7a3a3a', '#4a2430', '#2a1620'], '#ffe0a0', 11)],
  }, [xo + .46, xo + 1.37, -8.30, 6.55]);
  const OU = (z, y = 0) => [xo, Y + y, z], ES = (z, y = 0) => [xe, Y + y, z], T = 1.115; // contre le mur ouest (90) ou est (−90) ; T : dessus des tablettes
  o.decor((a, q) => {
    // au fond, dos à la fenêtre : le grand fauteuil pâle
    { const p = [xo + .392, Y, -8.36], col = '#c0a679'; q.la(p, f => {
      for (const s of [-1, 1]) { f.la([s * .305, .36, .43], [3, 0, 0], g => g.boite([0, 0, 0], [.13, .46, .74], 'crepi', col, { b: .022 })); for (const z of [.12, .74]) f.cyl([s * .29, 0, z], [s * .29, .14, z], .020, .026, 'veine', '#4a2416', { n: 8 }); }
      f.boite([0, .25, .43], [.50, .24, .70], 'crepi', '#ab936a', { b: .012 }); f.boite([0, .415, .47], [.485, .13, .66], 'crepi', col, { b: .035 });
      f.la([0, 0, .13], [-7, -90, 0], g => decoupe(g, [[-.11, .14], [.12, .14], [.125, .74], [.105, .81], [.06, .855], [0, .87], [-.06, .855], [-.10, .81], [-.115, .74]], .745, 'crepi', col));
    }); K.bloc(c, p, 0, -.37, 0, 0, .37, .84, .84, { vue: false }); }
    // le long du mur est : deux caisses à claire-voie, la table orange, l'arbuste sombre
    o.caisse(q, [xe - .258, Y, -6.27], 1.5, [.42, .33, .70]); o.caisse(q, [xe - .268, Y, -5.43], -3, [.42, .33, .70], '#84401f');
    o.table(q, ES(-4.36), -90, [1.22, .76, .30], '#b4622a', [0, .46, .13]); o.carton(q, [xe - .16, Y + .76, -4.76], 4, [.22, .15, .30]); o.bouteille(q, [xe - .11, Y + .76, -4.42], '#2f86b8'); o.livre(q, [xe - .16, Y + .76, -4.06], 12, '#7a2a3a'); o.livre(q, [xe - .155, Y + .795, -4.05], -6, '#d0a040', [.17, .028, .23]);
    K.topiaire(a, [xe - .24, Y, -3.27], 0, { h: 1.62, k: .92, pot: '#c2401f' });
    // tablettes à joues et écriteaux des trois chambres
    for (const [i, z, l, zt] of [[0, -7.39, .78, -7.98], [1, -2.24, 1.90, -3.40], [2, 4.86, 1.70, 3.80]]) { o.ecriteau(q, i, OU(z, 1.43), 90); o.tablette(q, OU(zt, T), 90, l); }
    livres(q, [xo + .015, Y + T, -2.56], 90, .52, .22, 4, .15); o.livre(q, [xo + .115, Y + T, -3.36], 84, '#2f5fa0'); o.livre(q, [xo + .115, Y + T + .035, -3.37], 101, '#c8862a', [.17, .028, .24]); o.cadre(q, 'fleurs', [xo + .13, Y + T + .125, -3.82], [-14, 90, 0], .15, .19, '#4a2418'); K.pile(a, [xo + .115, Y + T, -4.14], 90, 3, 6);
    { const p = [xo + .115, Y + T, 4.46]; q.tour(p, [[0, 0], [.045, 0], [.062, .05], [.048, .11], [.055, .13], [.045, .13]], 'crepi', '#8a3a24', { n: 12 }); for (let i = 0; i < 7; i++) { const t = i * .9, x = p[0] + Math.cos(t) * .055, z = p[2] + Math.sin(t) * .06, y = p[1] + .23 + .035 * (i % 3); q.tube([[p[0], p[1] + .12, p[2]], [(p[0] + x) / 2, y - .06, (p[2] + z) / 2], [x, y, z]], .004, 'uni', '#2f6a3c', { n: 3 }); q.boule([x, y, z], [.030, .024, .030], 'velours', i % 2 ? '#c8407a' : '#e07aa0', { n: 7 }); } }
    livres(q, [xo + .015, Y + T, 4.02], 90, .46, .21, 9, .15); o.cadre(q, 'soir', [xo + .13, Y + T + .115, 3.32], [-14, 90, 0], .14, .18, '#6a3420'); o.livre(q, [xo + .115, Y + T, 3.08], 92, '#8a2f3a');
    // murs ouest : cadres entre les portes, et une quatrième tablette
    o.cadre(q, 'nuit', OU(-5.36, 1.62), 90, .54, .37); o.cadre(q, 'fleurs', OU(-4.76, 1.60), 90, .30, .38, '#8a4a28'); o.tablette(q, OU(1.35, T), 90, 2.3); livres(q, [xo + .015, Y + T, 2.42], 90, .62, .23, 12, .15); K.pile(a, [xo + .115, Y + T, 1.52], 90, 4, 3); o.cadre(q, 'nuit', [xo + .13, Y + T + .11, 1.12], [-14, 90, 0], .24, .165, '#4a2418'); o.carton(q, [xo + .115, Y + T, .66], 90, [.28, .13, .17]); o.cadre(q, 'bois', OU(-.42, 1.62), 90, .33, .44); o.notes(a, OU(1.42, 1.78), 90, [[-.62, .02, .13], [-.40, -.05, .12], [-.16, .04, .14], [.10, -.03, .12], [.36, .05, .13]], 3);
    // murs est : affiche et notes au-dessus de la table orange, puis tout le long jusqu'à la mezzanine
    o.cadre(q, 'lac', ES(-5.62, 1.64), -90, .50, .37, '#4a2418'); o.cadre(q, 'soir', ES(-3.98, 1.66), -90, .32, .42, '#8a3a1e'); o.notes(a, ES(-4.78, 1.60), -90, [[-.30, .10, .13], [-.12, -.06, .14], [.08, .09, .12], [.26, -.03, .13], [-.33, -.12, .11]], 7);
    K.pendule(a, ES(-.42, 1.80), -90, .16, { h: 23, m: 40, c: '#5a2a1c' });
    o.table(q, ES(1.05), -90, [1.10, .74, .29], '#7a3a22'); o.carton(q, [xe - .15, Y + .74, .74], 90, [.36, .20, .24]); o.carton(q, [xe - .15, Y + .94, .76], 84, [.26, .13, .20], '#a06a38'); q.tour([xe - .14, Y + .74, 1.16], [[0, 0], [.040, 0], [.042, .10], [.036, .10], [.034, .01]], 'metal_peint', '#3f6a8a', { n: 12 }); for (const [x, z, k] of [[.05, .02, '#d0a030'], [-.06, .03, '#c23a34'], [.02, -.05, '#3a7a4a']]) q.cyl([xe - .14, Y + .75, 1.16], [xe - .14 + x, Y + .91, 1.16 + z], .004, .004, 'uni', k, { n: 5 }); o.livre(q, [xe - .15, Y + .74, 1.40], 80, '#3a5a8a'); o.notes(a, ES(1.05, 1.62), -90, [[-.34, .06, .14], [-.13, -.05, .13], [.09, .07, .14], [.30, -.04, .12]], 11);
    o.cadre(q, 'lac', ES(2.32, 1.64), -90, .50, .37, '#4a2418'); o.caisse(q, [xe - .255, Y, 2.36], 2, [.40, .32, .62], '#84401f'); for (const [x, z, k] of [[-.06, -.14, '#c8862a'], [.06, .02, '#a83a2c'], [-.04, .16, '#3f7a5a']]) q.boule([xe - .255 + x, Y + .125, 2.36 + z], .080, 'toile', k, { n: 11 });
    K.pateres(a, ES(3.36, 1.66), -90, 4, { c: '#6a3420' }); q.la([xe, Y + 1.62, 3.20], [0, -90, 0], f => { f.tube([[-.05, .02, .07], [0, .0, .075], [.05, .02, .07]], .022, 'tissu', '#7a2a24', { n: 7 }); f.la([0, -.36, .065], [2, 0, 0], g => g.boite([0, 0, 0], [.30, .72, .055], 'tissu', '#8a3228', { b: .025 })); f.boite([0, -.40, .096], [.012, .62, .004], 'tissu', '#4a1a18', { b: 0 }); }); K.balai(a, ES(3.86), -90, { g: 2 });
    K.topiaire(a, [xe - .21, Y, 4.46], 0, { h: 1.35, k: .84, pot: '#b8451f' });
    // au bout, sous un grand cadre : console étroite, vase et livres
    o.cadre(q, 'nuit', [(xo + xe) / 2, Y + 1.66, c.P.b[3]], 180, .80, .55); o.table(q, [(xo + xe) / 2, Y, c.P.b[3]], 180, [1.04, .74, .26], '#8a4622'); o.livre(q, [-3.72, Y + .74, 6.72], 8, '#6a4490'); o.livre(q, [-3.73, Y + .775, 6.72], -9, '#c23a34', [.18, .03, .23]); q.tour([-4.30, Y + .74, 6.72], [[0, 0], [.05, 0], [.085, .08], [.07, .19], [.035, .25], [.05, .29], [.04, .29]], 'faience', '#2f6a7a', { n: 16 });
  });
  o.tiroir('couloirG-tiroir', K.vers(ES(-4.36), -90, 0, .655, .300), -90, [.46, .13, .25], '#a5551f', 'Tiroir', 'Des bougies, une boîte d’allumettes, une bobine de fil.', (f, y, z) => { for (let i = 0; i < 3; i++) f.cyl([-.17, y + .012, z - .05 + i * .035], [-.02, y + .012, z - .055 + i * .040], .011, .011, 'plastique', '#e8dcc0', { n: 8 }); f.boite([.06, y + .012, z + .02], [.09, .022, .055], 'papier', '#b8321e', { r: [0, 18, 0], b: .002 }); f.cyl([.16, y, z - .02], [.16, y + .045, z - .02], .020, .020, 'toile', '#2f5fa0', { n: 10 }); });
  o.images();
};
