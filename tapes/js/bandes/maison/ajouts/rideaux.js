// Les rideaux du salon : tringle, deux pans de velours plissé qui glissent, et l'ombre de celui qui passe dehors.
import * as THREE from 'three';
import { Forme } from '../../../noyau/geo.js';
import { papier, partage } from '../../../noyau/papier.js';
import { OUV } from '../plan.js';
import { V, D, borne, lisse, mel, hasard } from './outils.js';
const P = Math.PI, ROUGE = [118, 26, 34], NC = 48, HT = 2.64, ECH = 1.3, ZL = -1.85; // plis par pan, hauteur de la tringle, grossissement de l'ombre, hauteur de la source derrière lui
// rangées d'un pan, de la tête à la traîne : [hauteur, ampleur des plis, avancée]
const RANGS = [[HT + .055, .42, .010], [HT + .012, .30, .014], [HT - .035, .34, .004], [HT - .16, .74, 0], [2.1, .92, 0], [1.6, 1, 0], [1.1, 1.06, 0], [.62, 1.12, .004], [.24, 1.2, .010], [.085, 1.24, .016], [.022, 1.3, .034], [.010, 1.36, .095]];
export const FENETRES = { 'f-salon': { H: .94, cote: 1 }, 'f-salon2': { H: .80, cote: 1 }, 'f-salon3': { H: .86, cote: -1 } };

// voile posé sur le tissu : la nuit qui passe au travers, et la silhouette
const VS = `in vec4 mat4x; uniform float uT, uVent; out vec3 vP, vN; void main(){ vec4 w = modelMatrix * vec4(position, 1.); float s = mat4x.z / 255.; if (s > 0.) { float a = uT * 1.7 + w.x * .8 + w.z * .6; w.xyz += vec3(sin(a) + .5 * sin(a * 2.7), 0., .6 * cos(a * .8)) * s * uVent * .35; } vP = position; vN = normal; gl_Position = projectionMatrix * viewMatrix * w; }`;
const FS = `precision highp float; in vec3 vP, vN; layout(location = 0) out vec4 s; layout(location = 1) out vec4 sn; uniform sampler2D uS; uniform float uK, uFond, uFlou, uL, uHx; uniform vec3 uCol;
void main(){ vec2 p = vP.xy; p.x += vP.z * .55; p.y -= vP.z * .2; float a = uL - .05, r = .40; vec2 q = vec2(abs(p.x), p.y - 1.69); vec2 e = q.y > 0. ? vec2(q.x - a + r, q.y - .76 + r) : vec2(q.x - a, -q.y - .76); float d = q.y > 0. ? length(max(e, 0.)) + min(max(e.x, e.y), 0.) - r : length(max(e, 0.)) + min(max(e.x, e.y), 0.);
 float m = smoothstep(.13, -.22, d), n = .5 + .5 * vN.z; float bar = 1. - .42 * exp(-p.x * p.x / .0016) - .36 * exp(-(q.y - .02) * (q.y - .02) / .0016); vec3 c = uCol * uFond * m * m * bar * (.35 + .65 * n * n) * (1.12 - .22 * abs(q.y));
 float o = 0.; if (uK > 0.) { vec2 u = vec2(p.x / uHx * .5 + .5, p.y / 2.7); float w = 0.; for (int i = 0; i < 12; i++) { float t = float(i) * 2.39996, z = sqrt((float(i) + .5) / 12.) * .021 * uFlou; float k = 1.; o += textureLod(uS, u + vec2(cos(t) * z, sin(t) * z * .9), .8 + uFlou * .5).r * k; w += k; } o = smoothstep(.06, .94, o / w) * uK; }
 c *= 1. - .985 * o; s = vec4(c, o * .62 * smoothstep(.16, -.05, d)); sn = vec4(0.); }`;

