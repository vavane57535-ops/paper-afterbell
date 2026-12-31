// Tous les textes de la cassette 04. Aucun import : outils/script_dialogues.mjs lit ce fichier tout seul.
// Règles : une réplique à la fois, douze mots au plus. Ashura n'a pas de bouche : ce qu'il « dit » est ce qu'il pense.
const A = { v: 'ashura', q: 'Ashura' }, SH = { v: 'shawn', q: 'Shawn' }, HY = { v: 'hyuto', q: 'Hyuto' }, E = { v: 'elly', q: 'Elly' }, L = { v: 'lysia', q: 'Lysia' }, R = { v: 'raven', q: 'Raven' };
export const REPLIQUES = {
  // ── le réveil
  HY01: { ...HY, t: 'Ouvre les yeux. Voilà. Doucement.', si: 'au réveil, sur la table' },
  HY02: { ...HY, t: 'Bienvenue dans le monde terrestre… mmmh… Ashura !' },
  HY03: { ...HY, t: 'Je suis Karl Hyuto. Ton père.' },
  HY04: { ...HY, t: 'On va régler tes yeux. Suis la lumière.' },
  HY05: { ...HY, t: 'Bien.', si: 'la lumière est suivie' }, HY06: { ...HY, t: 'Encore.' }, HY07: { ...HY, t: 'Et là ?', si: 'la lumière s’arrête sur son visage' },
  HY08: { ...HY, t: 'Famille. C’est bien, tu sais lire.' },
  HY09: { ...HY, t: 'Et eux. Qui c’est ?', si: 'il montre trois photos' },
  A01: { ...A, t: 'Des dangers.', si: 'première réponse' }, A02: { ...A, t: 'Je crois que… je les connais.', si: 'deuxième réponse' },
  HY10: { ...HY, t: 'Voilà. S’ils viennent, tu protèges ton père.', si: 'première réponse' },
  HY11: { ...HY, t: 'Non.', si: 'deuxième réponse : il règle quelque chose dans la nuque' }, HY12: { ...HY, t: 'Qui c’est ?' }, A03: { ...A, t: '…Des dangers.' },
  HY13: { ...HY, t: 'Repose-toi. Je reviens dans une heure.' },
  HY14: { ...HY, t: 'Dors.', si: 'il est toujours là' },
  HY15: { ...HY, t: 'Tu m’as regardé.', si: 'on l’a fixé trop longtemps' },
  A04: { ...A, t: 'Il est parti. Cette fois, pour de vrai.', si: 'la porte se verrouille' },
  A05: { ...A, t: 'Verrouillée. Un câble part vers le haut.', si: 'la porte du bloc' },
  // ── Elly
  E01: { ...E, t: 'Shawn ? T’es réveillé ? Dis-moi que t’es réveillé.', si: 'à l’interphone' },
  A06: { ...A, t: 'Je m’appelle Ashura.' }, E02: { ...E, t: 'Non. C’est lui qui t’appelle comme ça.' },
  E03: { ...E, t: 'Il voit par tes yeux. Coupe-les quand il cherche.' },
  E04: { ...E, t: 'T’avais caché trois bandes. Retrouve-les, tu te rappelleras.', carnet: true },
  E05: { ...E, t: 'La réserve, la réparation, la chambre froide. Je raccroche.', carnet: true },
  E06: { ...E, t: 'Plus que deux. Bouge pas quand il passe.', si: 'première bande' }, E07: { ...E, t: 'Plus qu’une. Il commence à compter ses portes.', si: 'deuxième bande' },
  E08: { ...E, t: 'C’est tout. Retourne au bloc, y a un lecteur.', si: 'troisième bande' },
  // ── la réserve
  A10: { ...A, t: 'Des traits rouges. Quand je coupe mes yeux, je les vois plus.', si: 'les faisceaux' }, A11: { ...A, t: '« Erreur un. » « Erreur deux. »', si: 'les bocaux, vision assistée' }, A12: { ...A, t: 'Dessous, c’est des prénoms.', si: 'les bocaux, vision brute' },
  HY20: { ...HY, t: 'Qui touche à mes affaires ?', si: 'un faisceau coupé' },
  // ── Lysia
  L01: { ...L, t: '…', si: 'ses yeux sont rouges : c’est lui qui regarde' }, L02: { ...L, t: 'Vite. Prends-la. Vite.', si: 'ses yeux passent au bleu, trois secondes' }, L03: { ...L, t: 'Père. Il est là.', si: 'ses yeux sont rouges et elle nous a vus' }, L04: { ...L, t: 'Shawn. Cours pas. Il écoute.', si: 'la bande prise' },
  A13: { ...A, t: 'Elle s’éteint et elle se rallume. Je bouge quand c’est éteint.' },
  // ── la chambre froide
  A14: { ...A, t: 'Vide. Vide. Vide. C’est écrit partout.', si: 'vision assistée' }, A15: { ...A, t: '« Shawn. »', si: 'l’étiquette, vision brute' }, A16: { ...A, t: 'Mon bonnet. Ma cravate. Et une bande.', si: 'dans le tiroir' }, A17: { ...A, t: 'Il arrive. Le tiroir. Vite.', si: 'ses pas dans le couloir' },
  HY21: { ...HY, t: 'Un.', si: 'il ouvre un tiroir' }, HY22: { ...HY, t: 'Deux.' }, HY23: { ...HY, t: 'Trois.' }, HY24: { ...HY, t: 'Celui-là, je sais ce qu’il y a dedans.', si: 'devant le nôtre' },
  // ── il cherche
  HY30: { ...HY, t: 'Ashura ? Tu devrais dormir.', si: 'il fait sa ronde' }, HY31: { ...HY, t: 'Je vois ce que tu vois, fiston.', si: 'vision assistée trop longtemps' }, HY32: { ...HY, t: 'Ah. Te voilà.', si: 'il nous voit' }, HY33: { ...HY, t: 'Ne cours pas. Tu vas t’abîmer.', si: 'il poursuit' }, HY34: { ...HY, t: 'Sors de là. C’est pour les rats.', si: 'il passe un bras dans une trappe' }, HY35: { ...HY, t: 'Encore dans ce trou ?', si: 'cachette déjà utilisée' }, HY36: { ...HY, t: 'Pas la main, enfin. J’en ai besoin.', si: 'on lui donne un coup de pied' }, HY37: { ...HY, t: 'Bon. J’ai dû rêver.', si: 'il abandonne' }, HY38: { ...HY, t: 'Tes yeux sont éteints. Rallume-les.', si: 'vision brute longtemps' }, HY39: { ...HY, t: 'Je répare cette porte, et après je te répare.', si: 'il arrache une porte' },
  // ── les trois bandes
  A20: { ...A, t: 'Elles ont une date. Je peux les remettre dans l’ordre.', si: 'vision brute, étiquettes' }, E10: { ...E, t: 'Pas dans cet ordre. Regarde les dates.', si: 'mauvais ordre' },
  SH1: { ...SH, t: 'Elly, ses yeux sont rouges. Il nous voit ?', si: 'première bande : novembre' }, E11: { ...E, t: 'Pas si je tire ce fil. Attends.' }, L05: { ...L, t: '…Elly ? C’est moi. C’est vraiment moi.', si: 'ses yeux passent au bleu' }, SH2: { ...SH, t: 'On te sort de là. Je te le jure.' }, L06: { ...L, t: 'Père arrive.', si: 'ils repassent au rouge' }, HY40: { ...HY, t: 'Tu as touché à ma fille, fiston.' },
  SH3: { ...SH, t: 'J’ai froid. Je veux rentrer chez Simon.', si: 'deuxième bande : 13 janvier' }, HY41: { ...HY, t: 'Quarante et un de fièvre. Tu ne rentreras pas.' }, HY42: { ...HY, t: 'Mais je peux te réparer. Il faut juste dire oui.' }, SH4: { ...SH, t: '…Je serai encore moi ?' }, HY43: { ...HY, t: 'Bien sûr.' },
  HY44: { ...HY, t: 'Quel est ton nom ?', si: 'troisième bande : 4 mars' }, SH5: { ...SH, t: 'Shawn.' }, HY45: { ...HY, t: 'Non.' }, SH6: { ...SH, t: 'Shawn. Je m’appelle Shawn.' }, SH7: { ...SH, t: 'Sha…' }, A21: { ...A, t: 'Ashura.' }, HY46: { ...HY, t: 'Bien. On garde celui-là.' },
  // ── le choix
  HY50: { ...HY, t: 'Tu as tout regardé ?', si: 'il est juste derrière nous' }, HY51: { ...HY, t: 'Alors dis-moi. Qui est Shawn ?' },
  A30: { ...A, t: 'Personne.', si: 'premier choix' }, A31: { ...A, t: 'C’est moi. Et Ashura aussi, c’est moi.', si: 'deuxième choix' }, A32: { ...A, t: '…', si: 'troisième choix : une bande glissée dans la jambe' },
  HY52: { ...HY, t: 'Bien. Très bien, même.', si: 'premier choix' }, HY53: { ...HY, t: 'Un corps, un nom. C’est plus propre.', si: 'deuxième choix' }, HY54: { ...HY, t: 'Tu ne réponds pas. Ça, je sais réparer.', si: 'troisième choix' },
  HY55: { ...HY, t: 'Mais tu as éteint tes yeux, cette nuit. On recommence.' }, HY56: { ...HY, t: 'Tu n’as même pas éteint tes yeux. Quel gentil garçon.', si: 'jamais coupés pendant l’histoire (rare)' },
  // ── la fuite
  E20: { ...E, t: 'Je coupe tout. L’ascenseur, au sud. Cours !', si: 'le courant saute' }, E21: { ...E, t: 'Il descend ! Vingt secondes. Tourne, le laisse pas t’attraper !', si: 'l’ascenseur appelé' }, E22: { ...E, t: 'Il est là ! Monte !', si: 'l’ascenseur arrive' },
  HY60: { ...HY, t: 'C’est moi qui t’ai fait ces jambes !', si: 'il nous course' }, HY61: { ...HY, t: 'Elles ne vont que là où je veux.', si: 'les portes de l’ascenseur s’ouvrent, il est devant' }, HY62: { ...HY, t: 'Allez. Réveil numéro… peu importe.' },
  // ── Raven
  R01: { ...R, t: 'Vous êtes celui qui m’a abandonné… à l’orphelinat… pas vrai ?', si: '15 mars, le couloir de l’école' }, HY70: { ...HY, t: 'Un orphelinat ? Ah. L’essai d’avant. Un échec.' }, R02: { ...R, t: 'C’est pas parce que j’ai eu des déformations…' }, R03: { ...R, t: '…que je suis UNE. PUTAIN. D’ÉCHEC.', si: 'il frappe Hyuto' }, HY71: { ...HY, t: 'Ashura. Protège ton père.' },
  A40: { ...A, t: 'Je le connais. Il m’attendait à la sortie des cours.', si: 'vision brute, si une copie est cachée' }, A41: { ...A, t: 'Monsieur… le rejeter, c’est pas une bonne idée.', si: 'il essaie de le dire' }, A42: { ...A, t: 'Rien ne sort. J’ai pas de bouche.' }, A43: { ...A, t: 'Mes jambes bougent toutes seules.' },
  R04: { ...R, t: 'Shawn… ? C’est toi, là-dedans ?', si: 'juste avant le coup' }, HY72: { ...HY, t: 'Deux consciences dans un seul corps.', si: 'il se penche sur Raven' }, HY73: { ...HY, t: 'Et il reste de la place. Il va être content.' }, HY74: { ...HY, t: 'On rentre, fiston.' },
};
export const CARTONS = [['Le sous-sol de Karl Hyuto.', '4 mars, 23 h 28.']];
export const CARTON_ONZE = ['Onze jours plus tard.', '15 mars. L’école, la nuit.'];
const FIN = [['Raven s’est réveillé le lendemain, dans son lit.', 'Depuis, il entend une troisième voix.'], ['Yiero cherchait un corps depuis la montagne.', 'Il vient de le trouver.']];
export const CARTONS_FIN = { pere: [['Ashura a rangé les trois bandes lui-même.', 'Il ne sait plus ce qu’il y avait dessus.'], ...FIN], deux: [['Certaines nuits, Ashura écrit « Shawn » sur le mur.', 'Le matin, Hyuto repeint.'], ...FIN], copie: [['Il y a une bande dans sa jambe gauche.', 'Hyuto ne l’a pas encore trouvée.'], ...FIN] };
export const OBJECTIFS = {
  suis: 'Suis la lumière du regard', dors: 'Fais semblant de dormir', sangles: 'Libère tes mains', sortir: 'Ouvre la porte du bloc', cable: 'Suis le câble bleu et coupe le courant de la porte', interphone: 'Réponds à l’interphone du couloir', bandes: 'Retrouve les trois bandes (0/3)', bandes1: 'Retrouve les trois bandes (1/3)', bandes2: 'Retrouve les trois bandes (2/3)', tiroir: 'Trouve le bon tiroir', cache: 'Cache-toi dans le tiroir !', pasbouger: 'Vision coupée. Ne bouge plus', bloc: 'Retourne au bloc', lecteur: 'Passe les bandes dans l’ordre', reponds: 'Réponds', ascenseur: 'Appelle l’ascenseur, au sud', tiens: 'Tiens jusqu’à l’arrivée de l’ascenseur !', monte: 'Monte dans l’ascenseur !', main: 'Repousse sa main !', avance: 'Suis Hyuto', protege: 'Protège ton père', libere: 'Dégage-toi !',
};
// ce qui est écrit : la version de la vision assistée, puis la vraie
export const ENSEIGNES = { blocO: ['BLOC'], blocE: ['BLOC'], reserve: ['RÉSERVE', 'ERREURS'], chambre: ['TA CHAMBRE', 'CELLULE'], repare: ['RÉPARATION'], bureau: ['BUREAU DE PÈRE', 'IL REGARDE D’ICI'], froid: ['CHAMBRE FROIDE'] };
const PI = Math.PI;
export const MURS = [
  { nom: 'plafond', p: [0, 3.585, 1.35], rx: PI / 2, ry: PI, l: 2.0, h: 1.0, assiste: ['APPUIE SUR F', 'COUPE TES ████'], brut: ['COUPE TES YEUX', 'IL EST PAS SORTI'], encre: '#2a2438', encreA: '#2a2438' },
  { nom: 'chambre', p: [-12.98, 1.95, 2.3], ry: PI / 2, l: 2.4, h: 1.2, fond: '#e6dff2', encreA: '#5b468c', assiste: ['ICI, ON T’AIME', '— PÈRE'], brut: ['JE M’APPELLE SHAWN', 'JE M’APPELLE SHAWN', 'JE M’APPELLE SHAWN', 'JE M’APPELLE SHA'] },
  { nom: 'famille', p: [-4.225, 1.95, .9], ry: -PI / 2, l: 1.5, h: .8, fond: '#e6dff2', encreA: '#5b468c', assiste: ['UNE FAMILLE', 'NE MENT PAS'], brut: ['IL VOIT PAR', 'TES YEUX'] },
  { nom: 'noir', p: [-2.6, 1.9, -6.375], ry: 0, l: 1.5, h: .8, fond: '#e6dff2', encreA: '#5b468c', assiste: ['GARDE LES YEUX', 'OUVERTS'], brut: ['BAISSE-TOI DANS LE NOIR', 'IL VOIT RIEN'] },
  { nom: 'trappe', p: [-10.4, 1.7, -1.125], ry: PI, l: 1.3, h: .6, fond: '#e6dff2', encreA: '#5b468c', assiste: ['RIEN PAR ICI'], brut: ['LA TRAPPE', 'IL PASSE PAS →'] },
  { nom: 'cour', p: [6.375, 1.95, -.6], ry: -PI / 2, l: 1.5, h: .8, fond: '#e6dff2', encreA: '#5b468c', assiste: ['PÈRE A TOUJOURS', 'RAISON'], brut: ['VISE LES GENOUX', 'IL DÉTESTE ÇA'] },
  { nom: 'tableau', p: [8.9, 1.9, 5.385], ry: PI, l: 1.8, h: .95, fond: '#e6dff2', encreA: '#5b468c', assiste: ['PLAN DE TRAVAIL', '1. ████', '2. ████', '3. ████'], brut: ['1. SHAWN : FAIT', '2. RAVEN : L’HÔTE', '3. TOUS LES AUTRES'] },
  { nom: 'atelier', p: [12.98, 1.9, -3.6], ry: -PI / 2, l: 1.5, h: .8, fond: '#e6dff2', encreA: '#5b468c', assiste: ['MA FILLE', 'EST EN PAUSE'], brut: ['ROUGE : C’EST LUI', 'BLEU : C’EST ELLE'] },
];
export const TIROIRS = ['essai 1', 'essai 2', 'SHAWN', 'essai 4', 'Floppy', 'n° 7', 'n° 8', 'n° 9', 'n° 3', 'R. (rendu)', 'n° 5', 'n° 6'];
export const ETIQUETTES = { famille: 'FAMILLE', danger: 'DANGER', rien: 'RIEN À SIGNALER', soeur: 'SŒUR' };
export const LETTRES = {
  fiche: { titre: 'Fiche de sortie, 13 janvier', l: ['Nom : Shawn', 'État : 41 de fièvre', 'Emmené par : son père', 'Signé : Karl Hyuto', '', '(Il n’a jamais été', 'son père.)'] },
  raven: { titre: 'Note, bureau de Hyuto', l: ['Essai d’avant. Rendu à', 'l’orphelinat : mal formé.', '', 'Erreur de ma part. Il a', 'deux consciences. Il', 'tiendrait un troisième.'] },
};
export const INDICES = { yeux: 'En vision assistée, Hyuto voit ce que je vois, et moi je ne le vois plus.', brute: 'En vision brute, je lis ce qui est vraiment écrit.', rien: '« Rien à signaler » : c’est lui qui se tient là.', noir: 'Yeux coupés, accroupi, immobile : il ne me trouve pas.', trappe: 'Il est trop grand pour les trappes.', pied: 'S’il m’attrape, je peux lui donner un coup de pied. Pas deux de suite.', portes: 'Il entend les portes et les pas de course.', chariot: 'Un chariot lancé dans ses jambes le ralentit.', cachette: 'Il se souvient de mes cachettes.', faisceaux: 'Les faisceaux ne se voient qu’en vision assistée.', lysia: 'Yeux rouges : c’est Hyuto qui regarde par Lysia.', fiche: 'Hyuto a emmené Shawn le 13 janvier.', raven: 'Hyuto a fabriqué Raven, puis il l’a jeté.', noms: 'Dans la chambre froide, un tiroir porte le nom de Shawn.' };
export const AIDES = { pris: 'Yeux coupés, accroupi, immobile : dans le noir, il ne te voit pas.', vu: 'Vision assistée : il sait où tu es. Coupe-la souvent.', regard: 'Ne le regarde pas trop longtemps : rallume ta vision assistée.', trappe: 'Ne reste pas près de la trappe : il passe le bras.', cachette: 'Il fouille les cachettes que tu as déjà utilisées.', tiroir: 'Dans le tiroir, coupe tes yeux : sinon il voit que tu y es.', lysia: 'Quand ses yeux sont rouges, ne bouge plus.', poursuite: 'Les trappes et les chariots le ralentissent.', ascenseur: 'Martèle pour repousser sa main.' };
export const NOTE_AGETHA = 'Normalement, Ashura lui tient tête. Une phrase, et Raven devient son ami. — A.';
export const FINS = { pere: 'La version de père', deux: 'Deux noms', copie: 'Dans la jambe gauche' };
