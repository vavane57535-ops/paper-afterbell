// Plan de la maison de Daniel, d'après les captures fournies. Tout est en mètres : +x est, +z sud (façade), y vers le haut.
// Les pièces, les ouvertures et les lampes viennent d'ici ; la coque, la navigation, la visibilité et l'acoustique s'en servent toutes.
export const E1 = 3.05, E2 = 5.90, TERRAIN = -.45, MUR = .16, EXT = .20; // sols de l'étage et du grenier, niveau du jardin, épaisseurs
export const FAITAGE = 9.40, PENTE = .646; // toit du grenier : hauteur au centre, pente de chaque côté

// Bandes de couleur des murs, du bas vers le haut : [hauteur du haut de la bande, matière, couleur]
const BAS = '#7d6494', MIL = '#5049a0', HT = '#6e5686', PL = '#5c2b24';
const deux = [[.24, 'veine', PL], [.70, 'crepi', BAS], [1.78, 'crepi', MIL], [9, 'crepi', HT]];
const unis = (c, pl = '#3a2a2e') => [[.22, 'veine', pl], [9, 'crepi', c]];
const lambris = [[.16, 'veine', '#c98f52'], [1.02, 'veine', '#7d4f3c'], [9, 'crepi', '#a26a5c', '#2a1c3c']]; // quatrième valeur : la couleur en haut de la bande (dégradé)
const fondHall = [[.24, 'veine', PL], [.70, 'crepi', '#a592b8'], [1.78, 'crepi', '#9088c6'], [9, 'crepi', '#c6b5d4', '#6e5686']];
/* b : [x0, z0, x1, z1] ; y, h : sol et plafond ; murs, ou murs par côté (n s o e) ; sans : côtés ouverts ; sol [matière, couleur, sens du fil] ; amb : lumière de fond la nuit, lampes éteintes */
export const PIECES = {
  hall:       { titre: 'le hall', b: [-2.92, .90, 2.92, 6.85], y: 0, h: 2.85, murs: deux, sans: 'n', sol: ['planches', '#a8764a', 0], plafond: ['crepi', '#6d51a0'], zone: [6, .55] },
  cage:       { nom: 'hall', titre: 'le hall', b: [-2.92, -2.82, 2.92, .90], y: 0, h: 5.70, murs: { d: deux, n: fondHall }, sans: 's', sol: ['planches', '#a8764a', 0], plafond: ['crepi', '#6d51a0'] },
  cuisine:    { titre: 'la cuisine', b: [-9.25, -1.92, -3.08, 6.85], y: 0, h: 2.85, murs: deux, sol: ['damier', '#fff2dc', 0], plafond: ['crepi', '#70508e'], zone: [6, .75] },
  salon:      { titre: 'le salon', b: [3.08, -1.92, 9.25, 6.85], y: 0, h: 2.85, murs: deux, sol: ['planches', '#8a5434', 0], plafond: ['crepi', '#8c4f7c'], zone: [6, .35] },
  cagibi:     { titre: 'le cagibi', b: [-9.25, -8.40, -3.08, -2.08], y: 0, h: 2.85, murs: [[.24, 'veine', PL], [9, 'crepi', '#785e82']], sol: ['planches', '#96694a', 0], plafond: ['crepi', '#7d5a94'], zone: [5, .55] },
  bains:      { titre: 'la salle de bains', b: [-2.92, -8.40, .94, -2.98], y: 0, h: 2.85, murs: deux, sol: ['carreaux', '#5a5cae', 0], plafond: ['crepi', '#6a5fa8'], zone: [4, 1] },
  infirmerie: { titre: 'l’infirmerie', b: [1.10, -8.40, 2.92, -2.98], y: 0, h: 2.85, murs: [[.24, 'veine', PL], [9, 'crepi', '#7f709e']], sol: ['planches', '#96694a', 1], plafond: ['crepi', '#7d5a94'], zone: [3, .7] },
  hobby:      { titre: 'la salle des hobbies', b: [3.08, -8.40, 9.25, -2.08], y: 0, h: 2.85, murs: [[.26, 'veine', '#4a2620'], [9, 'crepi', '#543c48']], sol: ['planches', '#86572f', 0], plafond: ['crepi', '#533b4c'], zone: [6, .4] },
  couloirG:   { titre: 'le couloir de gauche', b: [-4.90, -8.40, -3.08, 6.85], y: E1, h: 2.65, murs: lambris, sol: ['planches', '#8a5642', 0], plafond: ['planches', '#241729'], zone: [5, .35] },
  couloirD:   { titre: 'le couloir de droite', b: [3.08, -8.40, 4.90, 6.85], y: E1, h: 2.65, murs: lambris, sol: ['planches', '#8a5642', 0], plafond: ['planches', '#241729'], zone: [5, .35] },
  mezzanine:  { titre: 'la mezzanine', b: [-2.92, .90, 2.92, 6.85], y: E1, h: 2.65, murs: lambris, sans: 'n', sol: ['planches', '#8a5642', 0], plafond: ['planches', '#241729'], zone: [5, .4] },
  daniel:     { titre: 'la chambre de Daniel', b: [-9.25, -8.40, -5.06, -3.42], y: E1, h: 2.65, murs: { d: unis('#674f96'), e: unis('#a98d86') }, sol: ['boucle', '#98361f', 0], plafond: ['crepi', '#4f3a6c'], zone: [4, .15] },
  claire:     { titre: 'la chambre de Claire', b: [-9.25, -3.26, -5.06, 1.72], y: E1, h: 2.65, murs: { d: unis('#4e5f88'), e: unis('#8ea35c') }, sol: ['boucle', '#184220', 0], plafond: ['crepi', '#26402c'], zone: [4, .15] },
  engel:      { titre: 'la chambre d’Engel', b: [-9.25, 1.88, -5.06, 6.85], y: E1, h: 2.65, murs: { d: unis('#7d4f66'), e: unis('#b48c50') }, sol: ['boucle', '#5c3012', 0], plafond: ['crepi', '#5a3b52'], zone: [4, .15] },
  sofia:      { titre: 'la chambre de Sofia', b: [5.06, -8.40, 9.25, -3.42], y: E1, h: 2.65, murs: unis('#7159a0'), sol: ['boucle', '#e6d2ac', 0], plafond: ['crepi', '#4a449c'], zone: [4, .15] },
  biscuit:    { titre: 'la chambre de Biscuit', b: [5.06, -3.26, 9.25, 1.72], y: E1, h: 2.65, murs: unis('#4a58e0'), sol: ['boucle', '#c9a273', 0], plafond: ['crepi', '#17123c'], zone: [4, .15] },
  anova:      { titre: 'la chambre d’Anova', b: [5.06, 1.88, 9.25, 6.85], y: E1, h: 2.65, murs: unis('#4527a4'), sol: ['boucle', '#85233c', 0], plafond: ['crepi', '#3a2c6e'], zone: [4, .15] },
  grenier:    { titre: 'le grenier de Simon et Alice', b: [-4.70, -6.60, 4.70, 6.75], y: E2, h: 3.5, toit: true, sol: ['planches', '#8a5a34', 1], zone: [6, .3] },
};
export const NOMS = Object.keys(PIECES), nomDe = k => PIECES[k]?.nom || k;
// boîtes de pièces pour le moteur (elles vont jusqu'au milieu des murs)
export const BOITES = NOMS.map(k => { const p = PIECES[k], [x0, z0, x1, z1] = p.b, m = MUR / 2; return { nom: nomDe(k), cle: k, x0: x0 - m, z0: z0 - m, x1: x1 + m, z1: z1 + m, y0: p.y - .2, y1: k === 'cage' ? E2 : p.y === 0 ? E1 : p.y === E1 ? E2 : 12 }; });

