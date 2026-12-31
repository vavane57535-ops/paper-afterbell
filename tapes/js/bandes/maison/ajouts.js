// Ajouts de la maison pour la nuit du tueur : une seule façade, le travail est dans ajouts/*.js. Seulement le visible et ses états ; l'histoire, les gestes et les sons sont ailleurs.
import * as THREE from 'three';
import { Rideaux } from './ajouts/rideaux.js';
import { Casse } from './ajouts/casse.js';
import { Chaines } from './ajouts/chaines.js';
import { Grenier, MUR } from './ajouts/grenier.js';
import { Tenus } from './ajouts/tenus.js';
import { Vieille } from './ajouts/vieille.js';
import { Tele } from './ajouts/tele.js';
import { Meubles } from './ajouts/meubles.js';
import { Trous } from './ajouts/trou.js';
export const PORTES = ['cagibi-bains', 'bains-infirmerie', 'palier-bains', 'entree', 'derriere', 'rouge', 'balcon'], CHAINEES = ['entree', 'rouge', 'derriere', 'balcon'], RIDEAUX = ['f-salon', 'f-salon2', 'f-salon3'];
export const SORTIE = [[0, -9.2, 14.2, 1.30, 1], [.5, -9.2, 14.2, 1.30, 1], [2.2, -5.4, 15.3, 1.22, 1], [3.6, -2.3, 17.6, .62, 1], [4.7, -1.1, 21.2, .14, 1], [5.8, -.9, 26.2, 0, 1], [7.4, -.9, 40, 0, 1]];

export class Ajouts {
  constructor(F) {
    this.F = F; this.g = new THREE.Group(); F.scene.add(this.g);
    this.K = new Casse(F, this.g); this.R = new Rideaux(F, this.g); this.rideaux = this.R.t;
    this.C = new Chaines(F, this.g); this.chaines = this.C.t; this.Gr = new Grenier(F); this.murP = MUR; const T = this.T = new Tenus(F, this.g); this.pp = T.pp; this.cl = T.cl; this.tiroirCles = T.tiroirCles;
    this.vieille = new Vieille(F, this.g, SORTIE); this.Te = new Tele(F); this.Me = new Meubles(F); this.Me.prepare(); this.Tr = F.trous = new Trous(F);
  }
  async charge() { await this.Te.charge(); return this; }
  rideau(n, ferme, vitesse = 1.2) { this.R.va(n, ferme, vitesse); }
  silhouette(n, k) { this.R.sil(n, k); }
  chaine(n, etat) { this.C.met(n, etat, true); }
  maillon(n, i) { this.C.maillon(n, i); }
  tend(n, k) { this.C.tend(n, k); }
  entaille(n, i) { this.K.entaille(n, i); }
  brise(n, o) { this.K.brise(n, o); }
  repare(n) { this.K.repare(n); }
  meuble(id, i, o) { this.Me.met(id, i, o); }
  lit(k, o) { this.Gr.lit(k, o?.anime ?? true); }
  mur(k) { this.Gr.mur(k); }
  pince(ou) { this.T.pince(ou); }
  coupe(k) { this.T.coupe(k); }
  cles(ou) { this.T.cles(ou); }
  tele(nom) { this.Te.montre(nom); }
  etatNeuf() { return { rideaux: Object.fromEntries(RIDEAUX.map(n => [n, 0])), chaines: Object.fromEntries(CHAINEES.map(n => [n, null])), entailles: {}, cassees: [], meubles: {}, trous: [], lit: false, mur: false, pince: 'sol', cles: 'tiroir', bache: 0, pare: 0 }; }
  applique(e = {}) { e = { ...this.etatNeuf(), ...e }; for (const n of RIDEAUX) this.R.met(n, e.rideaux[n]); for (const n of CHAINEES) this.C.met(n, e.chaines[n]); for (const n of PORTES) e.cassees.includes(n) ? this.K.brise(n, { anime: false }) : this.K.entaille(n, e.entailles[n] || 0); this.Gr.lit(e.lit, false); this.Gr.mur(e.mur); this.pince(e.pince); this.cles(e.cles); this.vieille.neuf(); this.vieille.bache(e.bache); this.vieille.pare(e.pare); this.Me.applique(e.meubles); this.Tr.remet(e.trous); }
  maj(dt) { this.R.maj(dt); this.K.maj(dt); this.C.maj(dt); this.Gr.maj(dt); this.T.maj(dt); this.vieille.maj(dt); this.Te.maj(dt); this.Me.maj(dt); this.Tr.maj(dt); }
}
