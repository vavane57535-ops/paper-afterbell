// Extrait la vraie école et les arbres de la forêt pour l'introduction : node outils/ecole.mjs [dossier des lieux d'origine]
// Sortie : res/ecole.bin + res/ecole.json + res/ecole_affiches.webp. Même format de sommets que res/objets.bin ; les dossiers d'origine sont seulement lus.
// Les lampes d'origine ne luisent plus : la lueur (mat4x.y) est remise à zéro, sauf pour les objets que le décor allume lui-même (LUISENT).
import fs from 'node:fs'; import path from 'node:path';
const src = process.argv[2] || path.join(import.meta.dirname, '../../requiem/res/lieux'), res = path.join(import.meta.dirname, '../res'), D = -21.6; // l'école est reculée pour que sa porte d'entrée soit en z = 0
// ce que l'on garde de chaque zone, dans les coordonnées d'origine : c = centre du triangle, n = sa normale, x = son bord ouest
const ZONES = {
  hall: c => c[0] > -7.4 && c[0] < 7.4 && c[2] > 10.3 && c[2] < 21.9, boucle_s: c => c[0] < 9, boucle_o: () => true, boucle_n: (c, n, x) => c[0] < -9 || x < -15, classe: () => true, maths: () => true, patio: () => true,
  cour: (c, n) => !(n[1] > .7 && c[1] < -.3), // le sol de la cour est refait à plat
};
// objets posés dont on ne veut pas (ils sont remplacés, déplacés ou jouables)
const SANS = /^(neon|gyrophare|projecteur|suspension_1|suspension_3|solides|tableau_noir|herbe|arbre|buisson|lampadaire|banc_public|panier_basket|range_velos|bureau_eleve|chaise_ecole|chaise$|bureau_prof|decalque_7|decalque_8|decalque_31|decalque_32|pile_livres_[1-4]$|globe|plante|poubelle|lampe_table|banc|fanions|decalque|affiche)/;
const LUISENT = /^(neon|veilleuse|lampe_table|suspension_2|radio)$/;
// objets supplémentaires, avec leurs variantes ; « a>b » renomme
const LISTE = {
  ecole: 'neon veilleuse suspension_2 lampe_table grande_porte porte101 porte102 porte_simple porte_service porte_wc porte_battante porte_coupe_feu porte_infirmerie casier_creux casier_battant casier_cachette bloc_casiers bloc_casiers_6 bloc_casiers_9 chaise_mobile bureau_mobile table_mobile etagere_mobile banc_mobile boites_tombees pile_boites fiche boulette doudou cadenas planches planches_1 planches_2 planches_3 pilier_grille grille grille_battant arbre arbre_1 buisson buisson_1 buisson_2 herbe herbe_1 herbe_2 herbe_3 lampadaire_1 banc_public bureau_eleve bureau_eleve_1 bureau_prof chaise chaise_ecole chaise_ecole_1 globe pile_livres_1 pile_livres_2 pile_livres_3 plante plante_1 poubelle tableau_noir tableau_noir_1 carton carton_1 lit_hopital fanions pilier banc_1 suspension_1 vitrine_trophees',
  foret: 'arbre_sec arbre_sec_1 arbre_sec_2 bouleau bouleau_1 bouleau_2 bouleau_3 bouleau_4 fougere fougere_2 fourre fourre_1 fourre_2 racine racine_1 racine_2 racine_3 racine_4 sapin_plie sapin_plie_2 souche tronc_couche tronc_couche_1 tronc_couche_4 feuillets feuillets_1 feuillets_2 feuillets_3',
  campagne: 'lanterne_off racine>racine_b racine_4>racine_c racine_11>racine_d rocher rocher_1 rocher_3',
  hopital: 'dalles_tombees dalles_tombees_1 dalles_tombees_4 dalles_tombees_5 gravats gravats_3 gravats_5 gravats_8', labo: 'eboulis',
  vallee: 'ronce ronce_1 tas_feuilles tas_feuilles_1 tas_feuilles_4 valise cloture_vieille cloture_vieille_1 cloture_vieille_2 barricade grillage_nu', nuit_objets: 'radio',
};
const out = []; let o = 0; const J = { zones: {}, objets: {}, poses: {} };
const met = b => { const r = [o, b.length]; out.push(b); o += b.length; const p = (4 - o % 4) % 4; if (p) { out.push(Buffer.alloc(p)); o += p; } return r; };
const lis = l => { const j = JSON.parse(fs.readFileSync(path.join(src, l + '.json'))), B = fs.readFileSync(path.join(src, l + '.bin')), T = (a, C) => new C(B.buffer.slice(B.byteOffset + a[0], B.byteOffset + a[0] + a[1])); return { j, B, T }; };
const buf = t => Buffer.from(t.buffer, t.byteOffset, t.byteLength);
// range une géométrie ; garde(centre, normale) filtre les triangles, dz décale
function range(L, g, { garde, dz = 0, luit = false } = {}) {
  const v = L.T(g.v, Float32Array), n = L.T(g.nr, Int8Array), u = L.T(g.uv, Float32Array), c = L.T(g.c, Uint8Array), x = L.T(g.x, Uint8Array), f = L.T(g.f, g.g32 ? Uint32Array : Uint16Array), idx = new Map(), F = [], O = [];
  for (let i = 0; i < f.length; i += 3) { const t = [f[i], f[i + 1], f[i + 2]]; if (garde) { const m = [0, 1, 2].map(k => (v[t[0] * 3 + k] + v[t[1] * 3 + k] + v[t[2] * 3 + k]) / 3), nn = [0, 1, 2].map(k => n[t[0] * 4 + k] / 127); if (!garde(m, nn, Math.min(...t.map(s => v[s * 3])))) continue; } for (const s of t) { if (!idx.has(s)) { idx.set(s, O.length); O.push(s); } F.push(idx.get(s)); } }
  const k = O.length, V = new Float32Array(k * 3), N = new Int8Array(k * 4), U = new Float32Array(k * 2), C = new Uint8Array(k * 4), X = new Uint8Array(k * 4), a = [1e9, 1e9, 1e9], b = [-1e9, -1e9, -1e9];
  O.forEach((s, i) => { for (let z = 0; z < 3; z++) { const q = v[s * 3 + z] + (z === 2 ? dz : 0); V[i * 3 + z] = q; a[z] = Math.min(a[z], q); b[z] = Math.max(b[z], q); } for (let z = 0; z < 4; z++) { N[i * 4 + z] = n[s * 4 + z]; C[i * 4 + z] = c[s * 4 + z]; X[i * 4 + z] = x[s * 4 + z]; } U[i * 2] = u[s * 2]; U[i * 2 + 1] = u[s * 2 + 1]; if (!luit) X[i * 4 + 1] = 0; X[i * 4 + 3] = 0; });
  return { v: met(buf(V)), nr: met(buf(N)), uv: met(buf(U)), c: met(buf(C)), x: met(buf(X)), f: met(buf(k > 65535 ? new Uint32Array(F) : new Uint16Array(F))), g32: k > 65535 ? 1 : 0, b: [a, b].map(p => p.map(q => +q.toFixed(4))), t: F.length / 3 };
}
const E = lis('ecole'), lieux = { ecole: E }, z0 = E.j.zones; let tri = 0;
for (const nom in ZONES) { const i = z0.findIndex(z => z.nom === nom), g = E.j.geo.find(g => g.zone === i), r = J.zones[nom] = range(E, g, { garde: ZONES[nom], dz: D }); r.a = [z0[i].a[0], z0[i].a[1], z0[i].a[2] + D]; r.z = [z0[i].b[0], z0[i].b[1], z0[i].b[2] + D]; tri += r.t; }
const ajoute = (L, n, nom) => { if (J.objets[nom]) return; const g = L.j.objets[n]; if (!g) return console.warn('absent :', n); J.objets[nom] = range(L, g, { luit: LUISENT.test(nom) }); };
for (const n in E.j.poses) { if (SANS.test(n)) continue; for (const p of E.j.poses[n]) { const zone = z0[p[8]].nom; if (!ZONES[zone] || Math.abs(p[0]) > 28 || !ZONES[zone]([p[0], p[1], p[2]], [0, 0, 0]) || zone === 'boucle_n' && p[0] < -12 && /casier|enseigne_9/.test(n)) continue; ajoute(E, n, n); (J.poses[zone] ||= []).push([n, ...p.slice(0, 8).map((x, i) => +(x + (i === 2 ? D : 0)).toFixed(4)), p[9]]); } }
for (const l in LISTE) { const L = lieux[l] ||= lis(l); for (const m of LISTE[l].split(' ')) { const [a, b = a] = m.split('>'); ajoute(L, a, b); } }