/* Ouvertures. axe : direction qui traverse le mur ('x' ou 'z') ; pos : plan du mur ; c : centre le long du mur ; l, h : largeur, hauteur ; y : bas ; a : pièce du côté négatif, b : côté positif.
   type : arche | porte | libre | fenetre | bow. r : rayon de l'arrondi du haut. */
const O = [];
const o = (id, type, axe, pos, c, l, h, y, a, b, x = {}) => O.push({ id, type, axe, pos, c, l, h, y, a, b, ep: a === 'dehors' || b === 'dehors' ? EXT : MUR, ...x });
// rez-de-chaussée
o('hall-cuisine', 'arche', 'x', -3, 2.25, 1.75, 2.42, 0, 'cuisine', 'hall');
o('hall-salon', 'arche', 'x', 3, 2.25, 1.75, 2.42, 0, 'hall', 'salon');
o('cuisine-cagibi', 'arche', 'z', -2, -5.60, 1.55, 2.36, 0, 'cagibi', 'cuisine');
o('salon-hobby', 'arche', 'z', -2, 6.20, 1.75, 2.42, 0, 'hobby', 'salon');
o('infirmerie-hobby', 'arche', 'x', 3, -4.05, 1.55, 2.36, 0, 'infirmerie', 'hobby');
o('cagibi-bains', 'porte', 'x', -3, -5.10, .92, 2.06, 0, 'cagibi', 'bains', { style: 'brune', arc: true, verrou: 'libre' });
o('bains-infirmerie', 'porte', 'x', 1.02, -7.25, .92, 2.06, 0, 'bains', 'infirmerie', { style: 'blanche', verrou: 'libre', dedans: -1 });
o('palier-bains', 'porte', 'z', -2.90, 0, .96, 2.06, 1.50, 'bains', 'cage', { style: 'palier', verrou: 'libre' });
o('entree', 'porte', 'z', 6.95, 0, 1.02, 2.10, 0, 'hall', 'dehors', { style: 'entree', verrou: 'libre' });
o('derriere', 'porte', 'z', -8.50, -6.30, .96, 2.06, 0, 'dehors', 'cagibi', { style: 'derriere', verrou: 'mis' });
o('rouge', 'porte', 'z', -8.50, 8.35, .96, 2.06, 0, 'dehors', 'hobby', { style: 'rouge', verrou: 'mis' });
o('f-cuisine', 'fenetre', 'z', 6.95, -6.10, 1.50, 1.62, .88, 'cuisine', 'dehors', { r: .42, fleurs: true, parle: true });
o('f-cuisine2', 'fenetre', 'x', -9.35, 2.60, 1.40, 1.50, .98, 'dehors', 'cuisine', { r: .40, parle: true });
o('f-salon', 'fenetre', 'z', 6.95, 6.10, 1.50, 1.62, .88, 'salon', 'dehors', { r: .42, fleurs: true, parle: true });
o('f-salon2', 'fenetre', 'x', 9.35, 4.40, 1.40, 1.62, .88, 'salon', 'dehors', { r: .42, parle: true });
o('f-salon3', 'fenetre', 'x', 9.35, .30, 1.40, 1.62, .88, 'salon', 'dehors', { r: .42, parle: true });
o('f-bureau', 'fenetre', 'z', -8.50, 4.55, 1.25, 1.35, .95, 'dehors', 'hobby', { r: .30, coulisse: true, parle: true });
o('f-hobby', 'fenetre', 'z', -8.50, 6.60, 1.15, 1.35, .95, 'dehors', 'hobby', { r: .30, parle: true });
o('f-infirmerie', 'fenetre', 'z', -8.50, 2.0, .90, 1.20, 1.05, 'dehors', 'infirmerie', { r: .45, parle: true });
o('f-bains', 'fenetre', 'z', -8.50, -1.60, .80, .70, 1.62, 'dehors', 'bains', { r: .2, depoli: true });
o('f-cagibi', 'fenetre', 'x', -9.35, -5.60, 1.20, 1.30, .95, 'dehors', 'cagibi', { r: 0, store: true, parle: true });
// étage
o('marches-G', 'libre', 'x', -3, -2.16, 1.32, 2.20, E1, 'couloirG', 'cage');
o('marches-D', 'libre', 'x', 3, -2.16, 1.32, 2.20, E1, 'cage', 'couloirD');
o('mezz-G', 'arche', 'x', -3, 5.60, 1.35, 2.25, E1, 'couloirG', 'mezzanine');
o('mezz-D', 'arche', 'x', 3, 5.60, 1.35, 2.25, E1, 'mezzanine', 'couloirD');
o('balcon', 'porte', 'z', 6.95, 0, .96, 2.06, E1, 'mezzanine', 'dehors', { style: 'balcon', verrou: 'mis' });
for (const [n, z] of [['daniel', -6.55], ['claire', -1.40], ['engel', 5.70]]) o('p-' + n, 'porte', 'x', -4.98, z, .96, 2.06, E1, n, 'couloirG', { style: 'verte', perles: true });
for (const [n, z] of [['sofia', -5.30], ['biscuit', .55], ['anova', 5.70]]) o('p-' + n, 'porte', 'x', 4.98, z, .96, 2.06, E1, 'couloirD', n, { style: 'verte', perles: true });
for (const [n, z] of [['daniel', -5.60], ['claire', -.60], ['engel', 4.20]]) o('b-' + n, 'bow', 'x', -9.35, z, 1.70, 1.55, E1 + .72, 'dehors', n);
for (const [n, z] of [['sofia', -5.60], ['biscuit', -.60], ['anova', 4.20]]) o('b-' + n, 'bow', 'x', 9.35, z, 1.70, 1.55, E1 + .72, n, 'dehors');
o('f-couloirG', 'fenetre', 'z', -8.50, -4.0, .90, 1.30, E1 + .85, 'dehors', 'couloirG', { r: .2 });
o('f-couloirD', 'fenetre', 'z', -8.50, 4.0, .90, 1.30, E1 + .85, 'dehors', 'couloirD', { r: .2 });
export const OUVERTURES = O, OUV = Object.fromEntries(O.map(x => [x.id, x]));
// passages sans mur : la cage d'escalier donne sur la mezzanine, la trappe sur le grenier
export const LIAISONS = [{ a: 'hall', b: 'cage', seg: [-2.92, .90, 2.92, .90] }, { a: 'cage', b: 'mezzanine', seg: [-2.92, .90, 2.92, .90] }, { a: 'mezzanine', b: 'grenier', trou: true }];

