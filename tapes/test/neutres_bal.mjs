// Le joueur seul : une histoire qui ne raconte rien et des ennemis absents, pour essayer les gestes et le décor sans que personne ne vienne.
// S'emploie avec le banc : banc({ q, init: neutres }). index.js prend une classe de window.NEUTRES à la place du vrai morceau.
export const neutres = () => {
  class Neutre { constructor(F) { this.F = F; } monte() { } regle() { } applique() { } prend() { } maj() { } libere() { } }
  const ORDRE = ['fenetre', 'couloir', 'bal', 'princesse', 'manche1', 'usayuko', 'viande', 'chaine', 'plan', 'collier', 'fuite', 'duel'];
  const BUT = { fenetre: 'fenetre', couloir: 'gym', bal: 'photo', princesse: '', manche1: 'cours', usayuko: 'usayuko', viande: 'viande', chaine: 'secours', plan: 'scalpel', collier: 'collier', fuite: 'cle', duel: 'sors' };
  const INF = [16, -12.4, Math.PI / 2], OU = { fenetre: [16.6, -8.2, Math.PI + .35], couloir: INF, bal: [1.6, -34.2, 0], princesse: [1.6, -34.2, 0], manche1: [1.6, -30.4, Math.PI], usayuko: INF, viande: INF, chaine: INF, plan: INF, collier: [-8.6, -45.2, -Math.PI / 2], fuite: [.2, -38.9, Math.PI / 2], duel: [1.6, -35, 0] };
  window.NEUTRES = {
    alice: class extends Neutre {
      constructor(F) { super(F); const V = F.cam.position.constructor; this.p = new V(-3.4, 0, -38.9); Object.assign(this, { ry: 0, etat: 'ABSENTE', piece: 'gym', palier: 0, enChasse: false, reste: 0 }); }
      vue() { return false; } entend() { } flash() { } scene(nom) { this.nomScene = nom; } place(x, z, ry = 0) { this.p.set(x, 0, z); this.ry = ry; this.piece = this.F.espace.piece(x, z, 0); } regarde() { } bras() { } surgit() { return false; } colere() { } planche() { } retient(r) { this.reste = r; } vraie() { }
      *va(L, vitesse = 1.7) { for (const q of L) { const x = q.x ?? q[0], z = q.z ?? q[1]; yield Math.hypot(x - this.p.x, z - this.p.z) / vitesse; this.place(x, z, this.ry); } return true; }
      *pose(nom, duree = 1) { yield duree; } *griffe(p, elan = .45) { yield elan; return false; }
    },
    manches: class extends Neutre { constructor(F) { super(F); Object.assign(this, { n: 0, phase: '', reste: 0, nombre: 0 }); } actif() { } compte() { } annonce() { } ecourte() { } regarde() { } applique(e) { this.n = e.manches.n; } },
    pics: class extends Neutre { mur() { } sol() { } },
    morts: class extends Neutre { piece() { } joue(quoi, o = {}) { const F = this.F; F.noir = 1; F.fils.lance((function* () { yield .5; F.dit('mort', { quoi, cause: o.cause || '' }); })(), 'mort'); } },
    histoire: class extends Neutre {
      constructor(F) { super(F); this.objectif = ''; } get etape() { return this.F.e.etape; }
      va(nom) { if (!ORDRE.includes(nom)) return false; this.F.dit('etape', { nom }); this.montre(); return true; }
      montre() { const F = this.F, nuit = ORDRE.indexOf(F.e.etape) >= 3; this.objectif = BUT[F.e.etape]; F.hud.objectif(F.TEXTES.OBJECTIFS[this.objectif] || ''); F.nuit = nuit ? 1 : 0; F.D.fete(nuit ? 0 : 1); }
      reprise() { const [x, z, l] = OU[this.F.e.etape]; return { x, z, l, compte: 8 }; } applique() { this.montre(); }
      maj() { const F = this.F, k = F.e.etape; if (F.mourant) return; if (k === 'fenetre' && F.zone !== 'infirmerie') this.va('couloir'); else if (k === 'couloir' && F.zone === 'gym') this.va('bal'); }
    },
  };
};
