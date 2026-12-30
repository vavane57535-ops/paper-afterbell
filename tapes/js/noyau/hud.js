// Interface en jeu : tout ce qui doit rester net (viseur, libellés, sous-titres, carnet, papiers à lire). Rien ici ne passe par le filtre de la bande.
import { reglages as R, nomTouche, surReglage } from './reglages.js';
const el = (c, p, t = 'div') => { const e = document.createElement(t); e.className = c; p.append(e); return e; };
export class Hud {
  constructor(racine) {
    const r = this.r = el('hud', racine); this.viseur = el('viseur', r); this.repere = el('repere', r); this.cible = el('cible', r); this.prog = el('prog', r); this.prog.innerHTML = '<svg viewBox="0 0 40 40"><circle cx="20" cy="20" r="16"/><circle class="k" cx="20" cy="20" r="16" pathLength="1"/></svg>'; this.arc = this.prog.querySelector('.k'); this.choixE = el('choix', r); this.info = el('info', r); this.tcE = el('tc', r); this.bas = el('bas', r); this.leg = el('legendes', this.bas); this.st = el('soustitres', this.bas); this.carnetE = el('carnet', r); this.lectE = el('lecture', r); this.diagE = el('diag', r); this.lignes = []; this.legs = []; this.cle = ''; this.ck = ''; this.style(); surReglage(() => { this.cle = this.ck = null; this.style(); });
  }
  style() { document.documentElement.style.setProperty('--txt', R.texte); document.documentElement.style.setProperty('--txm', Math.min(1.35, R.texte)); this.r.classList.toggle('contraste', R.contraste > .5); }
  // la souris n'est pas encore à nous : le dire, sinon on croit que le jeu est bloqué
  souris(oui) { if (oui === this.sour) return; this.sour = oui; (this.sourE ||= el('souris', this.r)).textContent = 'Clique dans l’image pour regarder autour de toi'; this.sourE.classList.toggle('oui', oui); }
  montre(oui) { this.r.classList.toggle('cache', !oui); }
  // ── paroles et sons
  dit(qui, t, dur = 3) { if (!R.soustitres) return null; const e = el('l', this.st, 'p'); e.innerHTML = (qui ? '<b></b>' : '') + '<span></span>'; if (qui) e.firstChild.textContent = qui; e.lastChild.textContent = t; const o = { e, t: dur }; this.lignes.push(o); while (this.lignes.length > 3) this.ote(this.lignes, this.lignes[0]); return o; }
  // une seule réplique au premier plan : le texte apparaît lettre par lettre sans que la ligne bouge. o : { qui, t, n : lettres dites } ou null
  parole(o) { const E = this.parE ||= (() => { const e = el('parole', this.st, 'p'); e.innerHTML = '<b></b><span></span><i></i>'; return e; })(); if (!o || !R.soustitres) { E.classList.remove('oui'); this.pk = null; return; } if (this.pk !== o.t + o.qui) { this.pk = o.t + o.qui; E.children[0].textContent = o.qui || ''; E.children[0].style.display = o.qui ? '' : 'none'; E.classList.toggle('moi', !!o.moi); this.pn = -1; } if (this.pn !== o.n) { this.pn = o.n; E.children[1].textContent = o.t.slice(0, o.n); E.children[2].textContent = o.t.slice(o.n); } E.classList.add('oui'); }
  // indice sonore : « Trois coups, fenêtre de la cuisine », avec une flèche si on connaît sa direction
  legende(t, p, dur = 3.2) { if (!R.legendes) return; const d = this.legs.find(l => l.x === t); if (d) { d.t = dur; d.p = p; return; } const e = el('g', this.leg, 'p'); e.innerHTML = '<i></i><span></span><i></i>'; e.children[1].textContent = t; this.legs.push({ e, t: dur, p, x: t }); while (this.legs.length > 3) this.ote(this.legs, this.legs[0]); }
  ote(L, o) { const i = L.indexOf(o); if (i >= 0) L.splice(i, 1); o.e.remove(); }
  vide() { for (const L of [this.lignes, this.legs]) while (L.length) this.ote(L, L[0]); this.parole(null); this.choix(null); this.vise(null); this.info.className = 'info'; this.carnet(null); this.lit(null); }
  maj(dt, cam) {
    for (const L of [this.lignes, this.legs]) for (const o of [...L]) { o.t -= dt; if (o.t <= 0) this.ote(L, o); else if (o.p && cam) { const x = o.p.x - cam.position.x, z = o.p.z - cam.position.z, m = cam.matrixWorld.elements, a = Math.atan2(x * m[0] + z * m[2], -(x * m[8] + z * m[10])), d = Math.abs(a) < .45 ? '' : a < 0 ? 'g' : 'd', v = Math.abs(a) > 2.5 ? 'dos' : d; if (o.v !== v) { o.v = v; o.e.children[0].textContent = v === 'g' ? '◀' : v === 'dos' ? '▼' : ''; o.e.children[2].textContent = v === 'd' ? '▶' : v === 'dos' ? '▼' : ''; } } }
    if (this.ti > 0 && (this.ti -= dt) <= 0) this.info.classList.remove('oui');
  }
  // ── cible sous le regard
  vise(c, k = 0, pt = null) {
    this.viseur.classList.toggle('actif', !!c && !c.bas); this.cible.classList.toggle('bas', !!c?.bas); if (!c) { if (this.cle) { this.cible.innerHTML = ''; this.cle = ''; } this.prog.classList.remove('oui'); this.repere.classList.remove('oui'); return; } const L = c.actions().filter(a => !a.muet), cle = c.titre() + '|' + L.map(a => (a.avec || '') + a.t + a.l).join('|') + R.indications; if (cle !== this.cle) { this.cle = cle; this.cible.innerHTML = ''; el('t', this.cible).textContent = c.titre(); for (const a of L) { const e = el('a', this.cible); e.innerHTML = '<kbd></kbd><span></span>'; e.firstChild.textContent = (a.avec ? nomTouche(a.avec) + ' + ' : '') + nomTouche(a.t || 'agir'); e.lastChild.textContent = a.l + (a.maintien && !/^(Maintenir|Retenir)/.test(a.l) ? ' (maintenir)' : ''); } }
    this.prog.classList.toggle('oui', k > 0); if (k > 0) this.arc.style.strokeDashoffset = 1 - k; const v = pt && R.indications && !c.bas; this.repere.classList.toggle('oui', !!v); if (v) this.repere.style.transform = `translate(${pt.x}px,${pt.y}px)`;
  }
  // ── phrases que l'on peut dire : [{ l, fait }] ; touches 1 à 4
  choix(L) { const k = L?.map(c => c.l).join('|') || ''; this.C = L; if (k === this.ck) return; this.ck = k; this.choixE.innerHTML = ''; L?.forEach((c, i) => { const e = el('a', this.choixE); e.innerHTML = '<kbd></kbd><span></span>'; e.firstChild.textContent = i + 1; e.lastChild.textContent = c.l; }); }
  majChoix(ent) { if (!this.C) return; for (let i = 0; i < this.C.length; i++) if (ent.neuf.has('Digit' + (i + 1)) || ent.neuf.has('Numpad' + (i + 1))) { const c = this.C[i]; this.choix(null); c.fait(); return; } }
  annonce(t, dur = 4.5) { this.info.textContent = t; this.info.classList.add('oui'); this.ti = dur; }
  temps(s, etat = '▶') { const v = R.timecode; this.tcE.style.display = v ? '' : 'none'; if (!v) return; const p = n => String(Math.floor(n)).padStart(2, '0'), t = `${etat}  ${p(s / 3600)}:${p(s / 60 % 60)}:${p(s % 60)}`; if (t !== this.tcv) this.tcE.textContent = this.tcv = t; }
  // ── carnet : { titre, objectif, pages : [{ t, l : [textes] }] }
  carnet(o) { this.carnetE.classList.toggle('oui', !!o); this.carnetOuvert = !!o; if (!o) return; const c = this.carnetE; c.innerHTML = ''; const f = el('feuille', c); el('t', f).textContent = o.titre; el('obj', f).textContent = o.objectif; for (const p of o.pages) { if (!p.l.length) continue; el('s', f).textContent = p.t; const u = el('u', f, 'ul'); for (const x of p.l) { const li = el(x.fait ? 'fait' : '', u, 'li'); li.textContent = x.t || x; } } el('pied', f).textContent = `${nomTouche('carnet')} pour refermer`; }
  // ── papier tenu en main : toiles recto et verso
  lit(o) { this.lectE.classList.toggle('oui', !!o); this.lecture = o; if (!o) return; const L = this.lectE; L.innerHTML = ''; const f = el('papier' + (o.photo ? ' photo' : ''), L); f.append(o.recto); this.verso = false; if (o.texte) el('trans', L).textContent = o.texte; this.pied = el('pied', L); this.piedL(); }
  piedL() { this.pied.textContent = this.lecture.verso ? `${nomTouche('agir')} : retourner   ·   ${nomTouche('carnet')} ou clic droit : reposer` : `${nomTouche('agir')} ou clic droit : reposer`; }
  retourne() { const o = this.lecture; if (!o?.verso) return false; this.verso = !this.verso; const f = this.lectE.firstChild; f.classList.remove('tourne'); void f.offsetWidth; f.classList.add('tourne'); f.replaceChildren(this.verso ? o.verso : o.recto); const t = this.lectE.querySelector('.trans'); if (t) t.textContent = this.verso ? o.texteVerso || '' : o.texte || ''; if (this.verso) o.surVerso?.(); return true; }
  diag(t) { this.diagE.style.display = t ? '' : 'none'; if (t) this.diagE.textContent = t; }
}
