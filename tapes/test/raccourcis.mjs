// Raccourcis du robot, installés dans la page après robot.mjs : partir, décrocher, parler à Simon, faire signe…
export const outils = () => {
  const r = window.r = rob; window.C ??= []; window.ok = (v, t) => { C.push([!!v, t]); return !!v; };
  window.dit = id => J.some(l => new RegExp('  ' + id + ' ').test(l)); window.nb = re => J.filter(l => re.test(l)).length; window.f = () => F.e.faits;
  Object.assign(window, {
    depart(aide) { r.attends(4); if (aide) { r.agit(/La porte de derrière/, /Maintenir/); r.repond(/serrure/, 12); r.repond(/manque/, 12); r.repond(/blessé/, 60); } return r.attends(220, () => f().parti); },
    bureau: () => r.va(4.3, -6.5),
    combine() { bureau(); return r.agit(/Répondeur/, /combiné/) && r.attends(60, () => f().bandeFinie); },
    decroche() { r.attends(90, () => F.tel.sonne); bureau(); r.agit(/téléphone sonne/); return r.attends(70, () => f().C && !F.tel.ligne); },
    // va vers la vitre où il frappe, puis pose les questions, dans l'ordre donné
    parle(L = [/prénom/, /Alice/, /plus venir/]) { L = [...L]; r.attends(300, () => { if (f().D) return true; const i = r.choix.length ? L.findIndex(l => r.choix.some(c => l.test(c))) : -1; if (i >= 0) r.dis(L.splice(i, 1)[0]); return false; }); return !!f().D; },
    jusqueD(o = {}) { depart(true); if (!o.sansBande) combine(); r.attends(60, () => f().cle); if (o.sansTel) r.attends(120, () => f().C === 'repondeur' && !F.tel.annonce); else decroche(); r.attends(120, () => f().coups); return parle(o.L); },
    // mène l'appel jusqu'au choix voulu
    appelle(choix) { bureau(); if (!r.agit(/^Téléphone$/, /Appeler/)) return false; return r.repond(choix, 90); },
    verrous(L = ['derriere', 'entree', 'rouge', 'balcon']) { for (const n of L) { const d = F.M.portes[n], c = [...F.inter.L].find(c => c.obj === d.g); if (d.cible > .2) r.agitC(c, /Fermer|Pousser/); if (d.bloquee) continue; const v = r.cibles(/Le verrou, ouvert/).sort((a, b) => F.inter.point(a).distanceTo(d.milieu()) - F.inter.point(b).distanceTo(d.milieu()))[0]; if (v) r.agitC(v, /Lever|Tourner/); } return L.filter(n => F.M.portes[n].bloquee); },
    // attend Daniel devant la maison, en retenant les fenêtres que l'on force
    attendDaniel(t = 420) { return r.attends(t, () => { const n = F.histoire.force?.n; if (n && !r.occ) { r.occ = true; r.agit(new RegExp('^' + F.histoire.nomVitre(n).replace(/^(la|une) /, '').replace(/^./, c => c.toUpperCase())), /Retenir/, { tient: 17 }); r.occ = false; } return F.daniel.etat === 'devant'; }); },
    signe() { for (const p of [/Fenêtre du salon/, /Fenêtre de la cuisine/]) for (const c of r.cibles(p)) { if (f().signe) return true; if (r.agitC(c, /Faire signe/)) { r.attends(3); if (f().signe) return true; } } return !!f().signe; },
    termine: (t = 200) => r.attends(t, () => r.fini), photo() { r.agit(/photo : Daniel/, /Prendre/); r.attends(.5); return F.e.photo === 'joueur'; }, leve(oui = true) { if (!!F.e.photoHaute !== oui && !F.D.ligne?.x) { r.tape('objet'); if (!!F.e.photoHaute !== oui) r.clic(0); } return F.e.photoHaute === oui; }, face() { const S = F.simon; r.tourne(S.tp); },
  });
};
