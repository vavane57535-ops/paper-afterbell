// Voix en onomatopées, façon petit instrument vocal. Chaque personnage a son gabarit (hauteur, longueur du conduit, souffle, débit) ; aucun fichier son, tout est calculé une fois.
/* Emploi type dans une bande, avec le temps du jeu (la pause marche donc toute seule) :
     installe(sons) une fois le contexte audio ouvert, puis pour chaque réplique
     const P = chronologie(texte, 'simon'); let n = 0;                                  // au début
     let i = n; while (i < P.bips.length && P.bips[i].t <= t) i++;                      // à chaque image, t = temps écoulé depuis le début de la réplique
     if (i > n) { const b = P.bips[i - 1]; h = sons.joue('babil_simon_' + b.k, { p: bouche, v: b.v * .5, r: b.r, clef: true, bus: 'voix' }); n = i; } // après un à-coup d'image, un seul bip, jamais une rafale ; à plus de .5, Sons plafonne de près et le relief des bips se perd
     nombre de caractères visibles : ceux dont P.lettres[j] <= t ; la phrase est finie à P.duree. Pour couper : ne plus lancer de bips, h.stop(.04). */
const lim = (x, a, b) => x < a ? a : x > b ? b : x, doux = x => x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x), demi = s => Math.pow(2, s / 12), TAU = Math.PI * 2;
const graine = (t, s = 2166136261) => { for (let i = 0; i < t.length; i++) s = Math.imul(s ^ t.charCodeAt(i), 16777619); return s >>> 0; }, hasard = s => () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };

/* hauteur : Hz au repos · conduit : longueur de la gorge (> 1 = grand gabarit, formants plus bas) · ouverture : 1 = voyelles nettes, 0 = bouche immobile · pente : douceur de la source (dB/octave en plus)
   creux : timbre de tube, harmoniques pairs affaiblis et poitrine qui résonne à vide · nasal · rape : une vibration sur deux plus faible · souffle · metal : tintement inharmonique en queue de bip · bande : fréquences gardées (Hz)
   tenue : durée d'un bip (s) · attaque, relache (s) · chute : glissement de hauteur dans le bip (demi-tons)
   debit : lettres par seconde · melodie : amplitude (demi-tons) · air : 'libre', 'rengaine' (télé) ou 'plat' · monte : montée d'une question (demi-tons) · irregulier : flottement du débit · pause : longueur des silences · fin : étirement des dernières lettres · appui : relief entre début de mot et reste */
