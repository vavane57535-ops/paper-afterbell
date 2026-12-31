// Tous les textes de la cassette 02. Source : CASSETTE-02.md, section G. Aucun import : outils/script_dialogues.mjs lit ce fichier tout seul.
// Règles : une réplique à la fois, douze mots au plus. Les élèves vouvoient Elly. Fen n'a aucune réplique, ni ici ni ailleurs.
// v : voix (babil.js), q : qui parle, si : quand on l'entend, canal : hp = haut-parleur.
const E = { v: 'elly', q: 'Elly' }, G = { v: 'grace', q: 'Miss Grace', canal: 'hp' }, U = { v: 'usayuko', q: 'Usayuko' }, L = { v: 'lysia', q: 'Lysia' }, S = { v: 'simon_avant', q: 'Simon' }, Y = { v: 'frigy', q: 'Frigy' }, A = { v: 'alice', q: 'Alice' }, P = { v: 'fantome', q: 'Le fantôme' }, X = { v: 'noa', q: 'Derrière la porte' };
const NOMBRES = ['Un', 'Deux', 'Trois', 'Quatre', 'Cinq', 'Six', 'Sept', 'Huit', 'Neuf', 'Dix', 'Onze', 'Douze', 'Treize', 'Quatorze', 'Quinze', 'Seize', 'Dix-sept', 'Dix-huit', 'Dix-neuf', 'Vingt'];
export const REPLIQUES = {
  // ── la fenêtre
  E01: { ...E, t: 'Fen. La porte, tu connais ?', si: 'on voit Fen à la vitre' },
  E02: { ...E, t: 'Fais voir ta main.', si: 'la fenêtre est ouverte' },
  E03: { ...E, t: 'Un éclat noir. C’est Alice, ça ?', si: 'éclat retiré ; Fen hoche la tête et tape deux coups' },
  E04: { ...E, t: 'Et elle ? Aussi amochée que toi ?', si: 'pendant le bandage ; deux coups' },
  E04b: { ...E, t: 'Elle est enfermée, ce soir. C’est déjà ça.' },
  E05: { ...E, t: 'C’est moi, ça ? J’ai pas les oreilles si longues.', si: 'le lapin dessiné dans la buée' },
  E06a: { ...E, t: 'Tu vas au bal, toi ?', si: 'Fen secoue la tête et tape un coup' },
  E06b: { ...E, t: 'Moi non plus.' },
  G01: { ...G, t: 'Docteur, au gymnase, s’il vous plaît. Un doigt coupé.' },
  E06: { ...E, t: 'Un doigt coupé. Évidemment.' },
  E07: { ...E, t: 'Va finir ta ronde. Et touche pas au pansement.', si: 'à Fen, en partant' },
  G02: { ...G, t: 'Docteur. Le gymnase. Aujourd’hui, si possible.', si: 'on traîne deux minutes' },
  E16: { ...E, t: 'Confisqué. Pour la soirée. Merci, Miss Grace.', si: 'l’étui de fusil vide' },
  E17: { ...E, t: 'Pas besoin de ça pour un doigt.', si: 'le scalpel, avant l’attaque' },
  // ── le couloir
  E08: { ...E, t: 'Frigy ? C’est quoi, ce sac ?', si: 'on la croise' },
  Y01: { ...Y, t: 'Rien…', si: 'elle serre le sac' },
  E09: { ...E, t: 'Sa porte est ouverte. J’ai bien fait de remplir le frigo.', si: 'devant la porte d’Alice' },
  G06: { ...G, t: 'J’ai vu, docteur. Au gymnase. Ne courez pas.', si: 'juste après' },
  // ── le bal
  P01: { ...P, t: 'Bouh ! Allez, docteur, faites semblant.', si: 'près du surveillant au drap' },
  E10: { ...E, t: 'J’ai vu pire. Ce matin.' },
  P02: { ...P, t: 'Il fait une chaleur, là-dessous…' },
  U01: { ...U, t: 'M’sieur ! Je me suis battu avec une citrouille !' },
  E11: { ...E, t: 'Et c’est elle qui a gagné.' },
  U02: { ...U, t: 'Vous restez danser, m’sieur ?', si: 'doigt bandé' },
  E12: { ...E, t: 'Plutôt mourir.' },
  L01: { ...L, t: 'Devinez en quoi je suis déguisée !' },
  E13: { ...E, t: 'En élève qui va se faire un tour de reins.', si: 'elle fait le pont' },
  L02: { ...L, t: 'Non, en zombie ! Ils ne font pas ça ?' },
  S01: { ...S, t: 'Monsieur, vous nous prenez en photo ?' },
  S02: { ...S, t: 'Visez bien. Le flash, il arrache les yeux.' },
  S03: { ...S, t: 'Attendez. C’est à qui, la main, derrière ?', si: 'on regarde la photo' },
  S18: { ...S, t: 'Eh ! Mes yeux !', si: 'flashé au bal' },
  E14: { ...E, t: 'Frigy, tu m’enlèves ça tout de suite.', si: 'on remarque la chaîne pendant le bal' },
  Y02: { ...Y, t: 'Mh… Oui.', si: 'elle ne bouge pas' },
  // ── la princesse
  G03a: { ...G, t: 'Chers élèves…', si: 'coupée net' },
  S06: { ...S, t: 'C’est pas un costume.', si: 'tout bas, quand Alice entre' },
  A01: { ...A, t: 'Un bal n’est pas un bal sans la princesse Alice.', si: 'elle salue' },
  P03: { ...P, t: 'Ah, tu fais Alice ! C’est qui, là-dessous ?', si: 'il tire sur sa cape' },
  A02: { ...A, t: 'Et là-dessous, il y a qui ?', si: 'elle soulève le drap' },
  A03: { ...A, t: 'Je n’ai pas reçu mon invitation.', si: 'après, en s’essuyant' },
  S04: { ...S, t: 'C’est bloqué ! Y a une chaîne sur la porte !' },
  A04: { ...A, t: 'Quelqu’un a déjà fermé. Comme c’est gentil.' },
  U03: { ...U, t: 'Les petits, derrière moi !', si: 'juste avant d’être saisi' },
  E15: { ...E, t: 'Usayuko !' },
  A05: { ...A, t: 'Voulez-vous jouer à cache-cache ? Je compte jusqu’à vingt.' },
  A06: { ...A, t: 'Le but ? Ne. Pas. Mourir.' },
  // ── cache-cache
  S05: { ...S, t: 'Restez pas là ! Courez !' },
  G03: { ...G, t: 'Alice est de sortie. Élèves, protégez-vous.', si: 'dans les couloirs, au premier compte' },
  G03b: { ...G, t: 'Professeurs, protégez les élèves. En toutes circonstances.' },
  A07: { ...A, t: 'Tricheur.', si: 'on l’interrompt' },
  A08: { ...A, t: 'Je vous entends, docteur.', si: 'on approche pendant le compte' },
  A09: { ...A, t: 'Déjà ? Non. Courez, docteur.', si: 'la grâce, une seule fois' },
  A10: { ...A, t: 'Trouvé.', si: 'elle a pris quelqu’un' },
  A11: { ...A, t: 'Bon. On recommence !', si: 'elle rentre vers la scène' },
  A12: { ...A, t: 'Personne ? Vous n’êtes pas drôles.', si: 'elle n’a trouvé personne' },
  A13: { ...A, t: 'Toi, je te repose là. Tu restes sage.', si: 'elle ramène un ami à la scène' },
  A14: { ...A, t: 'Vous m’avez fait mal aux yeux.', si: 'après un flash, encore polie' },
  A15: { ...A, t: 'Encore une fois. Vas-y. Essaie.', si: 'après un flash, très en colère' },
  A16: { ...A, t: 'Vous tournez, vous tournez…', si: 'on tourne en rond' },
  A17: { ...A, t: 'Tu tournes, tu tournes…', si: 'la même, très en colère' },
  E18: { ...E, t: 'Aïe. Y en a partout, de ces saletés.', si: 'on se pique à une porte du dehors' },
  E19: { ...E, t: 'Eh ! Par ici !', si: 'on tape dans sa cachette pour l’attirer' },
  // ── Usayuko
  E20: { ...E, t: 'Usayuko est resté devant la scène. Avec elle.', si: 'fin de la première manche' },
  E21: { ...E, t: 'Quand elle compte, elle regarde pas. Bon.' },
  E22: { ...E, t: 'Accroche-toi. Pas à la gorge.', si: 'on prend Usayuko' },
  U04: { ...U, t: 'Je sens plus mon bras, m’sieur.' },
  E23: { ...E, t: 'Il est encore là. J’ai vérifié.' },
  U05: { ...U, t: 'Elle compte plus vite, là, non ?', si: 'quand c’est vrai' },
  E24: { ...E, t: 'Bouge pas. Je reviens.', si: 'on le pose' },
  U06: { ...U, t: 'Ouais… C’est ce qu’on dit.' },
  E25: { ...E, t: 'Si tu te lèves, je te sangle au lit.', si: 'arrivé au lit' },
  U07: { ...U, t: 'Et Fen ? Elle est où, Fen ?' },
  E26: { ...E, t: 'Dehors. Derrière cette foutue chaîne.', si: 'on a déjà vu la chaîne' },
  E26b: { ...E, t: 'Dehors. Et nous, on est dedans.', si: 'on n’a pas encore vu la chaîne' },
  // ── de la viande ou la mort
  A20: { ...A, t: 'De la viande ou la mort ?', si: 'trois coups à la porte' },
  E30: { ...E, t: 'Ah. Elle a faim.', si: 'tout bas' },
  E31: { ...E, t: 'Le frigo est là. Sers-toi.', si: 'porte ouverte' },
  A21: { ...A, t: 'Vous, docteur, au moins, vous savez recevoir.' },
  A22: { ...A, t: 'Vous avez de la chance. Ici, vous allez vivre.' },
  A23: { ...A, t: 'Mais dehors, vous jouez.' },
  A24: { ...A, t: 'J’ai faim, docteur. J’entre.', si: 'on n’a pas ouvert' },
  A25: { ...A, t: 'Non.', si: 'on tend la main vers la clé' },
  A26: { ...A, t: 'Vous restez longtemps, docteur. J’ai encore faim.', si: 'plus de 20 s à l’infirmerie, plus tard' },
  E32: { ...E, t: 'Journée normale, quoi.', si: 'elle est partie' },
  // ── la chaîne
  E33: { ...E, t: 'Ça, c’est pas une chaîne de vélo.', si: 'devant la sortie' },
  E34: { ...E, t: 'C’est la chaîne de la porte d’Alice.' },
  E35: { ...E, t: 'Fen ? C’est toi ?', si: 'on frappe dehors ; deux coups' },
  E36: { ...E, t: 'Vas-y, tire !' },
  E45: { ...E, t: 'Y en a jusque dans les murs.', si: 'elle a crevé la brique' },
  E37: { ...E, t: 'Ça tient Alice. Alors ça te tient aussi.', si: 'un coup' },
  E38: { ...E, t: 'La clé du crochet. Alice l’a autour du cou.', si: 'deux coups' },
  E39: { ...E, t: 'J’aurais dû rester couché.' },
  S10: { ...S, t: 'Psst. Monsieur. Par ici.', si: 'à la porte des coulisses' },
  // ── le plan
  S19: { ...S, t: 'Usa… il est vivant ?', si: 'aux coulisses, avant le plan' },
  E42: { ...E, t: 'Il râle. Donc oui.', si: 'Usayuko est à l’infirmerie' },
  E43: { ...E, t: 'Je vais le chercher.', si: 'Usayuko est encore dehors' },
  S11: { ...S, t: 'Elle repère les ombres. Moi, j’en ai plus.' },
  S12: { ...S, t: 'Elle compte, je lui saute dessus, vous prenez la clé.' },
  E40: { ...E, t: 'C’est ça, ton plan ?' },
  S13: { ...S, t: 'Vous en avez un autre ?' },
  E41: { ...E, t: '…Non. J’ai un scalpel, à l’infirmerie.', si: 'scalpel pas encore pris' },
  E44: { ...E, t: '…Non. J’ai un scalpel.', si: 'scalpel déjà en poche' },
  S14: { ...S, t: 'Il en reste dehors. Vous y allez, ou on y va ?', si: 'des amis manquent' },
  S15: { ...S, t: 'Moi, je bouge pas. Faites vite.', si: 'on sort chercher quelqu’un' },
  S26: { ...S, t: 'Pas ce coup-ci. Faut qu’elle s’ennuie d’abord.', si: 'trop tôt dans la nuit' },
  S16: { ...S, t: 'Prêt ? Au prochain compte.', si: 'on y va' },
  S17: { ...S, t: 'Attendez. À seize.', si: 'on part trop tôt' },
  S08: { ...S, t: 'Gardez ça pour elle !', si: 'flashé aux coulisses' },
  G04: { ...G, t: 'Lysia est en salle de classe. Elle ne bouge plus.', si: 'tout bas, après le plan' },
  G05: { ...G, t: 'On pleure aux toilettes. Alice va l’entendre.', si: 'plus tard' },
  // ── Lysia et Frigy
  E50: { ...E, t: 'Lysia. C’est moi. Regarde pas la porte.' },
  L10: { ...L, t: 'J’essaie de bouger, monsieur. Je n’y arrive pas.' },
  E51: { ...E, t: 'Ah oui. J’avais oublié ce que tu pèses.', si: 'on tente de la soulever' },
  E52: { ...E, t: 'Donne ta main. Un pas. Voilà.' },
  L11: { ...L, t: 'J’ai entendu du métal. C’était moi, monsieur ?', si: 'en route' },
  E53: { ...E, t: 'On en parlera demain.' },
  L12: { ...L, t: 'Elle est là. Elle est là.', si: 'elle se fige' },
  E54: { ...E, t: 'Je sais. Regarde-moi. Avance.' },
  L13: { ...L, t: 'Je peux rester debout ? Assise, j’ai peur.', si: 'à l’infirmerie' },
  Y10: { ...Y, t: 'C’est moi, la chaîne.' },
  Y11: { ...Y, t: 'Ils s’amusaient sans moi. J’ai voulu les enfermer. Un peu.' },
  E55: { ...E, t: 'Tu pleureras après. Là, tu me suis.' },
  Y12: { ...Y, t: 'Il est mort… à cause de moi ?', si: 'en route' },
  E56: { ...E, t: 'À cause d’elle. Baisse la tête et marche.', si: 'on lui répond ; elle ne renifle plus' },
  Y13: { ...Y, t: 'Je… peux plier les bandages.', si: 'à l’infirmerie' },
  // ── le collier
  S20: { ...S, t: 'Maintenant ! Venez !', si: 'il la tient' },
  A30: { ...A, t: 'Ça chatouille. Encore.', si: 'les dix premières secondes' },
  S21: { ...S, t: 'Dépêchez-vous ! Je suis pas Fen, moi !', si: 'à dix secondes' },
  A34: { ...A, t: 'Bon. Je m’ennuie.', si: 'à vingt secondes' },
  S22: { ...S, t: 'Devant ! Le nœud est devant !', si: 'on est derrière elle' },
  S23: { ...S, t: 'Mais flashez pas ! Je vois plus rien !' },
  A31: { ...A, t: 'Vous tremblez, docteur.', si: 'pendant que le cordon cède' },
  S24: { ...S, t: 'Eh, princesse. Souris.', si: 'sa main de métal rougeoie' },
  A32: { ...A, t: 'J’AI FINI DE COMPTER.', si: 'la vraie forme' },
  // ── la fuite
  E57: { ...E, t: 'La salle de musique ! On fait le tour !', si: 'devant le mur de pics, avec Simon' },
  E46: { ...E, t: 'La salle de musique. Faire le tour. Vite.', si: 'la même, seul' },
  S25: { ...S, t: 'Laissez-moi là… Vous êtes con ou quoi ?', si: 'on le porte' },
  E58: { ...E, t: 'T’es blessé. Donc tu te tais.' },
  E59: { ...E, t: 'Fen ! Pousse !', si: 'la clé est dans le cadenas' },
  // ── l'égale
  A33: { ...A, t: 'Encore toi.', si: 'Fen entre ; nulle part ailleurs' },
  E60: { ...E, t: 'Tout seul, j’y arriverai pas.', si: 'on tire la chaîne sans les autres' },
  Y20: { ...Y, t: 'C’est moi qui l’ai mise. Je vous aide.', si: 'l’autre fin' },
  E61: { ...E, t: 'Tous ! Tirez tous !' },
  L20: { ...L, t: 'Je suis très lourde. Pour une fois, ça sert !' },
  U20: { ...U, t: 'Il me reste un bras ! Il est bon !' },
  E62: { ...E, t: 'C’est bon, Fen. Lâche-la. On la tient.' },
  E63: { ...E, t: 'Cette porte s’est ouverte toute seule. Tu le sais.', si: 'devant la chambre d’Alice, au matin' },
  E64: { ...E, t: 'Tu vas rester là, hein.', si: 'elle hoche la tête, deux coups sur le plancher' },
  // ── Alice annonce où elle commence
  A40: { ...A, t: 'Je commence par la cantine.' }, A41: { ...A, t: 'Je commence par la bibliothèque.' }, A42: { ...A, t: 'Je commence par les toilettes.' }, A43: { ...A, t: 'Je commence par la cuisine.' }, A44: { ...A, t: 'Je commence par les salles de classe.' },
  A45: { ...A, t: 'Je commence par le hall.' }, A46: { ...A, t: 'Je commence par la musique.' }, A47: { ...A, t: 'Je commence par la réserve.' }, A48: { ...A, t: 'Je commence par les coulisses.' }, A49: { ...A, t: 'Je commence par chez moi.' },
  // ── les portes que l'on frappe
  X01: { ...X, t: 'C’est occupé !' }, X02: { ...X, t: 'Allez-vous-en, elle va nous entendre…' }, X03: { ...X, t: 'Vous êtes qui ? Vous êtes elle ?' }, X04: { ...X, t: 'Y a personne ! Y a personne…', si: 'Alice gratte à leur porte' },
};
// le compte : C01 à C20
NOMBRES.forEach((t, i) => { REPLIQUES['C' + String(i + 1).padStart(2, '0')] = { ...A, t: t + '.', si: 'le compte' }; });

