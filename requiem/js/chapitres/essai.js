// Bac à sable pour les tests du moteur.
export const essai = {
  id: 'essai', titre: 'Essai', date: 'Quelque part', sous: 'Bac à sable', lieu: 'essai', depart: [-6.5, 0, 0, 1.5708], roles: ['simon', 'lysia'], renforts: ['usayuko', 'ashura', 'silva', 'daniel', 'lun', 'alice'],
  monte(S) { }, ias: { ombre: { vit: [1, 2, 3.6], degats: 14 } },
  cines: { intro: async (C, S) => { const d = { p: [-6.5, 0, 0], r: 1.57 }; await C.acteur('simon', { p: d.p, r: d.r, humeur: 'peur' }); C.gros('simon', { cote: .5, d: 1.2, t: 4 }); await C.dit('simon', "T'as entendu ?", 2); } },
  etapes: [
    { id: 'a', nom: 'Début', cine: 'intro', debut(S) { S.objectif('Avance dans le couloir'); S.allies(['simon', 'lysia']); S.cree('o1', { modele: 'simon', nom: 'Ombre', controle: 1, type: 'ombre', p: [3, 0, 0], ry: -1.57, pv: 60 }); }, maj(S) { if (S.v['mort.o1']) S.suite(); } },
    { id: 'b', nom: 'Fin', debut(S) { S.objectif('Bravo'); S.apres(3, () => S.suite()); } }
  ]
};