export class Rideaux {
  constructor(F, g) {
    this.F = F; this.t = {}; this.mat = papier({ garde: .6 }); this.bois = papier();
    for (const n in FENETRES) {
      const o = OUV[n], { H, cote } = FENETRES[n], G = new THREE.Group(), z0 = o.pos - .315, r = o.axe === 'x' ? -P / 2 : P; G.position.set(o.axe === 'x' ? z0 : o.c, 0, o.axe === 'x' ? o.c : z0); G.rotation.y = r; G.name = 'rideau-' + n; g.add(G);
      // tringle, consoles et boules
      const f = new Forme(), or = '#b98a3c'; f.cyl([-H - .10, HT, 0], [H + .10, HT, 0], .013, .013, 'metal', or, { n: 10 }); for (const s of [-1, 1]) { f.boule([s * (H + .125), HT, 0], .030, 'metal', or, { n: 12 }); f.cyl([s * (H + .088), HT, 0], [s * (H + .10), HT, 0], .021, .021, 'metal', or, { n: 10 }); f.tube([[s * (H + .055), HT, 0], [s * (H + .055), HT - .02, -.09], [s * (H + .055), HT - .02, -.205]], .009, 'metal', or, { n: 6 }); f.boite([s * (H + .055), HT - .02, -.205], [.05, .09, .012], 'metal', or, { b: .004 }); } G.add(f.mesh(this.bois));
      const R = this.t[n] = { k: 0, but: 0, vite: 1.2, H, l: o.l / 2, G, kb: 0, vb: 0, sil: 0, pans: [-1, 1].map(s => this.pan(G, s, n)), poignee: null, poignees: [], fond: .055 };
      for (const p of R.pans) { const q = new Forme(); q.tube([[0, .17, 0], [.006, .10, .012], [0, .035, .010]], .004, 'tissu', or, { n: 5 }); q.boule([0, .020, .010], .017, 'tissu', or, { n: 10 }); q.tour([0, -.105, .010], [[.020, 0], [.017, .06], [.010, .105], [.004, .115]], 'tissu', '#d0a048', { n: 9 }); const m = q.mesh(this.bois); G.add(m); p.gland = m; R.poignees.push(m); } R.poignee = R.poignees[cote < 0 ? 0 : 1];
      R.boite = F.espace.boite({ c: [G.position.x, 1.36, G.position.z], h: o.axe === 'x' ? [.04, 1.34, H] : [H, 1.34, .04], vue: true, corps: false, actif: false, mobile: true, son: 'tissu', nom: 'rideau-' + n }); this.pose(R);
    }
  }
  // un pan : grille de tissu calculée ici ; ses plis sont tirés au sort une fois pour toutes
  pan(G, s, n) {
    const R = hasard(n.length * 31 + (s > 0 ? 7 : 3) + n.charCodeAt(n.length - 1)), nr = RANGS.length, nc = NC + 3, N = nr * nc, p = { s, n: 7, ph: R() * 6, a: Array.from({ length: 9 }, () => .72 + .5 * R()), P: new Float32Array(N * 3), N: new Float32Array(N * 3), nc, nr }, U = new Float32Array(N * 2), K = new Uint8Array(N * 4), X = new Uint8Array(N * 4), I = [];
    for (let j = 0; j < nr; j++) for (let i = 0; i < nc; i++) { const k = j * nc + i, c = Math.min(i, NC) / NC, pl = this.pli(p, c), o = (j > 8 ? .80 : 1) * (.52 + .48 * lisse(pl * .5 + .62)) * (i > NC - 1 ? 1.08 : 1), our = j === 9 || i === NC - 1 && j > 2; U[k * 2] = c * 1.35; U[k * 2 + 1] = RANGS[j][0]; for (let q = 0; q < 3; q++) K[k * 4 + q] = Math.min(255, ROUGE[q] * o * (our ? .82 : 1)); K[k * 4 + 3] = 255; X[k * 4] = 30; X[k * 4 + 2] = j > 3 ? (1 - RANGS[j][0] / 2.7) ** 2 * 16 : 0; }
    for (let j = 0; j < nr - 1; j++) for (let i = 0; i < nc - 1; i++) { const a = j * nc + i, b = a + 1, c = a + nc, d = c + 1; s < 0 ? I.push(a, c, d, a, d, b) : I.push(a, d, c, a, b, d); }
    const g = new THREE.BufferGeometry(), at = (k, a, t, z) => g.setAttribute(k, new THREE.BufferAttribute(a, t, z)); at('position', p.P, 3); at('normal', p.N, 3); at('uv', U, 2); at('couleur', K, 4, true); at('mat4x', X, 4, false); g.setIndex(I); g.boundingSphere = new THREE.Sphere(new V(s * .45, 1.35, 0), 1.6); p.g = g; p.m = new THREE.Mesh(g, this.mat); G.add(p.m);
    const u = p.u = { uT: partage.uT, uVent: partage.uVent, uS: { value: null }, uK: { value: 0 }, uFond: { value: 0 }, uFlou: { value: 1 }, uL: { value: OUV[n].l / 2 }, uHx: { value: 1 }, uCol: { value: new THREE.Color(.42, .055, .045) } };
    p.v = new THREE.Mesh(g, new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: u, vertexShader: VS, fragmentShader: FS, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor })); p.v.userData.sansOmbre = 1; p.v.visible = false; G.add(p.v); return p;
  }
  // forme des plis le long du tissu, de -1 à 1
  pli(p, c) { const x = c * p.n, i = Math.min(8, x | 0), a = p.a[i] + (p.a[Math.min(8, i + 1)] - p.a[i]) * (x - i); return Math.sin(x * 2 * P + p.ph + .35 * Math.sin(x * 2.1 + p.ph)) * a * .8 + .2 * Math.sin(x * 4 * P + 1); }
  // pose les deux pans selon k (en haut) et kb (en bas, qui traîne et balance)
  pose(R) {
    const fin = lisse(R.k); for (const p of R.pans) {
      const { P: A, N: B, nc, nr, s } = p, H = R.H; let e = 0;
      for (let j = 0; j < nr; j++) { const [y, am, av] = RANGS[j], t = borne((HT - y) / HT), k = mel(R.k, R.kb, t * t), w = mel(.285, H + .035, k), a = mel(.060, .026, k) * am, ec = 1 + .16 * t * (1 - k); for (let i = 0; i < nc; i++) { const c = Math.min(i, NC) / NC, o = (j * nc + i) * 3, pl = this.pli(p, c), re = i > NC ? i - NC : 0; A[o] = s * (H - w * ec * c + .010 * Math.sin(c * 40 + p.ph) * t * (1 - k) + (re ? .010 * re : 0)); A[o + 1] = y + (j === 0 ? .012 * Math.sin(c * 51 + p.ph) : j > 9 ? .004 * (1 + pl) : 0); A[o + 2] = pl * a + av * (.75 + .5 * pl) + .012 * t * Math.sin(c * 5 + p.ph + y * 1.4) - (re ? .013 * re : 0); if (j === 6 && i === NC - 1) e = o; } }
      for (let j = 0; j < nr; j++) for (let i = 0; i < nc; i++) { const o = (j * nc + i) * 3, l = (j * nc + Math.max(0, i - 1)) * 3, r = (j * nc + Math.min(nc - 1, i + 1)) * 3, h = (Math.max(0, j - 1) * nc + i) * 3, b = (Math.min(nr - 1, j + 1) * nc + i) * 3, ux = (A[l] - A[r]) * s, uy = (A[l + 1] - A[r + 1]) * s, uz = (A[l + 2] - A[r + 2]) * s, vx = A[h] - A[b], vy = A[h + 1] - A[b + 1], vz = A[h + 2] - A[b + 2]; let x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; const q = Math.hypot(x, y, z) || 1; if (z < 0 && Math.abs(z) > q * .02 && i < NC) { x = -x; y = -y; z = -z; } B[o] = x / q; B[o + 1] = y / q; B[o + 2] = z / q; }
      p.g.attributes.position.needsUpdate = p.g.attributes.normal.needsUpdate = true; p.gland.position.set(A[e] + s * .012, 1.13, A[e + 2] + .030); p.gland.updateMatrixWorld(true); p.v.visible = fin > .02; p.u.uFond.value = this.clarte(R) * fin;
    }
    R.boite.actif = R.k > .6;
  }
  clarte(R) { return R.fond + (.40 - R.fond) * R.sil; }
  va(n, ferme, vitesse = 1.2) { const R = this.t[n]; R.but = ferme ? 1 : 0; R.vite = vitesse; R.bouge = true; }
  met(n, k) { const R = this.t[n]; R.k = R.kb = R.but = k ? 1 : 0; R.vb = 0; R.bouge = false; R.sil = 0; this.sil(n, 0); this.pose(R); this.F.lum?.bouge(R.G.position, 3); }
  sil(n, k) { const R = this.t[n]; R.sil = borne(k); if (R.sil <= 0 || R.k < .5) { for (const p of R.pans) p.u.uK.value = 0; if (R.sil <= 0) for (const p of R.pans) p.u.uFond.value = this.clarte(R) * lisse(R.k); } }
  // dessine Simon seul, en blanc sur noir, vu depuis la pièce ; l'ombre est un peu plus grande que lui, comme sous une lanterne basse
  ombre(R) {
    const c = this.F.simon?.c, pe = c?.perso, R3 = this.F.rendu.R; for (const p of R.pans) p.u.uK.value = 0; if (!pe || !c.visible) return; R.G.updateMatrixWorld(true); const l = (this.vl ||= new V()).copy(c.p).applyMatrix4((this.mi ||= new THREE.Matrix4()).copy(R.G.matrixWorld).invert()); if (l.z > -.2 || l.z < -9 || Math.abs(l.x) > 3.2) return;
    const rt = R.rt ||= new THREE.WebGLRenderTarget(256, 288, { minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true }), Hx = R.H + .06, cam = this.co ||= new THREE.OrthographicCamera(); cam.left = -Hx / ECH; cam.right = Hx / ECH; cam.bottom = ZL - ZL / ECH; cam.top = ZL + (2.7 - ZL) / ECH; cam.near = 0; cam.far = 9; cam.updateProjectionMatrix(); cam.matrixAutoUpdate = false; cam.matrixWorldAutoUpdate = false; cam.matrixWorld.copy(R.G.matrixWorld).multiply((this.mt ||= new THREE.Matrix4()).makeTranslation(0, 0, -.25)); cam.matrixWorldInverse.copy(cam.matrixWorld).invert();
    const L = []; this.peau ||= new THREE.ShaderMaterial({ side: THREE.DoubleSide, vertexShader: `#include <common>\n#include <skinning_pars_vertex>\nvoid main(){ vec3 transformed = position;\n#include <skinbase_vertex>\n#include <skinning_vertex>\ngl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(transformed, 1.); }`, fragmentShader: 'void main(){ gl_FragColor = vec4(1.); }' });
    pe.racine.traverse(o => { if (!o.isMesh) return; L.push([o, o.material, o.visible]); if (o === pe.contour) o.visible = false; else o.material = this.peau; }); const ac = R3.autoClear; R3.autoClear = true; R3.setRenderTarget(rt); R3.setClearColor(0, 1); R3.render(pe.racine, cam); R3.setRenderTarget(null); R3.autoClear = ac; for (const [o, m, v] of L) { o.material = m; o.visible = v; }
    for (const p of R.pans) { p.u.uS.value = rt.texture; p.u.uK.value = R.sil; p.u.uHx.value = Hx; p.u.uFlou.value = borne(.45 + (-l.z - 1) * .22, .4, 2); }
  }
  maj(dt) {
    for (const n in this.t) { const R = this.t[n];
      if (R.bouge) { const s = Math.sign(R.but - R.k); if (s) { R.k += s * R.vite * dt * (.45 + .55 * Math.min(1, Math.abs(R.but - R.k) * 5)); if (s * (R.k - R.but) >= 0) R.k = R.but; } const h = Math.min(dt, .033); R.vb += ((R.k - R.kb) * 60 - R.vb * 9) * h; R.kb += R.vb * h; if (R.k === R.but && Math.abs(R.kb - R.k) < .002 && Math.abs(R.vb) < .01) { R.kb = R.k; R.vb = 0; R.bouge = false; } this.pose(R); this.F.lum.bouge(R.G.position, 3); }
      if (R.sil > 0 && R.k > .5) { for (const p of R.pans) p.u.uFond.value = this.clarte(R) * lisse(R.k); this.ombre(R); } }
  }
}
