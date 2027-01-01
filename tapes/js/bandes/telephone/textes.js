// Tous les textes de la cassette 07. Aucun import : outils/script_dialogues.mjs lit ce fichier tout seul.
// Règles : une réplique à la fois, douze mots au plus. On joue Miss Grace.
const G = { v: 'grace', q: 'Miss Grace', canal: 'moi' }, K = { v: 'korac', q: 'Korac' }, E = { v: 'eleves', q: 'Élève' }, N = { v: 'annonce', q: 'Le standard' }, A = { v: 'alice', q: 'Alice' }, S = { v: 'simon_avant', q: 'Simon' }, U = { v: 'usayuko', q: 'Usayuko' }, F = { v: 'frigy', q: 'Frigy' }, W = { v: 'west', q: 'Mister West' };
export const REPLIQUES = {
  // ── la direction
  G01: { ...G, t: 'Les camions. Ils ont encerclé l’école.', si: 'les phares passent sur les vitres' }, G02: { ...G, t: 'Sa porte ne bouge pas. Elle dort.', si: 'à la caméra, la porte d’Alice' },
  G03: { ...G, canal: 'hp', t: 'Merci de bien sortir de l’école sans faire d’histoire.', si: 'au micro, dans toute l’école' }, G031: { ...G, canal: 'hp', t: 'C’est un conseil.' },
  G04: { ...G, t: 'Ce téléphone est mort. Je l’ai fracassé contre le mur.', si: 'il sonne quand même' }, N01: { ...N, t: 'Paper School ? Ne quittez pas.', si: 'premier appel' }, G05: { ...G, t: 'Qui est à l’appareil ?' }, N02: { ...N, t: 'Je cherche votre correspondante.' }, G06: { ...G, t: 'Ça sonne. Partout. Elle va entendre.' },
  // ── les classes
  G07: { ...G, t: 'Debout. On sort. Et on se tait.', si: 'dans la classe' }, E01: { ...E, t: 'C’est un exercice, Miss Grace ?' }, G08: { ...G, t: 'Oui. Le dernier de l’année.' },
  S01: { ...S, t: 'On part pas sans Lysia !', si: 'à la bibliothèque' }, G09: { ...G, t: 'Elle est éteinte. Personne ne lui fera de mal.' }, F01: { ...F, t: 'Lâchez-moi, je sais marcher.' }, U01: { ...U, t: 'Viens, Simon. On reviendra la chercher.' }, G10: { ...G, t: 'Vous ne courez pas avant les camions.', si: 'dans le hall' }, S02: { ...S, t: 'C’est qui, tous ces soldats ?' },
  W01: { ...W, t: 'Claire ! Je peux pas te laisser mourir ici !', si: 'quelque part, derrière les murs' }, W02: { ...W, t: 'T’es ma fille !' }, G11: { ...G, t: 'Silence, West. Par pitié.' }, W03: { ...W, t: 'J’ai laissé Loïc. En salle de musique. Il dort.', si: 'dans le hall, à bout de souffle' },
  G12: { ...G, t: 'Ne te réveille pas, petit. Surtout pas maintenant.', si: 'le fauteuil roulant' }, W04: { ...W, t: 'Je l’ai. Merci, Miss Grace.', si: 'sur le seuil' },
  // ── les téléphones
  G13: { ...G, t: 'Un autre. Il faut que je décroche avant elle.', si: 'la première sonnerie' }, N03: { ...N, t: 'Ne quittez pas. Je vous la cherche.' }, N04: { ...N, t: 'Merci d’avoir patienté.' },
  N05: { ...N, t: 'Ne quittez pas. Une dame veut parler à sa fille.', si: 'deuxième appel' }, G14: { ...G, t: 'Laquelle ?' }, N06: { ...N, t: 'Celle qui dort.' },
  N07: { ...N, t: 'Combien en reste-t-il à l’intérieur ?', si: 'troisième appel' }, G15: { ...G, t: 'Je ne vous dirai rien.' }, N08: { ...N, t: 'Ne quittez pas.' },
  N09: { v: 'grace', q: 'Ta voix', t: 'Sa porte ne bouge pas.', si: 'un autre appel : sa propre voix' }, N10: { v: 'grace', q: 'Ta voix', t: 'Elle dort.' },
  G16: { ...G, t: 'Ça a raccroché. Ça va resonner.', si: 'elle a lâché la ligne trop tôt' },
  // ── elle se lève
  G17: { ...G, t: 'Sa porte est ouverte.', si: 'Alice marche en dormant' }, G18: { ...G, t: 'Elle dort encore. Elle n’entend que le bruit.' }, G19: { ...G, t: 'Ces roues. Doucement.', si: 'le fauteuil grince' },
  A01: { ...A, t: 'Mmh… c’est pour moi ?', si: 'elle marche vers une sonnerie' }, A02: { ...A, t: 'Qui… appelle…' },
  // ── la dernière ligne
  K01: { ...K, canal: 'hp', t: 'Grace. Ils sont tous dehors. Sortez.', si: 'par les haut-parleurs, tout bas' }, G20: { ...G, t: 'Il y en a encore un qui sonne. Devant sa chambre.' },
  N11: { ...N, t: 'Merci d’avoir patienté. Je vous la passe.', si: 'le téléphone devant la chambre d’Alice' }, A03: { ...A, t: 'Allô ?' }, A04: { ...A, t: 'Pourquoi c’est tout silencieux ?' }, G21: { ...G, t: '…Rendors-toi, Alice.' }, A05: { ...A, canal: 'direct', t: 'Je n’ai jamais aimé quand tout est silencieux.', si: 'juste derrière elle' },
  G22: { ...G, t: 'L’école s’écroule !', si: 'la fuite' }, G23: { ...G, t: 'La porte. La porte !' },
  // ── le hall, puis le parvis
  G24: { ...G, t: 'Encore ?', si: 'le téléphone du hall sonne une dernière fois' }, N12: { ...N, t: 'Ne quittez pas.', si: 'elle a décroché' }, A06: { ...A, canal: 'direct', t: 'Merci de m’avoir réveillée.' },
  K02: { ...K, t: 'Plus un geste ! Les mains en l’air !', si: 'sur le parvis, toutes les armes sur elle' }, K03: { ...K, t: 'Baissez vos armes.' }, G25: { ...G, t: 'Ça fait un bail, Korac.' }, S03: { ...S, t: '…Papa ?', si: 'caché derrière Miss Grace' }, K04: { ...K, t: 'Grace. C’était quoi, ce bruit ?' }, G26: { ...G, t: 'Elle est réveillée.' }, K05: { ...K, t: 'REPLIEZ-VOUS !', si: 'au-dessus du toit, un œil s’ouvre' },
};
export const OBJECTIFS = { camera: 'Surveille la porte d’Alice à la caméra', micro: 'Fais l’annonce au micro', bureau: 'Décroche', classe: 'Va chercher les élèves dans la classe, au sud-ouest', hall: 'Amène-les dans le hall, sans courir', biblio: 'Va chercher ceux de la bibliothèque', tel: 'Décroche avant qu’elle se réveille !', dernier: 'Trouve Loïc, en salle de musique', hall1: 'Pousse le fauteuil jusqu’au hall', ligne: 'Décroche le téléphone devant la chambre d’Alice', fuis: 'Cours jusqu’au hall !', sors: 'Sors de l’école', mains: 'Lève les mains', libere: 'Dégage-toi !' };
export const PISTES = { camera: 'Les écrans sont contre le mur, à côté du téléphone cassé.', micro: 'Le micro est posé sur le bureau.', classe: 'Couloir sud, tout au bout à gauche en sortant de la direction.', hall: 'Le hall est au milieu du couloir sud.', biblio: 'La bibliothèque donne sur les deux couloirs, au nord et au sud.', dernier: 'La salle de musique est dans le couloir nord, à l’ouest.', hall1: 'Le hall est au milieu du couloir sud.', ligne: 'Couloir nord, tout à l’ouest, puis au fond.' };
export const LETTRES = { liste: { titre: 'Évacuation', l: ['21 novembre, le soir.', 'Annonce courte. Pas de sirène.', '', 'Classe 2 ........ 4', 'Bibliothèque .... 4', 'Loïc ............ son fauteuil', '', 'Restent dedans :', 'Daniel, Oliver, Lysia (éteinte).', '', 'Ne pas attirer ALICE.'] } };
export const INDICES = { liste: 'Tout le monde dehors, sans attirer Alice.', casse: 'Le téléphone que j’ai cassé sonne.', tel: 'Si je raccroche trop tôt, ça resonne ailleurs.', dort: 'Alice marche en dormant. Elle va vers ce qui sonne.', voix: 'Au téléphone, c’était ma propre voix.', derniere: 'On m’a passé Alice. Elle était derrière moi.' };
export const CARTONS = [['21 novembre, le soir.', 'Les militaires viennent évacuer Paper School.'], ['Tu es Miss Grace, la directrice.', 'Alice dort. Il ne faut pas qu’elle se réveille.']];
export const CARTONS_FIN = {
  dehors: [['L’école devait être vide', 'quand Alice se réveillerait.'], ['Ce soir-là, les camions étaient encore devant.', 'Elle faisait quinze mètres.'], ['Trois sont repartis.', 'Un seul est arrivé.']],
  allo: [['Dehors, ils ont attendu Miss Grace.', 'Puis le toit s’est soulevé.'], ['On a retrouvé un combiné, sans fil au bout.', 'Il y avait quelqu’un en ligne.'], ['« Ne quittez pas. »']],
};
export const AIDES = { pris: 'Elle dort : elle n’a que ses oreilles. Marche accroupi près d’elle.', reveil: 'Décroche vite et garde la ligne jusqu’au bout. Ne cours pas dans les couloirs.', vraie: 'Ne t’arrête pas. Couloir, puis à gauche, puis le hall.', ecrase: 'La poussière tombe avant le plafond : écarte-toi.' };
export let NOTE_AGETHA = 'Normalement, le téléphone cassé ne sonne pas. Alice n’est jamais sortie, ce soir-là. — A.';
export const FINS = { dehors: 'La dernière dehors', allo: 'Ne quittez pas' };
