// Le fil de la nuit : ce qu'on cherche, où c'est, ce qu'on sait déjà. Les textes sont dans textes.js ; ici, on les montre au bon moment.
import * as THREE from 'three';
import { OBJ, RAD, NOTES, CARNET, MONSTRES, CONSEILS, QUI } from './textes.js';
import { reglages as R } from '../reglages.js';
import { fr } from '../hud.js';
import { ang, clamp, lisse } from '../etres.js';
const V3 = THREE.Vector3, a = new V3(), b = new V3();
// une phrase peut changer quand on joue seul, et qu'elle parle de soi : ['Simon a…', { simon: 'Tu as…' }]
const dite = (q, S) => { if (!Array.isArray(q)) return [q, '']; const h = S.moi?.heros, x = S.joueurs().length < 2 && q[1][h]; return x ? [x, '_' + h] : [q[0], '']; };
const mets = (t, o) => typeof t !== 'string' ? t : t.replace(/<(\w+)>/g, (m, k) => o?.[k] ?? m);
const HISTOIRE = /^(r_|s_|accueil|pacte|memoire|alice|regle|carte|six)/;
export class Guide {
  constructor(S) { Object.assign(this, { S, file: [], cour: null, tr: 0, o: null, pts: [], tI: 0, nI: 0, tC: 0, vus: 0, pt: null, d: 0, montreT: 0, dMin: 1e9, bruitT: null, refroidi: 0 }); }
  // ── l'objectif ──
  objectif(ob) {
    const S = this.S, H = S.hud, D = ob && OBJ[ob.k]; if (ob && !D) console.warn('objectif inconnu', ob.k); const av = this.o; this.pts = (ob?.c || []).map(p => new V3(...p)); this.pt = null; this.tC = 0; this.dMin = 1e9; if (!D) { this.o = null; H.objectif(null); return; }
    const meme = av && av.k === ob.k, q = this.o = { k: ob.k, D, v: ob.v, t: mets(D.t, ob.v), d: mets(D.d, ob.v), loin: ob.loin }; if (!meme) { this.tI = 0; this.nI = 0; } H.objectif(q, meme ? null : av && !ob.nu ? av.t : null); S.objP = this.pts[0] || null; if (!meme) this.montreT = 12;
  }
  // le point visé : le plus proche de ceux qui restent
  vise() { const e = this.S.moi; if (!e || !this.pts.length) return null; let m = null, d = 1e9; for (const p of this.pts) { const q = p.distanceTo(e.p) + Math.abs(p.y - e.p.y) * 3; if (q < d) { d = q; m = p; } } return m; }
  // à l'intérieur, le repère passe par les portes et les escaliers, pas à travers les murs
  route(dt) {
    const S = this.S, e = S.moi, c = this.vise(); S.objP = c; if (!c) { this.pt = null; return; } if (S.grand || this.o?.loin) { this.d = c.distanceTo(e.p); (this.pt ||= new V3()).copy(c); this.but = c; return; }
    this.tC -= dt; if (this.tC <= 0) { this.tC = .8; const P = S.phys, L = P.chemin(e.p, c, .3, true, 16000); this.but = c; this.wp = null; if (L?.complet) { let l = 0, p = e.p; const C = S.jeu.cam.position; for (const q of L) { l += p.distanceTo(q); p = q; } this.d = l; l = 0; p = e.p; if (L.length > 1 || l > 6) for (const q of L) { l += p.distanceTo(q); p = q; if (l > 16 && this.wp) break; if (!this.wp || P.vue(C, a.copy(q).setY(q.y + 1.25))) this.wp = q; } if (this.wp && this.wp.distanceTo(c) < 1.8 || L.length < 2) this.wp = null; } else this.d = c.distanceTo(e.p); }
    b.copy(this.wp || c); if (this.wp) b.y += 1.3; else b.y += .28; if (!this.pt) this.pt = b.clone(); else this.pt.lerp(b, lisse(this.pt.distanceTo(b) > 14 ? 30 : 5, dt));
  }
  // ── la radio ──
  radio(k, u) { const r = RAD[k], q = { k, r, i: 0, l: this.S.lieu, T: this.T || 0 }; if (!r) return console.warn('radio inconnue', k); if (u || r.u) { if (this.cour?.r.jette) this.file.shift(); this.tais(); this.file.unshift(q); } else this.file.push(q); }
  // un conseil qui arrive trop tard n'aide plus personne ; l'histoire, elle, attend son tour
  perime(q) { return q.r.tant && !q.r.tant(this.S) || !q.loc && !HISTOIRE.test(q.k) && (q.l !== this.S.lieu || (this.T || 0) - q.T > 45); }
  phrase(k, r) { this.file.push({ k, r, i: 0, loc: 1 }); }
  tais(tout) { if (this.cour) { this.h?.stop(.08); this.S.hud.radio(null); this.cour = null; } if (tout) this.file.length = 0; }
  parle() { return !!this.cour || this.file.length > 0; }
  majRadio(dt) {
    const S = this.S, J = S.jeu.joueur, P = S.jeu.peur, c = this.cour; if (S.enCine) { if (c) { this.h?.stop(.1); S.hud.radio(null); this.file.unshift(c); this.cour = null; } return; }
    this.T = (this.T || 0) + dt; if (c) { this.tr -= dt; if (this.tr <= 0) { c.i++; if (c.i >= c.r.l.length) { this.cour = null; this.file.shift(); S.hud.radio(null); this.tr = .7; if (this.talkie(c.r)) S.jeu.son.joue('talkie_off', { v: .5 * R.volRadio }); c.fin?.(); } else this.ligne(c); } return; }
    if (this.tr > 0) { this.tr -= dt; return; } while (this.file[0] && this.perime(this.file[0])) this.file.shift(); const q = this.file[0]; if (!q || (S.hud.dT > 0 && !q.r.u) || !S.pretEt || J?.capt || J?.gel || S.echec || S.v.traque != null && !q.r.u || S.jeu.menu.ouvert && !S.jeu.res.enLigne || P?.poursuite && !q.r.u) return; this.cour = q; if (this.talkie(q.r)) { S.jeu.son.joue('talkie_on', { v: .55 * R.volRadio }); this.tr = .28; q.i = -1; if (q.i < 0) return; } this.ligne(q);
  }
  talkie(r) { return QUI[r.de || 'agetha']?.talkie; }
  ligne(q) { const S = this.S, Q = QUI[q.r.de || 'agetha'], [br, hv] = dite(q.r.l[q.i], S), x = mets(fr(br), q.r.v || this.o?.v), g = S.joueurs().length > 1 && /\{/.test(br) ? '_g' : '', n = 'v_' + q.k + '_' + q.i + hv + g, son = S.jeu.son, inf = son.table[n]; this.tr = Math.max(inf?.d ? inf.d + .35 : 1.9, inf?.d ? 1 + x.length * .036 : 1 + x.length * .062); S.hud.radio(fr(Q.nom), x, this.tr + .2, q.r.de || 'agetha'); if (this.nv && this.nv !== n) son.bufs.delete(this.nv); /* une voix ne sert qu'une fois : on ne la garde pas */ this.nv = n; if (inf && R.voixRadio !== false) this.h = son.joue(n, { v: 1.15 * R.volRadio * (Q.v || 1), r: Q.r || 1, echo: Q.echo || 0 }); }
  // le talkie grésille quand quelque chose approche
  souffle(dt) { const S = this.S, P = S.jeu.peur, son = S.jeu.son, k = S.v.talkie && !S.enCine && !S.jeu.joueur?.mort ? clamp(((P?.men || 0) - .3) * 1.7, 0, 1) : 0; if (k > .03 && !this.gr) this.gr = son.joue('gresille', { boucle: true, v: 0, r: .8 }); if (this.gr) { this.gK = (this.gK || 0) + (k - (this.gK || 0)) * lisse(2.4, dt); this.gr.vol(this.gK * .55 * R.volRadio * (.55 + Math.random() * .7), .05); if (this.gK < .02 && k <= .03) { this.gr.stop(.2); this.gr = null; } } }
  // ── les indices ──
  indice(auto) {
    const S = this.S, o = this.o; if (!o || S.enCine || S.jeu.joueur?.mort) return; if (!auto) { this.montreT = 14; S.hud.rappelle(); } if (this.refroidi > 0 && !auto || this.parle()) return; const h = o.D.h; this.refroidi = 2.5; if (!h?.length) { if (!auto) S.hud.info(o.d || o.t, 0, 5); return; }
    const i = Math.min(this.nI, h.length - 1); this.nI = i + 1; this.tI = 0; (this.dits ||= {})[o.k] = Math.max(this.dits[o.k] || 0, i + 1); if (!S.v.talkie) { S.hud.info(mets(h[i], o.v), 0, 6); return; } this.phrase('h_' + o.k + '_' + i, { l: [h[i]], v: o.v });
  }
  touche(c) { const S = this.S, m = /^(?:Digit|Numpad)([1-6])$/.exec(c); if (m && S.hud.mt && S.carte) S.ch.choisit?.(S, +m[1] - 1); }
  // ── à chaque image ──
  maj(dt) {
    const S = this.S, J = S.jeu.joueur, H = S.hud, P = S.jeu.peur; fr.groupe = S.joueurs().length > 1; if (!J) return; H.cartes(S.jeu.entrees); if (S.jeu.entrees.neuf.carnet && !S.enCine) S.jeu.carnet(); this.refroidi -= dt; if (H.aCap && S.v.talkie && !this.parle() && !S.enCine && !P?.poursuite && S.pretEt) { this.tCap = (this.tCap || 0) + dt; if (this.tCap > 3) { H.info(H.aCap, 0, 8); H.aCap = null; } } this.majRadio(dt); this.souffle(dt); if (S.enCine || !this.o || !S.pretEt) { H.pose('obj', null); H.boussole(null); return; }
    const E = S.jeu.entrees; if (E.neuf.indice) this.indice(false); this.route(dt); this.montreT -= dt; if (this.d < this.dMin - (S.grand ? 18 : 6)) { this.dMin = this.d; this.tI = Math.min(this.tI, 25); }
    if (R.guide === 'complet' && !(P?.poursuite) && !J.mort && !J.capt && !this.parle()) { this.tI += dt; const h = this.o.D.h || [], t = this.o.D.att || (S.grand ? 150 : 70); if (this.nI < h.length && this.tI > t * (1 + this.nI * .35)) this.indice(true); }
    const mode = R.guide || 'complet', on = this.pt && !J.mort && (mode === 'complet' || mode === 'discret' && this.montreT > 0) && !H.mt; if (on) { const m = H.pose('obj', () => this.pt, { c: 'obj', ic: 'losange', dist: () => this.d > 1.5 ? Math.round(this.d) + ' m' : '' }); if (m) m.e.classList.toggle('pres', this.d < 2.6); } else H.pose('obj', null);
    if (S.grand && mode !== 'aucun' && !J.mort) H.boussole(this.points(), J.yaw); else H.boussole(null);
  }
  points() { const S = this.S, e = S.moi.p, L = [], add = (p, c, g, d) => { const x = p.x - e.x, z = p.z - e.z, l = Math.hypot(x, z); if (d && l > d || l < 1.5) return; L.push({ a: Math.atan2(x, z), c, g, l }); }; S.abris?.forEach(q => q.on() ? add(q.p, '#e0a35a', 'abri') : add(q.p, '#8b7a62', 'abri', 90)); for (const [, x] of S.parc?.l || []) if (!x.T.velo && x !== S.jeu.joueur.vehicule?.v && (S.v['V.' + x.id] || x.type === 'van')) add(x.p, '#8fa3c2', 'roue', x.type === 'van' ? 400 : 60); for (const j of S.joueurs()) if (j !== S.moi) add(j.p, '#d6d0c4', 'ami'); if (this.but) add(this.but, '#d8483f', 'but'); return L; }
  // ── le carnet ──
  carnet(t) {
    const S = this.S, V = S.v, L = [], T = (x, o) => fr(mets(x, o)); if (t === 'objectif') { const o = this.o; if (o) { L.push({ t: T(o.t), x: T(o.d) || '', g: 1 }); const h = (o.D.h || []).slice(0, this.dits?.[o.k] || 0); if (h.length) L.push({ t: 'Ce qu\'Agetha t\'a conseillé', x: h.map(q => T(q, o.v)).join('\n') }); } const f = V.frag || {}, N = CARNET.eclats; if (V['r.pacte'] || Object.keys(f).length) L.push({ t: 'Les six fragments du collier', x: Object.entries(N).map(([k, n]) => (f[k] ? '✓ ' : '· ') + n).join('\n') }); }
    else if (t === 'histoire') { for (const q of CARNET.histoire) if (!q.si || V['r.' + q.si] || V.frag?.[q.si]) L.push({ t: T(q.t), x: T(q.x) }); }
    else if (t === 'persos') { for (const q of CARNET.persos) if (!q.si || V['r.' + q.si] || V.frag?.[q.si]) L.push({ t: T(q.t), x: T(q.x) }); }
    else if (t === 'monstres') { for (const k in MONSTRES) { const q = MONSTRES[k]; L.push(V['m.' + k] ? { t: T(q.t), x: `${T(q.x)}\n\nCe qui l'attire : ${T(q.sent)}\nPour survivre : ${T(q.vis)}` } : { t: '? ? ?', x: 'Pas encore rencontré.', off: 1 }); } }
    else if (t === 'papiers') { for (const [k] of Object.entries(V).filter(([k, x]) => k.startsWith('p.') && x).sort((x, y) => x[1] - y[1])) { const n = NOTES[k.slice(2)]; if (n) L.push({ t: T(n.titre), x: T(n.x), de: T(n.de || '') }); } }
    else if (t === 'radio') { for (const [k] of Object.entries(V).filter(([k, x]) => k.startsWith('r.') && x).sort((x, y) => y[1] - x[1])) { const r = RAD[k.slice(2)]; if (r) L.push({ t: T(QUI[r.de || 'agetha'].nom), x: r.l.map(q => T(dite(q, S)[0])).join(' ') }); } } return L;
  }
  conseil(t) { const L = CONSEILS[t] || CONSEILS.tous; return L[(this.S.morts || 0) % L.length]; }
  libere() { this.tais(true); this.gr?.stop(.1); this.gr = null; this.S.hud.pose('obj', null); this.S.hud.boussole(null); }
}
