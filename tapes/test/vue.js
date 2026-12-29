// Vue de contrôle de la maison (0.2). Voir test/vue.mjs.
import * as THREE from 'three'; import { Rendu, IMAGE } from '../js/noyau/rendu.js'; import { chargeObjets } from '../js/noyau/objets.js'; import { construitMaison, STYLE } from '../js/bandes/maison/maison.js';
const q = new URLSearchParams(location.search), toile = document.querySelector('canvas'); try {
await chargeObjets('../res/'); const R = new Rendu(toile), S = new THREE.Scene(); if (q.get('q')) R.qualite(q.get('q')); const lum = R.nouvLum(1), seul = (q.get('pieces') || '').split(',').filter(Boolean); const M = await construitMaison(S, lum, { seul: seul.length ? seul : null, base: '../res/' });
const cam = new THREE.PerspectiveCamera(70, 1, .04, 170); cam.rotation.order = 'YXZ'; const I = { ...IMAGE, ...STYLE }; for (const k in I) if (q.has(k)) I[k] = +q.get(k);
if (q.has('eteint')) for (const k in M.lampes.groupes) M.lampes.groupes[k].actif = q.get('eteint') !== '' && !q.get('eteint').split(',').includes(k);
for (const p of (q.get('ouvre') || '').split(',')) if (M.portes[p]) { M.portes[p].a = M.portes[p].cible = 1.4; M.portes[p].pose(); }
window.vue = (x, y, z, l = 0, t = 0, fov = 70, tout = 0) => { cam.position.set(x, y, z); cam.rotation.set(t, l, 0); cam.fov = fov; cam.updateMatrixWorld(); M.maj(9, cam, { tout }); lum.liste.forEach(l => l.salit()); const t0 = performance.now(); R.image(S, cam, .016, { lum, i: I, adapt: 1, sec: true }); return { tris: R.tris, appels: R.appels, ms: Math.round(performance.now() - t0), pieces: M.visibles, lampes: lum.vues?.map(l => l.nom) }; }; Object.assign(window, { R, S, M, THREE, I, cam, lum });
window.pret = true; } catch (e) { window.erreur = e.stack; console.error(e.stack); }
