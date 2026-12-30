// Clavier et souris. « tenu(action) » pour un maintien, « presse(action) » une seule fois par appui.
import { reglages as R } from './reglages.js';
export class Entrees {
  constructor(toile) {
    this.toile = toile; this.bas = new Set(); this.neuf = new Set(); this.dx = this.dy = 0; this.clic = [false, false, false]; this.clicNeuf = [false, false, false]; this.libre = true; this.sx = this.sy = 0;
    addEventListener('keydown', e => { if (e.target?.matches?.('input,select')) return; if (['Tab', 'Space', 'ArrowUp', 'ArrowDown'].includes(e.code) || e.ctrlKey && ['KeyW', 'KeyS', 'KeyD', 'KeyA', 'KeyE', 'KeyF'].includes(e.code)) e.preventDefault(); if (this.surTouche?.(e)) return; if (!e.repeat) { this.bas.add(e.code); this.neuf.add(e.code); } });
    addEventListener('keyup', e => this.bas.delete(e.code)); addEventListener('blur', () => { this.bas.clear(); this.clic = [false, false, false]; if (this.veut) this.surPerte?.(); });
    addEventListener('mousemove', e => { this.sx = e.clientX / innerWidth * 2 - 1; this.sy = e.clientY / innerHeight * 2 - 1; if (this.verrou) { if (Math.abs(e.movementX) < 400 && Math.abs(e.movementY) < 400) { this.dx += e.movementX; this.dy += e.movementY; } } });
    addEventListener('mousedown', e => { if (e.target !== toile) return; if (this.veut && !this.verrou && !this.sansVerrou) { this.prend(); return; } this.clic[e.button] = this.clicNeuf[e.button] = true; }); addEventListener('mouseup', e => this.clic[e.button] = false); addEventListener('contextmenu', e => e.preventDefault());
    document.addEventListener('pointerlockchange', () => { const v = this.verrou; this.verrou = document.pointerLockElement === toile; if (this.verrou && !this.veut) { document.exitPointerLock(); return; } /* accordée après coup, alors qu'on l'a déjà rendue */ if (v && !this.verrou && this.veut) this.surPerte?.(); });
  }
  prend() { this.veut = true; if (!this.verrou && !this.sansVerrou) { const p = this.toile.requestPointerLock?.(); p?.catch?.(() => {}); } }
  rend() { this.veut = false; if (document.pointerLockElement) document.exitPointerLock(); }
  tenu(a) { const t = R.touches; return this.bas.has(t[a]) || (a === 'accroupi' && this.bas.has(t.accroupi2)); }
  presse(a) { const t = R.touches; return this.neuf.has(t[a]) || (a === 'accroupi' && this.neuf.has(t.accroupi2)); }
  mange(a) { this.neuf.delete(R.touches[a]); if (a === 'accroupi') this.neuf.delete(R.touches.accroupi2); }
  axe() { return [(this.tenu('droite') ? 1 : 0) - (this.tenu('gauche') ? 1 : 0), (this.tenu('avant') ? 1 : 0) - (this.tenu('arriere') ? 1 : 0)]; }
  fin() { this.neuf.clear(); this.dx = this.dy = 0; this.clicNeuf = [false, false, false]; }
}