export const OBJECTIFS = {
  fenetre: 'Ouvre la fenêtre à Fen', main: 'Soigne la main de Fen', gym: 'Va au gymnase', photo: 'Prends le groupe en photo', cours: 'COURS', cache: 'Cache-toi', usayuko: 'Ramène Usayuko à l’infirmerie', viande: 'Montre la viande à Alice', secours: 'Va à la sortie de secours', simon: 'Rejoins Simon dans les coulisses',
  scalpel: 'Prends ton scalpel à l’infirmerie', retour: 'Retourne voir Simon', attends: 'Attends qu’elle compte', collier: 'Coupe le collier d’Alice', cle: 'Ramasse la clé sur la scène', ouvre: 'Ouvre la sortie de secours', sors: 'Sors du gymnase', chaine: 'Ramasse la chaîne',
};
// aides, dans l'ordre, quand on n'avance pas (45, 90 et 150 s ; première étape : 30, 60 et 100 s)
export const AIDES = {
  fenetre: ['Quelqu’un tape à la vitre.', 'La fenêtre est au bout de la pièce.'], main: ['Approche-toi de sa main, à la fenêtre.'], gym: ['Le gymnase est au nord. Suis la musique.', 'Longe le couloir jusqu’au bout, puis à gauche.'], photo: ['Simon est près de la scène. Prends l’appareil.', 'Vise le groupe, puis prends la photo.'],
  usayuko: ['Il est au pied de la scène.', 'Va le chercher pendant qu’elle compte.', 'Pose-le, cache-toi, puis reprends-le.'], viande: ['Le frigo est contre le mur.', 'Ouvre-le, puis ouvre la porte.'], secours: ['La porte rouge, au fond du gymnase.', 'Vas-y pendant qu’elle cherche ailleurs.'], simon: ['La petite porte, à gauche de la sortie de secours.'],
  scalpel: ['Il est sur le plateau, près du frigo.'], retour: ['Simon t’attend dans les coulisses.', 'Dis-lui « On y va » quand tu es prêt.'], collier: ['Monte sur la scène. Mets-toi face à elle.'], cle: ['Elle est restée sur la scène. Vas-y quand Alice cherche.'], ouvre: ['Passe par la salle de musique.', 'Puis les coulisses, puis la petite porte.'],
};
export const GESTES = {
  soin: 'Maintiens {agir} : soigner.', viser: 'Clic droit : viser. Clic gauche : photo.', sortir: '{accroupi} : sortir.', souffle: 'Maintiens {courir} : retenir ton souffle.', poignee: 'Maintiens {agir} : tenir la poignée.', taper: 'Clic gauche : taper pour l’attirer.', caler: 'Maintiens {agir} : caler la porte.', claquer: '{agir} en passant une porte : la claquer.', poser: '{objet} : poser.', pic: 'Le sol craque : écarte-toi.',
};
// conseil donné après une mort, selon ce qui s'est vraiment passé (la cause vient de F.tue)
export const CONSEILS = {
  course: 'Une porte claquée la retarde. Une chaise, encore plus.', cachette_vue: 'Elle t’a vu entrer. Sème-la d’abord.', cachette_reprise: 'Elle se souvient de ta dernière cachette.', bruit: 'Elle t’a entendu. Retiens ton souffle quand l’œil est là.', sang: 'Le sang mène à toi. Bande-le avant de le porter.', porte: 'La porte était ouverte. Elle l’a remarqué.', poignee: 'Quand la poignée bouge, tiens-la.', pic: 'Quand le sol craque, fais un pas de côté.',
  flash: 'Aveuglée, elle frappe autour d’elle. Recule d’abord.', flashs: 'Trois flashs rapprochés, et ce n’est plus Alice.', vraie: 'Elle passe mal les petites portes.', compte: 'Quand elle compte, elle t’entend. Reste loin.', portant: 'Tu peux le poser, te cacher, puis revenir.', rond: 'Si tu tournes en rond, elle change de sens.', passage: 'Quand elle rentre, ne reste pas sur sa route.', collier: 'Attends son coup de griffe, puis avance.', cle: 'Pas devant elle. Pas pendant qu’elle mange.',
};
// la voix d'Alice suit sa colère : vexée, fâchée, furieuse, vraie forme. histoire.js appelle voixAlice(palier).
const VOIX_ALICE = ['alice', 'alice_casse', 'alice_double', 'alice_double'];
export const voixAlice = k => { for (const id in REPLIQUES) if (REPLIQUES[id].q === 'Alice') REPLIQUES[id].v = VOIX_ALICE[k] || 'alice'; };
// cartons de fin : {noms} et {r} sont remplis par fins.js
export const CARTONS = {
  debut: [['30 octobre.', 'Le bal d’Halloween de l’école.'], ['Tu es Elly, l’infirmier.', 'Ce soir, tu es de garde.']],
  fin: [['{noms}'], ['{autres}'], ['{r}'], ['Fen est ressortie des gravats, vivante.', 'Alice, personne ne l’a retrouvée.'], ['L’école a fermé jusqu’à Noël.', 'Tout le monde est parti au ski.']],
  cachee: [['Les quatre élèves ont dormi à l’infirmerie.'], ['Fen a gardé la porte d’Alice jusqu’à Noël.'], ['Après, tout le monde est parti au ski.', 'Fen aussi.'], ['La porte est restée toute seule.']],
};
const LETTRES = ['zéro', 'un', 'deux', 'trois', 'quatre', 'cinq', 'six', 'sept', 'huit', 'neuf', 'dix', 'onze', 'douze'];
export const sortisAvec = L => !L.length ? 'Elly est sorti seul.' : `Elly est sorti avec ${L.length > 1 ? L.slice(0, -1).join(', ') + ' et ' : ''}${L[L.length - 1]}.`;
export const restes = n => n >= 4 ? null : n === 3 ? 'On a sorti le quatrième des gravats. Vivant.' : 'On a sorti les autres des gravats. Vivants.';
export const ressortis = r => r >= 12 ? 'Les douze élèves cachés sont ressortis.' : r === 1 ? 'Sur douze élèves cachés, un seul est ressorti.' : r <= 0 ? 'Aucun des élèves cachés n’est ressorti.' : `Sur douze élèves cachés, ${LETTRES[r]} sont ressortis.`;

