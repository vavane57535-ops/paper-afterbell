// Tous les réglages de la cassette 02, séparés des comportements. Distances en mètres, durées en secondes.
const NORMAL = {
  mode: 'normal', vies: 2, guerit: 70, repit: 20, sauf: 8,
  // portée des bruits de Bleuette
  bruit: { accroupi: 1.1, marche: 3.2, course: 7.5, porte: 3.5, claque: 11, poignee: 4, cle: 17, flash: 7, casier: 3.5 },
  // le chef d'orchestre : la valse joue, ralentit (1,36 s : on est prévenu), se tait, puis le bras revient sur le disque (2,48 s)
  musique: { joue: [22, 34], coupe: [7, 11], premier: 15 },
  flash: { recharge: 12, aveugle: 3, portee: 11, angle: 38 },
  cle: { tour: 2.4 }, penche: 6, cache: 25, vide: 15, pilier: 20,
  alice: { portee: 24, cone: 62, reperePres: .34, repereLoin: .80, grace: .45, glisse: 3.35, absence: [12, 20] },
};
const HISTOIRE = {
  ...NORMAL, mode: 'histoire', vies: 3, guerit: 45, repit: 30, sauf: 11, penche: 4.5,
  bruit: { ...NORMAL.bruit, marche: 2.2, course: 5.5, cle: 12, flash: 4 }, musique: { joue: [26, 38], coupe: [6, 8.5], premier: 20 }, flash: { ...NORMAL.flash, recharge: 9, aveugle: 4 }, cle: { tour: 1.8 }, pilier: 12,
  alice: { portee: 18, cone: 55, reperePres: .55, repereLoin: 1.2, glisse: 2.95, absence: [24, 36] },
};
export const valeurs = mode => mode === 'histoire' ? HISTOIRE : NORMAL;
