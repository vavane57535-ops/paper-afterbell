// Tous les textes de la cassette 07. Aucun import : outils/script_dialogues.mjs lit ce fichier tout seul.
// Règles : une réplique à la fois, douze mots au plus. On joue Miss Grace.
const G = { v: 'grace', q: 'Miss Grace', canal: 'moi' }, K = { v: 'soldat', q: 'Le capitaine' }, E = { v: 'eleves', q: 'Élève' }, N = { v: 'claire', q: 'Le standard' }, A = { v: 'alice', q: 'Alice' };
export const REPLIQUES = {
  // ── la direction
  K01: { ...K, t: 'On est devant l’école. Trois camions, moteurs coupés.', si: 'au téléphone, avant l’aube' }, G01: { ...G, t: 'Elle dort. Je la vois à la caméra.' }, K02: { ...K, t: 'Alors sortez les élèves. Sans un bruit.' }, G02: { ...G, t: 'Et si elle se réveille ?' }, K03: { ...K, t: 'On ferme la route. Avec vous dedans.' },
  G03: { ...G, t: 'J’ai coupé la sonnerie de l’école. Il reste les vieux téléphones.' },
  // ── les classes
  G04: { ...G, t: 'Debout. Sans parler. On sort.', si: 'dans la classe' }, E01: { ...E, t: 'C’est un exercice, maîtresse ?' }, G05: { ...G, t: 'Oui. Le dernier de l’année.' },
  G06: { ...G, t: 'Posez ces livres. On s’en va, et on chuchote.', si: 'à la bibliothèque' }, E02: { ...E, t: 'Elle est derrière quelle porte ?' }, G07: { ...G, t: 'Aucune. Marche.' },
  G08: { ...G, t: 'Dehors. Vous ne courez pas avant les camions.', si: 'dans le hall' }, G09: { ...G, t: 'Il en manque un. Le petit qui joue de la musique.' },
  E03: { ...E, t: 'J’ai rien touché ! Le téléphone a sonné tout seul !', si: 'dans la salle de musique' }, G10: { ...G, t: 'Tais-toi. Donne ta main.' },
  // ── les téléphones
  G11: { ...G, t: 'Un téléphone. Il faut que je décroche avant elle.', si: 'la première sonnerie' }, N01: { ...N, t: 'Paper School ? Ne quittez pas.', si: 'premier appel' }, N02: { ...N, t: 'Ne quittez pas. Je cherche votre correspondant.' }, N03: { ...N, t: 'Merci d’avoir patienté.' },
  N04: { ...N, t: 'Ne quittez pas. Une dame veut parler à sa fille.', si: 'deuxième appel' }, G12: { ...G, t: 'Laquelle ?' }, N05: { ...N, t: 'Celle qui dort.' },
  N06: { ...N, t: 'Combien en reste-t-il à l’intérieur ?', si: 'troisième appel' }, G13: { ...G, t: 'Qui est à l’appareil ?' }, N07: { ...N, t: 'Ne quittez pas.' },
  N08: { v: 'grace', q: 'Ta voix', t: 'Elle dort. Je la vois à la caméra.', si: 'un autre appel : sa propre voix' }, N09: { v: 'grace', q: 'Ta voix', t: 'Et si elle se réveille ?' },
  G14: { ...G, t: 'Ça a raccroché. Ça va resonner.', si: 'elle a lâché la ligne trop tôt' },
  // ── elle se lève
  G15: { ...G, t: 'Sa porte est ouverte.', si: 'Alice marche en dormant' }, G16: { ...G, t: 'Elle dort encore. Elle n’entend que le bruit.' }, E04: { ...E, t: 'Maîtresse, elle a les yeux fermés.', si: 'l’élève la voit' }, G17: { ...G, t: 'Ne dis rien. Ne cours pas.' },
  A01: { ...A, t: 'Mmh… c’est pour moi ?', si: 'elle marche vers une sonnerie' }, A02: { ...A, t: 'Qui… appelle…' },
  // ── la dernière ligne
  K04: { ...K, canal: 'hp', t: 'Grace. Ils sont tous dehors. Sortez.', si: 'par les haut-parleurs, tout bas' }, G18: { ...G, t: 'Il y en a encore un qui sonne. Devant sa chambre.' },
  N10: { ...N, t: 'Merci d’avoir patienté. Je vous la passe.', si: 'le téléphone devant la chambre d’Alice' }, A03: { ...A, t: 'Allô ?' }, A04: { ...A, t: 'Maîtresse ? Pourquoi c’est tout silencieux ?' }, G19: { ...G, t: '…Rendors-toi, Alice.' }, A05: { ...A, canal: 'direct', t: 'Je n’ai jamais aimé quand tout est silencieux.', si: 'juste derrière elle' },
  G20: { ...G, t: 'L’école s’écroule !', si: 'la fuite' }, G21: { ...G, t: 'La porte. La porte !' },
  // ── le hall
  G22: { ...G, t: 'Encore ?', si: 'le téléphone du hall sonne une dernière fois' }, N11: { ...N, t: 'Ne quittez pas.', si: 'elle a décroché' }, A06: { ...A, canal: 'direct', t: 'Merci de m’avoir réveillée.' },
};
export const OBJECTIFS = { bureau: 'Réponds au téléphone', classe: 'Va chercher les élèves dans la classe, au sud-ouest', hall: 'Amène-les dans le hall, sans courir', biblio: 'Va chercher les élèves à la bibliothèque', tel: 'Décroche avant qu’elle se réveille !', dernier: 'Trouve le dernier élève, en salle de musique', hall1: 'Ramène-le dans le hall', ligne: 'Décroche le téléphone devant la chambre d’Alice', fuis: 'Cours jusqu’au hall !', sors: 'Sors de l’école', libere: 'Dégage-toi !' };
export const PISTES = { classe: 'Couloir sud, tout au bout à gauche en sortant de la direction.', hall: 'Le hall est au milieu du couloir sud.', biblio: 'La bibliothèque donne sur les deux couloirs, au nord et au sud.', dernier: 'La salle de musique est dans le couloir nord, à l’ouest.', hall1: 'Le hall est au milieu du couloir sud.', ligne: 'Couloir nord, tout à l’ouest, puis au fond.' };
export const LETTRES = { liste: { titre: 'Évacuation', l: ['Sans sirène. Sans courir.', '', 'Classe 2 ........ 4', 'Bibliothèque .... 4', 'Musique ......... 1', '', 'Elle n’ouvre pas les yeux.', 'Elle ÉCOUTE.', 'Un téléphone qui sonne', 'suffit.'] } };
export const INDICES = { liste: 'Elle n’ouvre pas les yeux. Elle écoute.', tel: 'Si je raccroche trop tôt, ça resonne ailleurs.', dort: 'Alice marche en dormant. Elle va vers ce qui sonne.', voix: 'Au téléphone, c’était ma propre voix.', derniere: 'On m’a passé Alice. Elle était derrière moi.' };
export const CARTONS = [['21 novembre, 5 h 40.', 'Paper School. Il fait encore nuit.'], ['Tu es Miss Grace.', 'Fais sortir tout le monde sans réveiller Alice.']];
export const CARTONS_FIN = {
  dehors: [['Miss Grace est sortie la dernière.', 'L’école est tombée derrière elle.'], ['Alice s’est relevée des gravats à l’aube.', 'Elle faisait quinze mètres.'], ['À midi, il n’y avait plus de ville.']],
  allo: [['On a retrouvé Miss Grace devant la grille.', 'Elle tenait un combiné sans fil au bout.'], ['Elle dit qu’on lui a demandé de ne pas quitter.', 'Elle attend encore.'], ['Alice faisait quinze mètres.', 'À midi, il n’y avait plus de ville.']],
};
export const AIDES = { pris: 'Elle dort : elle n’a que ses oreilles. Marche accroupi près d’elle.', reveil: 'Décroche vite et garde la ligne jusqu’au bout. Ne cours pas dans les couloirs.', vraie: 'Ne t’arrête pas. Couloir, puis à gauche, puis le hall.', ecrase: 'La poussière tombe avant le plafond : écarte-toi.' };
export let NOTE_AGETHA = 'Normalement, aucun téléphone ne sonne. Alice se réveille deux semaines plus tard, et l’école est vide. — A.';
export const FINS = { dehors: 'La dernière dehors', allo: 'Ne quittez pas' };