// ── escaliers : marches [x0, z0, x1, z1, hauteur]
export const PALIER = { x0: -.80, z0: -2.82, x1: .80, z1: -1.36, y: 1.50 };
export const TREMIE = { x0: -2.92, z0: 1.55, x1: -1.96, z1: 4.50 }; // trou du plancher du grenier
const M = []; const RH = 8, RL = 8;
for (let i = 0; i < RH - 1; i++) { const z = 1.20 - i * .32; M.push(['centre', -.80, z - .32, .80, z, 1.50 / RH * (i + 1)]); }                          // volée centrale
M.push(['centre', PALIER.x0, PALIER.z0, PALIER.x1, PALIER.z1 + .32, 1.50]);
for (const s of [-1, 1]) for (let i = 0; i < RL; i++) { const a = .80 + i * .265, b = i === RL - 1 ? 3.08 : a + .265; M.push([s < 0 ? 'gauche' : 'droite', s < 0 ? -b : a, -2.82, s < 0 ? -a : b, -1.50, 1.50 + (E1 - 1.50) / RL * (i + 1)]); } // vers les couloirs
for (let i = 0; i < 7; i++) M.push(['bains', -.62, -3.86 - i * .27, .62, -3.86 - i * .27 + .27, 1.50 - 1.50 / 8 * (i + 1)]); M.push(['bains', -.62, -3.59, .62, -2.82, 1.50]);                 // de la porte du palier à la salle de bains
for (let i = 0; i < 13; i++) { const z = 4.40 - i * .205; M.push(['grenier', -2.88, i === 12 ? TREMIE.z0 - .02 : z - .205, -2.0, z, E1 + (E2 - E1) / 13 * (i + 1)]); }                                                     // échelle de meunier du grenier
export const MARCHES = M.map(([v, x0, z0, x1, z1, y]) => ({ v, x0, z0, x1, z1, y }));

