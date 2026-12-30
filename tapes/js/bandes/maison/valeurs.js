// Tous les réglages de la cassette 01, séparés des comportements. Distances en mètres, durées en secondes.
const NORMAL = {
  // Simon est blessé : il marche plus lentement que le joueur (2,1) et le poursuit moins vite que sa course (4)
  marche: 1.15, dedans: 1.15, presse: 1.45, passe: .8, poursuite: 2.55,
  // vue : un cône, une portée qui dépend de la lumière, et une jauge qui monte tant qu'il voit
  cone: 100, vueClair: 12, vueNoir: 4, vueLampe: 15, repereProche: 1.0, repereLoin: 2.2, oubli: 1.4,
  // portée des bruits du joueur
  bruit: { accroupi: 1.6, marche: 3.6, course: 7.5, claque: 11, porte: 4, verrou: 3, objet: 4.5, chute: 10, source: 9, disjoncteur: 14, vitre: 13, telephone: 4, voix: 5, hp: 15 },
  contact: .72, avertit: 1.7, chasseMax: 25, chasseRepos: 90, chasseEncore: 26, oubliMain: 75, relache: 25, entrePics: 60, sauf: 5,
  libre: 35, apresCle: 20, sonneries: 4, avantCoups: 6, silenceD: 12, choixF: 8, choixCapture: 4, forceFenetre: 9, retient: 4, grimpe: 14, balcon: 8,
  panne: [70, 130], presence: 100, moteur: [45, 110], moteurAppel: 20, signeMax: 24, arretBruit: [3, 5.5],
};
const HISTOIRE = {
  ...NORMAL, mode: 'histoire', marche: 1.0, dedans: .95, presse: 1.2, poursuite: 2.0, vueClair: 9, vueNoir: 2.8, repereProche: 1.8, repereLoin: 4.2, oubli: .8, contact: .6, avertit: 3.2, chasseMax: 16, chasseRepos: 140, chasseEncore: 45, oubliMain: 60, relache: 40, sauf: 8,
  bruit: { ...NORMAL.bruit, marche: 2.4, course: 5, claque: 9, chute: 8 }, sonneries: 5, avantCoups: 12, silenceD: 16, choixF: 15, choixCapture: 7, forceFenetre: 14, retient: 3, grimpe: 22, balcon: 14,
};
export const valeurs = mode => mode === 'histoire' ? HISTOIRE : NORMAL;
