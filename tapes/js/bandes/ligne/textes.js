// Tous les textes de la cassette 10. Aucun import : outils/script_dialogues.mjs lit ce fichier tout seul.
// Règles : une réplique à la fois, douze mots au plus. On joue Lun : jamais « il » ni « elle », aucun accord.
const L = { v: 'lun', q: 'Lun', canal: 'moi' }, V = { v: 'fantome', q: 'Les voix' }, A = { v: 'agetha', q: 'Agetha' }, D = { v: 'lun', q: 'Lun ?' };
export const REPLIQUES = {
  L01: { ...L, t: 'Elles ont recommencé. Toutes en même temps.', si: 'au réveil' }, L02: { ...L, t: 'Agetha sait les faire taire. Il faut que j’appelle.' }, L03: { ...L, t: 'Quatre chiffres… Je les ai effacés de ma tête. Exprès.', si: 'après la note du téléphone' }, L04: { ...L, t: 'De l’air. Je sors.' },
  L05: { ...L, t: 'C’est chez moi. Je viens de sortir de chez moi.', si: 'la première boucle' }, V01: { ...V, t: 'Tu n’as jamais bougé.' }, L06: { ...L, t: 'Encore.', si: 'quand ça recommence' },
  L07: { ...L, t: 'De la buée… Il y a quelque chose d’écrit.', si: 'le miroir' }, L08: { ...L, t: 'Un chiffre. Il en reste trois.', si: 'le premier chiffre' }, L09: { ...L, t: 'Deux.', si: 'le deuxième' }, L10: { ...L, t: 'Trois. Plus qu’un.', si: 'le troisième' }, L11: { ...L, t: 'J’ai tout. Je peux appeler.', si: 'le dernier' },
  V02: { ...V, t: 'Tu ne nous entends pas.', si: 'dans le couloir' }, V03: { ...V, t: 'Il dort. Approche.', si: 'près du lit' }, L12: { ...L, t: 'Ça gratte. Sous mon lit.' }, V04: { ...V, t: 'Il te ressemble, tu trouves ?', si: 'l’autre est là' }, L13: { ...L, t: 'Pas courir. Pas courir.', si: 'dans le couloir, suivi de près' }, L14: { ...L, t: 'La lumière. Ça lui brûle les yeux, comme à moi.', si: 'la lampe le fait reculer' },
  D01: { ...D, t: 'Pourquoi tu ne fais pas ce qu’on te dit ?', si: 'l’autre Lun' }, D02: { ...D, t: 'On est bien, ici. Entre nous.' },
  L15: { ...L, t: 'Ça sonne. Décroche, s’il te plaît…', si: 'au téléphone' }, L16: { ...L, t: 'C’est Lun. Elles sont là. Elles sont toutes là.', si: 'pendant que ça sonne' }, D03: { ...D, t: 'Personne ne décroche jamais pour nous.' }, L17: { ...L, t: 'Encore une sonnerie. Encore une.' }, V05: { ...V, t: 'Allô ? C’est nous.', si: 'un mauvais numéro' },
  A01: { ...A, t: 'Vous êtes chez Agetha. Je ne suis pas là.', si: 'le répondeur' }, A02: { ...A, t: 'Parlez après le bip.' }, L18: { ...L, t: '…', si: 'après le bip' }, L19: { ...L, t: 'C’est pas grave.' }, D04: { ...D, t: 'On va se débrouiller entre nous.', si: 'c’est l’autre qui finit la phrase' },
  L20: { ...L, t: 'Personne. Il n’y a personne.', si: 'en raccrochant' }, D05: { ...D, t: 'Si. Il y a nous.' },
};
// ceux-là sont vrais
export const OBJECTIFS = { appelle: 'Appelle Agetha. Le téléphone est au salon', sors: 'Sors de l’appartement', ressors: 'Sors de l’appartement', compose: 'Compose le numéro d’Agetha', ligne: 'Reste en ligne', libere: 'Dégage-toi !' };
// ceux-là, en rouge, sont écrits par les voix : toujours faux
export const MENSONGES = { bain: 'Il n’y a rien sur le miroir de la salle de bain', derriere: 'Il n’y a rien derrière toi', lit: 'Il n’y a personne sous ton lit. Approche-toi', lit2: 'Il n’y a rien au-dessus de ton lit', cours: 'COURS !', arrete: 'ARRÊTE-TOI !', tourne: 'RETOURNE-TOI !', lampe: 'Éteins ta lampe. Il a peur du noir', frigo: 'Ton frigo est vide', raccroche: 'Raccroche', seul: 'Il n’y a personne derrière toi', fin: 'Agetha ne viendra pas. Raccroche' };
export const PISTES = { appelle: 'Le salon est au bout du couloir.', sors: 'La porte de sortie est au fond du salon, à droite.', bain: 'C’est rouge, donc c’est faux. Fais couler l’eau chaude devant le miroir.', derriere: 'C’est rouge, donc c’est faux. Regarde la porte par où tu es venu.', lit: 'C’est rouge, donc c’est faux. Reste loin du lit et éclaire le mur, au-dessus.', lampe: 'C’est rouge, donc c’est faux. Éclaire-le. Et ouvre le frigo.', compose: 'Les chiffres sont dans ton carnet.' };
export const LETTRES = { note: { titre: 'Collé sur le téléphone', l: ['Lun,', '', 'Mon numéro : quatre chiffres. Tu les as', 'cachés dans l’appartement, pour', 'qu’elles ne les trouvent pas.', '', 'Quand c’est écrit en ROUGE,', 'c’est elles. Elles mentent toujours.', '', 'Je décroche toujours. — A.'] } };
export const INDICES = { rouge: 'Ce qui s’écrit en rouge vient des voix. C’est toujours faux.', boucle: 'La sortie mène à l’entrée.', lit: 'L’autre Lun se cache sous le lit.', lumiere: 'L’autre Lun ne supporte pas la lumière.', note: 'Agetha décroche toujours. C’est écrit.' };
export const CARTONS = [['Avril. Il pleut depuis neuf jours.'], ['Tu es Lun.', 'Quelqu’un habite dans ta tête. Plusieurs, en fait.']];
export const CARTONS_FIN = {
  raccroche: [['Lun a raccroché à la vingt-deuxième sonnerie.'], ['Agetha a rappelé une minute après.', 'Le téléphone a sonné toute la nuit, dans un appartement vide.'], ['Elles avaient enfin quelqu’un', 'pour leur ouvrir la porte.']],
  message: [['Agetha a trouvé le message onze jours plus tard.'], ['« C’est pas grave. On va se débrouiller entre nous. »'], ['Lun n’habite plus chez Lun.', 'Yiero, si.']],
};
export const AIDES = { lit: 'C’était rouge. Il y avait donc quelqu’un sous le lit.', ordre: 'Quand c’est rouge, fais le contraire.', lampe: 'Garde ta lampe allumée, et braque-la sur lui.', numero: 'Le bon numéro est dans ton carnet. Le rouge ment.' };
export const NOTE_AGETHA = 'Normalement, je décroche à la deuxième sonnerie. Ce jour-là, j’étais avec toi, Noa. — A.';
export const FINS = { raccroche: 'Vingt-deux sonneries', message: 'Après le bip' };
