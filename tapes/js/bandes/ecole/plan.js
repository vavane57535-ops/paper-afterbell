// Plan de l'école : pièces, matières, ouvertures. Mètres ; entrée en z = 0, on avance vers -z, sol à y = 0, x vers l'est.
// Un mur passe toujours sur le bord commun de deux pièces : sa face intérieure est à EP de ce bord, sa face dehors à EXT.
export const EP = .10, EXT = .24, H = 3.4, HAUTE = 7.6, BASSE = 4.2;
// b : [x0, z0, x1, z1] ; h : plafond ; toit : haut du bâtiment à cet endroit ; murs : bandes [hauteur, matière, couleur, 'debout' (lames verticales)] de bas en haut
const B = (h, m, c, d) => [h, m, c, d], fin = (m, c, d) => B(99, m, c, d);
const COUL = [B(1.2, 'brique', '#6f93ad'), fin('crepi', '#e9ddc3')], COUL2 = { plinthe: '#2f3c55', lisse: '#d9a441' };
export const PIECES = {
  hall: { b: [-7, -11, 7, 0], h: 7.2, toit: HAUTE, murs: [B(1.25, 'planches', '#8a4f36', 1), fin('crepi', '#ecd9bd')], plinthe: '#4a2a22', lisse: '#6b3b28', sol: ['damier', '#cdbfa8'], plafond: ['platre', '#eadfcb'], fond: [1, .86, .66] },
  boucle_s: { b: [-18.6, -14.6, 18.6, -11], h: H, toit: HAUTE, murs: COUL, ...COUL2, sol: ['carrelage', '#bcae98'], plafond: ['dalle', '#e6e2d8'], fond: [1, .92, .78] },
  boucle_n: { b: [-18.6, -32.2, 18.6, -28.6], h: H, toit: BASSE, murs: COUL, ...COUL2, sol: ['carrelage', '#bcae98'], plafond: ['dalle', '#e6e2d8'], fond: [1, .92, .78] },
  boucle_o: { b: [-18.6, -28.6, -15, -14.6], h: H, toit: BASSE, murs: COUL, ...COUL2, sol: ['carrelage', '#bcae98'], plafond: ['dalle', '#e6e2d8'], fond: [1, .92, .78] },
  boucle_e: { b: [15, -28.6, 18.6, -14.6], h: H, toit: BASSE, murs: COUL, ...COUL2, sol: ['carrelage', '#bcae98'], plafond: ['dalle', '#e6e2d8'], fond: [1, .92, .78] },
  classe: { b: [-27.4, -21.6, -18.6, -11], h: H, toit: BASSE, murs: [B(1.05, 'planches', '#a0653f', 1), fin('crepi', '#ead9a8')], plinthe: '#54301f', lisse: '#6e3f27', sol: ['parquet', '#b07a4c'], plafond: ['dalle', '#e9e3d2'], fond: [1, .88, .62] },
  maths: { b: [-27.4, -32.2, -18.6, -21.6], h: H, toit: BASSE, murs: [B(1.05, 'planches', '#5c7f9c', 1), fin('crepi', '#d5dfe2')], plinthe: '#2f4257', lisse: '#3c566f', sol: ['parquet', '#9a7350'], plafond: ['dalle', '#e4e6e4'], fond: [.9, .95, 1] },
  musique: { b: [-15.2, -41.2, -5, -32.2], h: H, toit: BASSE, murs: [B(1.1, 'planches', '#6e3a30', 1), fin('crepi', '#cf8f7c')], plinthe: '#3a1d1a', lisse: '#4d2720', sol: ['parquet', '#8f5a3a'], plafond: ['dalle', '#dccfc6'], fond: [1, .72, .58] },
  coulisses: { b: [-15.2, -47.6, -5, -41.2], h: H, toit: BASSE, murs: [fin('brique', '#8d7a72')], plinthe: '#2a2326', sol: ['parquet', '#5f4636'], plafond: ['planches', '#5a4438'], fond: [1, .74, .6] },
  couloir_alice: { b: [-18.6, -49.2, -15.2, -32.2], h: H, toit: BASSE, murs: [B(1.2, 'brique', '#59506e'), fin('crepi', '#8f86a0')], plinthe: '#241f33', lisse: '#3b3350', sol: ['lino', '#6d6680'], plafond: ['dalle', '#8d8798'], fond: [.72, .66, 1] },
  alice: { b: [-22.4, -58.6, -11.4, -49.2], h: H, toit: BASSE, murs: [B(.95, 'planches', '#4d3342', 1), fin('toile', '#a07a8e')], plinthe: '#2a1a24', lisse: '#38222f', sol: ['planches', '#6d4a40'], plafond: ['platre', '#7d6f7e'], fond: [1, .66, .82] },
  gym: { b: [-5, -49.2, 16, -32.2], h: 7, toit: HAUTE, murs: [B(2.2, 'planches', '#b67b42', 1), fin('brique', '#e2d6bd')], plinthe: '#5a3a20', lisse: '#a8322a', sol: ['parquet', '#c98f52'], plafond: ['metal_peint', '#8d96a2'], fond: [1, .86, .64] },
  reserve: { b: [16, -38.6, 24, -32.2], h: H, toit: BASSE, murs: [fin('beton', '#b0aba6')], plinthe: '#5a5658', sol: ['beton', '#9b958f'], plafond: ['beton', '#a5a09b'], fond: [.9, .9, .95] },
  biblio: { b: [1, -28.6, 15, -14.6], h: 4.4, toit: 5.1, murs: [B(1.15, 'planches', '#6b3f2a', 1), fin('crepi', '#cfae7a')], plinthe: '#38201a', lisse: '#4a2a1e', sol: ['parquet', '#8a5836'], plafond: ['platre', '#dcc9a6'], fond: [1, .8, .52] },
  cantine: { b: [18.6, -32.2, 30.6, -17.6], h: H, toit: BASSE, murs: [B(1.2, 'carreaux', '#e08a4c'), fin('crepi', '#f0dba6')], plinthe: '#8a4a2a', lisse: '#a8552f', sol: ['carrelage', '#cfa584'], plafond: ['dalle', '#ebe2cd'], fond: [1, .86, .6] },
  cuisine: { b: [18.6, -17.6, 30.6, -11], h: H, toit: BASSE, murs: [B(2.0, 'faience', '#e3e9e6'), fin('platre', '#e9ebe6')], plinthe: '#6f8088', lisse: '#4d7f8c', sol: ['faience', '#a3b2b6'], plafond: ['dalle', '#e2e6e6'], fond: [.88, 1, 1] },
  infirmerie: { b: [13.6, -11, 22, -4], h: H, toit: HAUTE, murs: [B(1.44, 'carreaux', '#b5ddd6'), fin('crepi', '#edf1ea')], plinthe: '#5f8f8a', lisse: '#4f9a90', sol: ['lino', '#a9c4bf'], plafond: ['dalle', '#e8ecea'], fond: [.86, 1, .96] },
  direction: { b: [7, -11, 13.6, -4], h: H, toit: HAUTE, murs: [B(1.15, 'planches', '#5e3424', 1), fin('toile', '#7f8f62')], plinthe: '#301a14', lisse: '#40231a', sol: ['parquet', '#7d4d30'], plafond: ['platre', '#ddd2b8'], fond: [1, .82, .56] },
  info: { b: [-13.6, -11, -7, -4], h: H, toit: HAUTE, murs: [B(1.05, 'metal_peint', '#43597a'), fin('crepi', '#b9c4d2')], plinthe: '#232f45', lisse: '#2c3c58', sol: ['lino', '#6f7c92'], plafond: ['dalle', '#d2d8e0'], fond: [.74, .86, 1] },
  toilettes: { b: [-18.6, -11, -13.6, -4], h: H, toit: HAUTE, murs: [B(1.8, 'carreaux', '#93c1c4'), fin('platre', '#e2e8e4')], plinthe: '#47787c', lisse: '#3d6c72', sol: ['faience', '#8fa9ae'], plafond: ['dalle', '#dfe5e4'], fond: [.82, 1, 1] },
};
export const NOMS = Object.keys(PIECES);
// régions à ciel ouvert ; tout le reste est « dehors »
export const PATIO = [-15, -28.6, 1, -14.6], COUR = [-22, 0, 26, 16.4], RUE = [-40, 16.4, 44, 26];
export const FACADE = { brique: '#b0614a', soubassement: '#a59c92', patio: '#c08a68', toit: '#4a4550', cadre: '#e9e2d2' };
export const MURAL_ABANDON = { ombre: [.70, .66, .60] }; // l'école vidée : mêmes couleurs, ternies

