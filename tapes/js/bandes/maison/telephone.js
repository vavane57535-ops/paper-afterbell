// Le téléphone à fil et le répondeur du bureau. Un seul endroit décide de ce qui sort du combiné (privé) et du haut-parleur (tout le monde l'entend).
// La bande garde sa position : une réplique coupée repart à son début, jamais une autre.
import * as THREE from 'three';
import { LIEUX } from './plan.js';
const V = THREE.Vector3;
export class Telephone {
  constructor(F) { this.F = F; this.remet(); }
  // e.tel : { pos : réplique suivante de la bande, tours : bandes entendues jusqu'au bout par Noa, C : l'appel de Daniel a été enregistré, lu : Noa a entendu C, ouvert : le voyant clignote }
  remet() { const F = this.F; this.boucle?.stop(.02); this.boucle = null; this.sonne = false; this.vibre = false; this.combine = false; this.haut = false; this.hautLigne = false; this.annonce = this.repondu = false; this.ligne = null; this.lecture = null; this.dose = false; F.O?.reposeComb(); }
  get e() { return this.F.e.tel; } get nouveau() { return this.e.neuf && !this.lecture; }
  get p() { return this.F.O.p.tel; } get prep() { return this.F.O.p.rep; }
  get pres() { const J = this.F.joueur.p, p = this.p; return Math.abs(J.y - 0) < 1 && Math.hypot(J.x - p.x, J.z - p.z) < 2.3; }
  bande() { return ['B01', 'B02', 'B03', ...(this.e.C ? ['C10', 'C11'] : [])]; }
  // ── ce que l'on peut faire, selon l'état réel
  titre() { return this.sonne ? 'Le téléphone sonne' : this.combine ? 'Le combiné, en main' : this.hautLigne ? 'Daniel, sur haut-parleur' : 'Téléphone'; }
  actions() {
    const F = this.F, H = F.histoire; if (this.sonne) return [{ l: 'Décrocher', fait: () => this.decroche() }]; if (this.hautLigne) return [{ l: 'Couper le haut-parleur', fait: () => H.coupeHP() }]; if (this.combine) return [{ l: 'Raccrocher', fait: () => this.raccroche() }]; if (this.annonce) return [{ l: 'Décrocher', fait: () => this.decroche() }];
    if (this.lecture) return [{ l: 'Arrêter la bande', fait: () => this.arrete() }]; const L = []; if (F.e.faits.parti && !H.fini) L.push({ l: 'Appeler Daniel', fait: () => { if (H.touchePoste()) H.appelle(); } }); L.push({ t: 'objet', l: 'Écouter le message au combiné', fait: () => { if (H.touchePoste()) this.lit('combine', 'joueur'); } }); return L;
  }
  titreRep() { return this.lecture ? 'Répondeur : la bande tourne' : this.e.neuf ? 'Répondeur : un message' : 'Répondeur'; }
  actionsRep() {
    const H = this.F.histoire; if (this.sonne || this.annonce || this.hautLigne || this.ligne) return []; if (this.lecture) return [{ l: 'Arrêter la bande', fait: () => this.arrete() }]; if (this.combine) return [];
    return [H.peutSuite() ? { l: 'Lui faire écouter la suite', fait: () => H.lanceSuite() } : { l: this.e.pos > 0 ? 'Reprendre, dans la pièce' : 'Diffuser dans la pièce', fait: () => { if (H.touchePoste()) this.lit('hp', 'joueur'); } }, { t: 'objet', l: 'Écouter au combiné', fait: () => { if (H.touchePoste()) this.lit('combine', 'joueur'); } }, ...(this.e.pos > 0 ? [{ t: 'lampe', l: 'Rembobiner', fait: () => { this.e.pos = 0; this.F.son('rembobine', { p: this.prep, v: .5, portee: 9 }); this.F.bruit(this.prep, 3, 'le répondeur', 'rep'); } }] : [])];
  }
  prend() { if (this.combine) return; this.combine = true; this.F.O.prendComb(); this.F.son('tel_decroche', { p: this.p, v: .7 }); if (this.F.e.objets.bas === 'main') this.F.O.placeAssiette('bas', 'plan'); this.F.e.photoHaute = false; }
  decroche() { this.prend(); this.repondu = true; this.vibre = false; }
  raccroche(muet) { if (!this.combine) return; this.combine = false; this.F.O.reposeComb(); if (!muet) this.F.son('tel_raccroche', { p: this.p, v: .7 }); if (this.lecture?.mode === 'combine') this.arrete(); this.ligne = null; }
  // ── la bande
  arrete() { if (!this.lecture) return false; this.F.D.arrete('bande'); return true; }
  // qui : 'joueur' | 'simon' ; mode : 'combine' | 'hp'
  lit(mode, qui) {
    const F = this.F, T = this; if (this.lecture || this.ligne || this.sonne) return false; if (mode === 'combine') this.prend(); const L = { mode, qui, entendues: [], simon: [] }; if (qui === 'simon') this.e.pos = 0;
    const ok = F.D.lance('bande', function* () { yield* T.joue(L); }, { prio: 2, fin: fini => { T.lecture = null; T.boucle?.stop(.05); T.boucle = null; if (mode === 'hp') T.haut = false; if (fini) T.e.pos = 0; if (T.combine && mode === 'combine') T.raccroche(); F.evt('bande_fin', { ...L, fini }); } }); if (!ok) { if (mode === 'combine') this.raccroche(true); return false; } return true;
  }
  *joue(L) {
    const F = this.F, hp = L.mode === 'hp', p = hp ? this.prep : undefined, S = F.simon; this.lecture = L; this.haut = hp; F.son('rep_clic', { p: this.prep, v: hp ? .8 : .5 }); if (hp) F.bruit(this.prep, 5, 'le répondeur', 'rep'); yield .5; const B = this.bande();
    while (this.e.pos < B.length) {
      const id = B[this.e.pos], o = { p, tel: true, canal: hp ? 'hp' : 'combine', portee: 15 }; if (id === 'B01' || id === 'C10') { F.son('rep_bip', { p, v: .5, tel: !hp, portee: 14 }); yield .7; }
      const pres = hp && id === 'B03' && F.histoire.finitSaPhrase(L); if (pres) { const r = F.D.T.B03, k = r.t.indexOf('t’es'); o.tant = () => (F.D.ligne?.n ?? 0) < k; }
      const entS = hp && F.histoire.simonEcoute(this.prep); if (entS && !L.simon.length) F.histoire.simonSaVoix(id); const r = yield* F.D.dis(id, o); if (pres) { const g = yield* F.D.dis('G01', { p: S.tp, portee: 20 }); if (g.ouie > .3 || F.peur.vu) { F.e.faits.G01oui = true; F.indice('bande'); } r.fini = true; } if (!r.fini) return; // coupée : elle repartira à son début
      if (hp) { const h = F.histoire.simonEcoute(this.prep) && entS; if (h) { L.simon.push(id); F.histoire.simonEntendLigne(id, L); } else if (id !== 'B03') L.simon.length = 0; } if (r.ouie > .5 || pres) { L.entendues.push(id); F.evt('ligne', { id, mode: L.mode }); } this.e.pos++; if (id === 'B03' || id === 'C11') { yield .35; if (id === 'B03' && B.length > 3) yield .5; }
    }
    // le dernier bip, puis le déclic
    F.son('bip_fin', { p, v: .7, tel: !hp, portee: 15 }); if (hp && F.histoire.simonEcoute(this.prep)) L.bip = true; F.legende(hp ? 'Le répondeur bipe. Plus de message' : 'Un bip. Plus de message', hp ? this.prep : null, 3); yield 1.5; F.son('rep_coupe', { p, v: .6, portee: 12 }); if (!hp && L.entendues.length >= 3) yield* F.histoire.sousLeDeclic(); yield .5;
  }
  // ── une image : un combiné ne suit pas le joueur dans la maison
  maj(dt) {
    const F = this.F; if (this.combine && !this.pres) { F.annonce('Le fil est trop court. Le combiné est reposé.', 3); this.raccroche(); } if (this.lecture && !this.boucle) this.boucle = F.son('rembobine', { p: this.prep, v: .04, boucle: true, portee: 6 });
  }
}
