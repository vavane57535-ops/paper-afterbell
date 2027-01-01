// Tous les textes de la cassette 15. Aucun import : outils/script_dialogues.mjs lit ce fichier tout seul.
// Règles : une réplique à la fois, douze mots au plus. On joue Ashura, sur ses rollers, pendant la dernière minute. Yiero parle en capitales, comme dans le RP.
const H = { v: 'ashura', q: 'Ashura', canal: 'moi' }, G = { v: 'agetha', q: 'Agetha', canal: 'hp' }, Y = { v: 'yiero', q: 'Yiero' }, F = { v: 'ashura', q: 'Ashura ?' };
export const REPLIQUES = {
  G01: { ...G, t: 'Ashura ? C’est Agetha. Tu m’entends ?', si: 'au début' }, H01: { ...H, t: 'Ouais. J’suis dans le hall. T’es où ?' }, G02: { ...G, t: 'Derrière la porte, au bout du couloir nord.' }, G03: { ...G, t: 'Trois leviers la bloquent. Et lui, il arrive.' }, H02: { ...H, t: 'Il est où, là ?' }, G04: { ...G, t: 'Regarde dehors.' },
  Y01: { ...Y, t: 'LA RÉCRÉATION EST FINIE, MON ENFANT.', si: 'dehors' }, G05: { ...G, t: 'Suis le câble rouge. Vite !', si: 'le temps part' },
  H03: { ...H, t: 'Je le tiens ! C’est bon ?', si: 'le premier levier' }, G06: { ...G, t: 'Il faut les trois. En même temps.' }, H04: { ...H, t: 'J’suis tout seul !' }, G07: { ...G, t: 'Alors on rembobine.' },
  H05: { ...H, t: 'Attends… c’est moi, devant ?', si: 'la deuxième boucle' }, G08: { ...G, t: 'C’est ta piste d’avant. Elle refait tout pareil.' }, G09: { ...G, t: 'Laisse-la tenir le rouge. Toi, prends le jaune.' },
  Y02: { ...Y, t: 'TU RECOMMENCES. MOI, JE ME SOUVIENS.', si: 'le deuxième levier' }, H06: { ...H, t: 'Dépêche, dépêche…' },
  H07: { ...H, t: 'Agetha. Y en a trois, là.', si: 'la troisième boucle' }, G10: { ...G, t: 'Trois ? Non. Tu n’en as enregistré que deux.' }, F01: { ...F, t: 'Attends-moi.', si: 'celui qui est en trop' }, G11: { ...G, t: 'Il suit tes pas. Ne t’arrête pas !' }, G12: { ...G, t: 'Le bleu ! Le dernier !', si: 'la troisième boucle' },
  F02: { ...F, t: 'On est pareils, toi et moi.', si: 'il rattrape' }, Y03: { ...Y, t: 'NOUS SOMMES PAREILS, MON ENFANT !', si: 'le troisième levier' }, H08: { ...H, t: 'Lâche-moi !', si: 'on se dégage' },
  G13: { ...G, t: 'Les trois vont tenir. Cours à la porte !', si: 'la dernière boucle' }, H09: { ...H, t: 'Il est où, l’autre ?' }, G14: { ...G, t: 'Ne te retourne pas.' }, H10: { ...H, t: 'Ouvre ! Agetha, ouvre !', si: 'à la porte' }, G15: { ...G, t: 'Tire de ton côté ! Encore !' },
  G16: { v: 'agetha', q: 'Agetha', t: 'Une seconde. Il nous reste une seconde.', si: 'la porte ouverte' }, G17: { v: 'agetha', q: 'Agetha', t: 'Donne ta main !' }, H11: { ...H, t: 'Et si je la lâche, qui la tient ?' },
  H12: { ...H, t: 'Tire-moi de là !', si: 'on passe' }, G18: { v: 'agetha', q: 'Agetha', t: 'Je ferme !' }, G19: { v: 'agetha', q: 'Agetha', t: 'Non. Non, non… sa main !' }, Y04: { ...Y, t: 'UNE SECONDE TROP TARD.' },
  H13: { ...H, t: 'Ferme ! J’le retiens, ferme !', si: 'on reste' }, G20: { v: 'agetha', q: 'Agetha', t: 'Je reviendrai te chercher.' }, H14: { ...H, t: 'C’est bon. C’est fini. Il est resté derrière.' }, F03: { ...F, t: 'Derrière quoi ?' }, Y05: { v: 'yiero', q: 'Ashura', t: 'J’ÉTAIS DÉJÀ DE CE CÔTÉ.' },
  H15: { ...H, t: 'L’ombre, par terre… freine !', si: 'la main tombe' }, G21: { ...G, t: 'Trente secondes.', si: 'le temps' }, G22: { ...G, t: 'Dix secondes !', si: 'le temps' }, G23: { ...G, t: 'Trop tard. Je te remets au début.', si: 'le temps est fini' },
};
export const OBJECTIFS = { rouge: 'Suis le câble rouge, tiens le levier', jaune: 'Suis le câble jaune, tiens le levier', bleu: 'Suis le câble bleu, tiens le levier', porte: 'Cours à la porte, au bout des câbles', tire: 'Tire la porte', hall: 'Écoute Agetha', libere: 'Dégage-toi !' };
export const PISTES = { rouge: 'Couloir nord, tout à l’est : la réserve. Le patio est le plus court.', jaune: 'Le gymnase, tout au fond. Le patio est le plus court.', bleu: 'À l’ouest : la salle de classe, au bout du couloir sud.', porte: 'Couloir nord, tout à l’ouest, là où les trois câbles se rejoignent.', tire: 'Garde la touche enfoncée.', hall: 'Regarde par les portes vitrées.' };
export const LETTRES = { plan: { titre: 'PLAN D’ÉVACUATION', l: ['En cas d’évacuation :', '1. Restez calmes.', '2. Suivez les câbles.', '3. Ne vous retournez pas.', '', 'Au stylo, dessous : « Il manque toujours une seconde. »'] } };
export const INDICES = { piste: 'Tes anciennes pistes refont exactement ce que tu as fait.', ombre: 'Une ombre par terre : la main va tomber là. Freine ou tourne.', faux: 'Celui qui est en trop suit tes pas. Plus tu traînes, plus il est près.', levier: 'Une fois le levier tenu, le temps file. Ne lâche pas.' };
export const CARTONS = [['La dernière seconde.', 'L’école, sous un ciel rouge.'], ['Tu es Ashura. Yiero est sorti de toi ce matin.']];
export const CARTONS_FIN = {
  passe: [['Agetha a fermé la porte.', 'Trois doigts étaient déjà passés.'], ['Une seconde plus tôt, c’était gagné.', 'Ici, c’était une seconde trop tard.'], ['Le ciel est resté rouge onze ans.', 'La porte est toujours dans le mur de l’école.'], ['Derrière, Agetha a posé un téléviseur', 'et quinze cassettes.']],
  reste: [['La porte s’est fermée à temps.', 'Du mauvais côté.'], ['Ashura est sorti de l’école en souriant.', 'Personne n’a remarqué la voix.'], ['Agetha a tenu parole. Iel a cherché quinze fois.', 'Chaque fois, c’était une seconde trop tard.'], ['Derrière la porte, il reste un téléviseur', 'et quinze cassettes.']],
};
export const AIDES = { main: 'Quand une ombre s’étale par terre, freine ou change de côté.', temps: 'Suis le câble au sol. Passe par le patio, c’est tout droit.', faux: 'Il refait tes pas. Ne reviens pas en arrière, ne t’arrête pas.' };
export const NOTE_AGETHA = 'Normalement, j’arrive à temps. — A.';
export const FINS = { passe: 'Trois doigts', reste: 'Du mauvais côté' };