// Collisions : les murs et les gros meubles gardés, coupés entre .3 et 1.7 m, posés sur une maille de 10 cm puis réunis en rectangles [x0, z0, x1, z1, hauteur]
{ const M = .1, x0 = -29, z0 = -34, nx = 560, nz = 380, g = new Float32Array(nx * nz), clip = (P, ax, s, d) => { const R = []; for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length], da = s * (a[ax] - d), db = s * (b[ax] - d); if (da >= 0) R.push(a); if (da * db < 0) { const t = da / (da - db); R.push([0, 1, 2].map(k => a[k] + (b[k] - a[k]) * t)); } } return R; };
  const pose = P => { P = clip(P, 1, 1, .3); if (P.length > 2) P = clip(P, 1, -1, 1.7); if (P.length < 3) return; const X = P.map(p => p[0]), Z = P.map(p => p[2]), c = (v, o, n) => Math.max(0, Math.min(n - 1, Math.floor((v - o) / M))), a0 = c(Math.min(...X) + .012, x0, nx), a1 = Math.max(a0, c(Math.max(...X) - .012, x0, nx)), b0 = c(Math.min(...Z) + .012, z0, nz), b1 = Math.max(b0, c(Math.max(...Z) - .012, z0, nz)); if (Math.max(...X) < x0 || Math.max(...Z) < z0 || Math.min(...Z) > z0 + nz * M) return;
    for (let a = a0; a <= a1; a++) { const Q = clip(clip(P, 0, 1, x0 + a * M - .002), 0, -1, x0 + (a + 1) * M + .002); if (!Q.length) continue; for (let b = b0; b <= b1; b++) { const q = clip(clip(Q, 2, 1, z0 + b * M - .002), 2, -1, z0 + (b + 1) * M + .002); if (q.length) g[a * nz + b] = Math.max(g[a * nz + b], ...q.map(p => p[1])); } } };
  const B = () => Buffer.concat(out), D0 = B(), T = (a, C) => new C(D0.buffer.slice(D0.byteOffset + a[0], D0.byteOffset + a[0] + a[1])), tris = (r, f) => { const v = T(r.v, Float32Array), i = T(r.f, r.g32 ? Uint32Array : Uint16Array); for (let k = 0; k < i.length; k += 3) pose([0, 1, 2].map(j => f([v[i[k + j] * 3], v[i[k + j] * 3 + 1], v[i[k + j] * 3 + 2]]))); };
  for (const n in J.zones) if (n !== 'patio') tris(J.zones[n], p => p);
  for (const n in J.poses) if (n !== 'patio') for (const [o, x, y, z, a, b, c, d, e] of J.poses[n]) { if (/affiche|enseigne|decalque|cadre|horloge|camera|parleur|veilleuse|applique|plafonnier|suspension|rideau|fenetre|lettres|livres|compas|extincteur/.test(o) || y > 1.5) continue; tris(J.objets[o], ([u, v, w]) => { u *= e; v *= e; w *= e; const tx = 2 * (b * w - c * v), ty = 2 * (c * u - a * w), tz = 2 * (a * v - b * u); return [x + u + d * tx + b * tz - c * ty, y + v + d * ty + c * tx - a * tz, z + w + d * tz + a * ty - b * tx]; }); }
  const cl = h => h ? h < 1.25 ? 1 + Math.floor(h / .3) : 9 : 0, vu = new Uint8Array(g.length), R = []; for (let a = 0; a < nx; a++) for (let b = 0; b < nz; b++) { const k = cl(g[a * nz + b]); if (!k || vu[a * nz + b]) continue; const ok = (i, j) => i < nx && j < nz && !vu[i * nz + j] && cl(g[i * nz + j]) === k; let l = 1, w = 1, h = 0; while (ok(a, b + l)) l++; b2: while (a + w < nx) { for (let j = 0; j < l; j++) if (!ok(a + w, b + j)) break b2; w++; } for (let i = 0; i < w; i++) for (let j = 0; j < l; j++) { vu[(a + i) * nz + b + j] = 1; h = Math.max(h, g[(a + i) * nz + b + j]); } R.push([x0 + a * M, z0 + b * M, x0 + (a + w) * M, z0 + (b + l) * M, h].map(v => +v.toFixed(2))); }
  J.boites = R; console.log(R.length, 'boîtes de collision'); }
