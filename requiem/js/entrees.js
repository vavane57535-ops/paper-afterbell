// Clavier, souris et manette → les mêmes intentions.
import { reglages as R } from './reglages.js';
export const ACTIONS = { courir: 'ShiftLeft', accroupi: 'ControlLeft', souffle: 'Space', interagir: 'KeyE', frappe: 'Souris0', vise: 'Souris2', pouvoir1: 'KeyQ', recharge: 'KeyR', fusee: 'KeyG', soigner: 'KeyH', lampe: 'KeyF', parler: 'KeyV', carte: 'Tab', micro: 'KeyM', indice: 'KeyT', carnet: 'KeyJ' }, AUTRES = { KeyC: 'accroupi', ShiftRight: 'courir', ControlRight: 'accroupi' };
let noms = {}; navigator.keyboard?.getLayoutMap?.().then(m => { noms = Object.fromEntries(m); }).catch(() => { });
export const touche = a => { const c = ACTIONS[a] || a; return { Souris0: 'Clic gauche', Souris2: 'Clic droit', Space: 'Espace', ShiftLeft: 'Maj', ControlLeft: 'Ctrl', Tab: 'Tab' }[c] || (noms[c] || (/^fr/i.test(navigator.language) ? { KeyQ: 'a', KeyA: 'q', KeyW: 'z', KeyZ: 'w', KeyM: ',' }[c] : '') || c.replace('Key', '')).toUpperCase(); };
export class Entrees {
  constructor(zone) {
    Object.assign(this, { zone, mx: 0, my: 0, lx: 0, ly: 0, tenu: {}, neuf: {}, lache: {}, actif: false, k: new Set(), verrou: false, surMenu: null, libre: false }); const inv = Object.fromEntries(Object.entries(ACTIONS).map(([a, c]) => [c, a]));
    addEventListener('keydown', e => { if (e.target.matches?.('input,textarea,select')) return; if (e.code === 'Tab' || e.code === 'Space' && this.actif || e.ctrlKey && this.actif && /Key[WASDRFECGHQ]/.test(e.code)) e.preventDefault(); if (e.repeat) return; this.k.add(e.code); if (e.code === 'Escape' && !this.verrou) this.surMenu?.(); const a = inv[e.code] || AUTRES[e.code]; if (a) this.presse(a); if (this.actif) this.surTouche?.(e.code); }); addEventListener('keyup', e => { this.k.delete(e.code); const a = inv[e.code] || AUTRES[e.code]; if (a) this.releve(a); }); addEventListener('blur', () => { this.k.clear(); for (const a in this.tenu) this.releve(a); });
    zone.addEventListener('contextmenu', e => e.preventDefault()); zone.addEventListener('mousedown', e => { if (!this.actif) return; if (!this.verrou && !this.libre) { this.capture(); return; } const a = inv['Souris' + e.button]; if (a) this.presse(a); }); addEventListener('mouseup', e => { const a = inv['Souris' + e.button]; if (a) this.releve(a); });
    // certains pilotes envoient de temps en temps un bond énorme : on le jette
    document.addEventListener('mousemove', e => { if (!this.verrou || !this.actif) return; if (Math.abs(e.movementX) > 400 || Math.abs(e.movementY) > 400) return; this.lx += e.movementX * .0022; this.ly += e.movementY * .0022; }); document.addEventListener('pointerlockchange', () => { const v = document.pointerLockElement === zone; if (this.verrou && !v && this.actif && !this.libre) this.surMenu?.(); this.verrou = v; });
  }
  capture() { const z = this.zone; try { const p = z.requestPointerLock({ unadjustedMovement: true }); p?.catch?.(() => { try { z.requestPointerLock()?.catch?.(() => { }); } catch { } }); } catch { try { z.requestPointerLock(); } catch { } } }
  code(a) { return ACTIONS[a]; }
  relache() { if (document.pointerLockElement) document.exitPointerLock(); }
  presse(a) { if (!this.tenu[a]) { this.tenu[a] = performance.now(); this.neuf[a] = true; } } releve(a) { if (this.tenu[a]) { delete this.tenu[a]; this.lache[a] = true; } }
  active(oui) { this.actif = oui; if (oui && !this.libre) this.capture(); if (!oui) { this.relache(); this.mx = this.my = this.lx = this.ly = 0; this.neuf = {}; for (const a in this.tenu) this.releve(a); } }
  lit(dt) {
    const k = this.k; let x = 0, y = 0; if (this.actif) { if (k.has('KeyW') || k.has('ArrowUp')) y++; if (k.has('KeyS') || k.has('ArrowDown')) y--; if (k.has('KeyD') || k.has('ArrowRight')) x++; if (k.has('KeyA') || k.has('ArrowLeft')) x--; const g = [...(navigator.getGamepads?.() || [])].find(Boolean); if (g) this.pad(g, dt, v => { x = v[0]; y = v[1]; }); } const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } this.mx = x; this.my = y;
  }
  pad(g, dt, m) { const z = v => Math.abs(v) < .16 ? 0 : (v - Math.sign(v) * .16) / .84, x = z(g.axes[0]), y = -z(g.axes[1]); if (x || y) m([x, y]); const lx = z(g.axes[2] || 0), ly = z(g.axes[3] || 0); this.lx += lx * Math.abs(lx) * dt * 3.4; this.ly += ly * Math.abs(ly) * dt * 2.4; const B = ['interagir', 'accroupi', 'recharge', 'pouvoir1', 'soigner', 'fusee', 'vise', 'frappe', 'carte', null, 'courir', 'souffle', 'lampe', 'micro', 'indice', 'parler']; this.pb ??= []; g.buttons.forEach((b, i) => { const p = b.pressed, a = B[i]; if (p !== !!this.pb[i]) { this.pb[i] = p; if (i === 9 && p) this.surMenu?.(); else if (a) p ? this.presse(a) : this.releve(a); } }); }
  regarde() { const r = [this.lx, this.ly]; this.lx = this.ly = 0; return r; }
  finImage() { this.neuf = {}; this.lache = {}; }
}