const SIMON = { conduit: 1.17, ouverture: .66, creux: .7, nasal: 0, rape: 0, bande: [98, 3600] }; // la même gorge avant et après
export const VOIX = {
  simon: { ...SIMON, hauteur: 80, pente: 1.6, souffle: .17, metal: .036, tenue: .116, attaque: .016, relache: .05, chute: -.25, debit: 15.6, melodie: .5, air: 'libre', monte: 1.1, irregulier: .05, pause: 1, fin: 1.18, appui: .06 },
  simon_avant: { ...SIMON, hauteur: 80 * demi(3), pente: 1, souffle: .08, metal: 0, tenue: .086, attaque: .008, relache: .028, chute: .5, debit: 19.5, melodie: 2.6, air: 'libre', monte: 3.6, irregulier: .16, pause: .72, fin: .95, appui: .2 },
  daniel: { hauteur: 116, conduit: 1, ouverture: 1, pente: .6, creux: 0, nasal: 0, rape: .27, souffle: .09, metal: 0, bande: [100, 4600], tenue: .084, attaque: .008, relache: .024, chute: -.9, debit: 18, melodie: 1.7, air: 'libre', monte: 2.8, irregulier: .11, pause: .88, fin: .84, appui: .18 },
  noa: { hauteur: 238, conduit: .82, ouverture: .92, pente: 3, creux: 0, nasal: 0, rape: 0, souffle: .15, metal: 0, bande: [150, 5200], tenue: .078, attaque: .012, relache: .034, chute: .5, debit: 17.4, melodie: 1.8, air: 'libre', monte: 3, irregulier: .1, pause: .95, fin: 1.05, appui: .12 },
  claire: { hauteur: 262, conduit: .80, ouverture: .96, pente: 2.4, creux: 0, nasal: .1, rape: 0, souffle: .12, metal: 0, bande: [160, 5400], tenue: .070, attaque: .010, relache: .028, chute: .4, debit: 19.2, melodie: 2.3, air: 'libre', monte: 3.4, irregulier: .13, pause: .85, fin: .98, appui: .16 },
  alice: { hauteur: 206, conduit: .90, ouverture: .8, pente: 2.6, creux: .3, nasal: 0, rape: 0, souffle: .20, metal: 0, bande: [130, 4600], tenue: .092, attaque: .016, relache: .044, chute: -.2, debit: 14.8, melodie: 1.5, air: 'libre', monte: 2.2, irregulier: .07, pause: 1.05, fin: 1.12, appui: .08 },
  agetha: { hauteur: 224, conduit: .86, ouverture: .9, pente: .2, creux: 0, nasal: .35, rape: .18, souffle: .04, metal: .030, bande: [190, 4200], tenue: .058, attaque: .004, relache: .014, chute: 1.4, debit: 21.5, melodie: 3.2, air: 'libre', monte: 3.8, irregulier: .30, pause: .7, fin: .9, appui: .2 },
  yiero: { hauteur: 46, conduit: 1.42, ouverture: .5, pente: 1.1, creux: .6, nasal: 0, rape: .45, souffle: .22, metal: .045, bande: [40, 2600], tenue: .170, attaque: .020, relache: .070, chute: -.7, debit: 10.4, melodie: .7, air: 'libre', monte: .6, irregulier: .05, pause: 1.15, fin: 1.3, appui: .06 },
  presentateur: { hauteur: 152, conduit: .98, ouverture: .85, pente: -1, creux: 0, nasal: 1, rape: 0, souffle: .02, metal: 0, bande: [420, 2900], tenue: .074, attaque: .006, relache: .02, chute: -.4, debit: 19, melodie: 1.8, air: 'rengaine', monte: 2.2, irregulier: .02, pause: .8, fin: 1, appui: .14 },
  annonce: { hauteur: 186, conduit: .94, ouverture: .55, pente: 6, creux: 0, nasal: 0, rape: 0, souffle: .02, metal: 0, bande: [170, 2400], tenue: .068, attaque: .01, relache: .024, chute: 0, debit: 16, melodie: .5, air: 'plat', monte: 1.2, irregulier: 0, pause: 1, fin: 1, appui: 0 },
};
const voix = n => VOIX[n] || VOIX.daniel;