/* Lampes : p position de la source ; vraie : éclaire et fait des ombres (les autres cubes ne font que briller) ; g : groupe commandé par l'interrupteur */
const L = []; const cube = (g, x, z, vraie = 1, x2 = {}) => { const p = PIECES[g === 'hall' ? 'hall' : g]; L.push({ g, piece: nomDe(g), p: [x, p.y + p.h - .42, z], plafond: p.y + p.h, vraie: !!vraie, force: 1, portee: 7.5, ...x2 }); };
cube('hall', 0, 1.75, 1, { force: 1.35, portee: 9 });
cube('cuisine', -5.2, 4.9, 1, { force: 1.15, portee: 8 }); cube('cuisine', -7.6, 1.9, 0); cube('cuisine', -5.0, .2, 1, { force: 1.05, portee: 8 }); cube('cuisine', -7.9, 5.3, 0);
cube('salon', 5.0, 4.6, 1, { force: 1.1, portee: 8 }); cube('salon', 7.6, 2.2, 0); cube('salon', 5.2, -.4, 1, { force: 1, portee: 8 });
cube('cagibi', -5.7, -4.2, 1, { force: 1.05, portee: 8 }); cube('cagibi', -4.3, -3.3, 0);
cube('bains', -1.4, -6.6, 1, { force: .7, portee: 7, couleur: '#b9c4ff' });
cube('infirmerie', 2.0, -5.6, 1, { force: .7, portee: 6 });
cube('hobby', 7.4, -4.1, 1, { force: 1, portee: 8 }); cube('hobby', 5.4, -5.4, 0); cube('hobby', 4.2, -6.6, 1, { force: .9, portee: 7 });
cube('mezzanine', .9, 3.9, 1, { force: .85, portee: 7 });
for (const [g, x] of [['couloirG', -4], ['couloirD', 4]]) { cube(g, x, 4.9, 1, { force: .75, portee: 6.5 }); cube(g, x, 1.2, 0); cube(g, x, -2.4, 1, { force: .75, portee: 6.5 }); cube(g, x, -6.4, 0); }
for (const [g, x, z] of [['daniel', -7.1, -5.8], ['claire', -7.1, -.8], ['engel', -7.1, 4.4], ['sofia', 7.1, -5.8], ['biscuit', 7.1, -.8], ['anova', 7.1, 4.4]]) cube(g, x, z, 1, { force: .85, portee: 6.5 });
L.push({ g: 'grenier', piece: 'grenier', p: [.6, E2 + 2.05, .4], plafond: 0, vraie: true, force: .95, portee: 8.5, couleur: '#ffb870', suspension: true });
export const LAMPES = L.map((l, i) => ({ id: l.g + '-' + L.slice(0, i).filter(x => x.g === l.g).length, couleur: '#ffdcaa', ...l }));
// interrupteurs : [x, y, z, angle en degrés, face vers +z à 0]
export const INTERRUPTEURS = { hall: [2.92, 1.30, 5.6, -90], cuisine: [-3.08, 1.30, 3.75, -90], salon: [3.08, 1.30, 3.65, 90], cagibi: [-4.35, 1.30, -2.08, 180], bains: [-2.92, 1.30, -6.0, 90], infirmerie: [2.92, 1.30, -5.25, -90], hobby: [7.50, 1.30, -2.08, 180], couloirG: [-3.08, E1 + 1.30, -1.10, -90], couloirD: [3.08, E1 + 1.30, -1.10, 90], mezzanine: [1.0, E1 + 1.30, 6.85, 180], daniel: [-5.06, E1 + 1.30, -7.36, -90], claire: [-5.06, E1 + 1.30, -2.20, -90], engel: [-5.06, E1 + 1.30, 4.85, -90], sofia: [5.06, E1 + 1.30, -6.10, 90], biscuit: [5.06, E1 + 1.30, -.24, 90], anova: [5.06, E1 + 1.30, 4.85, 90], grenier: null };
// lanternes du jardin : potences en L
export const LANTERNES = [{ id: 'allee', x: -5.2, z: 12.4, dir: 0, vraie: true }, { id: 'portail', x: 6.4, z: 19.5, dir: 0, vraie: true }, { id: 'est', x: 13.2, z: 11.2, dir: 180, vraie: true }, { id: 'ouest', x: -13.4, z: 3.2, dir: 0, vraie: true }, { id: 'arriere', x: -8.6, z: -12.6, dir: 0, vraie: true }, { id: 'remise', x: 9.8, z: -12.8, dir: 180, vraie: true }];

