// Démarche de tueur : remplace, chaque image, la pose des 25 os du corps (les mèches restent au moteur).
// Pieds verrouillés dans le monde pendant l'appui, cycle calé sur la distance réellement parcourue par la racine.
// Prothèses à GAUCHE (bras et jambe) : la jambe gauche traîne, le bras gauche pend comme un poids mort. Hache à DROITE.
// Repère du corps : +Z devant, +X sa gauche, +Y haut. Angles de réglage en degrés, distances en unités du modèle (taille 1).
import * as THREE from 'three';
const V = THREE.Vector3, Qt = THREE.Quaternion, PI = Math.PI, T2 = PI * 2, DEG = PI / 180;
const lim = (x, a, b) => x < a ? a : x > b ? b : x, mix = (a, b, k) => a + (b - a) * k, dx = (x, a = 0, b = 1) => { x = lim((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
const am = (k, dt) => 1 - Math.exp(-k * dt), ang = a => { a = (a + PI) % T2; return (a < 0 ? a + T2 : a) - PI; }, fr = x => x - Math.floor(x), cs = (p, c = 0) => Math.cos(T2 * (p - c));
const smin = (a, b, k = .008) => { const m = Math.min(a, b); return m - k * Math.log(Math.exp((m - a) / k) + Math.exp((m - b) / k)); };
const CORPS = ['bassin', 'colonne', 'torse', 'cou', 'tete', 'epaule_G', 'bras_G', 'avant_G', 'main_G', 'doigts_G', 'pouce_G', 'epaule_D', 'bras_D', 'avant_D', 'main_D', 'hache', 'doigts_D', 'pouce_D', 'cuisse_G', 'jambe_G', 'pied_G', 'orteil_G', 'cuisse_D', 'jambe_D', 'pied_D', 'orteil_D'];
const HAUT = new Set(['colonne', 'torse', 'cou', 'tete']), BRASG = new Set(['epaule_G', 'bras_G', 'avant_G', 'main_G', 'doigts_G', 'pouce_G']);

/* ── réglages ── [marche, course] ; G = jambe de métal, D = bonne jambe */
export const REGLAGES = {
  appuiG: [.60, .33], appuiD: [.66, .37],   // part du cycle passée au sol
  decale: [.455, .47],                      // instant où le pied droit se pose (0 = pose du pied gauche) : < .5 = boiterie
  centre: [-.035, -.070],                   // milieu de l'appui par rapport au bassin
  ecart: [.088, .062], ouvre: [10, 5],      // écart des pieds, pointe vers l'extérieur
  talon: [15, 4], poussee: [44, 62],        // attaque du talon, décollement
  leveD: [.045, .17], leveG: [.004, .085],  // garde au sol pendant l'envol : la jambe gauche racle
  cercleG: [.045, .03],                     // la jambe raide passe par l'extérieur
  bas: [.030, .070],                        // genoux pliés
};
// longueur d'un cycle (deux pas) en mètres selon la vitesse : foulée longue, cadence lente
export const foulee = (v, r) => mix(Math.min(1.36, 1.27 * Math.pow(Math.max(.12, v), .55)), 1.02 + .40 * v, r);

/* ── poses : fonctions pures qui remplissent un objet de canaux ──
   p* bassin (décalage) ; b* bassin, c* colonne, t* torse : t tangage (+ = penché devant), l lacet, r roulis (+ = penché vers la hache)
   eG/eD épaules [baisse, avance] ; bD aD bras et avant-bras droits ; h manche de la hache (vers le fer), f tranchant ; gl glissement du poing vers le bout du manche
   bG aG bras gauche, kG pouce gauche, dG doigts repliés ; ht hr tête (ajouts)
   kf part des pieds tenus par le geste (0 = au sol) ; fG fD chevilles [côté, hauteur, devant], pG pD bout du pied baissé (degrés) */
const ORT = .60; // pliure maximale de la semelle (radians)
const vide = () => ({ px: 0, py: 0, pz: 0, bt: 0, bl: 0, br: 0, ct: 0, cl: 0, cr: 0, tt: 0, tl: 0, tr: 0, eG: [0, 0], eD: [0, 0], bD: [0, 0, 0], aD: [0, 0, 0], h: [0, 0, 0], f: [0, 0, 0], gl: 0, bG: [0, 0, 0], aG: [0, 0, 0], kG: [0, 0, 0], dG: 0, ht: 0, hr: 0, kf: 0, fG: [0, 0, 0], fD: [0, 0, 0], pG: 0, pD: 0 });
function melange(o, a, b, k) { for (const n in o) { const x = a[n], y = b[n]; if (typeof x === 'number') o[n] = x + (y - x) * k; else for (let i = 0; i < x.length; i++) o[n][i] = x[i] + (y[i] - x[i]) * k; } return o; }
// direction d'un bras qui pend : av vers l'avant, ec vers l'extérieur ; s = +1 gauche, -1 droite
const pend = (o, s, av, ec) => { av *= DEG; ec *= DEG; o[0] = s * Math.sin(ec); o[1] = -Math.cos(ec) * Math.cos(av); o[2] = Math.cos(ec) * Math.sin(av); return o; }, met = (o, x, y, z) => { o[0] = x; o[1] = y; o[2] = z; return o; };

function marche(o, p, m, R) { // p : phase, m : ampleur (0 à l'arrêt), R : ressorts des chocs
  const g = .29, d = .80; // milieu de l'appui gauche, milieu de l'appui droit
  o.px = m * (.034 * cs(p, g) - .008); o.py = m * .012 * cs(p * 2, g * 2) + R.y; o.pz = 0;
  o.bt = 9 + m * 2 * cs(p * 2, .1); o.bl = -m * 8 * cs(p, .01); o.br = m * (1 + 4.6 * cs(p * 2, g * 2 + .03));
  o.ct = 19 + m * 1.5 * cs(p * 2, .2) + R.t * .6; o.cl = -m * 1 * cs(p, .02); o.cr = 1.5 + m * 3.5 * cs(p, d);
  o.tt = 30 + m * 2 * cs(p * 2, .26) + R.t; o.tl = m * (2 + 8 * cs(p, .06)); o.tr = 3.5 + m * 9 * cs(p, d + .03);
  met(o.eG, 5 + R.y * -260, 13); met(o.eD, 11 + R.y * -380, 9);
  pend(o.bD, -1, -3 + m * 8 * cs(p, .02), 15 + m * 2 * cs(p, d)); pend(o.aD, -1, 13 + m * 9 * cs(p, .07), 9 + m * 3 * cs(p, d + .06));
  pend(o.h, -1, 9 + m * 15 * cs(p, .13) + R.h, 7 + m * 6 * cs(p, d + .12)); met(o.f, -1, 0, .25); o.gl = .07;
  pend(o.bG, 1, 7 + m * 5 * cs(p, .60) + R.b * .5, 13 - m * 2 * cs(p, d)); pend(o.aG, 1, 12 + m * 6 * cs(p, .66) + R.b, 8 - m * 3 * cs(p, d + .08)); met(o.kG, -.55, 0, .85); o.dG = .75;
  o.ht = 0; o.hr = 5 - m * 2 * cs(p, d);
}
function course(o, p, m, R) {
  const g = .18, d = .675;
  o.px = m * .012 * cs(p, g); o.py = -m * .026 * cs(p * 2, g * 2 - .02) + R.y; o.pz = .015;
  o.bt = 19 + 3 * cs(p * 2, .05); o.bl = -10 * cs(p, .02); o.br = 1 + 4 * cs(p * 2, g * 2);
  o.ct = 31 + 2 * cs(p * 2, .1) + R.t * .5; o.cl = 2 * cs(p, .02); o.cr = 1 + 3 * cs(p, d);
  o.tt = 44 + 3 * cs(p * 2, .14) + R.t; o.tl = -4 + 14 * cs(p, .04); o.tr = 3 + 6 * cs(p, d + .02);
  met(o.eG, 0, 16); met(o.eD, 4, 4);
  // la hache reste basse, en arrière, le fer derrière la cuisse
  pend(o.bD, -1, -30 + 17 * cs(p, .02), 24); pend(o.aD, -1, 6 + 22 * cs(p, .05), 18); { const a = (-46 + 20 * cs(p, .09) + R.h) * DEG; met(o.h, -.30, -Math.cos(a), Math.sin(a)); } met(o.f, -.9, -.35, -.2); o.gl = .03;
  // le bras de métal pompe, coude raide
  pend(o.bG, 1, -4 + 33 * cs(p, .53), 17); pend(o.aG, 1, 46 + 34 * cs(p, .56), 2); met(o.kG, -.5, .4, .7); o.dG = .95;
  o.ht = 0; o.hr = 3;
}
function arret(o, t, R, k) { // k : 0 = simple arrêt, 1 = traque (la tête se penche, tout le reste est mort)
  const s = Math.sin(t * 1.35), l = Math.sin(t * .43); // souffle, balancement presque invisible
  o.px = -.022 + .004 * l; o.py = -.004 + .003 * s + R.y; o.pz = 0; o.bt = 7; o.bl = 4; o.br = 3; o.ct = 13 + 1.1 * s + R.t * .5; o.cl = 1; o.cr = 3 + .8 * l; o.tt = mix(22, 19, k) + 1.8 * s + R.t; o.tl = -3; o.tr = 4 + 1.4 * l;
  met(o.eG, 7 - 2.2 * s, 13); met(o.eD, 13 - 2.6 * s, 8);
  pend(o.bD, -1, -26 + 1.2 * l, 36); pend(o.aD, -1, 44 + 1.6 * l, 4); met(o.h, .56 + .02 * Math.sin(t * .74 + 1), -.72, .40 + .02 * Math.sin(t * .9)); met(o.f, -.74, -.60, .02); o.gl = -.13; // le manche en travers de la hanche, le fer à plat devant la cuisse
  pend(o.bG, 1, -10 + l, 30); pend(o.aG, 1, 52 + 1.5 * l + R.b, 16); met(o.kG, -.5, .5, .6); o.dG = .95; o.ht = 0; o.hr = 4;
}
// hache levée (menace ou course finale) : le coude monte, le fer passe derrière l'épaule
function leve(o, p, m) { const y = m * .05 * cs(p * 2, .3); o.tt = -5; o.tl = -15; o.tr = -2; met(o.eD, -20, -4); met(o.bD, -.88, .10 + y, .30); met(o.aD, -.16, .90, .22 + y); met(o.h, .30, .84, -.44 + y); met(o.f, .10, .42, .90); o.gl = 0; o.ht = 0; o.hr = 0; }
// main de métal tendue vers la proie
function tend(o, p, m) { const y = m * .05 * cs(p * 2, .1); met(o.eG, -8, 26); met(o.bG, .10, -.16 + y, .98); met(o.aG, -.12, .10 + y, .98); met(o.kG, -.55, .83, 0); o.dG = .35; }

/* ── gestes : [instant, canaux changés, courbe] ; les canaux absents reviennent à la démarche ── */
const herm = (s, a, b) => { const q = s * s, c = q * s; return (c - 2 * q + s) * a + (3 * q - 2 * c) + (c - q) * b; }; // départ et arrivée réglables
const doux = x => x * x * (3 - 2 * x), vif = x => 1 - Math.pow(1 - x, 3);
export const GESTES = {
  // coup de hache vertical : 0,46 s d'élan lisible, frappe en 0,11 s
  hache: { dur: 1.45, evt: [[.42, 'siffle'], [.61, 'touche'], [.70, 'fin']], cles: [
    [.36, { pz: -.035, py: -.006, bt: 2, bl: -10, ct: 1, cl: -16, tt: -8, tl: -28, tr: -7, cr: -4, eD: [-30, -8], bD: [-.86, .42, .10], aD: [-.10, .98, -.02], h: [.24, .80, -.54], f: [.10, .52, .85], gl: 0, bG: [.42, -.55, .70], aG: [-.15, .15, .97], kG: [-.5, .8, 0], dG: .4, ht: 3 }, doux],
    [.48, { pz: -.045, py: -.008, bt: 0, bl: -12, ct: -2, cl: -19, tt: -13, tl: -34, tr: -9, cr: -5, eD: [-34, -13], bD: [-.84, .50, -.08], aD: [-.06, .95, -.28], h: [.26, .56, -.78], f: [.08, .80, .60], gl: 0, bG: [.40, -.50, .76], aG: [-.15, .2, .97], kG: [-.5, .8, 0], dG: .3, ht: 5 }, doux],
    [.555, { pz: .010, py: -.018, bt: 8, bl: -3, ct: 13, cl: -4, tt: 14, tl: -8, tr: -4, cr: -2, eD: [-22, 12], bD: [-.42, .58, .70], aD: [.02, .88, .48], h: [.16, .90, .40], f: [.03, -.40, .92], gl: 0, bG: [.45, -.72, .30], aG: [.05, -.40, .85], kG: [-.5, .7, .4], dG: .6, ht: 2 }, x => Math.pow(x, 1.6)],
    [.61, { pz: .055, py: -.050, bt: 18, bl: 8, ct: 30, cl: 14, tt: 46, tl: 24, tr: 2, cr: 0, eD: [4, 30], bD: [-.16, -.22, .96], aD: [.08, -.30, .95], h: [.10, -.34, .93], f: [.02, -.94, -.34], gl: 0, bG: [.40, -.80, -.45], aG: [.20, -.85, .10], kG: [-.5, .4, .7], dG: .9, ht: 0 }, x => x],
    [.74, { pz: .055, py: -.085, bt: 22, bl: 12, ct: 41, cl: 20, tt: 58, tl: 33, tr: -4, cr: -2, eD: [12, 26], bD: [.16, -.80, .56], aD: [.36, -.86, .30], h: [.52, -.78, -.10], f: [.10, -.05, -.99], gl: 0, bG: [.38, -.78, -.50], aG: [.20, -.90, -.10], kG: [-.5, .4, .7], dG: .9, ht: 0 }, vif],
    [1.00, { pz: .035, py: -.060, bt: 18, bl: 9, ct: 34, cl: 14, tt: 49, tl: 24, tr: 0, cr: 0, eD: [13, 18], bD: [.02, -.92, .34], aD: [.18, -.95, .22], h: [.30, -.93, .02], f: [-.5, -.2, -.8], gl: .02, bG: [.32, -.88, -.15], aG: [.15, -.98, .05], kG: [-.5, .2, .8], dG: .85, ht: 0 }, doux] ] },
  // coup dans une porte : grand arc de côté, le fer reste planté, il l'arrache en poussant du bras de métal
  porte: { dur: 1.75, evt: [[.44, 'siffle'], [.62, 'planté'], [1.12, 'arrache']], tremble: [.62, 1.10], cles: [
    [.40, { pz: -.050, py: -.015, bt: 5, bl: -20, ct: 6, cl: -30, tt: 2, tl: -48, tr: 6, cr: 3, eD: [-20, -24], bD: [-.86, .30, -.38], aD: [-.30, .78, -.52], h: [-.20, .60, -.78], f: [-.62, .55, .56], gl: 0, bG: [.38, -.42, .82], aG: [-.05, .30, .95], kG: [-.6, .75, 0], dG: .2, ht: 4 }, doux],
    [.51, { pz: -.055, py: -.018, bt: 4, bl: -22, ct: 5, cl: -33, tt: 0, tl: -53, tr: 7, cr: 3, eD: [-22, -26], bD: [-.84, .34, -.43], aD: [-.34, .72, -.60], h: [-.28, .46, -.84], f: [-.62, .62, .48], gl: 0, bG: [.38, -.40, .82], aG: [-.05, .32, .95], kG: [-.6, .75, 0], dG: .2, ht: 4 }, doux],
    [.565, { pz: .005, py: -.022, bt: 9, bl: -2, ct: 12, cl: -5, tt: 13, tl: -10, tr: 5, cr: 2, eD: [-16, 8], bD: [-.74, .24, .56], aD: [-.10, .66, .72], h: [-.24, .84, .46], f: [.55, -.25, .80], gl: 0, bG: [.45, -.62, .20], aG: [.12, -.35, .85], kG: [-.55, .65, .3], dG: .5, ht: 5 }, x => Math.pow(x, 1.6)],
    [.62, { pz: .055, py: -.035, bt: 14, bl: 14, ct: 20, cl: 22, tt: 25, tl: 32, tr: 4, cr: 2, eD: [-6, 30], bD: [-.36, -.06, .93], aD: [.20, .14, .97], h: [.42, .26, .87], f: [.82, -.32, -.46], gl: 0, bG: [.44, -.70, -.52], aG: [.22, -.80, .40], kG: [-.5, .5, .6], dG: .9, ht: 6 }, x => x],
    [.80, { pz: .060, py: -.045, bt: 15, bl: 12, ct: 22, cl: 20, tt: 28, tl: 28, tr: 5, cr: 2, eD: [-4, 30], bD: [-.40, -.10, .91], aD: [.22, .20, .96], h: [.44, .24, .86], f: [.82, -.32, -.46], gl: 0, bG: [.30, -.10, .95], aG: [-.10, .30, .95], kG: [-.95, .1, 0], dG: .05, ht: 6 }, doux],
    [1.10, { pz: -.010, py: -.060, bt: 10, bl: 2, ct: 14, cl: 4, tt: 12, tl: 4, tr: 9, cr: 5, eD: [-2, 26], bD: [-.46, -.10, .88], aD: [.30, .22, .93], h: [.46, .24, .85], f: [.82, -.32, -.46], gl: 0, bG: [.26, -.02, .97], aG: [-.02, .16, .98], kG: [-.95, .1, 0], dG: .05, ht: 8 }, doux],
    [1.24, { pz: -.060, py: -.030, bt: 5, bl: -14, ct: 6, cl: -20, tt: 6, tl: -30, tr: 8, cr: 4, eD: [4, -10], bD: [-.66, -.66, -.34], aD: [-.36, -.10, .92], h: [-.30, .30, .90], f: [-.55, -.78, .10], gl: 0, bG: [.40, -.50, .76], aG: [-.02, -.10, .98], kG: [-.8, .4, 0], dG: .4, ht: 4 }, vif] ] },
  // coup du bras de métal, à revers : court, sans hache
  poing: { dur: 1.15, evt: [[.34, 'siffle'], [.50, 'touche'], [.58, 'fin']], cles: [
    [.34, { pz: -.030, py: -.015, bt: 6, bl: 14, ct: 8, cl: 24, tt: 8, tl: 38, tr: 8, cr: 4, eG: [-24, -20], eD: [6, 10], bD: [-.42, -.80, .42], aD: [-.10, -.20, .97], h: [-.1, -.6, .8], f: [-1, 0, .2], bG: [.88, .22, -.42], aG: [.30, .70, -.64], kG: [-.2, .6, .7], dG: .95, ht: 4 }, doux],
    [.42, { pz: -.010, py: -.020, bt: 10, bl: 6, ct: 14, cl: 10, tt: 16, tl: 14, tr: 5, cr: 2, eG: [-20, 4], eD: [6, 6], bD: [-.48, -.85, .20], aD: [-.16, -.50, .85], h: [-.1, -.6, .8], f: [-1, 0, .2], bG: [.90, .16, .40], aG: [.55, .50, .66], kG: [-.2, .8, .4], dG: 1, ht: 2 }, x => Math.pow(x, 1.6)],
    [.50, { pz: .050, py: -.040, bt: 12, bl: -8, ct: 16, cl: -14, tt: 18, tl: -26, tr: -2, cr: 0, eG: [-4, 30], eD: [8, -6], bD: [-.52, -.84, -.20], aD: [-.30, -.80, .50], h: [-.1, -.6, .8], f: [-1, 0, .2], bG: [.20, .50, .84], aG: [-.30, .56, .77], kG: [-.2, .9, .2], dG: 1, ht: 0 }, x => x],
    [.66, { pz: .055, py: -.050, bt: 14, bl: -14, ct: 18, cl: -20, tt: 22, tl: -36, tr: -4, cr: -2, eG: [2, 32], eD: [10, -8], bD: [-.50, -.84, -.24], aD: [-.30, -.86, .40], h: [-.1, -.6, .8], f: [-1, 0, .2], bG: [-.34, .22, .91], aG: [-.84, .20, .50], kG: [-.2, .9, .2], dG: .9, ht: 0 }, vif] ] },
  // la hache lancée : il se fige, la main de métal montre la proie, le fer passe derrière la tête, puis tout le corps se détend
  lance: { dur: 1.75, evt: [[.60, 'pret'], [.93, 'siffle'], [.955, 'part'], [1.10, 'fin']], tremble: null, cles: [
    [.40, { pz: -.045, py: -.012, bt: 3, bl: -16, ct: 3, cl: -22, tt: 0, tl: -34, tr: -6, cr: -3, eG: [-10, 26], eD: [-26, -16], bD: [-.95, .20, -.10], aD: [-.42, .88, .05], h: [-.42, .84, -.34], f: [-.55, .05, .83], gl: 0, bG: [.10, -.02, .99], aG: [-.06, .06, .99], kG: [-.4, .9, 0], dG: .15, ht: 4 }, doux],
    [.86, { pz: -.075, py: -.022, bt: -3, bl: -20, ct: -6, cl: -26, tt: -14, tl: -42, tr: -9, cr: -5, eG: [-14, 26], eD: [-34, -22], bD: [-.88, .34, -.36], aD: [-.40, .82, -.42], h: [-.80, .34, -.50], f: [.30, .92, .20], gl: 0, bG: [.12, .10, .98], aG: [-.06, .16, .98], kG: [-.4, .9, 0], dG: .05, ht: 7 }, doux],
    [.93, { pz: .000, py: -.020, bt: 8, bl: -4, ct: 10, cl: -8, tt: 8, tl: -12, tr: -4, cr: -2, eG: [0, 6], eD: [-24, 10], bD: [-.62, .55, .50], aD: [-.02, .96, .20], h: [.06, .90, -.40], f: [.02, .40, .90], gl: 0, bG: [.40, -.45, .75], aG: [.10, -.25, .90], kG: [-.5, .6, .4], dG: .5, ht: 3 }, x => Math.pow(x, 1.5)],
    [.98, { pz: .060, py: -.035, bt: 16, bl: 8, ct: 24, cl: 12, tt: 32, tl: 20, tr: 0, cr: 0, eG: [4, -10], eD: [-8, 32], bD: [-.24, .24, .94], aD: [.02, .30, .95], h: [.05, .62, .78], f: [.02, -.78, .62], gl: 0, bG: [.42, -.78, -.40], aG: [.20, -.90, .10], kG: [-.5, .4, .7], dG: .9, ht: 0 }, x => x],
    [1.14, { pz: .070, py: -.075, bt: 22, bl: 14, ct: 36, cl: 20, tt: 52, tl: 34, tr: -4, cr: -2, eG: [4, -14], eD: [10, 32], bD: [.10, -.62, .78], aD: [.34, -.60, .72], h: [.4, -.6, .6], f: [0, -.7, -.7], gl: 0, bG: [.40, -.74, -.55], aG: [.22, -.92, -.10], kG: [-.5, .4, .7], dG: .9, ht: 0 }, vif],
    [1.38, { pz: .040, py: -.050, bt: 17, bl: 8, ct: 28, cl: 12, tt: 40, tl: 18, tr: 0, cr: 0, eG: [4, 4], eD: [10, 20], bD: [-.14, -.88, .44], aD: [.10, -.86, .48], h: [.2, -.8, .5], f: [0, -.6, -.8], gl: 0, bG: [.32, -.88, -.10], aG: [.16, -.96, .20], kG: [-.5, .2, .8], dG: .85, ht: 0 }, doux] ] },
  /* par-dessus un meuble de hauteur H : la main de métal s'abat dessus, il s'accroupit, bascule, glisse assis les pieds devant, retombe plié. Le corps avance de GLISSE.part à GLISSE.pose. */
  glisse: { dur: 2.15, evt: [[.17, 'main'], [.52, 'saute'], [1.16, 'pose'], [1.24, 'fer']], cles: H => { const h = H - .7623, m = H + .10, a = x => .7623 + x; return [ // h : ce que le bassin doit monter ; m : cheville posée à plat sur le dessus
    [.17, { pz: .060, py: -.060, bt: 20, bl: -12, ct: 24, cl: -14, tt: 26, tl: -14, tr: 6, cr: 3, eG: [8, 22], eD: [-14, -18], bD: [-.86, .10, -.50], aD: [-.62, .70, -.35], h: [-.50, .70, -.50], f: [-.5, .3, .8], gl: 0, bG: [.30, H - 1.12, .56], aG: [.02, H - 1.12, .62], kG: [-.95, 0, .3], dG: 0, ht: 6 }, x => Math.pow(x, 1.5)],
    [.52, { pz: .020, py: -.150, bt: 24, bl: -14, ct: 26, cl: -16, tt: 24, tl: -16, tr: 7, cr: 4, eG: [4, 24], eD: [-18, -22], bD: [-.86, .20, -.55], aD: [-.56, .78, -.35], h: [-.45, .74, -.50], f: [-.5, .3, .8], gl: 0, bG: [.34, H - 1.02, .62], aG: [.02, H - 1.02, .66], kG: [-.95, 0, .3], dG: 0, ht: 6 }, doux],
    [.70, { pz: -.02, py: h * .75 + .10, bt: -8, bl: -14, ct: 0, cl: -12, tt: 4, tl: -14, tr: 12, cr: 8, eG: [-6, 6], eD: [-24, -20], bD: [-.90, .30, -.30], aD: [-.56, .82, -.10], h: [-.40, .80, -.44], f: [-.5, .3, .8], gl: 0, bG: [.52, -.80, .20], aG: [.14, -.96, .10], kG: [-.9, 0, .4], dG: 0, ht: 6, kf: 1, fD: [-.10, m + .10, .42], fG: [.12, a(h) * .62, .20], pD: -38, pG: 10 }, doux],
    [.84, { pz: -.06, py: h + .125, bt: -30, bl: -12, ct: -20, cl: -12, tt: -6, tl: -12, tr: 14, cr: 10, eG: [-14, -14], eD: [-26, -18], bD: [-.92, .30, -.10], aD: [-.62, .78, .10], h: [-.45, .82, -.34], f: [-.4, .3, .85], gl: 0, bG: [.58, -.76, -.34], aG: [.24, -.94, -.20], kG: [-.8, 0, -.5], dG: 0, ht: 14, kf: 1, fD: [-.10, m + .10, .56], fG: [.10, m + .03, .50], pD: -58, pG: -48 }, x => x],
    [1.02, { pz: -.04, py: h + .115, bt: -26, bl: -4, ct: -16, cl: -6, tt: 0, tl: -6, tr: 12, cr: 8, eG: [-16, -20], eD: [-22, -8], bD: [-.90, .28, .12], aD: [-.56, .80, .22], h: [-.40, .86, -.28], f: [-.3, .3, .9], gl: 0, bG: [.54, -.72, -.46], aG: [.26, -.90, -.36], kG: [-.8, 0, -.5], dG: 0, ht: 12, kf: 1, fD: [-.11, m - .06, .60], fG: [.11, m - .16, .54], pD: -46, pG: -34 }, x => x],
    [1.16, { pz: .02, py: -.13, bt: 14, bl: 4, ct: 20, cl: 6, tt: 24, tl: 8, tr: 6, cr: 3, eG: [-8, 0], eD: [-10, 14], bD: [-.80, .10, .55], aD: [-.40, .55, .74], h: [-.20, .85, .45], f: [0, -.4, .9], gl: 0, bG: [.70, -.40, -.45], aG: [.50, -.60, -.50], kG: [-.8, 0, -.5], dG: .2, ht: 4, kf: 1, fD: [-.13, .085, .20], fG: [.12, .085, .02], pD: 0, pG: 0 }, x => x * x],
    [1.27, { pz: .03, py: -.265, bt: 30, bl: 8, ct: 38, cl: 12, tt: 48, tl: 20, tr: 2, cr: 0, eG: [4, 20], eD: [8, 24], bD: [-.34, -.60, .72], aD: [.02, -.62, .78], h: [.06, -.62, .78], f: [0, -.78, -.6], gl: 0, bG: [.42, -.80, .40], aG: [.16, -.92, .34], kG: [-.8, 0, .5], dG: 0, ht: -6, kf: 0 }, vif],
    [1.62, { pz: .03, py: -.225, bt: 28, bl: 6, ct: 36, cl: 10, tt: 44, tl: 14, tr: 3, cr: 1, eG: [6, 18], eD: [10, 20], bD: [-.32, -.70, .62], aD: [-.02, -.72, .70], h: [.04, -.68, .73], f: [0, -.73, -.65], gl: 0, bG: [.40, -.84, .34], aG: [.16, -.94, .28], kG: [-.8, 0, .5], dG: .1, ht: -14, kf: 0 }, doux] ]; } },
  // la hache cogne le mur de droite, en passant, sans s'arrêter
  cogne: { dur: .85, evt: [[.26, 'touche']], cles: [
    [.16, { tl: 10, tr: -4, eD: [-14, 10], bD: [-.40, -.30, .86], aD: [.10, .30, .95], h: [.10, .80, .58], f: [-1, .1, 0], gl: 0, bG: [.40, -.78, -.40], aG: [.2, -.8, .5], kG: [-.5, .4, .7], dG: 1, ht: 4 }, doux],
    [.26, { tl: -20, tr: 9, eD: [-6, -14], bD: [-.92, -.20, .34], aD: [-.86, .20, .46], h: [-.90, .40, .16], f: [-.6, -.7, .2], gl: 0, bG: [.42, -.80, .30], aG: [.2, -.7, .7], kG: [-.5, .4, .7], dG: 1, ht: 0 }, x => x * x],
    [.44, { tl: -16, tr: 7, eD: [-4, -10], bD: [-.90, -.30, .30], aD: [-.76, .10, .62], h: [-.78, .30, .52], f: [-.6, -.7, .2], gl: 0, bG: [.42, -.80, .20], aG: [.2, -.8, .5], kG: [-.5, .4, .7], dG: 1, ht: 0 }, vif] ] },
  // avant la charge : il se ramasse, la tête disparaît entre les épaules, un pied racle et prend appui
  appui: { dur: 1.0, evt: [], cles: [
    [.26, { pz: -.05, py: -.13, bt: 22, bl: 8, ct: 36, cl: 8, tt: 58, tl: 10, tr: 2, cr: 0, eG: [-22, 24], eD: [-20, 16], bD: [-.62, -.62, -.48], aD: [-.30, -.60, .30], h: [-.50, -.50, -.70], f: [-.9, -.3, -.2], gl: 0, bG: [.70, -.66, .20], aG: [.20, -.50, .84], kG: [-.5, .5, .5], dG: 1, ht: 18 }, doux],
    [.48, { pz: -.13, py: -.09, bt: 16, bl: -4, ct: 26, cl: -4, tt: 44, tl: -6, tr: -8, cr: -4, eG: [-26, 26], eD: [-24, 14], bD: [-.82, -.16, -.55], aD: [-.60, .10, -.10], h: [-.70, .30, -.64], f: [-.9, -.3, -.2], gl: 0, bG: [.80, -.50, .10], aG: [.30, -.60, .74], kG: [-.5, .5, .5], dG: 1, ht: 10 }, doux],
    [.74, { pz: -.06, py: -.24, bt: 32, bl: 10, ct: 50, cl: 10, tt: 76, tl: 14, tr: 6, cr: 2, eG: [-26, 26], eD: [-22, 14], bD: [-.92, -.10, -.38], aD: [-.70, .04, -.30], h: [-.86, .16, -.48], f: [-.9, -.3, -.2], gl: 0, bG: [.72, -.60, .30], aG: [.16, -.42, .90], kG: [-.5, .5, .5], dG: 1, ht: 24 }, doux] ] },
  // il a percuté le mur : rejeté en arrière, la main de métal au front, il cherche l'équilibre
  sonne: { dur: 1.75, evt: [], cles: [
    [.10, { pz: -.05, py: -.03, bt: -8, bl: -8, ct: -10, cl: -10, tt: -16, tl: -14, tr: 10, cr: 5, eG: [-10, -10], eD: [-10, -14], bD: [-.86, -.30, .20], aD: [-.60, -.10, .78], h: [-.50, .30, .80], f: [-.8, -.4, .2], gl: 0, bG: [.80, -.30, .40], aG: [.40, .30, .86], kG: [-.5, .5, .5], dG: .2, ht: -16 }, vif],
    [.52, { pz: -.02, py: -.09, bt: 16, bl: 6, ct: 28, cl: 10, tt: 42, tl: 10, tr: -10, cr: -6, eG: [-16, 26], eD: [14, 6], bD: [-.34, -.92, .10], aD: [-.12, -.96, .20], h: [-.20, -.95, .20], f: [-1, 0, .2], gl: .08, bG: [.52, -.10, .84], aG: [-.52, .80, .28], kG: [-.4, -.2, -.9], dG: .3, ht: 12 }, doux],
    [1.00, { pz: -.03, py: -.08, bt: 14, bl: -4, ct: 24, cl: -6, tt: 38, tl: -10, tr: 11, cr: 7, eG: [-14, 26], eD: [15, 6], bD: [-.36, -.92, .06], aD: [-.16, -.96, .16], h: [-.24, -.95, .16], f: [-1, 0, .2], gl: .08, bG: [.54, -.06, .82], aG: [-.50, .82, .26], kG: [-.4, -.2, -.9], dG: .3, ht: 14 }, doux],
    [1.36, { pz: -.01, py: -.05, bt: 12, bl: 2, ct: 20, cl: 2, tt: 32, tl: 2, tr: -4, cr: -2, eG: [-6, 18], eD: [12, 8], bD: [-.32, -.93, .12], aD: [-.12, -.96, .24], h: [-.20, -.95, .22], f: [-1, 0, .2], gl: .06, bG: [.50, -.60, .60], aG: [-.10, .10, .98], kG: [-.5, .3, .4], dG: .5, ht: -6 }, doux] ] },
  // la main de métal à la gorge, le bras qui monte : tenu tant que le temps du geste ne repart pas
  etrangle: { dur: 1.2, evt: [], cles: [
    [.14, { pz: .02, py: -.03, bt: 10, bl: -8, ct: 14, cl: -8, tt: 14, tl: -16, tr: 0, cr: 0, eG: [-10, 30], eD: [10, -4], bD: [-.44, -.88, -.10], aD: [-.24, -.92, .20], h: [-.26, -.94, .10], f: [-1, 0, .2], gl: .06, bG: [.30, -.05, .95], aG: [-.14, .22, .96], kG: [-.55, .83, 0], dG: .5, ht: 0 }, vif],
    [.60, { pz: .02, py: .012, bt: 4, bl: -6, ct: 6, cl: -8, tt: 6, tl: -14, tr: -3, cr: 0, eG: [-20, 22], eD: [12, -6], bD: [-.40, -.90, -.12], aD: [-.20, -.95, .14], h: [-.22, -.96, .08], f: [-1, 0, .2], gl: .06, bG: [.74, .02, .56], aG: [-.60, .52, .60], kG: [-.55, .83, 0], dG: .8, ht: -8 }, doux],
    [.80, { pz: .03, py: .012, bt: 5, bl: -6, ct: 7, cl: -8, tt: 7, tl: -14, tr: -3, cr: 0, eG: [-22, 24], eD: [12, -6], bD: [-.40, -.90, -.12], aD: [-.20, -.95, .14], h: [-.22, -.96, .08], f: [-1, 0, .2], gl: .06, bG: [.76, .06, .54], aG: [-.60, .54, .58], kG: [-.55, .83, 0], dG: .95, ht: -8 }, doux] ] },
  // repoussé : le buste part en arrière, les bras s'ouvrent, deux pas pour se rattraper
  repousse: { dur: 1.35, evt: [], cles: [
    [.12, { pz: -.05, py: -.02, bt: -6, bl: 8, ct: -8, cl: 12, tt: -14, tl: 18, tr: -8, cr: -4, eG: [-16, -16], eD: [-8, -14], bD: [-.86, -.34, .16], aD: [-.62, -.30, .60], h: [-.55, .10, .80], f: [-.8, -.4, .2], gl: 0, bG: [.88, .10, .20], aG: [.62, .52, .50], kG: [-.5, .5, .5], dG: .1, ht: -14 }, vif],
    [.62, { pz: -.02, py: -.08, bt: 10, bl: 2, ct: 18, cl: 4, tt: 28, tl: 4, tr: 7, cr: 4, eG: [-6, 14], eD: [8, 8], bD: [-.46, -.86, .16], aD: [-.24, -.90, .32], h: [-.30, -.90, .28], f: [-1, 0, .2], gl: .04, bG: [.62, -.62, .30], aG: [.20, -.40, .88], kG: [-.5, .5, .5], dG: .3, ht: 8 }, doux],
    [1.00, { pz: 0, py: -.06, bt: 12, bl: 0, ct: 20, cl: 0, tt: 34, tl: 0, tr: 2, cr: 1, eG: [-8, 16], eD: [6, 8], bD: [-.38, -.92, .10], aD: [-.16, -.94, .26], h: [-.24, -.94, .22], f: [-1, 0, .2], gl: .05, bG: [.54, -.78, .20], aG: [.18, -.70, .68], kG: [-.5, .5, .5], dG: .6, ht: 4 }, doux] ] },
  // la main se referme sur le manche à la hauteur H (mètres du modèle), tire, et l'arrache
  reprend: { dur: 1.05, evt: [[.34, 'prend'], [.62, 'arrache']], cles: H => { const b = lim((1.12 - H) / 1.0, -.2, 1), y = lim(H - 1.18 + .55 * Math.max(0, b), -.9, .5); return [
    [.30, { pz: .04, py: -.02 - .26 * Math.max(0, b), bt: 12 + 24 * b, bl: 8, ct: 14 + 24 * b, cl: 12, tt: 12 + 34 * b, tl: 20, tr: 0, cr: 0, eD: [-6 + 16 * b, 32], bD: [-.24, y - .1, .92], aD: [.06, y, .95], h: [.05, .5, .85], f: [0, -.8, .5], gl: 0, bG: [.40, -.80, -.30], aG: [.14, -.60, .75], kG: [-.8, .2, .5], dG: .1, ht: 0 }, doux],
    [.52, { pz: .00, py: -.04 - .24 * Math.max(0, b), bt: 10 + 22 * b, bl: 4, ct: 12 + 22 * b, cl: 6, tt: 10 + 30 * b, tl: 10, tr: 4, cr: 2, eD: [-2 + 14 * b, 24], bD: [-.34, y - .1, .86], aD: [.02, y, .95], h: [.05, .5, .85], f: [0, -.8, .5], gl: 0, bG: [.30, -.40, .85], aG: [-.02, .10, .98], kG: [-.95, .1, 0], dG: 0, ht: 4 }, doux],
    [.68, { pz: -.05, py: -.02, bt: 4, bl: -14, ct: 6, cl: -18, tt: 4, tl: -30, tr: 6, cr: 3, eD: [-10, -16], bD: [-.80, -.30, -.40], aD: [-.46, .50, .70], h: [-.30, .75, .55], f: [-.4, -.4, .8], gl: 0, bG: [.42, -.50, .74], aG: [-.02, -.10, .98], kG: [-.8, .4, 0], dG: .4, ht: 2 }, vif] ]; } },
};
// instants du passage par-dessus : départ et fin de l'avancée du corps
export const GLISSE = { part: .46, pose: 1.18 };
// canaux que les gestes imposent sur chaque image (la tête garde sa visée)
const pris = c => { const o = vide(); for (const n in o) if (n in c) { if (typeof o[n] === 'number') o[n] = c[n]; else c[n].forEach((x, i) => o[n][i] = x); } return o; };
const poses = L => L.map(([t, c, f]) => [t, pris(c), f]); for (const g of Object.values(GESTES)) if (typeof g.cles !== 'function') g.cles = poses(g.cles);

export class Demarche {
  /* perso : objet Perso du jeu (racine, os, H). o : { sol(x, z, y) → hauteur, surPas(cote, force, pos), surCoup(nom, quand), surRacle(force 0 à 1, pos) : chaque image tant que le fer frotte, puis une fois avec 0 } */
  constructor(perso, o = {}) {
    this.P = perso; this.os = perso.os; Object.assign(this, { sol: null, surPas: null, surCoup: null, surRacle: null }, o); const os = this.os, n0 = new V(0, 0, 1), cle = (n, d, k) => { this.inv[n] = this.repere(d, k, new Qt()).invert(); };
    this._x = new V(); this._y = new V(); this._z = new V(); this._m = new THREE.Matrix4(); this.inv = {}; this.G = {}; for (const n of [...CORPS, 'racine']) this.G[n] = new Qt(); this.pere = {}; for (const n of CORPS) this.pere[n] = os.get(n)?.parent?.name || 'racine';
    const pos = n => os.get(n).position; for (const s of ['G', 'D']) { cle('cuisse_' + s, pos('jambe_' + s), n0); cle('jambe_' + s, pos('pied_' + s), n0); cle('bras_' + s, pos('avant_' + s), n0); cle('avant_' + s, pos('main_' + s), n0); cle('main_' + s, pos('doigts_' + s), n0); }
    const b = os.get('hache')?.userData.bout; this.hT = new V(...(b || [0, -.2, .2])).normalize(); const D = pos('doigts_D').clone().normalize(), Y = D.clone().addScaledVector(this.hT, -D.dot(this.hT)).normalize(); if (os.get('hache')) { cle('hache', this.hT, Y); this.h0 = pos('hache').clone(); }
    this.b0 = pos('bassin').clone(); this.la = pos('jambe_G').length(); this.lb = pos('pied_G').length(); this.hc = pos('cuisse_G').clone(); this.ha = this.b0.y + pos('cuisse_G').y + pos('jambe_G').y + pos('pied_G').y; this.zb = pos('orteil_G').z; this.zt = .085;
    this.A = vide(); this.B = vide(); this.C = vide(); this.O = vide(); this.R = { y: 0, t: 0, h: 0, b: 0 }; this.vR = { y: 0, t: 0, h: 0, b: 0 }; this.pied = {}; for (const c of ['G', 'D']) this.pied[c] = { F: new V(), y: 0, pit: 0, A: new V(), A0: new V(), p0: 0, y0: 0, mode: 'sol', s: 0, u: .3 };
    this.p0 = new V(); this.dir = new V(0, 0, 1); this.M = new THREE.Matrix4(); this.Mi = new THREE.Matrix4(); this.t = Math.random() * 9; this.remet();
  }
  remet() { this.neuf = true; this.ph = 0; this.v = 0; this.mv = 0; this.r = 0; this.k = this.k ?? 0; this.g = null; this.kg = 0; this.kl = 0; this.kt = 0; this.kr = 0; this.ka = 0; this.yaw = 0; this.pit = 0; this.tilt = 0; this.tT = 0; this.esc = 0; this.yB = null; this.tic = 0; this.tTic = 3; this.kf = this.kf0 = 0; this.tb = .36; this.fz = 0; this.Z = null; }
  repere(d, k, o) { const y = this._y.copy(d).normalize(), z = this._z.copy(k).addScaledVector(y, -k.dot(y)); if (z.lengthSq() < 1e-8) z.set(y.y, -y.x, .01).addScaledVector(y, -.01 * y.z); z.normalize(); const x = this._x.crossVectors(y, z); return o.setFromRotationMatrix(this._m.makeBasis(x, y, z)); }
  // même chose à partir de l'axe de côté (jambes) : jamais dégénéré, même cuisse à l'horizontale
  viseX(n, d, cote) { const y = this._y.copy(d).normalize(), x = this._x.copy(cote).addScaledVector(y, -cote.dot(y)).normalize(), z = this._z.crossVectors(x, y); return this.G[n].setFromRotationMatrix(this._m.makeBasis(x, y, z)).multiply(this.inv[n]); }
  vise(n, d, k) { return this.repere(d, k, this.G[n]).multiply(this.inv[n]); }
  eul(n, t, l, r) { return this.G[n].setFromEuler(E.set(t * DEG, l * DEG, r * DEG, 'YXZ')); }
  /* lance un geste : 'hache', 'porte', 'poing', 'lance', 'glisse' ou 'reprend' ; vitesse 1 = normale ; haut : hauteur du meuble ou de la prise, en mètres */
  coup(nom, o = {}) { let d = GESTES[nom], coupe = this.kg > .02; if (typeof d.cles === 'function') d = { ...d, cles: poses(d.cles((o.haut ?? .9) / (this.ech || 1.1))) }; if (this.Z && (coupe || d.cles[0][0] < .12)) { this.Z0 = melange(this.Z0 ||= vide(), this.Z, this.Z, 0); this.fz = 1; this.dz = coupe ? .17 : .10; } /* un geste sec, ou qui en coupe un autre, repart de la pose où il est : jamais d'un saut */ this.g = { nom, d, t: 0, v: o.vitesse || 1, i: 0 }; return this.g; }
  get enCoup() { return !!this.g; } // nue : la main droite est vide, la hache n'est pas dessinée

  /* à appeler une fois par image, après l'animateur et avant les mèches.
     o : cible (Vector3 monde ou null), course (0 à 1 ; absent = d'après la vitesse), leve, tend, racle, traque (0 à 1), tombe (tête baissée, radians), tics (0 à 1), poids (0 à 1) */
  maj(dt, o = {}) {
    this.dt = dt = lim(dt, 0, .1); const S = this.P.racine; S.updateWorldMatrix(true, false); this.M.copy(S.matrixWorld); this.Mi.copy(this.M).invert(); const m = this.M.elements, ech = this.ech = Math.hypot(m[4], m[5], m[6]), ry = this.ry = Math.atan2(m[8], m[10]), p = a1.setFromMatrixPosition(this.M); this.t += dt;
    const dX = p.x - this.p0.x, dZ = p.z - this.p0.z, D = Math.hypot(dX, dZ); if (this.neuf || D > .8 || Math.abs(p.y - this.p0.y) > .7) { this.p0.copy(p); this.pose0(p); this.neuf = false; return this.maj(dt, o); } this.p0.copy(p);
    const vi = dt > 0 ? D / dt : 0; this.v += (vi - this.v) * am(vi > this.v ? 10 : 14, dt); if (this.v < .01) this.v = 0; if (D > 1e-5) { a2.set(dX / D, 0, dZ / D); this.dir.lerp(a2, am(10, dt)).normalize(); }
    const v = this.v, veutC = o.course ?? (v > (this.r > .5 ? 1.5 : 1.75) ? 1 : 0); this.r += (veutC - this.r) * am(6, dt); const r = this.r < .002 ? 0 : this.r > .998 ? 1 : this.r, X = this.X ||= {}; for (const n in REGLAGES) X[n] = mix(REGLAGES[n][0], REGLAGES[n][1], r);
    this.mv += (dx(v, .05, .55) - this.mv) * am(9, dt); { const w = .42 * ech, h = this.hSol(p.x + this.dir.x * w, p.z + this.dir.z * w, p.y), b = this.hSol(p.x - this.dir.x * w, p.z - this.dir.z * w, p.y); this.esc += (dx(Math.abs(h - b), .10, .30) * (v > .05) - this.esc) * am(7, dt); } this.pas(dt, v, r, X, p, ry, ech); this.ressorts(dt);
    // ── pose du haut : marche ↔ course ↔ arrêt, puis hache levée, main tendue, geste
    const q = this.ph, Mv = this.mv, A = this.A, B = this.B, O = this.O; this.kt += ((o.traque || 0) - this.kt) * am(3, dt); marche(A, q, 1, this.R); if (r > 0) { course(B, q, 1, this.R); melange(A, A, B, r); } if (Mv < .999) { arret(B, this.t, this.R, this.kt); melange(O, B, A, Mv); } else melange(O, A, A, 0);
    O.py -= X.bas * mix(.30, 1, Mv); const kr = this.kr += ((o.racle || 0) - this.kr) * am(4, dt); if (kr > .002) this.traine(O, kr, q, Mv);
    this.kl += ((o.leve || 0) - this.kl) * am(o.leve ? 8 : 4, dt); this.ka += ((o.tend || 0) - this.ka) * am(6, dt);
    if (this.kl > .002) { melange(B, O, O, 0); leve(B, q, Mv); B.tt += O.tt; B.tl += O.tl * .4; B.tr += O.tr; melange(O, O, B, this.kl); } if (this.ka > .002) { melange(B, O, O, 0); tend(B, q, Mv); melange(O, O, B, this.ka); }
    { const a = this.ra = (this.ra || 0) + ((this.rage || 0) - (this.ra || 0)) * am(2, dt); if (a > .01) { const s = Math.sin(this.t * 5.4), w = Math.sin(this.t * 21) * Math.sin(this.t * 3.1); O.eG[0] -= a * (24 + 8 * s); O.eD[0] -= a * (26 + 8 * s); O.eG[1] += 10 * a; O.eD[1] += 9 * a; O.ct += a * (6 + 5 * s); O.tt += a * (15 + 4 * s + w); O.ht -= 14 * a; O.hr += a * (w * 5 + 9 * Math.sin(this.t * 1.3)); O.bG[0] += .55 * a; O.bD[0] -= .50 * a; O.bG[2] -= .22 * a; O.dG = Math.min(1, O.dG + .3 * a); } } // en colère : épaules hautes, souffle court, bras écartés, la tête tremble
    this.geste(dt, O); this.enLair(O);
    // ── squelette
    this.k += ((o.poids ?? 1) - this.k) * am(9, dt); if (o.net) this.k = o.poids ?? 1; this.squelette(O, X, r, kr); this.tete(dt, o, O); this.applique();
    if (this.surRacle) { const fo = this.racleOk ? kr * this.k * (1 - this.kg) * (1 - this.kl) * dx(v, .06, .7) : 0; if (fo > .02 || this.fo > .02) { const b = this.os.get('hache'); if (b) { b.updateWorldMatrix(true, false); this.surRacle(this.fo = fo > .02 ? fo : 0, a3.copy(this.hT).multiplyScalar(.425).applyMatrix4(b.matrixWorld)); } } }
  }
  // ── pieds ────────────────────────────────────────────────────────────────
  hSol(x, z, y) { const h = this.sol ? this.sol(x, z, y) : y; return Number.isFinite(h) && Math.abs(h - y) < .55 ? h : y; }
  neutre(c, p, ry, ech, o) { const s = c === 'G' ? 1 : -1, x = s * (c === 'G' ? .098 : .112) * ech, z = (c === 'G' ? .045 : -.055) * ech, a = Math.sin(ry), b = Math.cos(ry); o.set(p.x + x * b + z * a, 0, p.z - x * a + z * b); o.y = this.hSol(o.x, o.z, p.y); return o; }
  pose0(p) { for (const c of ['G', 'D']) { const f = this.pied[c]; this.neutre(c, p, this.ry, this.ech, f.F); f.y = this.ry + (c === 'G' ? 12 : -16) * DEG; f.pit = 0; f.mode = 'sol'; f.u = .3; this.cheville(f.F, f.y, 0, this.ech, f.A); } this.v = this.mv = 0; }
  // cheville d'un pied posé : il roule sur le talon (pit < 0) puis sur l'avant (pit > 0)
  cheville(F, y, pit, e, o) { const s = Math.sin(pit), c = Math.cos(pit), h = this.ha * e, zp = (pit < 0 ? -this.zt : this.zb) * e, Y = h * c + zp * s + (pit > ORT ? Math.sin(pit - ORT) * .115 * e : 0), Z = zp + h * s - zp * c; return o.set(F.x + Math.sin(y) * Z, F.y + Y, F.z + Math.cos(y) * Z); }
  haut(pit, e) { const s = Math.sin(pit), c = Math.cos(pit); return e * (this.ha * c + (pit < 0 ? -this.zt : this.zb) * s + (pit > ORT ? Math.sin(pit - ORT) * .115 : 0)); }
  pas(dt, v, r, X, p, ry, ech) {
    const L = this.L = foulee(v, r) * (1 - .36 * this.esc), vol = this.pied.G.mode === 'vol' || this.pied.D.mode === 'vol', mini = vol ? 1.25 * (1 - dx(v, .1, .4)) : 0; let cad = v / L; const arrete = v < .045 && !vol;
    if (arrete) { this.tArret = (this.tArret || 0) + dt; cad = 0; } else { if (this.tArret > .15 && v > .045) { const g = this.recul('G', p, ry), d = this.recul('D', p, ry); this.ph = d <= g ? fr(X.decale + X.appuiD * .82) : X.appuiG * .82; } this.tArret = 0; cad = Math.max(cad, mini); } this.ph = fr(this.ph + cad * dt); this.cad = cad;
    for (const c of ['G', 'D']) {
      const f = this.pied[c], sg = c === 'G' ? 1 : -1, b = c === 'G' ? X.appuiG : X.appuiD, q = c === 'G' ? this.ph : fr(this.ph - X.decale), autre = this.pied[c === 'G' ? 'D' : 'G'];
      if (f.mode === 'pas') { f.s += dt / f.duree; const but = q => v > .1 ? this.atterrit(f, c, p, ry, v, X, ech, v * Math.max(0, 1 - f.s) * f.duree, q) : this.neutre(c, p, ry, ech, q); if (f.s >= 1) { f.mode = 'sol'; f.pit = 0; f.u = .3; but(f.F); f.y = ry + sg * 13 * DEG; this.choc(c, .35, r); } else { but(a2); this.enVol(f, f.s, a2, ry + sg * 13 * DEG, 0, .02, .02, c, ech); } }
      else if (f.mode === 'sol') {
        if (Math.hypot(f.F.x - p.x, f.F.z - p.z) > (.49 + .13 * r) * ech || Math.abs((f.F.x - p.x) * Math.cos(ry) - (f.F.z - p.z) * Math.sin(ry) - sg * X.ecart * ech) > .21 * ech) this.decolle(f, 'pas', .26); // virage serré, recul : le pied resté loin derrière est rappelé
        else if (arrete) { f.pit *= Math.exp(-dt * 9); this.neutre(c, p, ry, ech, a2); const e = Math.hypot(a2.x - f.F.x, a2.z - f.F.z), y = Math.abs(ang(ry + sg * 13 * DEG - f.y)); if (this.tArret > .12 && autre.mode === 'sol' && (e > .13 * ech || y > .62)) this.decolle(f, 'pas'); }
        else { f.u = q / b; if (q >= b && (autre.mode === 'sol' || r > .4)) { this.decolle(f, 'vol'); f.s0 = (q - b) / (1 - b); } else { const u = Math.min(1, f.u), a = X.talon * (c === 'G' ? .45 : 1) * DEG, k = X.poussee * (c === 'G' ? .72 : 1) * DEG, d0 = mix(.62, .45, r); const pc = u < .16 ? -a * (1 - doux(u / .16)) : u > d0 ? k * Math.pow((u - d0) / (1 - d0), 1.6) : 0; f.pit += (pc - f.pit) * am(u < .16 ? 60 : 26 + 30 * r, dt); } }
        if (f.mode === 'sol') this.cheville(f.F, f.y, f.pit, ech, f.A);
      }
      if (f.mode === 'vol') {
        const s = q >= b ? ((q - b) / (1 - b) - f.s0) / (1 - f.s0) : 1; f.s = Math.max(f.s, lim(s, 0, 1)); if (q < b && f.s > .5 || f.s >= .9999) { const u = X.talon * (c === 'G' ? .45 : 1) * DEG; this.atterrit(f, c, p, ry, v, X, ech, 0); f.mode = 'sol'; f.pit = -u; this.cheville(f.F, f.y, f.pit, ech, f.A); this.choc(c, 1, r); f.u = 0; continue; }
        const reste = cad > 1e-4 ? v * (1 - f.s) * (1 - b) / cad : 0; this.atterrit(f, c, p, ry, v, X, ech, reste, a2); this.enVol(f, f.s, a2, ry + sg * X.ouvre * (c === 'G' ? 1.3 : 1) * DEG, -X.talon * (c === 'G' ? .45 : 1) * DEG, c === 'G' ? X.leveG : X.leveD, c === 'G' ? X.cercleG : -.006, c, ech, r);
      }
    }
  }
  recul(c, p, ry) { const f = this.pied[c].F; return (f.x - p.x) * Math.sin(ry) + (f.z - p.z) * Math.cos(ry); }
  decolle(f, mode, duree = .46) { f.mode = mode; f.duree = duree; f.s = 0; f.gs = f.F.y; f.A0.copy(f.A); f.p0 = f.pit; f.yA = f.y; f.g0 = f.F.y; }
  // point du sol où le pied se posera : la racine aura avancé de « reste »
  atterrit(f, c, p, ry, v, X, ech, reste, o = f.F) { const s = c === 'G' ? 1 : -1, b = c === 'G' ? X.appuiG : X.appuiD, L = this.L, z = Math.min(.40 * ech, b * L * .5 * dx(v, .02, .5)) + X.centre * ech, a = Math.sin(ry), k = Math.cos(ry), x = s * X.ecart * ech; o.set(p.x + this.dir.x * (reste + z) + x * k, 0, p.z + this.dir.z * (reste + z) - x * a); o.y = this.hSol(o.x, o.z, p.y); if (o === f.F) f.y = ry + s * X.ouvre * (c === 'G' ? 1.3 : 1) * DEG; return o; }
  enVol(f, s, F, y, pit1, garde, cercle, c, e, r = 0) {
    const traine = c === 'G' && f.mode === 'vol' ? 1 - r : 0, k = herm(s, .15, mix(.45, .80, r)), fl = r * 34 * DEG * Math.sin(PI * Math.pow(s, .62)); let pit = mix(f.p0, pit1, mix(dx(s, .02, .80), dx(s, .45, .98), traine)) + fl; if (f.mode === 'pas') pit = f.p0 * (1 - dx(s, 0, .7)) + 14 * DEG * Math.sin(PI * s);
    f.pit = pit; f.y = f.yA + ang(y - f.yA) * dx(s, .1, .9); this.cheville(F, y, pit1, e, a3); f.gs += (F.y - f.gs) * .28; const g = mix(f.g0, f.gs, dx(s, .10, .75)), sg = c === 'G' ? 1 : -1, l = sg * cercle * e * Math.sin(PI * s), b = Math.sin(PI * Math.pow(s, mix(.85, .72, r)));
    f.A.set(mix(f.A0.x, a3.x, k) + Math.cos(this.ry) * l, g + this.haut(pit, e) + garde * e * b + Math.max(0, f.gs - f.g0) * .16 * Math.sin(PI * s), mix(f.A0.z, a3.z, k) - Math.sin(this.ry) * l); f.F.copy(F).setY(g);
  }
  // ── chocs : chaque pose de pied secoue le corps, les épaules, la hache
  choc(c, f, r) { const k = f * mix(1, 1.5, r) * lim(.5 + this.v * .5, .5, 1.6), V_ = this.vR; if (c === 'D') { V_.y -= .30 * k; V_.t += 46 * k; V_.h += 60 * k; V_.b += 30 * k; } else { V_.y -= .19 * k; V_.t += 26 * k; V_.h -= 40 * k; V_.b -= 55 * k; } if (!(this.kf > .3)) this.surPas?.(c, f, this.pied[c].F, r); }
  ressorts(dt) { const R = this.R, W = this.vR, n = Math.max(1, Math.ceil(dt / .008)), h = dt / n; for (let i = 0; i < n; i++) for (const [c, k, a] of RES) { W[c] += (-k * R[c] - a * W[c]) * h; R[c] += W[c] * h; } }
  // la hache traîne : épaule basse, bras en arrière, le fer touche vraiment le sol
  traine(O, k, p, m) { const B = this.B; melange(B, O, O, 0); B.py -= .042; B.bt += 4; B.ct += 9; B.cr += 7; B.tt += 12; B.tr += 10; B.tl -= 9; met(B.eD, O.eD[0] + 13, 0); pend(B.bD, -1, -12 + 4 * m * cs(p, .02), 12); pend(B.aD, -1, -6 + 5 * m * cs(p, .06), 9); B.gl = .150; melange(O, O, B, k); }
  geste(dt, O) {
    const g = this.g; if (g) { const t0 = g.t; g.t += dt * g.v; for (const [t, n] of g.d.evt) if (t0 < t && g.t >= t) this.surCoup?.(g.nom, n); if (g.t >= g.d.dur) this.g = null; else { const K = g.d.cles; let i = 0; while (i < K.length && g.t > K[i][0]) i++; const C = this.C; if (i === 0) { this.kg = K[0][2](g.t / K[0][0]); melange(C, K[0][1], K[0][1], 0); } else if (i < K.length) { this.kg = 1; melange(C, K[i - 1][1], K[i][1], K[i][2]((g.t - K[i - 1][0]) / (K[i][0] - K[i - 1][0]))); } else { const u = (g.t - K[i - 1][0]) / (g.d.dur - K[i - 1][0]); this.kg = 1 - doux(lim(u, 0, 1)); melange(C, K[i - 1][1], K[i - 1][1], 0); }
      const T = g.d.tremble; if (T && g.t > T[0] && g.t < T[1]) { const e = Math.exp(-(g.t - T[0]) * 9), w = Math.sin(g.t * 88) * e, tire = dx(g.t, T[0] + .22, T[1]) * Math.sin(g.t * 31); C.h[0] += w * .05 + tire * .03; C.h[1] += w * .06; C.tt += w * 3 + tire * 1.6; C.py += tire * .004; } } } else this.kg = Math.max(0, this.kg - dt * 6);
    if (this.kg > .001) { const k = this.kg, y = O.py, C = this.C, sy = C.py; C.py = O.py + sy; const hr = O.hr; melange(O, O, C, k); O.hr = hr; C.py = sy; }
    if (this.fz > 0) { this.fz = Math.max(0, this.fz - dt / this.dz); const hr = O.hr, kf = O.kf; melange(O, O, this.Z0, doux(this.fz)); O.hr = hr; O.kf = kf; }
  }
  // pendant un saut, les chevilles suivent le corps au lieu du sol ; à la retombée, elles se replantent là où il est
  enLair(O) {
    const k = this.kf = O.kf; if (k < .002) return; for (const c of ['G', 'D']) { const f = this.pied[c]; f.A.lerp(b1.fromArray(O['f' + c]).applyMatrix4(this.M), k); f.pit += (O['p' + c] * DEG - f.pit) * k; f.y += ang(this.ry - f.y) * k; }
    if (k < this.kf0) { if (!this.replante) { this.replante = true; const p = a1.setFromMatrixPosition(this.M); for (const c of ['G', 'D']) { const f = this.pied[c]; this.neutre(c, p, this.ry, this.ech, f.F); f.mode = 'sol'; f.u = .3; } } } else this.replante = false; this.kf0 = k;
  }
  // ── pose → quaternions du corps (repère du modèle)
  squelette(O, X, r, kr) {
    const G = this.G, os = this.os, u = b1, w = b2; G.racine.identity(); this.eul('bassin', O.bt, O.bl, O.br); this.eul('colonne', O.ct, O.cl, O.cr); this.eul('torse', O.tt, O.tl, O.tr);
    // bassin aussi haut que les deux jambes le permettent
    const base = this.b0.y + O.py; let ymax = 9; for (const c of ['G', 'D']) { const f = this.pied[c]; f.m ||= new V(); f.m.copy(f.A).applyMatrix4(this.Mi); f.o ||= new V(); f.o.copy(this.hc); if (c === 'D') f.o.x *= -1; f.o.applyQuaternion(G.bassin); const x = f.m.x - O.px - this.b0.x - f.o.x, z = f.m.z - O.pz - this.b0.z - f.o.z, l = (this.la + this.lb - .002) * .98, h = f.m.y + Math.sqrt(Math.max(.01, l * l - x * x - z * z)) - f.o.y + (f.mode === 'sol' ? .05 * r * dx(f.u, .55, 1) : .05 * r * (1 - f.s) + .30 * Math.pow(Math.sin(PI * f.s), .6)); ymax = smin(ymax, h); }
    const B = this.PB ||= new V(); const y1 = smin(base, ymax, .006); this.yB = this.yB === null ? y1 : this.yB + (y1 - this.yB) * am(y1 > this.yB ? 16 : 38, this.dt); B.set(this.b0.x + O.px, this.yB, this.b0.z + O.pz);
    for (const c of ['G', 'D']) { const f = this.pied[c], sg = c === 'G' ? 1 : -1; u.copy(B).add(f.o); w.copy(f.m).sub(u); let d = w.length(); const a = this.la, b = this.lb, dm = a + b - .002; w.multiplyScalar(1 / d); { const d1 = dm * .975; if (d > d1) d = d1 + (dm - d1) * (1 - Math.exp(-(d - d1) / (dm - d1))); d = Math.max(.2, d); } const yp = ang(f.y - this.ry) * .55 + O.bl * DEG * .45 + sg * .05, cote = b3.set(-Math.cos(yp), 0, Math.sin(yp)), K = b4.crossVectors(cote, w).normalize(), co = lim((a * a + d * d - b * b) / (2 * a * d), -1, 1), si = Math.sqrt(1 - co * co); const cu = b5.copy(w).multiplyScalar(co).addScaledVector(K, si), ja = b6.copy(w).multiplyScalar(d).addScaledVector(cu, -a); this.viseX('cuisse_' + c, cu, cote); this.viseX('jambe_' + c, ja, cote); const y = f.y - this.ry; G['pied_' + c].setFromEuler(E.set(f.pit, y, 0, 'YXZ')); const plie = f.mode === 'sol' ? lim(f.pit, 0, ORT) : lim(f.pit, 0, ORT) * (1 - f.s); G['orteil_' + c].setFromEuler(E.set(f.pit - plie, y, 0, 'YXZ')); }
    // épaules et bras
    for (const c of ['G', 'D']) { const s = c === 'G' ? 1 : -1, e = O['e' + c]; q1.setFromEuler(E.set(0, -s * e[1] * DEG, -s * e[0] * DEG, 'YXZ')); G['epaule_' + c].copy(G.torse).multiply(q1); }
    const bG = b1.fromArray(O.bG).normalize(), aG = b2.fromArray(O.aG).normalize(), k = b3.fromArray(O.kG); if (this.gorge && this.g?.nom === 'etrangle') { this.saisit(B, bG, aG, k, this.gorge, this.kg * dx(this.g.t, .02, .14)); bG.toArray(O.bG); aG.toArray(O.aG); k.toArray(O.kG); } this.vise('bras_G', bG, b4.copy(aG).addScaledVector(bG, -aG.dot(bG)).multiplyScalar(3).addScaledVector(k, .35)); this.vise('avant_G', aG, k); this.vise('main_G', b4.copy(aG).addScaledVector(b5.crossVectors(k, aG), .10).addScaledVector(k, .06), k);
    q1.setFromEuler(E.set(0, .10, -(.25 + O.dG * .9), 'XYZ')); G.doigts_G.copy(G.main_G).multiply(q1); q1.setFromEuler(E.set(.25 * O.dG, 0, -.55 * O.dG, 'XYZ')); G.pouce_G.copy(G.main_G).multiply(q1);
    const bD = b1.fromArray(O.bD).normalize(), aD = b2.fromArray(O.aD).normalize(), h = b3.fromArray(O.h).normalize(), f = b4.fromArray(O.f); kr *= 1 - this.kl; if (kr > .002) this.auSol(B, bD, aD, h, f, O, kr);
    this.vise('hache', h, f); q2.copy(G.hache); const po = b5.set(0, 0, 1).applyQuaternion(q2); this.vise('bras_D', bD, b6.copy(aD).addScaledVector(bD, -aD.dot(bD)).multiplyScalar(3).addScaledVector(po, .30)); this.vise('avant_D', aD, b6.copy(po).addScaledVector(b7.set(0, 0, 1).applyQuaternion(G.bras_D), .45)); { const a = G.avant_D.angleTo(q2); G.main_D.copy(G.avant_D).slerp(q2, a < .01 ? 1 : Math.min(1, .72 / a, .82)); }
    if (this.nue) { G.main_D.copy(G.avant_D); G.doigts_D.copy(G.main_D).multiply(MOLLE); G.pouce_D.copy(G.main_D); } else { G.doigts_D.copy(G.main_D).multiply(FERME); G.pouce_D.copy(G.main_D).multiply(POUCE); } this.gl = O.gl; this.Z = melange(this.Z ||= vide(), O, O, 0);
  }
  // la main de métal va exactement au point T (monde) : épaule, coude tourné vers le dehors, poignet
  saisit(B, bG, aG, k, T, w) {
    const G = this.G, os = this.os, q = b6.copy(os.get('colonne').position).applyQuaternion(G.bassin).add(B); q.add(b7.copy(os.get('torse').position).applyQuaternion(G.colonne)).add(b7.copy(os.get('epaule_G').position).applyQuaternion(G.torse)).add(b7.copy(os.get('bras_G').position).applyQuaternion(G.epaule_G));
    const l = this.lg1 ||= os.get('avant_G').position.length(), n = this.lg2 ||= os.get('main_G').position.length(), d = b5.copy(T).applyMatrix4(this.Mi).sub(q); let D = d.length(); if (D < .05) return; d.multiplyScalar(1 / D); D = lim(D, Math.abs(l - n) + .02, (l + n) * .995); const co = lim((l * l + D * D - n * n) / (2 * l * D), -1, 1), si = Math.sqrt(1 - co * co), v = b7.set(.96, -.22, -.1).addScaledVector(d, -(d.x * .96 - d.y * .22 - d.z * .1)); if (v.lengthSq() < 1e-4) return; v.normalize();
    b4.copy(d).multiplyScalar(co * l).addScaledVector(v, si * l); q.copy(d).multiplyScalar(D).sub(b4).normalize(); bG.lerp(b4.normalize(), w).normalize(); aG.lerp(q, w).normalize(); k.set(-.2, .95, .1).addScaledVector(aG, .2 * aG.x - .95 * aG.y - .1 * aG.z); if (k.lengthSq() < 1e-4) k.set(1, 0, 0); k.normalize();
  }
  // le manche s'incline juste assez pour que le fer frotte le sol, derrière lui
  auSol(B, bD, aD, h, f, O, kr) { const G = this.G, os = this.os, q = b6.copy(os.get('colonne').position).applyQuaternion(G.bassin).add(B); q.add(b7.copy(os.get('torse').position).applyQuaternion(G.colonne)).add(b7.copy(os.get('epaule_D').position).applyQuaternion(G.torse)).add(b7.copy(os.get('bras_D').position).applyQuaternion(G.epaule_D)).addScaledVector(bD, this.la_ ||= os.get('avant_D').position.length()).addScaledVector(aD, (this.lm_ ||= os.get('main_D').position.length()) + .08); const l = .435 + O.gl, y = -(q.y - .012) / l, yy = Math.max(-.985, y), z = Math.sqrt(1 - yy * yy); this.racleOk = y > -1; this.yMain = q.y; h.lerp(b7.set(-.30 * z, yy, -.954 * z), kr).normalize(); f.lerp(b7.set(-1, -.5, .1), kr); }
  tete(dt, o, O) {
    const G = this.G, os = this.os; let yv = 0, pv = 0; const c = o.cible; if (c) { b1.copy(c).applyMatrix4(this.Mi); b2.copy(os.get('colonne').position).applyQuaternion(G.bassin).add(this.PB).add(b3.copy(os.get('torse').position).applyQuaternion(G.colonne)).add(b3.copy(os.get('cou').position).applyQuaternion(G.torse)); b2.y += .20; b1.sub(b2); yv = Math.atan2(b1.x, b1.z); if (Math.abs(yv) > 2.3) yv = 0; pv = lim(-Math.atan2(b1.y, Math.hypot(b1.x, b1.z)), -.75, .75); }
    const k = am(7, dt); this.yaw += (lim(yv, -1.25, 1.25) - this.yaw) * k; this.pit += (pv - this.pit) * k; // en traque, la tête se penche lentement, puis d'un cran
    const T = this.kt; this.tT = T > .5 ? this.tT + dt : 0; const cib = T * (this.sens || 1) * (13 * dx(this.tT, .8, 3.4) + 17 * dx(this.tT, 4.1, 4.22)); this.tilt += (cib - this.tilt) * am(this.tT > 4 ? 30 : 6, dt); if (T < .02) this.sens = Math.random() < .5 ? -1 : 1;
    let jt = 0, jr = 0; if (o.tics) { if ((this.tTic -= dt) < 0) { this.tTic = 1.4 + Math.random() * 3.6; this.tic = .07 + Math.random() * .05; this.jr = (Math.random() < .5 ? -1 : 1) * (12 + Math.random() * 14); this.jt = (Math.random() - .5) * 18; } if ((this.tic -= dt) > 0) { jr = this.jr * o.tics; jt = this.jt * o.tics; } }
    const bas = (this.tb += ((o.tombe ?? mix(.36, .22, this.r)) - this.tb) * am(13, dt)) / DEG, t = this.pit / DEG + bas + O.ht, l = this.yaw / DEG + jt, r = O.hr + this.tilt + jr; this.eul('tete', t, l, r); q1.setFromEuler(E.set((t * .35 + O.tt * .65) * DEG, (l * .5 + O.tl * .5) * DEG, (r * .4 + O.tr * .6) * DEG, 'YXZ')); G.cou.copy(q1);
  }
  applique() {
    const K = this.k, G = this.G, an = this.P.anim; let kT = 0, kB = 0; for (const g of an?.gestes || []) { const w = g.w * g.w * (3 - 2 * g.w); if (g.masque === 'tout') kT = Math.max(kT, w); else if (g.masque !== 'bas') kB = Math.max(kB, w); } // un geste du moteur garde la main sur le bras gauche
    for (const n of CORPS) { const b = this.os.get(n); if (!b) continue; const w = K * (1 - kT) * (BRASG.has(n) ? 1 - kB : HAUT.has(n) ? 1 - kB * .35 : 1); if (w <= 0) continue; q1.copy(G[this.pere[n]]).invert().multiply(G[n]); if (w >= .999) b.quaternion.copy(q1); else b.quaternion.slerp(q1, w); }
    const w = K * (1 - kT), b = this.os.get('bassin'); b.position.lerp(this.PB, w); const h = this.os.get('hache'); if (h) h.scale.setScalar(this.nue ? 1e-4 : 1); if (h) h.position.copy(this.h0).addScaledVector(this.hT, (this.gl || 0) * w);
  }
}
const E = new THREE.Euler(), a1 = new V(), a2 = new V(), a3 = new V(), b1 = new V(), b2 = new V(), b3 = new V(), b4 = new V(), b5 = new V(), b6 = new V(), b7 = new V(), q1 = new Qt(), q2 = new Qt();
const FERME = new Qt().setFromEuler(new THREE.Euler(0, 0, 1.42)), POUCE = new Qt().setFromEuler(new THREE.Euler(.5, 0, .75)), MOLLE = new Qt().setFromEuler(new THREE.Euler(0, 0, .42)), RES = [['y', 210, 17], ['t', 120, 13], ['h', 46, 5.5], ['b', 60, 6]];