export const FEUILLES = {
  frigo: { titre: 'Un mot sur le frigo', l: ['POUR ALICE.', 'Ne pas toucher.', 'Oui, toi non plus.', '', 'Tant qu’elle mange, elle discute.', '— Elly'] },
  dossier: { titre: 'Le dossier d’Alice', l: ['ALICE', '', 'Taille : demander une échelle.', 'Vue : la lumière lui fait mal.', 'Ça la rend folle.', 'Ouïe : très bonne.', 'Elle sent les ombres. Rester dans le noir.', 'Quand elle rit, elle ment.', 'Une fois lancée, viser les petites portes.'] },
  programme: { titre: 'Le programme du bal', l: ['BAL D’HALLOWEEN', '20 h, citrouilles.', '21 h, photo.', '22 h, danse.', '', 'Quelqu’un a prévenu Alice ?', 'Pas moi.', 'Moi non plus.'] },
  consigne: { titre: 'La consigne de Miss Grace', l: ['La chaîne reste sur sa porte.', 'Elle tient Alice. Elle tiendrait Fen.', '', 'La clé reste au crochet.', 'Personne n’y touche.', '— Miss Grace'] },
  alice: { titre: 'Un mot écrit très droit', l: ['Je compte bien.', 'Je compte mieux que tout le monde.', 'Quand je compte, ils jouent.', 'Quand j’arrive à vingt,', 'il n’y a plus personne.'] },
  craie: { titre: 'La craie de Simon', l: ['| | |', '', 'ELLE TRICHE'] },
};
// ce qui reste dans le carnet, page « Ce que je sais »
export const INDICES = {
  frigo: 'Tant qu’Alice mange, elle discute.', dossier: 'Alice sent les ombres. Quand elle rit, elle ment.', programme: 'Personne n’a prévenu Alice, pour le bal.', consigne: 'La chaîne de sa porte tient Alice. Elle tiendrait Fen.', alice: 'À vingt, elle cherche.', craie: 'Elle triche en comptant.',
  code: 'Fen : deux coups, c’est oui. Un coup, c’est non.', photo: 'Sur la photo, une main tout en haut de la porte.', regle: 'Elle compte sur la scène, puis elle cherche.', refuge: 'Alice ne tue personne à l’infirmerie.', chaine: 'La chaîne d’Alice ferme la sortie de secours.', cle: 'La clé de la chaîne est au cou d’Alice.', plan: 'Simon lui saute dessus à « seize ». Je coupe le cordon.', frigy: 'C’est Frigy qui a mis la chaîne.',
};
// la note dépend de la fin : fins.js appelle choisitNote(id), et le local lit NOTE_AGETHA juste après
export let NOTE_AGETHA = 'Normalement, Frigy renonce. Fen entre à temps, et Alice retourne dormir. — A.';
export const NOTES_AGETHA = { ecole: NOTE_AGETHA, porte: 'Normalement, Frigy renonce. Et quelqu’un reste toujours près de la porte. — A.' };
export const choisitNote = id => { NOTE_AGETHA = NOTES_AGETHA[id] || NOTE_AGETHA; };
export const FINS = { ecole: 'Sous les gravats', porte: 'Devant la porte' };
