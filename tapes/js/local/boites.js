// Les quinze boîtes : tranche manuscrite, jaquette devant, fiche au dos. Une boîte est un vrai volume, on la prend et on la retourne.
import * as THREE from 'three';
import { Forme } from '../noyau/geo.js';
import { papier } from '../noyau/papier.js';
import { BANDES } from '../bandes/index.js';
import { bande } from '../noyau/sauvegarde.js';
import { PLACES } from './piece.js';
export const B = { l: .205, h: .033, p: .125 }; // longueur, épaisseur, profondeur
const V = THREE.Vector3, Q = THREE.Quaternion, dn = n => String(n).padStart(2, '0'), hms = s => `${String(s / 60 | 0).padStart(2, '0')}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
const toile = (l, h) => { const c = document.createElement('canvas'); c.width = l; c.height = h; return c; }, tex = c => { const t = new THREE.CanvasTexture(c); t.anisotropy = 8; return t; };
// état de lecture, en une phrase
export function progres(f) { if (!f.scene) return 'Bande en restauration'; const p = bande(f.n), F = f.fins.filter(([k]) => k !== 'champ'), v = F.filter(([k]) => p.fins[k]).length; if (p.abimee) return 'Sauvegarde illisible'; const L = []; if (p.reprise) L.push(`Arrêtée à ${hms(p.reprise.temps || 0)}`); if (p.jouee) L.push(`Lue ${p.jouee} fois, ${v} fin${v > 1 ? 's' : ''} sur ${F.length}${p.fins.champ ? ' + hors champ' : ''}`); else if (p.anciennes) L.push('Remontée depuis ta dernière lecture'); return L.join(' · ') || 'Jamais lue'; }
export const dire = f => [['Lieu', f.lieu], ['Époque', f.epoque], ['Type', f.type], ['Durée', f.duree], ['Thèmes sensibles', f.themes], ['Progression', progres(f)]];
function coupe(x, t, l) { const o = []; let s = ''; for (const m of t.split(' ')) { if (s && x.measureText(s + ' ' + m).width > l) { o.push(s); s = m; } else s = s ? s + ' ' + m : m; } o.push(s); return o; }
const COUL = ['#e6dfcd', '#ddd9cf', '#e8e0c6', '#d8d6d2'];
function dessineTranche(f) { const c = toile(1024, 160), x = c.getContext('2d'), i = f.n; x.fillStyle = '#1a191d'; x.fillRect(0, 0, 1024, 160); x.fillStyle = COUL[i % 4]; x.fillRect(22, 14, 980, 132); x.fillStyle = f.scene ? '#a2443a' : '#55535b'; x.fillRect(22, 14, 128, 132); x.fillStyle = '#f4efe2'; x.font = '600 92px Barlow'; x.textAlign = 'center'; x.fillText(dn(i), 86, 112); x.fillStyle = '#1d1b22'; x.textAlign = 'left'; let p = 74; do x.font = `700 ${p -= 2}px Kalam`; while (x.measureText(f.titre).width > 800); x.save(); x.translate(176, 104); x.rotate((i * 37 % 5 - 2) * .004); x.fillText(f.titre, 0, 0); x.restore(); return tex(c); }
export function dessineDos(f, c = toile(640, 1050)) {
  const x = c.getContext('2d'), L = 640, H = 1050; x.fillStyle = '#e7e0cf'; x.fillRect(0, 0, L, H); x.fillStyle = '#1d1b22'; x.fillRect(0, 0, L, 16); x.fillRect(0, H - 16, L, 16); x.textAlign = 'left'; x.font = '600 34px Barlow'; x.fillStyle = '#a2443a'; x.fillText(`CASSETTE ${dn(f.n)}`, 44, 74); x.fillStyle = '#1d1b22'; let p = 62, T; do { x.font = `600 ${p -= 3}px Barlow`; T = coupe(x, f.titre, L - 88); } while (T.length > 2); let y = 74; for (const t of T) x.fillText(t, 44, y += p + 4); y += 26; x.fillRect(44, y, L - 88, 3); y += 14;
  for (const [k, v] of dire(f)) { if (k === 'Progression') continue; x.font = '600 25px Barlow'; x.fillStyle = '#6d675c'; x.fillText(k.toUpperCase(), 44, y += 36); x.font = '400 38px Kalam'; x.fillStyle = '#1d1b22'; for (const t of coupe(x, v, L - 88)) x.fillText(t, 44, y += 44); y += 8; }
  x.save(); if (!f.scene) { x.translate(L / 2, H - 128); x.rotate(-.05); x.strokeStyle = x.fillStyle = '#a2443a'; x.lineWidth = 6; x.strokeRect(-262, -52, 524, 104); x.textAlign = 'center'; x.font = '600 50px Barlow'; x.fillText('BANDE EN RESTAURATION', 0, 18); } else { x.fillStyle = '#d6cdb6'; x.fillRect(44, H - 184, L - 88, 134); x.fillStyle = '#6d675c'; x.font = '600 25px Barlow'; x.fillText('PROGRESSION', 64, H - 146); x.fillStyle = '#1d1b22'; x.font = '700 34px Kalam'; coupe(x, progres(f), L - 128).slice(0, 2).forEach((t, i) => x.fillText(t, 64, H - 106 + i * 40)); } x.restore(); return c;
}
export class Boites {
  constructor(scene) {
    this.L = []; const g = new Forme(); g.boite([0, 0, 0], [B.l, B.h, B.p], 'plastique', '#1b1a1e', { b: .0025 }); const corps = g.geom(), M = papier(), col = [BANDES.slice(0, 8), BANDES.slice(8)]; const q0 = new Q().setFromAxisAngle(new V(0, 1, 0), PLACES.rpile);
    const plaque = (a, b, c, d) => { const f = new Forme(); f.quad(a, b, c, d, 'uni', '#ffffff', { uv: [[0, 0], [1, 0], [1, 1], [0, 1]] }); return f.geom(); }, X = B.l / 2 - .0015, Z = B.p / 2 - .0015, Y = B.h / 2 + .0004, e = B.h / 2 - .0015; const av = plaque([X, Y, Z], [X, Y, -Z], [-X, Y, -Z], [-X, Y, Z]), ar = plaque([X, -Y, -Z], [X, -Y, Z], [-X, -Y, Z], [-X, -Y, -Z]), tr = plaque([-X, -e, Z + .002], [X, -e, Z + .002], [X, e, Z + .002], [-X, e, Z + .002]);
    col.forEach((C, k) => C.forEach((f, i) => { // la 01 est en haut de la première pile
      const o = new THREE.Group(), rg = C.length - 1 - i, d = (f.n * 53 % 11 - 5) / 5; o.add(new THREE.Mesh(corps, M)); const m = (g, t) => { const z = new THREE.Mesh(g, papier({ image: t, garde: 1 })); o.add(z); return z; }; const dos = dessineDos(f), b = { f, o, dos, td: tex(dos), sort: 0, vise: false }; m(tr, dessineTranche(f)); b.dosM = m(ar, b.td); b.av = m(av, tex(this.provisoire(f)));
      b.p0 = new V((k ? .165 : -.115) + d * .006, .0165 + rg * (B.h + .0008), .015 + d * .010).applyQuaternion(q0).add(PLACES.pile); b.q0 = new Q().setFromAxisAngle(new V(0, 1, 0), PLACES.rpile + d * .035); b.dir = new V(0, 0, 1).applyQuaternion(b.q0); o.position.copy(b.p0); o.quaternion.copy(b.q0); o.userData.cible = { boite: b }; scene.add(o); this.L.push(b); }));
  }
  provisoire(f) { const c = toile(560, 1000), x = c.getContext('2d'); x.fillStyle = '#26242b'; x.fillRect(0, 0, 560, 1000); x.fillStyle = '#e7e0cf'; x.textAlign = 'center'; x.font = '600 60px Barlow'; coupe(x, f.titre, 480).forEach((t, i) => x.fillText(t, 280, 200 + i * 70)); return c; }
  async charge() { await Promise.all(this.L.map(async b => { const i = new Image(); i.src = b.f.jaquette; try { await i.decode(); const t = new THREE.Texture(i); t.anisotropy = 8; t.needsUpdate = true; b.av.material.u.uImage.value = t; b.image = i; } catch { /* jaquette absente : le titre seul reste */ } })); }
  de(n) { return this.L.find(b => b.f.n === n); }
  refait() { for (const b of this.L) if (b.f.scene) { dessineDos(b.f, b.dos); b.td.needsUpdate = true; } }
  // au survol, la boîte sort de trois centimètres
  maj(dt) { let bouge = false; for (const b of this.L) { if (b.pris) continue; const v = b.vise ? .03 : 0, a = b.sort; b.sort += (v - b.sort) * Math.min(1, dt * 11); if (Math.abs(b.sort - a) > 1e-5) { b.o.position.copy(b.p0).addScaledVector(b.dir, b.sort); bouge = true; } } return bouge; }
}
// orientation dans la main : jaquette (0) ou dos (1) vers le joueur, haut de la boîte en haut
export const DEVANT = new Q().setFromRotationMatrix(new THREE.Matrix4().set(0, 0, -1, 0, -1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1)), DOS = new Q().setFromRotationMatrix(new THREE.Matrix4().set(0, 0, 1, 0, -1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 0, 1));
export { hms, dn };