// pièce (ou région) qui contient un point du plan
export function lieu(x, z) { for (const k of NOMS) { const [a, b, c, d] = PIECES[k].b; if (x > a && x < c && z > b && z < d) return k; } const p = PATIO; return x > p[0] && x < p[2] && z > p[1] && z < p[3] ? 'patio' : z > -4 ? 'cour' : 'dehors'; }
export const toitDe = (x, z) => PIECES[lieu(x, z)]?.toit || 0;

/* Ouvertures. axe 'x' : mur x = pos, on glisse sur z ; axe 'z' : mur z = pos, on glisse sur x. c : milieu, l largeur, y bas, h hauteur. a : côté des petites coordonnées, b : l'autre.
   porte : modele, battants 1 ou 2, vers (pièce où elle s'ouvre), gond ±1 (bout où elle tourne, pour un seul battant) ; fenetre : nx × ny carreaux */
const porte = (id, axe, pos, c, l, h, a, b, modele, o = {}) => ({ id, type: 'porte', axe, pos, c, l, y: 0, h, a, b, modele, battants: l > 1.6 ? 2 : 1, gond: -1, ...o });
const fen = (id, axe, pos, c, l, y0, y1, a, b, o = {}) => ({ id, type: 'fenetre', axe, pos, c, l, y: y0, h: y1 - y0, a, b, nx: Math.max(2, Math.round(l / .8)), ny: Math.max(2, Math.round((y1 - y0) / .85)), ...o });
export const OUVERTURES = [
  porte('hall', 'z', 0, 0, 3, 2.9, 'hall', 'cour', 'entree', { vers: 'hall' }),
  { id: 'hall_couloir', type: 'libre', axe: 'z', pos: -11, c: 0, l: 6, y: 0, h: 2.95, a: 'boucle_s', b: 'hall' },
  { id: 'coin_no', type: 'libre', axe: 'z', pos: -14.6, c: -16.8, l: 3.0, y: 0, h: 2.9, a: 'boucle_o', b: 'boucle_s' },
  { id: 'coin_ne', type: 'libre', axe: 'z', pos: -28.6, c: 16.8, l: 3.0, y: 0, h: 2.9, a: 'boucle_n', b: 'boucle_e' },
  { id: 'passe_plat', type: 'trou', axe: 'z', pos: -17.6, c: 26, l: 6.4, y: 1.02, h: 1.28, a: 'cantine', b: 'cuisine' },
  porte('patio_n', 'z', -28.6, -7, 1.9, 2.3, 'boucle_n', 'patio', 'jardin', { vers: 'patio' }), porte('patio_s', 'z', -14.6, -7, 1.9, 2.3, 'patio', 'boucle_s', 'jardin', { vers: 'patio' }),
  porte('biblio_n', 'z', -28.6, 8, 1.9, 2.3, 'boucle_n', 'biblio', 'biblio', { vers: 'biblio' }), porte('biblio_s', 'z', -14.6, 8, 1.9, 2.3, 'biblio', 'boucle_s', 'biblio', { vers: 'biblio' }),
  porte('cf_no', 'z', -28.6, -16.8, 2.4, 2.6, 'boucle_n', 'boucle_o', 'coupe_feu', { vers: 'boucle_n' }), porte('cf_se', 'z', -14.6, 16.8, 2.4, 2.6, 'boucle_e', 'boucle_s', 'coupe_feu', { vers: 'boucle_e' }),
  porte('couloir_alice', 'z', -32.2, -16.9, 2.2, 2.4, 'couloir_alice', 'boucle_n', 'sombre', { vers: 'couloir_alice' }),
  porte('musique', 'z', -32.2, -12.4, 1.1, 2.12, 'musique', 'boucle_n', 'classe', { vers: 'musique', col: '#a5483a' }),
  porte('gym', 'z', -32.2, 1.6, 1.9, 2.4, 'gym', 'boucle_n', 'gym', { vers: 'gym' }), porte('gym_e', 'z', -32.2, 12, 1.9, 2.4, 'gym', 'boucle_n', 'gym', { vers: 'gym' }),
  porte('reserve', 'z', -32.2, 17.3, 1.1, 2.12, 'reserve', 'boucle_n', 'service', { vers: 'reserve' }),
  porte('toilettes', 'z', -11, -15.6, 1.1, 2.12, 'boucle_s', 'toilettes', 'wc', { vers: 'toilettes' }), porte('info', 'z', -11, -10.2, 1.1, 2.12, 'boucle_s', 'info', 'classe', { vers: 'info', col: '#43597a' }),
  porte('direction', 'z', -11, 10.2, 1.1, 2.12, 'boucle_s', 'direction', 'bureau', { vers: 'direction' }), porte('infirmerie', 'z', -11, 16, 1.1, 2.12, 'boucle_s', 'infirmerie', 'soin', { vers: 'infirmerie' }),
  porte('maths', 'x', -18.6, -29.8, 1.1, 2.12, 'maths', 'boucle_n', 'classe', { vers: 'maths', col: '#3f6a8c' }), porte('classe', 'x', -18.6, -13.4, 1.1, 2.12, 'classe', 'boucle_s', 'classe', { vers: 'classe', gond: 1, col: '#a8683a' }),
  porte('cantine', 'x', 18.6, -30.4, 1.9, 2.3, 'boucle_n', 'cantine', 'cantine', { vers: 'cantine' }), porte('cantine_s', 'x', 18.6, -20.2, 1.9, 2.3, 'boucle_e', 'cantine', 'cantine', { vers: 'cantine' }),
  porte('cuisine', 'x', 18.6, -13.5, 1.1, 2.12, 'boucle_s', 'cuisine', 'service', { vers: 'cuisine' }), porte('classe_maths', 'z', -21.6, -20, 1.1, 2.12, 'maths', 'classe', 'classe', { vers: 'classe', col: '#8a5a38' }),
  porte('coulisses', 'z', -41.2, -13.6, 1.1, 2.12, 'coulisses', 'musique', 'service', { vers: 'coulisses' }), porte('coulisses_o', 'x', -15.2, -44.6, 1.1, 2.12, 'couloir_alice', 'coulisses', 'service', { vers: 'coulisses' }),
  porte('alice', 'z', -49.2, -16.9, 1.5, 2.46, 'alice', 'couloir_alice', 'alice', { vers: 'couloir_alice' }),
  porte('gym_coulisses', 'x', -5, -46.2, 1.1, 2.12, 'coulisses', 'gym', 'service', { vers: 'coulisses' }), porte('gym_reserve', 'x', 16, -35.6, 1.1, 2.12, 'gym', 'reserve', 'service', { vers: 'reserve' }),
  porte('secours', 'z', -49.2, .4, 1.9, 2.4, 'dehors', 'gym', 'secours', { vers: 'dehors' }),
  porte('cuisine_cantine', 'z', -17.6, 20, 1.1, 2.12, 'cantine', 'cuisine', 'service', { vers: 'cuisine' }), porte('livraison', 'x', 30.6, -13, 1.1, 2.12, 'cuisine', 'dehors', 'service', { vers: 'cuisine' }),
  porte('hall_info', 'x', -7, -9.4, 1.1, 2.12, 'info', 'hall', 'service', { vers: 'info' }), porte('hall_direction', 'x', 7, -9.4, 1.1, 2.12, 'hall', 'direction', 'bureau', { vers: 'direction' }), porte('direction_infirmerie', 'x', 13.6, -9.4, 1.1, 2.12, 'direction', 'infirmerie', 'soin', { vers: 'infirmerie' }),
  // fenêtres
  ...[-13, -10.2, -3.8, -1].flatMap((c, i) => [fen('pn' + i, 'z', -28.6, c, 2.4, .95, 2.75, 'boucle_n', 'patio'), fen('ps' + i, 'z', -14.6, c, 2.4, .95, 2.75, 'patio', 'boucle_s')]),
  ...[-26.4, -23.2, -20, -16.8].map((c, i) => fen('po' + i, 'x', -15, c, 2.5, .95, 2.75, 'boucle_o', 'patio')), ...[-26, -21.6, -17.2].map((c, i) => fen('bi' + i, 'x', 1, c, 2.8, .9, 3.3, 'patio', 'biblio')),
  ...[-19.4, -16.3, -13.2].map((c, i) => fen('cl' + i, 'x', -27.4, c, 2.2, 1, 2.75, 'dehors', 'classe')), ...[-30, -26.9, -23.8].map((c, i) => fen('ma' + i, 'x', -27.4, c, 2.2, 1, 2.75, 'dehors', 'maths')),
  fen('al0', 'x', -22.4, -56, 1.8, 1, 2.6, 'dehors', 'alice'), fen('al1', 'x', -22.4, -52, 1.8, 1, 2.6, 'dehors', 'alice'), fen('al2', 'z', -58.6, -14.4, 1.8, 1, 2.6, 'dehors', 'alice'),
  ...[.4, 5.2, 10, 14].flatMap((c, i) => [fen('gn' + i, 'z', -49.2, c, 3, 4.5, 6.2, 'dehors', 'gym', { nx: 4 }), fen('gs' + i, 'z', -32.2, c, 3, 4.6, 6.2, 'gym', 'toits', { nx: 4 })]),
  ...[-29.8, -26.2, -22.6, -19.6].map((c, i) => fen('ca' + i, 'x', 30.6, c, 2.4, .9, 2.8, 'cantine', 'dehors')), fen('cu0', 'x', 30.6, -15.6, 1.4, 1.3, 2.6, 'cuisine', 'dehors'),
  fen('ha0', 'z', 0, -4.7, 1.9, .9, 2.75, 'hall', 'cour'), fen('ha1', 'z', 0, 4.7, 1.9, .9, 2.75, 'hall', 'cour'), ...[-4.4, 0, 4.4].map((c, i) => fen('hh' + i, 'z', 0, c, 2.6, 4, 6.5, 'hall', 'cour', { ny: 3 })),
  fen('to0', 'z', -4, -16.1, 1.6, 1.9, 2.7, 'toilettes', 'cour', { depoli: true, ny: 1 }), fen('in0', 'z', -4, -10.3, 2.6, 1, 2.75, 'info', 'cour'), fen('di0', 'z', -4, 10.3, 3.4, .8, 2.85, 'direction', 'cour'), fen('if0', 'z', -4, 18.4, 2.8, .85, 2.8, 'infirmerie', 'cour'),
];
export const OUV = Object.fromEntries(OUVERTURES.map(t => [t.id, t]));
// Escaliers du hall : 20 marches de chaque côté, qui montent vers -z jusqu'à la galerie
export const HALL = { x: 5.84, l: 2.12, z0: -2.2, pas: .30, marche: .18, n: 20, galerie: 3.6, bord: -8.2, rampe: 4.80, dessous: 3.4 };
// Néons et suspensions : [x, z, lacet°] ; chaque ligne est une lampe (une lumière) et peut porter plusieurs tubes
export const LAMPES = {
  boucle_s: [[-14.6, -12.8], [-7, -12.8], [0, -12.8], [7, -12.8], [14.6, -12.8]].map(p => ({ t: 'neon', p })), boucle_n: [[-14.6, -30.4], [-7, -30.4], [0, -30.4], [7, -30.4], [14.6, -30.4]].map(p => ({ t: 'neon', p })),
  boucle_o: [[-16.8, -26], [-16.8, -21.6], [-16.8, -17.2]].map(p => ({ t: 'neon', p, r: 90 })), boucle_e: [[16.8, -26], [16.8, -21.6], [16.8, -17.2]].map(p => ({ t: 'neon', p, r: 90 })),
  classe: [{ t: 'neon', p: [-25.0, -16.4], r: 90, deux: 2.6 }, { t: 'neon', p: [-21.0, -16.4], r: 90, deux: 2.6 }], maths: [{ t: 'neon', p: [-25.0, -27.0], r: 90, deux: 2.6 }, { t: 'neon', p: [-21.0, -27.0], r: 90, deux: 2.6 }],
  musique: [{ t: 'neon', p: [-12.4, -36.8], r: 90, deux: 2.2 }, { t: 'neon', p: [-7.8, -36.8], r: 90, deux: 2.2 }], coulisses: [{ t: 'neon', p: [-10, -44.4] }], couloir_alice: [[-16.9, -36], [-16.9, -41], [-16.9, -46]].map(p => ({ t: 'neon', p, r: 90 })),
  alice: [{ t: 'cloche', p: [-16.4, -53.4], y: 2.35 }], gym: [[1.6, -44.4], [10.4, -44.4], [1.6, -37], [10.4, -37]].map(p => ({ t: 'projo', p })), reserve: [{ t: 'neon', p: [20.2, -35.0] }],
  biblio: [{ t: 'cloche', p: [3.4, -21.6], y: 3.0, autres: [[3.4, -26], [3.4, -17.2]] }, { t: 'cloche', p: [8, -24.6], y: 3.0, autres: [[8, -18.6]] }, { t: 'cloche', p: [12.3, -21.6], y: 3.0, autres: [[12.3, -27.1], [12.3, -16.1]] }],
  cantine: [{ t: 'cloche', p: [22.4, -25.9], y: 2.5, autres: [[22.4, -30.2], [22.4, -21.6]] }, { t: 'cloche', p: [26.8, -25.9], y: 2.5, autres: [[26.8, -30.2], [26.8, -21.6]] }], cuisine: [{ t: 'neon', p: [22, -14.4] }, { t: 'neon', p: [27, -14.4] }],
  infirmerie: [{ t: 'neon', p: [16.6, -7.4], r: 90, deux: 1.4 }, { t: 'neon', p: [20, -7.4], r: 90, deux: 1.4 }], direction: [{ t: 'cloche', p: [10.3, -7.6], y: 2.55 }], info: [{ t: 'neon', p: [-10.3, -7.4], deux: 1.6 }], toilettes: [{ t: 'neon', p: [-15.7, -7.5], r: 90 }],
  hall: [{ t: 'lustre', p: [-2.6, -4.6], y: 5.3 }, { t: 'lustre', p: [2.6, -4.6], y: 5.3 }, { t: 'plafonnier', p: [0, -9.6], y: 3.4, autres: [[-2.2, -9.6], [2.2, -9.6]] }],
};
export const FORCES = { neon: [1.55, 10.5, '#ffefd2'], cloche: [1.8, 10, '#ffd9a4'], projo: [3.4, 17, '#fff0d2'], lustre: [2.6, 14, '#ffdca8'], plafonnier: [1.3, 9, '#ffdca8'] };
// Cachettes : casiers vides glissés entre les blocs, armoires, tables à nappe. ry : lacet° du meuble (0 = face vers +z)
const casier = (id, piece, x, z, ry) => ({ id, type: 'casier', piece, p: [x, z], ry, titre: 'Casier vide' });
export const CACHETTES = [
  casier('casier-gym', 'boucle_n', -6.3, -31.85, 0), casier('casier-gym-est', 'boucle_n', 10.35, -31.85, 0), casier('casier-nord-est', 'boucle_n', 14.75, -28.95, 180), casier('casier-patio', 'boucle_s', 1.2, -14.25, 0), casier('casier-sud-est', 'boucle_s', 14.75, -14.25, 0),
  casier('casier-info', 'boucle_s', -9.1, -11.35, 180), casier('casier-direction', 'boucle_s', 9, -11.35, 180), casier('casier-ouest', 'boucle_o', -18.25, -21.9, 90), casier('casier-cantine', 'boucle_e', 18.25, -23.9, -90), casier('casier-biblio', 'boucle_e', 15.35, -21.6, 90),
  { id: 'armoire-classe', type: 'armoire', piece: 'classe', p: [-22, -21.17], ry: 0, titre: 'Armoire' }, { id: 'armoire-maths', type: 'armoire', piece: 'maths', p: [-24.4, -22.03], ry: 180, titre: 'Armoire' }, { id: 'armoire-direction', type: 'armoire', piece: 'direction', p: [13.17, -5], ry: -90, titre: 'Armoire' },
  { id: 'table-gym', type: 'table', piece: 'gym', p: [13.4, -46.0], ry: 0, titre: 'Sous la nappe' }, { id: 'table-cantine', type: 'table', piece: 'cantine', p: [29.2, -24.4], ry: 90, titre: 'Sous la nappe' }, { id: 'table-musique', type: 'table', piece: 'musique', p: [-13.9, -40.2], ry: 0, titre: 'Sous la nappe' },
];
export const PLATINES = [{ id: 'gym', piece: 'gym', p: [-3.2, -36.4], y: .9, ry: 90, titre: 'Platine du gymnase' }, { id: 'musique', piece: 'musique', p: [-5.55, -36.4], y: 0, ry: -90, titre: 'Tourne-disque' }, { id: 'cantine', piece: 'cantine', p: [19.15, -23.6], y: 0, ry: 90, titre: 'Tourne-disque' }];
// Points utiles : { p: [x, y, z], l: regard en radians (0 = vers -z) }
const R = (x, z, l = 0, y = 0) => ({ p: [x, y, z], l: l * Math.PI / 180 });
export const REPERES = { hall: R(0, -2.6), galerie: R(0, -9.6, 180, 3.6), boucle_s: R(-2, -12.8, 90), boucle_o: R(-16.8, -20, 0), boucle_n: R(-6, -30.4, -90), boucle_e: R(16.8, -20, 0), patio: R(-7, -20.6), classe: R(-19.6, -12.6, 60), maths: R(-19.6, -30.8, 120), musique: R(-12.4, -33.4), coulisses: R(-13.6, -42.4, -40), couloir_alice: R(-16.9, -33.6), alice: R(-16.9, -50.4), gym: R(1.6, -33.6), scene: R(-3.4, -38.9, -90, .9), reserve: R(17.3, -33.2, -40), biblio: R(8, -27.4, 180), cantine: R(19.8, -30.4, -90), cuisine: R(20, -16.6, -120), infirmerie: R(16, -10, 180), direction: R(10.2, -10, 180), info: R(-10.2, -10, 180), toilettes: R(-15.6, -10, 180), cour: R(0, 8), parvis: R(0, 1.6), secours: R(.4, -50.8, 180), livraison: R(32, -13, 90) };