// ── La partition ──────────────────────────────────────────────
const SILENCES = { ',': .17, ';': .21, ':': .21, '—': .2, '–': .2, '.': .33, '!': .33, '?': .36, '…': .62, '\n': .4 }, LETTRE = /[\p{L}\p{N}]/u, VOY = /[aeiouyàâäéèêëîïôöùûüœæ]/;
// voyelle entendue pour chaque lettre d'un mot : a é i o ou(u) eu(e) è. Les groupes « ou », « eau », « on »… donnent le même son à toutes leurs lettres.
const GROUPES = [[/^eau/, 'o'], [/^(ou|où|oû)/, 'u'], [/^(oi|oî)/, 'a'], [/^au/, 'o'], [/^(ai|ei|aî)/, 'è'], [/^(eu|œu|œ|eû)/, 'e'], [/^(an|am|en|em)(?![aeiouyéèêhnm])/, 'a'], [/^(on|om)(?![aeiouyéèêhnm])/, 'o'], [/^(in|im|un|um|yn)(?![aeiouyéèêhnm])/, 'è'], [/^e(r|z|t)$/, 'é'], [/^e(ll|tt|nn|rr|ss|s|r|l)(?=[^aeiouy])/, 'è'], [/^[éë]/, 'é'], [/^[èê]/, 'è'], [/^[aàâä]/, 'a'], [/^[iîïyuùûü]/, 'i'], [/^[oôö]/, 'o'], [/^e/, 'e'], [/^æ/, 'è']], CHIFFRES = 'éèeauèiièe', MUETTES = /^(e|es|ent|[stxdpz]{1,2})$/; // MUETTES : fins de mot qu'on n'entend pas
const sonne = m => { const o = []; for (let i = 0; i < m.length;) { if (m[i] >= '0' && m[i] <= '9') { o.push(CHIFFRES[+m[i++]]); continue; } if (m[i] === 'q' && m[i + 1] === 'u') { o.push('', ''); i += 2; continue; } const g = VOY.test(m[i]) && GROUPES.find(([re]) => re.test(m.slice(i))); if (!g) { o.push(''); i++; continue; } const n = m.slice(i).match(g[0])[0].length; for (let k = 0; k < n; k++) o.push(g[1]); i += n; } return o; };
export function chronologie(texte, nomVoix, o = {}) {
  texte = String(texte ?? ''); const V = voix(nomVoix), n = texte.length, vite = lim(o.vite || 1, .4, 3), R = hasard(graine(texte) ^ graine(nomVoix)), lettres = new Float32Array(n), bips = []; const C = []; // C : ce qu'il y a à dire, lettre par lettre
  // 1. mots, silences et morceaux de phrase
  let mot = null, morceau = { t: '.', L: [] }; const M = [morceau]; for (let i = 0; i < n; i++) { const c = texte[i], s = SILENCES[c]; if (LETTRE.test(c)) { mot ||= { i, s: '', L: [] }; const x = { i, mot, m: morceau, j: mot.L.length }; mot.s += c.toLowerCase(); mot.L.push(x); morceau.L.push(x); C.push(x); } else if (c === '’' || c === "'" || c === '-') { /* le mot continue : J’étais, là-haut */ } else { mot = null; if (s && !(c === '.' && LETTRE.test(texte[i + 1] || ''))) { if (morceau.L.length) { morceau.t = c; morceau = { t: '.', L: [] }; M.push(morceau); } else if (M.length > 1 && c === '?') M[M.length - 2].t = '?'; C.push({ i, s, c }); } else C.push({ i, vide: true }); } }
  // 2. durée de chaque caractère : la voyelle pèse un peu plus que la consonne, la fin de phrase s'étire ou se resserre selon la voix
  const base = 1 / V.debit; let silence = 0, t = 0; for (let q = 0; q < C.length; q++) { const x = C[q]; if (x.mot) { const L = x.m.L, f = L.length - 1 - L.indexOf(x); x.d = base * (VOY.test(x.mot.s[x.j]) ? 1.08 : .94) * (1 + (R() - .5) * 2 * V.irregulier) * (f < 3 && L.length > 4 ? V.fin : 1); continue; }
    const S = [x]; while (C[q + 1] && !C[q + 1].mot) S.push(C[++q]); const P = S.filter(y => y.s), avant = S[0] !== C[0], apres = !!C[q + 1]; for (const y of S) y.d = 0; if (!P.length) { if (avant && apres) x.d = base * .92; continue; } if (!apres && avant) continue; // entre deux mots : une espace, ou un silence ; après le dernier mot, rien (une réplique « … » seule garde son silence)
    const pts = P.filter(y => y.c === '.').length, d = (pts > 2 ? SILENCES['…'] : Math.max(...P.map(y => y.s))) * V.pause; silence += d; if (pts > 2) P.forEach(y => { y.d = d / P.length; y.p = 1; }); else { const y = S.filter(y => !/[\s«“(]/.test(texte[y.i]) || y.s).pop(); y.d = d; y.p = 1; } }
  const quota = Math.max(.72, .02 * n), tasse = silence > quota ? quota / silence : 1; for (const x of C) { if (x.p) x.d *= tasse; x.d /= vite; x.t = t; t += x.d; lettres[x.i] = x.t; } for (let i = 1; i < n; i++) lettres[i] = Math.max(lettres[i], lettres[i - 1]); // beaucoup de ponctuation ne doit pas allonger la phrase sans fin
  // 3. les bips : un toutes les deux lettres, le premier au début du mot ; une fin de mot muette ne sonne pas
  let pk = -1, w = -1, vu = null, cote = 1, nm = 0; for (const x of C) { if (!x.mot) continue; const m = x.mot, S = m.son ||= sonne(m.s), L = m.L.length; if (m !== vu) { vu = m; w = (R() - .5) * 2; cote = -cote; nm++; } const num = m.s[x.j] >= '0' && m.s[x.j] <= '9'; if (x.j % 2 && !num) continue; if (x.j && MUETTES.test(m.s.slice(x.j))) continue;
    const son = S[x.j] || S[x.j + 1] || S[x.j + 2] || 'e', faible = !S[x.j] && !S[x.j + 1]; let k = SONS[son]; if (k === pk && son === 'a') k = 7; else if (k === pk && bips.length > 1 && bips[bips.length - 2].k === k) k = (k + 5) % 7; pk = k;
    const P = x.m.L, u = P.length > 1 ? P.indexOf(x) / (P.length - 1) : .5, f = x.m.t, dernier = P.length - P.indexOf(x) <= 3; let a; // u : avancement dans le morceau de phrase
    if (V.air === 'rengaine') a = cote * .55 + (x.j ? -.18 : .18) + (.35 - u) * .6; else if (V.air === 'plat') a = nm % 3 === 1 ? .8 : nm % 3 === 2 ? 0 : -.5; else a = (.45 - u) * 1.05 + w * .5 + (R() - .5) * .45 + (x.j ? 0 : .16);
    if (f === ',' || f === ':' || f === ';' || f === '—') a += .55 * doux((u - .7) / .3); else if (f === '!') a += .5; else if (f === '…') a -= .35 * u; else if (f === '.') a -= .4 * doux((u - .7) / .3); let st = a * V.melodie; if (f === '?') st = st * (1 - .7 * doux((u - .4) / .4)) + V.monte * doux((u - .45) / .5);
    let v = .9 + (x.j ? -V.appui / 2 : V.appui / 2) + (R() - .5) * V.appui * .5 - (faible ? .12 : 0) + (f === '!' ? .1 : 0) - (f === '…' ? .22 * u : 0); if (dernier && (f === '.' || f === '…')) v -= V.fin > 1 ? .12 : .03; bips.push({ t: x.t, i: x.i, r: demi(lim(st, -5, 6)), v: lim(v, .35, 1), k }); }
  // 4. la phrase finit quand son dernier bip s'éteint
  const z = bips[bips.length - 1]; return { duree: z ? Math.max(t, z.t + DUREE(V, z.k) / z.r) : t, lettres, bips };
}

// ── Les grains ────────────────────────────────────────────────
// formants d'une bouche adulte moyenne (Hz) ; DEPARTS : position de la langue ou des lèvres d'où part la consonne ; GRAINS : voyelle, consonne, durée relative
const VOYELLES = { a: [690, 1240, 2480], é: [390, 1950, 2620], i: [300, 2120, 2900], o: [440, 860, 2440], u: [320, 780, 2260], e: [430, 1430, 2380], è: [550, 1700, 2520], neutre: [480, 1400, 2420] }, DEPARTS = { b: [240, 820, 2150], d: [260, 1720, 2620], g: [260, 1950, 2300], l: [330, 1280, 2650], m: [250, 960, 2150], n: [260, 1500, 2500], v: [270, 1050, 2200] };
const GRAINS = [['a', 'b', 1.02], ['é', 'd', .96], ['i', 'l', .92], ['o', 'm', 1.02], ['u', 'v', .98], ['e', 'n', .96], ['è', 'g', .98], ['a', 'l', .98]], SONS = { a: 0, é: 1, i: 2, o: 3, u: 4, e: 5, è: 6 }, DUREE = (V, k) => V.tenue * GRAINS[k][2];
const PAS = 96, FACT = .0088, COS = Float64Array.from({ length: 96 }, (_, i) => Math.cos(TAU * i / 96)); // le spectre est recalculé tous les 96 échantillons, puis fondu ; FACT : niveau commun à toutes les voix
// réponse d'un résonateur à la fréquence f : [réel, imaginaire] multipliés dans z
const resonne = (z, f, F, B) => { const a = F * F - f * f, b = B * f, m = F * F / (a * a + b * b), x = a * m, y = -b * m, r = z[0]; z[0] = r * x - z[1] * y; z[1] = r * y + z[1] * x; };
function grain(V, k, fe, R) {
  const [voy, con] = GRAINS[k], n = Math.round(DUREE(V, k) * fe), T = n / fe, x = new Float64Array(n), W = new Float64Array(n), f0 = V.hauteur, NH = Math.max(3, Math.floor(Math.min(V.bande[1] * 1.35, fe * .45) / f0)), nas = con === 'm' || con === 'n', TV = V.metal ? T * .86 : T, bloc = Math.ceil(n / PAS) + 1, trans = nas || con === 'l' ? .030 : .022;
  const but = VOYELLES[voy].map((F, i) => (VOYELLES.neutre[i] + (F - VOYELLES.neutre[i]) * V.ouverture) / V.conduit), dep = DEPARTS[con].map((F, i) => (F * .7 + VOYELLES[voy][i] * .3) / V.conduit), A = [], B = [], LF = []; // spectre voulu, bloc par bloc : la bouche part de la consonne et s'ouvre sur la voyelle
  const spectre = (F, q, d) => { const re = new Float64Array(NH + 1), im = new Float64Array(NH + 1); for (let h = 1; h <= NH; h++) { const f = h * f0, z = [1, 0], bosse = (F, L) => Math.exp(-Math.pow((f - F) / L, 2)); resonne(z, f, F[0], 75 + F[0] * .12); resonne(z, f, F[1], 95 + F[1] * .06); resonne(z, f, F[2], 150 + F[2] * .05); resonne(z, f, 3500 / V.conduit, 320);
    const nez = V.nasal || (nas ? (1 - q) * .8 : 0), g = (1 + nez * (1.5 * bosse(1050, 260) - .72 * bosse(620, 170))) * (1 + V.creux * (1.5 * bosse(385, 125) - .95 * bosse(860, 260) + 1.4 * bosse(2300, 170))) * (h % 2 ? 1 : 1 - V.creux) // nez : un creux vers 620 Hz, une bosse vers 1 kHz
      * Math.pow(h, -.9) * Math.pow(10, -V.pente * Math.max(0, Math.log2(f / 200)) / 20) / Math.sqrt(1 + Math.pow(V.bande[0] / f, 6)) / Math.sqrt(1 + Math.pow(f / V.bande[1], 10)), c = Math.cos(d * h * h) * g, s = Math.sin(d * h * h) * g; re[h] = z[0] * c - z[1] * s; im[h] = z[0] * s + z[1] * c; } return [re, im]; };
  // la phase en h² étale chaque vibration au lieu d'en faire un claquement : on garde l'étalement qui donne l'onde la plus ronde
  let etale = 0, rond = 1e9; for (let N = 2.5; N < 26; N *= 1.12) for (const sg of [1, -1]) { const d = sg * Math.PI / N, [re, im] = spectre(but, 1, d); let p = 0, e = 0; for (let i = 0; i < 96; i++) { let y = 0; for (let h = 1; h <= Math.min(NH, 24); h++) y += re[h] * COS[h * i % 96] - im[h] * COS[(h * i + 72) % 96]; p = Math.max(p, Math.abs(y)); e += y * y; } const q = p / Math.sqrt(e / 96); if (q < rond) { rond = q; etale = d; } }
  for (let b = 0; b < bloc; b++) { const q = doux(b * PAS / fe / trans), F = but.map((f, i) => dep[i] + (f - dep[i]) * q), [re, im] = spectre(F, q, etale); LF.push(F); A.push(re); B.push(im); }
  let ph = 0, derive = 0; const res = [[0, 0], [0, 0], [0, 0]], ro = V.attaque * (con === 'b' || con === 'd' || con === 'g' ? .75 : 1.15), G = [.9, .8, .5]; let vent = 0, ev = 0, ey = 0;
  for (let i = 0; i < n; i++) {
    const t = i / fe, b = i / PAS | 0, w = i / PAS - b, a0 = A[b], a1 = A[b + 1], b0 = B[b], b1 = B[b + 1], u = t / T; derive += (R() - .5) * .0011 * (V.rape ? 2.4 : 1) - derive * .003; ph += f0 * demi(V.chute * (.4 - u)) * (1 + derive) / fe; const c = Math.cos(TAU * ph), s = Math.sin(TAU * ph); let cr = c, ci = s, y = 0;
    for (let h = 1; h <= NH; h++) { y += (a0[h] + (a1[h] - a0[h]) * w) * cr - (b0[h] + (b1[h] - b0[h]) * w) * ci; const r = cr * c - ci * s; ci = cr * s + ci * c; cr = r; }
    if (V.rape) y *= 1 - V.rape * (.5 - .5 * Math.cos(Math.PI * ph)); // une vibration sur deux un peu plus faible : voix râpeuse
    const bruit = R() * 2 - 1, F = LF[b]; vent = 0; for (let q = 0; q < 3; q++) { const e = res[q], bw = 160 + F[q] * .16, r = Math.exp(-Math.PI * bw / fe), v = bruit * (1 - r) * 2 + 2 * r * Math.cos(TAU * F[q] / fe) * e[0] - r * r * e[1]; e[1] = e[0]; e[0] = v; vent += v * G[q]; }
    const murmure = nas || con === 'l' ? .55 + .45 * doux(t / .028) : 1, eclat = con === 'b' || con === 'd' || con === 'g' ? 1.3 * Math.exp(-t / .006) : con === 'v' ? 1.1 * Math.exp(-Math.pow((t - .012) / .010, 2)) : 0, env = doux(t / ro) * doux((TV - t) / V.relache), envV = doux(t / (ro * .7)) * doux((T - t) / (V.relache * .8));
    x[i] = y * env * murmure * (1 - .22 * u); W[i] = vent * (V.souffle * (.65 + .35 * c) + eclat * (.05 + V.souffle * .5)) * envV; ev += vent * vent; ey += x[i] * x[i];
  }
  const g = Math.sqrt(ey / ev); for (let i = 0; i < n; i++) x[i] += W[i] * g; return x; // le souffle est dosé par rapport à la voix elle-même
}
// énergie telle que l'oreille (et un petit haut-parleur) la perçoit : le grave compte moins
const percu = (x, fe) => { const a = Math.exp(-TAU * 230 / fe); let l = 0, m = 0, e = 0; for (const v of x) { l = v + (l - v) * a; const h = v - l; m = h + (m - h) * a; const g = .5 * h + .5 * (h - m); e += g * g; } return e / fe; };
const cache = new Map();
export function grains(nomVoix, sampleRate = 48000) {
  const nom = VOIX[nomVoix] ? nomVoix : 'daniel', cle = nom + ':' + sampleRate; if (cache.has(cle)) return cache.get(cle); const V = VOIX[nom], fe = sampleRate, cadence = V.debit / 2.6;
  const L = GRAINS.map((_, k) => { const x = grain(V, k, fe, hasard(graine('babil' + k, 77))), g = Math.sqrt(FACT / cadence / percu(x, fe)); // même niveau perçu pour tous, compte tenu du nombre de bips par seconde
    for (let i = 0; i < x.length; i++) x[i] *= g; if (V.metal) { const n = x.length, d = Math.floor(n * .34), T = (n - d) / fe, f = 1130 * [1, 1.02, .985, 1.01][k % 4]; for (let i = d; i < n; i++) { const t = (i - d) / fe, e = doux(t / .012) * Math.exp(-t / .06) * doux((T - t) / .022); x[i] += V.metal * e * (Math.sin(TAU * f * t) * .8 + Math.sin(TAU * f * 1.513 * t) * .6 + Math.sin(TAU * f * 1.527 * t) * .5 + Math.sin(TAU * f * 2.391 * t) * .3); } } // quatre partiels sans rapport entier, deux qui battent : du métal, très loin derrière
    const y = new Float32Array(x.length); for (let i = 0; i < x.length; i++) { const a = Math.abs(x[i]); y[i] = a < .42 ? x[i] : Math.sign(x[i]) * (.42 + .16 * Math.tanh((a - .42) / .16)); } y[0] = 0; y[y.length - 1] = 0; return y; }); // les rares pointes s'arrondissent au lieu de claquer
  cache.set(cle, L); return L;
}

// ── Branchement sur Sons ──────────────────────────────────────
// Crée babil_<voix> (grain au hasard) et babil_<voix>_<k>. Peut être rappelé sans dommage, par exemple si la table des sons a été rechargée. Rend { voix : nombre de grains }.
export function installe(sons) {
  const c = sons.ctx, fe = c?.sampleRate || 48000, o = {}; for (const n in VOIX) { const L = grains(n, fe), T = L.map((x, k) => { const b = c ? c.createBuffer(1, x.length, fe) : typeof AudioBuffer === 'function' ? new AudioBuffer({ length: x.length, sampleRate: fe, numberOfChannels: 1 }) : null; if (b) b.getChannelData(0).set(x); return b; }).filter(Boolean), nom = 'babil_' + n, d = L.reduce((a, x) => Math.max(a, x.length), 0) / fe, echo = n === 'simon' ? .6 : n === 'presentateur' || n === 'annonce' ? .25 : .4; const met = (nom, B, d) => { sons.table[nom] = { d, v: 1, echo }; if (B.length && !sons.tampons.has(nom)) sons.tampons.set(nom, Promise.resolve(B)); };
    met(nom, T, d); L.forEach((x, k) => met(nom + '_' + k, T[k] ? [T[k]] : [], x.length / fe)); o[n] = L.length; } return o;
}
