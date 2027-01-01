// La musique de la peluche : celle du jeu, ou celle que le joueur a posée dans le dossier « Musique de la peluche ».
// On écoute le morceau une fois pour trouver son tempo et son premier temps, puis on le coupe sur des mesures entières : il boucle sans accroc et la danse tombe dessus.
const lim = (x, a, b) => x < a ? a : x > b ? b : x;

// attaques du son, cent fois par seconde : les graves (la grosse caisse) comptent le plus
function attaques(x, sr) {
  const P = Math.round(sr / 100), n = Math.floor(x.length / P), a = 1 - Math.exp(-2 * Math.PI * 150 / sr), o = new Float32Array(n); let l1 = 0, l2 = 0, av = 0, gp = 0, hp = 0;
  for (let i = 0, k = 0; i < n; i++) { let g = 0, h = 0; for (let j = 0; j < P; j++, k++) { const v = x[k]; l1 += a * (v - l1); l2 += a * (l1 - l2); g += l2 * l2; const d = v - av; av = v; h += d * d; } g = Math.log(1 + 2000 * g / P); h = Math.log(1 + 2000 * h / P); o[i] = i ? Math.max(0, g - gp) + .45 * Math.max(0, h - hp) : 0; gp = g; hp = h; }
  let m = 0; for (let i = 0; i < n; i++) m += o[i]; m /= n || 1; for (let i = 0; i < n; i++) o[i] = Math.max(0, o[i] - m); return o;
}
// force d'un peigne de pas p posé au mieux sur les attaques ; rend [force, décalage]
function peigne(e, p, n) { let M = -1, D = 0; const K = Math.floor((n - 2) / p); for (let d = 0; d < p; d++) { let s = 0; for (let k = 0; k < K; k++) { const q = d + k * p, i = q | 0, f = q - i; s += e[i] * (1 - f) + e[i + 1] * f; } s /= K; if (s > M) { M = s; D = d; } } return [M, D]; }
// → { temps : durée d'un battement, debut : premier temps, n : battements gardés }, ou null s'il n'y a pas de rythme
export function analyse(x, sr) {
  const e = attaques(x, sr), n = e.length, court = Math.min(n, 3000); if (n < 300) return null;
  const A = new Float32Array(260); for (let l = 28; l < 260; l++) { let s = 0; for (let i = 0; i + l < court; i++) s += e[i] * e[i + l]; A[l] = s / (court - l); }
  let p = 0, M = 0; for (let l = 32; l <= 86; l++) { const b = 6000 / l, v = (A[l] + .6 * Math.max(A[2 * l - 1], A[2 * l], A[2 * l + 1])) * Math.exp(-.5 * (Math.log2(b / 124) / .55) ** 2); if (v > M) { M = v; p = l; } } if (!p || M <= 0) return null;
  for (const [larg, pas, lon] of [[.03, .0015, 1500], [.004, .0003, 4000], [.0008, .00005, 15000], [.0002, .00002, 40000]]) { const N = Math.min(n, lon); let m = -1, q = p; for (let k = -larg; k <= larg + 1e-9; k += pas) { const s = peigne(e, p * (1 + k), N)[0]; if (s > m) { m = s; q = p * (1 + k); } } p = q; if (N === n) break; }
  let d = peigne(e, p, n)[1]; // puis on passe une droite par toutes les attaques trouvées près des battements : précis au millième
  for (const r of [6, 4, 3]) { let W = 0, X = 0, Y = 0, XX = 0, XY = 0; for (let k = 0; ; k++) { const q = d + k * p; if (q + r + 1 >= n) break; let g = 0, t = 0; for (let i = Math.max(0, Math.round(q) - r); i <= Math.round(q) + r; i++) { const v = e[i] * e[i]; g += v; t += v * i; } if (g < 1e-6) continue; t /= g; g = Math.sqrt(g); W += g; X += g * k; Y += g * t; XX += g * k * k; XY += g * k * t; } const D = W * XX - X * X; if (D < 1e-6) break; const q = (W * XY - X * Y) / D; if (Math.abs(q / p - 1) > .004) break; p = q; d = (Y - p * X) / W; }
  while (d > p - 6) d -= p; const H = Math.round(sr / 100) / sr, temps = p * H, debut = Math.max(0, d * H - .005), b = Math.floor((x.length / sr - debut + .03) / temps / 8) * 8; return { temps, debut, n: b, bpm: 60 / temps };
}
// un fichier (mp3, mp4, ogg, wav…) → une boucle prête à jouer
export async function prepare(ctx, fichier) {
  const S = await ctx.decodeAudioData(fichier), sr = S.sampleRate, C = Math.min(2, S.numberOfChannels), L = Math.min(S.length, sr * 420), x = new Float32Array(L), v = []; for (let c = 0; c < C; c++) { v.push(S.getChannelData(c)); for (let i = 0; i < L; i++) x[i] += v[c][i] / C; }
  let z = 0; while (z < L && Math.abs(x[z]) < .003) z++; if (z >= L) throw new Error('fichier muet'); const R = analyse(x.subarray(z), sr), T = R && R.n ? R : { temps: R?.temps || 60 / 132, debut: 0, n: 0 }, d = z + Math.round(T.debut * sr), lon = Math.min(L - d, T.n ? Math.round(T.n * T.temps * sr) : L - d), B = ctx.createBuffer(C, lon, sr), F = Math.min(Math.round(.012 * sr), d, lon >> 2);
  let e = 0, pic = 0; for (let i = 0; i < lon; i++) { const q = Math.abs(x[d + i]); e += q * q; if (q > pic) pic = q; } const g = Math.min(.19 / Math.sqrt(e / lon + 1e-9), 1 / (pic + 1e-9), 6);
  for (let c = 0; c < C; c++) { const o = B.getChannelData(c); for (let i = 0; i < lon; i++) o[i] = v[c][d + i] * g; for (let i = 0; i < F; i++) { const k = i / F, j = lon - F + i; o[j] = o[j] * (1 - k) + v[c][d - F + i] * g * k; } } // la fin se fond dans ce qui précède le premier temps
  return { tampon: B, temps: T.temps, n: T.n || lon / sr / T.temps, bpm: 60 / T.temps };
}
// le dossier du joueur, seulement dans la version PC. Rend null s'il est vide
export async function maMusique(ctx, avant) {
  if (!window.tapes?.musique || !ctx) return null; const i = await (await fetch('ma-musique?info')).json(); if (!i.nom) return null; const cle = [i.nom, i.taille, i.date].join('|'); if (avant?.cle === cle) return avant;
  const r = await prepare(ctx, await (await fetch('ma-musique')).arrayBuffer()); return { ...r, cle, nom: i.nom };
}
