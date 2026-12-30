// La porte qui n'existe pas : une porte de papier blanc posée sur un mur nu. Le monde ne sait pas la dessiner : ses morceaux se décalent, ses couleurs se séparent, elle saute de place.
/* new PorteGlitch(F, { p, l, large: 1.1, haut: 2.2, mur: { g: 1.3, d: 1.3, h: 2.8 }, sol: true, ombre: true, force: 1 })
   p : milieu du seuil, contre le mur ; l : lacet du joueur qui la regarde bien en face (celui de A.L.glitch). mur : place libre à gauche, à droite et en hauteur, pour les traces.
   k 0…1 apparition ; ouvre(k) le battant, vers nous ; claque() ; efface(s) la fait disparaître ; maj(dt). devant(d) : un point à d mètres devant le seuil.
   Réglage « Clignotements » coupé : plus de sauts ni d'éclats, tout glisse et respire lentement. */
import * as THREE from 'three';
import { commun, SAIN } from '../../noyau/lumiere.js';
import { reglages } from '../../noyau/reglages.js';
const V = THREE.Vector3, lim = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, doux = (x, a = 0, b = 1) => { x = lim((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const VS = /*glsl*/`out vec2 q; out vec3 vW, vN; void main(){ q = position.xy; vec4 p = modelMatrix * vec4(position, 1.); vW = p.xyz; vN = normalize(mat3(modelMatrix) * normal + vec3(0., 1e-9, 0.)); gl_Position = projectionMatrix * viewMatrix * p; }`;
const TETE = /*glsl*/`precision highp float; in vec2 q; in vec3 vW, vN; layout(location = 0) out vec4 s; layout(location = 1) out vec4 sn; uniform float uK, uOuv, uGl, uTic, uTic2, uFon, uT, uTr, uFeu; uniform vec2 uL; uniform vec4 uMur, uBr; uniform mat4 uInv;${SAIN}
float h2(vec2 p){ vec3 a = fract(vec3(p.xyx) * .1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); } float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1., 0.)), f.x), mix(h2(i + vec2(0., 1.)), h2(i + vec2(1., 1.)), f.x), f.y); }
const vec3 CY = vec3(.02, .85, 1.), MA = vec3(1., .03, .55);
// deux horloges fondues : quand les clignotements sont coupés, uFon va doucement de l'une à l'autre
float ha(vec2 p){ return mix(h2(p + uTic * 17.13), h2(p + uTic2 * 17.13), uFon); }
void fin(vec3 c){ float d = distance(cameraPosition, vW); s = vec4(sain(mix(uBr.rgb, c, exp(-d * uBr.w * .7))), 1.); sn = vec4(normalize((viewMatrix * vec4(vN, 0.)).xyz), -d); }
float boite(vec2 p, vec2 b){ vec2 d = abs(p) - b; return length(max(d, 0.)) + min(max(d.x, d.y), 0.); }
float trait(float d, float w, vec2 p){ d += (n2(p * 7.) - .5) * .010 + (n2(p * 31.) - .5) * .004; return 1. - smoothstep(w, w + .0045, abs(d)); }
// le dessin de la porte : x gris du papier, y présence
vec2 dessin(vec2 p, bool cadre){ float ax = abs(p.x); vec2 o = uL + (cadre ? vec2(.085, .085) : vec2(0.)); if (ax > o.x || p.y > o.y || p.y < 0.) return vec2(0.);
 float g = .80 + .10 * (n2(p * vec2(7., 46.)) - .5) + .09 * (n2(p * 120.) - .5) - .05 * smoothstep(.5, .8, n2(p * 2.3 + 4.)), e = 0.; float bord = max(ax - uL.x, p.y - uL.y);
 if (cadre) { e = max(e, trait(max(ax - o.x + .008, p.y - o.y + .008), .006, p)); e = max(e, trait(bord, .005, p + 3.)); if (bord > 0.) g *= .90; }
 else e = max(e, trait(max(abs(p.x) - uL.x + .006, abs(p.y - uL.y * .5) - uL.y * .5 + .006), .006, p));
 if (bord <= 0.) { for (int i = 0; i < 2; i++) { vec2 c = p - vec2(0., uL.y * (i == 0 ? .715 : .275)); float b = boite(c, vec2(uL.x * .62, uL.y * (i == 0 ? .185 : .200))); e = max(e, trait(b, .0045, p + 9.)); e = max(e, trait(b + .035, .0022, p + 5.)); if (b < -.035) { float w = fwidth((p.x + p.y) * 42.), z = (c.x * .8 - c.y * .6) / uL.x; e = max(e, smoothstep(.62, .80, abs(fract((p.x + p.y) * 42. + n2(p * 9.) * .7) * 2. - 1.)) * smoothstep(-.10, -.62, z) * .55 * (1. - smoothstep(.4, 1., w))); } }
  vec2 m = p - vec2(uL.x * .80, uL.y * .465); e = max(e, 1. - smoothstep(.034, .038, length(m) + (n2(p * 40.) - .5) * .006)); e = max(e, (1. - smoothstep(.007, .011, length(m + vec2(0., .10)))) ); g = mix(g, .75, (1. - smoothstep(.006, .011, length(m + vec2(.010, -.012))))); e *= 1. - (1. - smoothstep(.006, .011, length(m + vec2(.010, -.012)))); }
 return vec2(mix(g, .012, e), 1.); }`;
// le mur : la porte, ses doubles cyan et magenta, les carrés qui s'échappent ; et le vide éclairé quand elle s'ouvre
const FS = TETE + /*glsl*/`
void main(){ vec2 p = q; float b = floor(p.y * 8.5 + ha(vec2(3., 1.)) * 2.), rb = ha(vec2(b, 5.)); float dec = rb > 1. - .60 * uGl ? (ha(vec2(b, 9.)) - .5) * .62 * uGl : 0.; p.x += dec; float fin2 = floor(p.y * 46.); if (ha(vec2(fin2, 2.)) > 1. - .10 * uGl) p.x += (ha(vec2(fin2, 8.)) - .5) * .30 * uGl;
 float sep = .006 + .050 * uGl * ha(vec2(b, 21.)); vec2 a = dessin(p + vec2(sep, 0.), true), c = dessin(p - vec2(sep, sep * .3), true);
 // elle se construit carré par carré
 vec2 ca = floor(q / .055); float r = h2(ca + 3.) * .72 + h2(floor(q / vec2(.44, .11)) + 8.) * .28, vis = step(r, uK * 1.04 - .02), bordK = step(r, uK * 1.04 + .10) * (1. - vis) * step(.01, uK) * step(uK, .995);
 vec3 col = vec3(a.x * a.y, c.x * c.y, mix(a.x * a.y, c.x * c.y, .6)); bool la = a.y + c.y > .5; if (a.y < .5) col = CY * c.x * .75; else if (c.y < .5) col = MA * a.x * .75; else col *= vec3(.90, .97, 1.); col *= uFeu;
 float haut = max(abs(q.x) - uL.x, q.y - uL.y);
 if (uOuv > .002 && abs(q.x) < uL.x && q.y < uL.y && q.y > 0.) { // derrière : des portes, encore des portes, dans une lumière sans source
  vec3 D = normalize((uInv * vec4(vW - cameraPosition, 0.)).xyz); vec3 l = vec3(.55, .96, 1.) * 1.05; float z = max(-D.z, .08), noir = 0.; for (int i = 1; i < 9; i++) { vec2 h = q + D.xy / z * (float(i) * .62); float w = .010 + .003 * float(i), dd = max(abs(h.x) - uL.x, h.y - uL.y); if (dd > 0. || h.y < 0.) { l *= .985 - .012 * float(i); } noir = max(noir, (1. - smoothstep(w, w + .008, abs(dd))) * step(0., h.y) * exp(-float(i) * .34)); noir = max(noir, (1. - smoothstep(w, w + .008, abs(h.y))) * step(dd, 0.) * exp(-float(i) * .34)); } l = mix(l, vec3(.02, .16, .20), noir * .85); l *= .55 + .75 * uOuv; fin(l); return; }
 if (la && vis > .5) { fin(col); return; }
 if (la && bordK > .5) { fin((h2(ca) > .5 ? CY : MA) * .55 * uFeu); return; }
 // les carrés échappés
 vec2 cb = floor(q / vec2(.075, .036)); float d = max(haut - .085, 0.), pr = (.05 + .42 * uGl) * exp(-d * 7.) * uK; if (d > 0. && q.y > 0. && ha(cb) < pr && q.x > -uMur.x && q.x < uMur.y && q.y < uMur.z) { float t = ha(cb + 41.); fin((t < .42 ? CY : t < .72 ? MA : t < .88 ? vec3(.8) : vec3(.004)) * (.25 + .45 * ha(cb + 77.)) * uFeu); return; }
 discard; }`;
// le battant seul, quand il tourne
const FB = TETE + /*glsl*/`
void main(){ vec2 p = q; float b = floor(p.y * 8.5), dec = ha(vec2(b, 5.)) > 1. - .35 * uGl ? (ha(vec2(b, 9.)) - .5) * .16 * uGl : 0.; vec2 a = dessin(p + vec2(dec, 0.), false); if (a.y < .5) discard; vec3 D = normalize(cameraPosition - vW); float dos = dot(D, vN) < 0. ? 1. : 0., bd = smoothstep(uL.x * .6, uL.x, p.x); vec3 c = vec3(a.x) * vec3(.90, .97, 1.) * mix(mix(1., .26 + .10 * bd, smoothstep(.0, .30, uOuv)), .95, dos) * uFeu * mix(vec3(1.), vec3(.55, .96, 1.), .5 + .5 * dos); fin(c); }`;
// les traces : des lignes de carrés arrachés, qui gagnent le mur et le sol et n'en partent plus
const FT = TETE + /*glsl*/`
uniform float uSol; void main(){ vec2 p = q; if (uSol < .5 && (p.x < -uMur.x || p.x > uMur.y || p.y > uMur.z || p.y < 0.)) discard; float d = uSol > .5 ? length(vec2(max(abs(p.x) - uL.x * .8, 0.), p.y * .9)) : length(max(vec2(abs(p.x) - uL.x - .08, p.y - uL.y - .08), 0.));
 float R = uTr * (uSol > .5 ? 1.6 : 1.7); if (R <= 0.) discard; vec2 e = uSol > .5 ? vec2(.030, .085) : vec2(.11, .028); float rang = uSol > .5 ? floor(p.x / e.x) : floor(p.y / e.y), w = .5 + 1.8 * h2(vec2(rang, 4.)); vec2 ce = uSol > .5 ? vec2(rang, floor(p.y / (e.y * w) + h2(vec2(rang, 1.)))) : vec2(floor(p.x / (e.x * w) + h2(vec2(rang, 1.)) * 5.), rang);
 float port = R * (.25 + 1.0 * h2(vec2(rang, 11.)) * h2(vec2(rang, 12.) + .5) * 1.5), u = d / max(port, .001); if (u > 1.) discard; float r = h2(ce + 61.); if (r < .16 + .84 * pow(u, .7)) discard; float t = h2(ce + 23.), bout = smoothstep(.72, 1., u), av = ha(ce * .37 + 5.);
 vec3 c = t < .46 ? vec3(.0035, .004, .005) : t < .70 ? vec3(.36) * (.75 + .35 * n2(p * 60.)) : t < .90 ? CY * .24 : MA * .20; c = mix(c, (t < .6 ? CY : MA) * (.25 + .5 * av), bout * .8); fin(c * (.35 + .65 * uFeu)); }`;
export class PorteGlitch {
  constructor(F, o = {}) {
    const p = o.p || [0, 0, 0]; Object.assign(this, { F, o, p: Array.isArray(p) ? new V(...p) : p.clone(), l: o.l ?? 0, L: new THREE.Vector2((o.large ?? 1.1) / 2, o.haut ?? 2.2), k: 0, ouv: 0, but: null, t: 0, sx: 0, sy: 0, tS: 0, tJ: 1.2, tic: 1, tic2: 2, fon: 0, trace: 0, eclat: 0, son: null, visible: true, vit: 0 });
    const m = { g: 1.3, d: 1.3, h: 2.8, ...(o.mur || {}) }, u = this.u = { uBr: commun.uBr, uK: { value: 0 }, uOuv: { value: 0 }, uGl: { value: 0 }, uTic: { value: 1 }, uTic2: { value: 2 }, uFon: { value: 0 }, uT: { value: 0 }, uTr: { value: 0 }, uFeu: { value: 1 }, uL: { value: this.L }, uMur: { value: new THREE.Vector4(m.g, m.d, m.h, 0) }, uInv: { value: new THREE.Matrix4() } };
    const mat = (f, x = {}) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, uniforms: { ...u, ...x }, vertexShader: VS, fragmentShader: f, side: THREE.DoubleSide }), plan = (x0, y0, x1, y1) => { const g = new THREE.PlaneGeometry(x1 - x0, y1 - y0); g.translate((x0 + x1) / 2, (y0 + y1) / 2, 0); return g; }, pose = (g, mt) => { const n = new THREE.Mesh(g, mt); n.userData.sansOmbre = 1; n.frustumCulled = false; return n; };
    this.g = new THREE.Group(); this.g.position.copy(this.p); this.g.rotation.y = this.l; this.face = new THREE.Group(); this.g.add(this.face); this.mur = pose(plan(-this.L.x - .95, 0, this.L.x + .95, this.L.y + .55), mat(FS)); this.mur.position.z = .012; this.face.add(this.mur); this.gond = new THREE.Group(); this.gond.position.set(-this.L.x, 0, .016); this.face.add(this.gond); this.bat = pose(plan(-this.L.x, 0, this.L.x, this.L.y), mat(FB)); this.bat.position.x = this.L.x; this.gond.add(this.bat); this.traces = pose(plan(-m.g, 0, m.d, m.h), mat(FT, { uSol: { value: 0 } })); this.traces.position.z = .006; this.g.add(this.traces);
    if (o.sol !== false) { this.sol = pose(plan(-m.g, 0, m.d, 1.9), mat(FT, { uSol: { value: 1 } })); this.sol.rotation.x = Math.PI / 2; this.sol.position.set(0, .006, .01); this.g.add(this.sol); } this.g.visible = false; F.scene.add(this.g); this.g.updateMatrixWorld(true);
    this.lampe = F.lum?.ajoute({ nom: 'glitch', type: 'point', p: this.devant(.42, 1.35), couleur: new THREE.Color(.30, .92, 1), force: 0, portee: o.portee ?? 7, allumee: false, ombre: o.ombre !== false, prio: 3 });
  }
  devant(d = 1, y = 0, x = 0) { return new V(this.p.x + Math.sin(this.l) * d + Math.cos(this.l) * x, this.p.y + y, this.p.z + Math.cos(this.l) * d - Math.sin(this.l) * x); }
  montre(oui) { this.visible = oui; if (!oui) this.muet(); return this; }
  ouvre(k) { this.but = null; this.ouv = lim(k); return this; }
  // elle se referme d'un coup : 0,12 s
  claque(o = {}) { this.but = 0; this.vit = 1 / (o.duree ?? .12); this.apres = o; return this; }
  efface(duree = .5) { this.fin = duree; return this; }
  bruit(n, o) { return this.F.sons?.table?.[n] ? this.F.sons.joue(n, o) : null; }
  muet() { this.son?.stop?.(); this.son = null; }
  saute(f = 1) { if (!reglages.clignote) return; const m = this.u.uMur.value, l = Math.max(0, Math.min(m.x, m.y) - this.L.x - .10); this.sx = (Math.random() < .5 ? -1 : 1) * (.05 + Math.random() * .40) * f; this.sx = lim(this.sx, -l, l); this.sy = Math.random() < .3 ? Math.random() * .10 * f : 0; this.tS = .05 + Math.random() * .13; this.eclat = Math.max(this.eclat, .7 * f); this.bruit('glitch_saut', { p: this.devant(.2, 1.2), v: .7 }); }
  maj(dt) {
    const u = this.u, vif = reglages.clignote !== false; this.t += dt; if (this.fin) { this.k = Math.max(0, this.k - dt / this.fin); if (!this.k) this.fin = 0; } const k = lim(this.k), vu = this.visible && (k > .001 || this.trace > .001); this.g.visible = vu; if (this.lampe) this.lampe.allumee = this.visible && k > .01; if (!vu) { this.muet(); return; }
    if (this.but !== null) { this.ouv += lim(this.but - this.ouv, -dt * this.vit, dt * this.vit); if (Math.abs(this.ouv - this.but) < .001) { this.ouv = this.but; this.but = null; this.eclat = vif ? 1.3 : 0; this.bruit('glitch_ferme', { p: this.devant(.2, 1.2), v: 1 }); if (this.F.joueur) this.F.joueur.secoue = Math.max(this.F.joueur.secoue || 0, .6); this.apres?.suite?.(this); if (this.apres?.efface) this.efface(this.apres.efface === true ? .5 : this.apres.efface); } }
    // l'horloge : onze dessins par seconde ; coupée, un fondu lent de l'un à l'autre
    if (vif) { this.tH = (this.tH || 0) + dt; if (this.tH > .09) { this.tH = 0; this.tic = this.tic2 = Math.floor(Math.random() * 97) + 1; } this.fon = 0; } else { this.fon += dt / 2.4; if (this.fon >= 1) { this.fon -= 1; this.tic = this.tic2; this.tic2 = Math.floor(Math.random() * 97) + 1; } }
    this.eclat = Math.max(0, this.eclat - dt * 3.2); if (this.tS > 0 && (this.tS -= dt) <= 0) { this.sx = this.sy = 0; } if (vif && k > .05 && this.ouv < .02 && this.but === null && (this.tJ -= dt) < 0) { this.tJ = .35 + Math.random() * (k < .9 ? .9 : 2.2); this.saute(k < .9 ? 1 : .7); if (Math.random() < .35) this.tJ = .12; }
    const calme = 1 - doux(this.ouv, 0, .4) * .75, base = (k < .98 ? .55 : .20) + .12 * Math.sin(this.t * 1.7) * (vif ? 1 : .4), gl = lim((base * (vif ? 1 : .5) + this.eclat) * calme, 0, 1.2); this.trace += Math.max(0, Math.min(1, k * .55 + this.t2(dt, k)) - this.trace) * Math.min(1, dt * 1.4); this.face.position.set(this.sx, this.sy, 0);
    const pal = vif ? .86 + .14 * Math.sin(this.tic * 12.9) + this.eclat * .25 : .92 + .08 * Math.sin(this.t * .9); u.uK.value = k; u.uOuv.value = this.ouv; u.uGl.value = gl; u.uTic.value = this.tic; u.uTic2.value = this.tic2; u.uFon.value = this.fon * this.fon * (3 - 2 * this.fon); u.uT.value = this.t; u.uTr.value = this.trace; u.uFeu.value = (.42 + .16 * pal) * (.4 + .6 * k); this.gond.rotation.y = -doux(this.ouv) * 1.82; this.bat.visible = this.ouv > .002 && k > .5; this.g.updateMatrixWorld(true); u.uInv.value.copy(this.g.matrixWorld).invert();
    if (this.lampe) { this.lampe.force = k * pal * (.50 + 1.7 * doux(this.ouv)) * (this.o.force ?? 1); this.lampe.couleur.setRGB(.30 + .35 * this.ouv, .92, 1); }
    if (k > .1 && !this.son) { this.son = this.bruit('glitch_porte', { p: this.devant(.2, 1.2), boucle: true, v: .8 }); } if (k <= .05) this.muet(); this.son?.vol?.(.25 + .75 * k);
  }
  // les traces gagnent du terrain tant que la porte est là
  t2(dt, k) { return this.age = Math.min(.45, (this.age || 0) + dt * k * .03); }
  etat() { return { k: this.k, ouv: this.ouv, trace: this.trace }; }
  remet(e = {}) { this.k = e.k ?? 0; this.ouv = e.ouv ?? 0; this.trace = e.trace ?? 0; this.age = 0; this.but = null; this.fin = 0; this.eclat = 0; this.sx = this.sy = this.tS = 0; this.muet(); return this; }
  libere() { this.muet(); this.g.removeFromParent(); this.g.traverse(n => { n.geometry?.dispose(); n.material?.dispose(); }); if (this.lampe) this.F.lum.retire?.(this.lampe); }
}