// ── jardin
export const JARDIN = { x0: -20, z0: -17.5, x1: 20, z1: 27 };
export const PORCHE = { x0: -2.75, z0: 7.05, x1: 2.75, z1: 9.05, y: 0 }, BALCON = { ...PORCHE, y: E1 };
export const surface = (x, z) => { const R = (a, b, c, d) => x > a && x < c && z > b && z < d; const al = Math.abs(x + Math.sin(z * .32) * 1.1) < 2.5 && z > 9 || Math.hypot(x, (z - 14.5) * 1.25) < 7.2 || R(-9, -11, -4, -8.4); return al ? 'sol_terre' : 'sol_herbe'; };

// ── objets de jeu et cachettes. Les décors laissent ces endroits libres ou y posent le meuble indiqué.
export const LIEUX = {
  telephone: { piece: 'hobby', p: [3.45, .90, -6.35], ry: 90 }, repondeur: { piece: 'hobby', p: [3.45, .90, -6.85], ry: 90 },
  photo: { piece: 'hall', p: [2.58, .86, 4.45], ry: -90 }, lampe: { piece: 'hall', p: [-2.55, 1.02, 5.95], ry: 40 },
  tele: { piece: 'salon', p: [8.88, .78, 2.35], ry: -90 }, platine: { piece: 'salon', p: [8.90, .80, 3.35], ry: -90 }, radio: { piece: 'cuisine', p: [-5.9, .94, 2.1], ry: 160 },
  boombox: { piece: 'grenier', p: [1.9, E2 + .55, -1.6], ry: -30 }, tableau: { piece: 'cagibi', p: [-9.25, 1.45, -7.55], ry: 90 }, assiettes: { piece: 'cuisine', p: [-4.0, .92, 6.45], ry: 180 }, chaise: { piece: 'cuisine', p: [-6.1, 0, -.35], ry: 20 },
};
/* cachettes : p où se tient le joueur, y des yeux, l regard (lacet en degrés), sortie où il ressort ; type armoire | lit | rideau | escalier */
export const CACHETTES = [
  { id: 'armoire-cagibi', type: 'armoire', piece: 'cagibi', p: [-3.42, -7.35], ry: -90, titre: 'Armoire' },
  { id: 'baignoire', type: 'rideau', piece: 'bains', p: [-2.45, -4.0], ry: 90, titre: 'Rideau de douche' },
  { id: 'escalier', type: 'escalier', piece: 'hall', p: [0, -.95], ry: 0, titre: 'Sous l’escalier' },
  { id: 'armoire-daniel', type: 'armoire', piece: 'daniel', p: [-5.42, -4.85], ry: -90, titre: 'Armoire' },
  { id: 'lit-claire', type: 'lit', piece: 'claire', p: [-8.4, 1.05], ry: 180, cote: 90, titre: 'Sous le lit' },
  { id: 'armoire-engel', type: 'armoire', piece: 'engel', p: [-5.42, 4.05], ry: -90, titre: 'Armoire' },
  { id: 'armoire-sofia', type: 'armoire', piece: 'sofia', p: [5.42, -6.75], ry: 90, titre: 'Armoire' },
  { id: 'armoire-biscuit', type: 'armoire', piece: 'biscuit', p: [5.42, -.95], ry: 90, titre: 'Armoire' },
  { id: 'lit-anova', type: 'lit', piece: 'anova', p: [8.3, 6.0], ry: 180, cote: -90, titre: 'Sous le lit' },
  { id: 'pouf-grenier', type: 'lit', piece: 'grenier', p: [-2.9, -4.6], ry: 0, titre: 'Derrière le lit-voiture' },
];
