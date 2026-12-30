// Le téléphone à fil de l'établi : il sonne, on décroche, on parle, on raccroche. Le répondeur ne sert qu'à la toute fin (et à une fin cachée).
export class Telephone {
  constructor(F) { this.F = F; this.remet(); }
  remet() { const F = this.F; this.sonne = this.vibre = this.combine = this.repondu = this.mort = this.lecture = false; this.tS = 0; this.h?.stop(.05); this.h = null; F.O?.reposeComb(); }
  get p() { return this.F.O.p.tel; } get prep() { return this.F.O.p.rep; }
  get pres() { const J = this.F.joueur.p, p = this.p; return Math.abs(J.y) < 1 && Math.hypot(J.x - p.x, J.z - p.z) < 2.3; }
  titre() { return this.sonne ? 'Le téléphone sonne' : this.combine ? 'Le combiné' : 'Téléphone'; }
  actions() {
    const F = this.F; if (this.sonne) return [{ l: 'Décrocher', fait: () => this.decroche() }]; if (this.combine) return F.histoire.peutRaccrocher() ? [{ l: 'Raccrocher', fait: () => this.raccroche() }] : [];
    if (F.histoire.etape === 'face' && !F.histoire.f.vuFace) return []; return [{ l: 'Décrocher', fait: () => { F.son('tel_decroche', { p: this.p, v: .5 }); F.fils.lance((function* () { yield .5; F.son('tel_raccroche', { p: F.O.p.tel, v: .5 }); })(), 'tonalite'); F.annonce(this.mort ? 'Plus rien. La ligne est coupée.' : 'La tonalité. Daniel est sur la route, on ne peut pas le joindre.', 3.5); } }];
  }
  titreRep() { return this.F.e.rep === 'debranche' ? 'Répondeur, débranché' : 'Répondeur'; }
  actionsRep() { const F = this.F, e = F.e; if (this.sonne || this.combine) return []; return [{ l: e.rep === 'debranche' ? 'Rebrancher' : 'Débrancher', maintien: .5, fait: () => { e.rep = e.rep === 'debranche' ? 'branche' : 'debranche'; F.son('interrupteur', { p: this.prep, v: .7 }); F.evt('repondeur', e.rep); } }]; }
  // il sonne jusqu'à ce qu'on réponde
  appelle() { if (this.sonne) return; this.sonne = true; this.repondu = false; this.tS = 0; }
  prend() { if (this.combine) return; this.combine = true; this.F.O.prendComb(); this.F.son('tel_decroche', { p: this.p, v: .8 }); }
  decroche() { this.sonne = this.vibre = false; this.h?.stop(.03); this.h = null; this.prend(); this.repondu = true; }
  raccroche(muet) { if (!this.combine) return; this.combine = false; this.F.O.reposeComb(); if (!muet) this.F.son('tel_raccroche', { p: this.p, v: .8 }); this.F.evt('raccroche'); }
  maj(dt) {
    const F = this.F; if (this.sonne) { this.tS -= dt; this.vibre = this.tS > 1.6; if (this.tS <= 0) { this.tS = 3.4; this.h = F.son('tel_sonne', { p: this.p, v: 1.5, portee: 60, clef: true }); F.legende('Le téléphone sonne', this.p, 3); } }
    if (this.combine && !this.pres && !F.vue) { this.raccroche(); F.evt('lache_combine'); }
  }
}