J.atlas = JSON.parse(fs.readFileSync(path.join(src, '../affiches.json'))); // place de chaque image dans la planche : [u, v, largeur, hauteur], v vers le bas
J.reperes = Object.fromEntries(Object.entries(E.j.reperes).filter(([n]) => /^(p_(hall|classe|maths|classe_maths|toilettes|info|hall_info|hall_direction|patio_s|cf_no|couloir_alice)|cache\d+)(_b)?$/.test(n)).map(([n, r]) => [n, { p: [r.p[0], r.p[1], +(r.p[2] + D).toFixed(3)], r: r.r }]));
fs.writeFileSync(path.join(res, 'ecole.bin'), Buffer.concat(out)); fs.writeFileSync(path.join(res, 'ecole.json'), JSON.stringify(J)); fs.copyFileSync(path.join(src, '../affiches.webp'), path.join(res, 'ecole_affiches.webp'));
console.log(Object.keys(J.objets).length, 'objets', Object.values(J.poses).flat().length, 'poses', tri, 'triangles de murs', (o / 1e6).toFixed(2), 'Mo');


// ── Deuxième paquet, pour l'école entière (js/bandes/ecole) : res/bal.bin + res/bal.json = les meubles absents du premier ; res/ecole_poses.json = la place de tous les meubles, pièce par pièce.
// L'introduction ne charge que le premier et les places. Les murs, portes, fenêtres et lampes ne sont pas repris : le jeu les construit lui-même.
{ out.length = 0; o = 0; const deja = new Set(Object.keys(J.objets)), J2 = { objets: {} }, P = {}, NON = /^(cadre_porte|fenetre|fausse_fenetre|porte|grande_porte|grille_battant|neon|suspension|plafonnier|applique|projecteur|gyrophare|viande|combine|sonnerie|casier_c)/;
  const range2 = n => { const g = E.j.objets[n]; J2.objets[n] = range(E, g, { luit: LUISENT.test(n) || /^(bougie|servante|coiffeuse|lampe_verte|ordinateur|mur_ecrans|tele$|distributeur|micro_annonce)/.test(n) }); if (g.verre) J2.objets[n].verre = range(E, g.verre); };
  for (const n in E.j.poses) { if (NON.test(n)) continue; if (!deja.has(n)) range2(n); for (const p of E.j.poses[n]) { const zone = z0[p[8]].nom, dehors = zone === 'cour' || zone === 'rue'; (P[zone] ||= []).push([n, ...p.slice(0, 8).map((x, i) => +(x + (i === 2 ? D : i === 1 && dehors ? .45 : 0)).toFixed(i < 3 ? 3 : 4)), p[9]]); } } // dehors, le sol du jeu est à y = 0
  J2.verres = { vitrine_trophees: range(E, E.j.objets.vitrine_trophees.verre) }; // la vitre de la vitrine du hall
  fs.writeFileSync(path.join(res, 'bal.bin'), Buffer.concat(out)); fs.writeFileSync(path.join(res, 'bal.json'), JSON.stringify(J2)); fs.writeFileSync(path.join(res, 'ecole_poses.json'), JSON.stringify(P));
  console.log('second paquet :', Object.keys(J2.objets).length, 'objets', Object.values(P).flat().length, 'places', (o / 1e6).toFixed(2), 'Mo'); }
