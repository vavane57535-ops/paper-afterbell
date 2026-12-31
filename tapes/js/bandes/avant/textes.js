// Tous les textes de l'introduction. Une réplique : douze mots au plus. Un objectif : le plus court possible, un seul à la fois.
// v : gabarit de voix (babil.js) · q : nom affiché · canal : direct, moi, hp (sort de la radio)
export const CARTONS = [['Yiero a gagné.'], ['Il n’a fallu qu’une nuit.'], ['Tu t’appelles Noa.', 'Il ne reste presque personne.']];
export const OBJECTIFS = { cours: 'Cours', arbre: 'Passe sous l’arbre', ecole: 'Entre dans l’école', barre: 'Bloque la porte', lampe: 'Trouve une lampe', voix: 'Trouve d’où vient la voix', cachette: 'Trouve un endroit où te cacher', cache: 'Cache-toi', porte: 'Cours vers la porte', degage: 'Dégage-toi' };
const noa = t => ({ v: 'noa', q: 'Noa', t, canal: 'moi' }), autre = (v, t, canal = 'direct') => ({ v, q: '???', t, canal }), radio = t => ({ v: 'annonce', q: 'La radio', t, canal: 'hp' }), yiero = t => ({ v: 'yiero', q: 'Yiero', t });
export const TEXTES = {
  // la forêt
  N01: noa('Ne regarde pas derrière.'), V01: autre('claire', 'Noa ? Attends-moi…'), N02: noa('C’est un piège. N’écoute pas.'), V02: autre('claire', 'J’ai froid. Attends-moi.'), V03: autre('claire', 'Pourquoi tu cours, Noa ?'), N03: noa('Yiero…'),
  // la grille
  N04: noa('Elles s’arrêtent. C’est la lumière.'), N05: noa('La lampe va lâcher !'),
  // le hall
  N06: noa('La barre. Vite, la barre !'), V04: autre('claire', 'Noa… tu m’ouvres ?'), N07: noa('Il y a une lueur, sur le comptoir.'), N08: noa('« Si on vous appelle dehors, ne répondez pas. »'), N09: noa('Trois bus. Le dernier n’est jamais parti.'), N10: noa('Ils étaient huit. Ils attendaient le dernier bus.'),
  // le couloir et la radio
  N11: noa('Une voix. Il reste quelqu’un.'), N12: noa('Vide.'), N13: noa('Ça vient du fond du couloir.'), R01: radio('Ici l’école. Les bus ne reviendront plus.'), R02: radio('Restez dans la lumière. Si on vous appelle, ne répondez pas.'), R03: radio('S’il entre, cachez-vous. Ne respirez plus.'), V05: autre('claire', 'Noa ? Ne te retourne pas.', 'hp'), N14: noa('L’autre porte s’est ouverte.'),
  // la classe
  N15: noa('Huit places. Huit taches d’encre.'), N16: noa('« Il n’aime pas la lumière. »'), N17: noa('Cette chaise… elle regardait le tableau.'), N18: noa('Je dois sortir d’ici.'), N20: noa('Fermée à clé.'),
  // il entre
  Y01: yiero('La récréation est finie, mon enfant.'), N19: noa('Le casier.'),
  // la porte
  G01: autre('agetha', 'Hé. Psst. J’ai pas le droit de t’aider.'), G02: autre('agetha', 'Alors je t’aide pas. J’ai juste… oublié de fermer une porte.'), G03: autre('agetha', 'Cours.'), Y02: yiero('Personne ne t’a permis de sortir.'),
};
