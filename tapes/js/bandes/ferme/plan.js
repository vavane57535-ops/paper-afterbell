// Plan de la ferme de Daniel, en mètres. +x = est, +z = sud. La maison fait 12 × 9 m, centrée sur l'origine.
// Boucle principale : cuisine → buanderie → couloir → séjour. Seconde boucle : cuisine → bureau → salon.
export const H = 2.6, SOL = -.16; // plafond, terrain autour de la maison
export const PIECES = [
  { nom: 'bureau',    x0: -6,   x1: -2.6, z0: -4.5, z1: -1.1, t: 4, dur: .5 },
  { nom: 'cuisine',   x0: -2.6, x1: 1.6,  z0: -4.5, z1: -1.1, t: 6, dur: .8 },
  { nom: 'sejour',    x0: -6,   x1: 1.6,  z0: -1.1, z1: 4.5,  t: 8, dur: .5 },
  { nom: 'buanderie', x0: 1.6,  x1: 6,    z0: -4.5, z1: -1.5, t: 4, dur: 1 },
  { nom: 'couloir',   x0: 1.6,  x1: 2.95, z0: -1.5, z1: 4.5,  t: 4, dur: .7 },
  { nom: 'placard',   x0: 2.95, x1: 6,    z0: -1.5, z1: .1,   t: 1, dur: .1 },
  { nom: 'chambre',   x0: 2.95, x1: 6,    z0: .1,   z1: 4.5,  t: 4, dur: .4 },
];
export const NOMS = { bureau: 'le bureau', cuisine: 'la cuisine', sejour: 'le séjour', buanderie: 'la buanderie', couloir: 'le couloir', placard: 'le placard', chambre: 'la chambre', dehors: 'dehors' };
// murs : axe du mur, position, début, fin, extérieur ? , ouvertures { a, b, y0, y1, n }
export const MURS = [
  { ax: 'x', p: -4.5, a: -6, b: 6, ext: -1, t: [{ n: 'f_cuisine', a: -1.7, b: .7, y0: 1.0, y1: 2.14 }, { n: 'f_vasistas', a: 3.3, b: 4.1, y0: 1.78, y1: 2.16 }] },
  { ax: 'x', p: 4.5, a: -6, b: 6, ext: 1, t: [{ n: 'f_salon', a: -5.1, b: -3.5, y0: .86, y1: 2.12 }, { n: 'd_entree', a: -.45, b: .47, y0: 0, y1: 2.08 }, { n: 'f_entree', a: .80, b: 1.18, y0: 1.0, y1: 2.0 }] },
  { ax: 'z', p: -6, a: -4.5, b: 4.5, ext: -1, t: [{ n: 'f_bureau', a: -3.6, b: -2.5, y0: .95, y1: 2.08 }] },
  { ax: 'z', p: 6, a: -4.5, b: 4.5, ext: 1, t: [{ n: 'd_service', a: -3.5, b: -2.58, y0: 0, y1: 2.08 }, { n: 'f_chambre', a: 1.5, b: 2.6, y0: .95, y1: 2.08 }] },
  { ax: 'z', p: -2.6, a: -4.5, b: -1.1, t: [{ n: 'd_bureau', a: -2.35, b: -1.45, y0: 0, y1: 2.08 }] },
  { ax: 'x', p: -1.1, a: -6, b: -2.6, t: [{ n: 'arche_bureau', a: -4.75, b: -3.7, y0: 0, y1: 2.14 }] },
  { ax: 'z', p: 1.6, a: -4.5, b: 4.5, t: [{ n: 'd_cuisine', a: -3.15, b: -2.25, y0: 0, y1: 2.08 }, { n: 'd_couloir', a: 1.9, b: 2.8, y0: 0, y1: 2.08 }] },
  { ax: 'x', p: -1.5, a: 1.6, b: 6, t: [{ n: 'arche_buanderie', a: 1.78, b: 2.78, y0: 0, y1: 2.14 }] },
  { ax: 'z', p: 2.95, a: -1.5, b: 4.5, t: [{ n: 'd_placard', a: -1.15, b: -.35, y0: 0, y1: 2.08 }, { n: 'd_chambre', a: 2.7, b: 3.6, y0: 0, y1: 2.08 }] },
  { ax: 'x', p: .1, a: 2.95, b: 6, t: [] },
];
// portes : gond, angle fermé, sens d'ouverture. dedans : côté du verrou
export const PORTES = {
  entree:  { nom: 'entree', x: -.45, z: 4.5, dir: 0, sens: 1, l: .92, verrou: 'libre', dedans: -1, max: 1.6, col: '#a7a298', titre: 'la porte d’entrée', jamb: 'd_entree', a: 'dehors', b: 'sejour' },
  service: { nom: 'service', x: 6, z: -3.5, dir: -Math.PI / 2, sens: -1, l: .92, verrou: 'libre', dedans: -1, max: 1.6, col: '#9b9a96', titre: 'la porte de service', a: 'dehors', b: 'buanderie' },
  cuisine: { nom: 'cuisine', x: 1.6, z: -3.15, dir: -Math.PI / 2, sens: -1, l: .9, max: 1.62, titre: 'la porte de la buanderie', a: 'cuisine', b: 'buanderie' },
  couloir: { nom: 'couloir', x: 1.6, z: 2.8, dir: Math.PI / 2, sens: 1, l: .9, max: 1.62, titre: 'la porte du couloir', a: 'sejour', b: 'couloir' },
  bureau:  { nom: 'bureau', x: -2.6, z: -1.45, dir: Math.PI / 2, sens: -1, l: .9, max: 1.62, titre: 'la porte du bureau', a: 'cuisine', b: 'bureau' },
  chambre: { nom: 'chambre', x: 2.95, z: 2.7, dir: -Math.PI / 2, sens: 1, l: .9, max: 1.62, titre: 'la porte de la chambre', a: 'couloir', b: 'chambre' },
  placard: { nom: 'placard', x: 2.95, z: -1.15, dir: -Math.PI / 2, sens: 1, l: .8, max: 1.5, ajoure: true, titre: 'la porte du placard', a: 'couloir', b: 'placard' },
};
// fenêtres : centre, largeur, bas, haut, normale vers l'extérieur
export const FENETRES = {
  cuisine:  { nom: 'cuisine', x: -.5, z: -4.5, l: 2.4, y0: 1.0, y1: 2.14, n: [0, -1], piece: 'cuisine', titre: 'la fenêtre de la cuisine', croix: 3 },
  salon:    { nom: 'salon', x: -4.3, z: 4.5, l: 1.6, y0: .86, y1: 2.12, n: [0, 1], piece: 'sejour', titre: 'la fenêtre du séjour', croix: 2 },
  bureau:   { nom: 'bureau', x: -6, z: -3.05, l: 1.1, y0: .95, y1: 2.08, n: [-1, 0], piece: 'bureau', titre: 'la fenêtre du bureau', croix: 2 },
  chambre:  { nom: 'chambre', x: 6, z: 2.05, l: 1.1, y0: .95, y1: 2.08, n: [1, 0], piece: 'chambre', titre: 'la fenêtre de la chambre', croix: 2 },
  vasistas: { nom: 'vasistas', x: 3.7, z: -4.5, l: .8, y0: 1.78, y1: 2.16, n: [0, -1], piece: 'buanderie', titre: 'le vasistas', croix: 1 },
  entree:   { nom: 'entree', x: .99, z: 4.5, l: .38, y0: 1.0, y1: 2.0, n: [0, 1], piece: 'sejour', titre: 'le carreau de l’entrée', croix: 1 },
};
// surfaces du terrain : on doit pouvoir situer un visiteur au bruit de ses pas
export const surface = (x, z) => z > 4.5 && z < 26 && Math.abs(x) < (z < 8.4 ? 7.2 : 2.3) ? 'gravier' : x > 5.9 && x < 8.6 && z > -7 && z <= 4.7 ? 'terre' : 'herbe';
export const SOLS = [
  [-6, -4.5, 6, 4.5, 0, 'parquet'], [-2.6, -4.5, 1.6, -1.1, 0, 'carrelage'], [1.6, -4.5, 6, -1.5, 0, 'carrelage'],
  [-1.35, 4.4, 1.5, 6.0, 0, 'bois'], [-1.0, 6.0, 1.1, 6.35, -.08, 'bois'], [6, -3.7, 6.7, -2.4, -.06, 'pierre'],
  [-2.9, -5.75, 2.3, -4.5, -.06, 'planches'], [-1.1, -11.2, -.1, -5.75, -.10, 'planches'],
];
// repères extérieurs
export const LIEUX = { abreuvoir: [2.6, -11.6], grange: [-12.5, -16.5], linge: [-8.6, 10.6], portail: [0, 23.5], voiture: [4.4, 9.6], barriere: [-7.4, -13.2] };
export const TERRAIN = { x0: -15, z0: -14.5, x1: 14, z1: 24 };
// photo encadrée : posée sur la commode du séjour
export const COMMODE = { x: 1.27, z: .55 };
