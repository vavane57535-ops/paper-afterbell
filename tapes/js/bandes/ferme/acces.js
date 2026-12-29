// Portes, verrous, vitres et interrupteurs : ce que le joueur peut en faire, et le bruit que cela produit.
import * as THREE from 'three';
import { reglages as R } from '../../noyau/reglages.js';
const V = THREE.Vector3;

export function installeAcces(F) {
  const { M, L, inter } = F;
  for (const n in M.portes) {
    const p = M.portes[n], ici = () => p.milieu().setY(1.1);
    inter.ajoute({ obj: p.g, c: [p.l * .58, 1.06, 0], h: [p.l * .40, .34, .05], b: p.b, portee: 1.7, titre: () => p.titre, actions: () => {
      if (F.e.mains === 'chaise') { const libre = !p.ouverte && !p.calee && p.verrou !== 'mis' && p.verrou !== 'vide', dedans = p.cote(F.joueur.p) > 0, ouvre = { l: 'Ouvrir du coude', fait: () => F.ouvrePorte(n, 'joueur') }; return !p.ouverte && !p.calee && dedans ? [...(libre ? [{ ...ouvre, avec: 'courir' }] : []), { l: 'Caler la chaise sous la poignée', fait: () => { F.e.mains = null; F.O.cale(n, 'joueur'); } }] : libre ? [ouvre] : [{ l: 'Poser la chaise', fait: () => F.O.lacheChaise() }]; }
      if (p.ouverte) return [{ l: 'Claquer', avec: 'courir', fait: () => F.fermePorte(n, true) }, { l: 'Fermer doucement', fait: () => F.fermePorte(n, false) }];
      if (p.calee) return [{ l: p.cote(F.joueur.p) > 0 ? 'La chaise bloque la poignée' : 'Pousser', fait: () => { p.remue(); F.son('poignee_bloque', { p: ici(), v: .7 }); F.annonce('Calée. Ça ne bouge pas.'); } }];
      if (p.verrou === 'mis' || p.verrou === 'vide') return p.cote(F.joueur.p) > 0 ? [{ l: 'Vérifier en tirant doucement', fait: () => F.verifie(n) }] : [{ l: 'Tirer la poignée', fait: () => F.verifie(n) }];
      return [{ l: 'Ouvrir', fait: () => F.ouvrePorte(n, 'joueur') }];
    } });
    if (p.pv) inter.ajoute({ obj: p.pv, c: [0, 0, -.02], h: [.10, .06, .05], b: p.b, portee: 1.6, recule: -.10, titre: () => 'le verrou', actif: () => !p.ouverte && p.cote(F.joueur.p) > 0, actions: () => { const fermer = p.verrou === 'libre', simple = R.gesteSimple; const fait = () => F.verrou(n, fermer, 'joueur'); return [{ l: fermer ? 'Soulever et tourner le verrou' : 'Tirer le verrou', maintien: simple ? 0 : fermer ? 1.0 : .5, debut: () => fermer && F.son('verrou_leve', { p: ici(), v: .7 }), pendant: k => fermer && F.leve(n, k), lache: () => F.leve(n, 0), fait: () => { F.leve(n, 0); fait(); } }]; } });
  }
  for (const n in L) { const l = L[n], fait = () => F.lampe(n), a = () => [{ l: l.actif ? 'Éteindre' : 'Allumer', fait }]; if (l.bouton) inter.ajoute({ obj: l.bouton, c: [0, 0, .01], h: [.05, .05, .02], portee: 1.7, titre: () => 'interrupteur : ' + l.titre, actions: a }); else { const [x, y, z] = l.sol || l.pose; inter.ajoute({ obj: l.g, c: [x, l.sol ? 1.0 : y + .2, z], h: l.sol ? [.16, .60, .16] : [.13, .20, .13], b: [...F.espace.boites].filter(b => ['table_nuit'].includes(b.nom) || b === F.O.bb), portee: 1.8, titre: () => l.titre, actions: a }); } }
  // vitres : montrer la photo, parler, essuyer la buée
  for (const n in M.fenetres) { const w = M.fenetres[n]; inter.ajoute({ obj: w.g, c: [0, 0, 0], h: [w.l / 2, (w.y1 - w.y0) / 2, .04], b: w.b, portee: 2.3, recule: .25, titre: () => w.titre, actif: () => F.vitreActive(n), actions: () => F.surVitre(n) }); }
}
export const gestes = {
  ouvrePorte(n, qui) { const p = this.M.portes[n]; if (p.bloquee) return false; p.ouvre(qui === 'joueur' ? 2.2 : 1.7); p.remue(); this.son('porte_ouvre', { p: p.milieu().setY(1.1), v: .7 }); if (qui === 'joueur') { this.bruit(p.milieu(), this.V.bruit.porte, p.titre); this.evt('porte_ouverte', n); } return true; },
  fermePorte(n, fort, qui = 'joueur') { const p = this.M.portes[n]; p.ferme(fort ? 8 : 1.7); p.fort = fort; p.qui = qui; },
  porteFermee(n) { const p = this.M.portes[n], c = p.milieu().setY(1.1); this.son(p.fort ? 'porte_claque' : 'porte_ferme', { p: c, v: p.fort ? 1 : .55 }); if (p.qui === 'joueur') this.bruit(c, p.fort ? this.V.bruit.claque : 1.6, p.titre); p.fort = false; this.evt('porte_fermee', n); },
  leve(n, k) { const p = this.M.portes[n]; p.g.position.y = Math.min(.018, k * .05); if (p.barre) { p.main = k > 0; if (k > .35) p.barre.position.x = Math.min(1, (k - .35) / .6) * .045; } p.g.updateMatrixWorld(true); },
  // ferme ou ouvre un verrou ; le premier à y toucher est retenu pour la suite de la saison
  verrou(n, mis, qui, vide = false) { const p = this.M.portes[n], c = p.milieu().setY(1.3); p.main = false; p.verrou = mis ? vide ? 'vide' : 'mis' : 'libre'; this.son(mis ? vide ? 'verrou_vide' : 'verrou_clac' : 'verrou_ouvre', { p: c, v: .8 }); if (qui === 'joueur') { this.bruit(c, this.V.bruit.verrou, 'le verrou'); if (n === 'service' && !this.e.faits.verrouPremier) this.e.faits.verrouPremier = 'joueur'; } this.evt('verrou', { n, mis, qui }); },
  // tirer doucement : un verrou bien mis résiste, un verrou « dans le vide » cède
  verifie(n) { const p = this.M.portes[n], c = p.milieu().setY(1.1); p.remue(.5); if (p.verrou === 'mis') { this.son('poignee_resiste', { p: c, v: .8 }); this.annonce('La poignée résiste. C’est bien fermé.'); this.evt('verifie', { n, bon: true }); } else { p.verrou = 'libre'; p.ouvre(.6, .10); this.fils.lance((function* () { yield .7; if (p.cible === .10) p.ferme(.4); })(), 'tire_' + n); this.son('verrou_vide', { p: c, v: .8 }); this.son('porte_grince', { p: c, v: .5 }); this.annonce('La porte cède. Le verrou avait tourné dans le vide.'); this.evt('verifie', { n, bon: false }); } this.bruit(c, 2, 'la poignée'); },
  lampe(n, oui) { const l = this.L[n]; l.actif = oui ?? !l.actif; this.e.lampes[n] = l.actif; const p = l.bouton ? l.bouton.position : new V(...l.p); this.son('interrupteur', { p, v: .6 }); this.bruit(p, 1.2, 'un interrupteur'); this.evt('lampe_mur', { n, oui: l.actif }); },
};
