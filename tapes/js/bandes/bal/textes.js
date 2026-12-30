// Tous les textes de la cassette 02. Répliques : douze mots au plus. v : voix (babil.js), q : qui parle, si : condition en clair.
const B = { v: 'bleuette', q: 'Bleuette' }, S = { v: 'simon_avant', q: 'Simon' }, L = { v: 'lysia', q: 'Lysia' }, U = { v: 'usayuko', q: 'Usayuko' }, E = { v: 'elly', q: 'Elly' }, G = { v: 'grace', q: 'Miss Grace' }, A = { v: 'alice', q: 'Alice' }, F = { v: 'fen', q: 'Fen' }, Y = { v: 'frigy', q: 'Frigy' };
export const REPLIQUES = {
  // ── le bal
  L01: { ...L, t: 'Bouh ! Alors, on a eu peur ?' }, B01: { ...B, t: 'Même pas. Tu as vu tes tresses ?' },
  S01: { ...S, t: 'Bleuette ! Enfin ! On t’attendait pour la photo.' }, S02: { ...S, t: 'Tiens, prends l’appareil. Moi, je fais le beau.' }, B02: { ...B, t: 'Serrez-vous un peu.' },
  S03: { ...S, t: 'Alors ? Je suis beau ?' }, B03: { ...B, t: 'C’est qui, derrière ? Tout au fond.' }, L02: { ...L, t: 'Personne n’est aussi grand, ici.' }, S04: { ...S, t: 'Un prof déguisé. Ou une citrouille sur un balai.' },
  U01: { ...U, t: 'Bleuette ? Elly n’a plus de pansements.' }, U02: { ...U, t: 'Tu lui en portes ? L’infirmerie, à côté du grand hall.' }, B04: { ...B, t: 'J’y vais. Gardez-moi du punch.' },
  B05: { ...B, t: 'Une invitation. Sans nom.', si: 'ramassée au stand de maquillage' }, B06: { ...B, t: 'Quelqu’un a oublié d’inviter quelqu’un.' }, B07: { ...B, t: 'Voilà. Comme ça, personne n’est oublié.', si: 'glissée sous la porte d’Alice' },
  B08: { ...B, t: 'Il y a quelqu’un, là-bas ?', si: 'au bout du couloir d’Alice' }, B09: { ...B, t: 'Je n’entre pas là.', si: 'devant le couloir d’Alice, avant minuit' },
  Y01: { ...Y, t: 'Tu verras, à minuit. On va bien rire.', si: 'près de la sortie de secours, pendant le bal' }, B15: { ...B, t: 'Frigy… Tu as fait quoi ?' }, Y02: { ...Y, t: 'Rien. Enfin… presque rien.' },
  // ── l'infirmerie
  E01: { ...E, t: 'Mes pansements ! Tu me sauves la soirée.' }, B10: { ...B, t: 'Quelqu’un dansait dans le couloir d’Alice.', si: 'on l’a vue' }, B11: { ...B, t: 'Pourquoi il est tout noir, le couloir du fond ?', si: 'on n’a rien vu' },
  E02: { ...E, t: 'C’est chez Alice. Elle adore danser.' }, E03: { ...E, t: 'Mais elle ne supporte pas qu’on l’oublie.' }, E04: { ...E, t: 'Le soir du bal, Fen vient lui tenir compagnie.' }, B12: { ...B, t: 'Et sa porte est fermée ?' }, E05: { ...E, t: 'Bien sûr. Personne ne va là-bas.' }, E06: { ...E, t: 'File, tu vas rater la dernière danse.' },
  E07: { ...E, t: 'Je vais voir Miss Grace. Toi, retrouve les autres.', si: 'on est encore à l’infirmerie quand la musique se coupe' },
  G01: { ...G, canal: 'hp', t: 'Votre attention. Restez calmes. Alice est sortie de sa' }, B13: { ...B, t: 'La musique s’est arrêtée.' }, B14: { ...B, t: 'Simon ? Lysia ?' },
  // ── la règle
  A01: { ...A, t: 'Un bal n’est pas un bal sans la princesse Alice.' }, A02: { ...A, t: 'Vous avez oublié de m’inviter.' }, A02b: { ...A, t: 'Une seule personne m’a invitée. Une seule.', si: 'l’invitation a été glissée' }, A03: { ...A, t: 'On va danser. Quand la musique s’arrête, plus personne ne bouge.' },
  A04: { ...A, t: 'Toi. Tu as bougé.' }, S05: { ...S, t: 'Hé ! Par ici !' }, S06: { ...S, t: 'Cours, Bleuette !' }, S07: { ...S, t: 'Pars ! Je la retiens !', si: 'depuis le gymnase, quand on est dans le couloir' }, B26: { ...B, t: 'Simon ?', si: 'le noir l’a pris' },
  A05: { ...A, t: 'Tu m’as marché sur le pied.' }, A06: { ...A, t: 'Encore. En rythme, cette fois.' },
  // ── le haut-parleur
  E10: { ...E, canal: 'hp', t: 'Bleuette ? C’est Elly. Je me suis enfermée à la direction.' }, E11: { ...E, canal: 'hp', t: 'Fen arrive. Elle seule peut arrêter Alice.' }, E12: { ...E, canal: 'hp', t: 'Elle est dehors, derrière la sortie du gymnase.' }, E13: { ...E, canal: 'hp', t: 'Ouvre-lui. Et si la musique s’arrête, ne bouge plus.' },
  F01: { ...F, t: 'Ouvre… C’est fermé, de mon côté.' }, B20: { ...B, t: 'C’est fermé à clé !' }, F02: { ...F, t: 'Il faut la clé. Vite. Avant minuit.' }, B21: { ...B, t: 'Frigy… Elle a fermé pour nous faire peur.' }, B22: { ...B, t: 'La clé est chez Alice.' },
  A10: { ...A, t: 'Qui est entré chez moi ?' }, A11: { ...A, t: 'Tu veux jouer ? D’accord.' }, B23: { ...B, t: 'Elle est repartie.' }, B24: { ...B, t: 'Les portes rouges se sont fermées.' },
  E14: { ...E, canal: 'hp', t: 'Alice va là où la valse joue.', si: 'on part chercher la clé' }, E15: { ...E, canal: 'hp', t: 'Remets-la ailleurs : à la cantine, ou en musique.' },
  E20: { ...E, canal: 'hp', t: 'Les ombres qui dansent… Ce sont les élèves.' }, E21: { ...E, canal: 'hp', t: 'Ne les frôle pas. Elle le sentirait.' }, B25: { ...B, t: 'Simon… C’est toi ?', si: 'la première ombre que l’on voit de près' },
  E30: { ...E, t: 'C’est toi ? Je ne peux pas ouvrir. Pas avant Fen.', si: 'on frappe à la direction, la nuit' }, E31: { ...E, t: 'Ne reste pas là ! Elle t’entend !' },
  // ── chez Alice : ce que l'on regarde
  B40: { ...B, t: 'Deux assiettes. Une seule a servi.' }, B41: { ...B, t: 'Sa robe de bal. Elle est devenue trop grande.' }, B42: { ...B, t: 'Elle se mesurait ici. Ça continue jusqu’au plafond.' }, B43: { ...B, t: 'Tous les jours sont barrés. Sauf ce soir.' }, B44: { ...B, t: 'Un, deux, trois. Elle a appris toute seule.' }, B45: { ...B, t: 'Voilà. Cette fois, quelqu’un t’invite.', si: 'l’invitation posée à la place vide' }, F03: { ...F, t: 'Je t’entends ! Tourne la clé !' }, F04: { ...F, t: 'Encore ! Elle est dure !' }, F05: { ...F, t: 'Le dernier tour ! Vas-y !' },
  // ── les fins
  F10: { ...F, t: 'Alice ! Ça suffit. On rentre.' }, A20: { ...A, t: 'Il est minuit passé, Fen.' }, F11: { ...F, t: 'Bleuette… cours.' }, B30: { ...B, t: 'Fen ?' },
  A30: { ...A, t: 'Tu m’as invitée.' }, A31: { ...A, t: 'Personne ne m’invite jamais.' }, A32: { ...A, t: 'Une chanson. La porte reste ouverte une chanson.' }, B31: { ...B, t: 'Sortez ! Tous ! Vite !' }, F12: { ...F, t: 'Alice… tu trembles.', si: 'fin cachée' },
};
// verbe + chose + lieu, six mots environ. Un seul à la fois.
export const OBJECTIFS = {
  simon: 'Rejoins Simon près de la scène', photo: 'Prends la photo du groupe', pansements: 'Porte les pansements à l’infirmerie', retour: 'Retourne au bal', immobile: 'Ne bouge plus', sors: 'Sors du gymnase', cours: 'COURS', cache: 'Cache-toi',
  secours: 'Ouvre la sortie de secours du gymnase', mot: 'Lis le mot sur la porte', cle: 'Prends la clé dans la chambre d’Alice', rapporte: 'Rapporte la clé au gymnase', ouvre: 'Ouvre la sortie de secours', dehors: 'Sors dehors',
};
// aides : la première à 45 s, la deuxième à 90 s, la dernière à 150 s sans avancer
export const AIDES = {
  simon: ['Les portes du gymnase sont devant toi.', 'Simon est près de la scène, au milieu du gymnase.'], photo: ['Mets-toi devant la scène, face au groupe.', 'Vise le groupe, puis prends la photo.'],
  pansements: ['L’infirmerie est de l’autre côté de l’école.', 'Prends le couloir à gauche en sortant du gymnase, puis fais le tour.', 'Longe le grand hall. L’infirmerie est tout au bout, à droite.'], retour: ['Refais le chemin en sens inverse.', 'Le gymnase est au nord, dans le long couloir.'],
  sors: ['Les portes du gymnase sont ouvertes.'], cache: ['Les casiers ouverts, les armoires, les nappes.', 'Elle ne doit pas te voir entrer.'],
  secours: ['La sortie de secours est au fond du gymnase, à côté des gradins.', 'C’est la porte rouge, dans le mur du fond.'], mot: ['Le mot est collé sur la porte rouge.', 'Vise le papier, sur la sortie de secours.'],
  cle: ['Le couloir d’Alice est au bout à gauche du long couloir.', 'La chambre est tout au fond du couloir violet.', 'La clé brille sur le tapis, près de la porte.'],
  rapporte: ['Une porte du couloir d’Alice mène aux coulisses.', 'Les coulisses mènent au gymnase. Le long couloir aussi.', 'Le flash efface les ombres.'], ouvre: ['La sortie de secours est au fond du gymnase.', 'Il faut trois tours. Tu peux lâcher entre deux.', 'Une platine, loin d’ici, l’attire.'], dehors: ['La porte est ouverte.'],
};
// ce que Bleuette a compris (le carnet)
export const INDICES = {
  photo: 'Sur la photo, quelqu’un de très grand se tient au fond.', invitation: 'Une invitation est restée sans nom, au stand de maquillage.', couloir: 'Une silhouette dansait au bout du couloir d’Alice.', fen: 'Le soir du bal, Fen garde Alice. Sa porte devait être fermée.', regle: 'Quand la musique s’arrête, plus personne ne bouge.', mot: 'Frigy a fermé la sortie pour nous faire peur. La clé est chez Alice.', registre: 'Alice ne voit rien quand elle danse. Quand la musique s’arrête, elle voit tout.', pochette: 'La valse est à elle. Où on la joue, elle vient.', programme: 'L’an dernier, on a rayé Alice du bal. Personne ne le lui a dit.', table: 'Alice a mis une deuxième assiette. Elle attend une invitation.', elly: 'Elly est enfermée à la direction.', platine: 'Alice va là où la valse joue. Il y a trois platines.', ombres: 'Les ombres sont les élèves. Les frôler prévient Alice. Le flash les écarte.',
};
// ce qui traîne et que l'on peut lire : chaque feuille apprend une chose utile
export const FEUILLES = {
  registre: { titre: 'Le registre de l’infirmerie', l: ['Alice, il y a trois ans : 1 m 48.', 'A dansé toute la nuit.', 'Alice, l’an dernier : 2 m 05.', 'Ne tient plus dans le lit.', '', 'Elle danse les yeux fermés.', 'Mais si la musique s’arrête,', 'elle voit tout. Ne plus bouger !', 'Elly'] },
  pochette: { titre: 'Une pochette de disque', l: ['LA VALSE D’ALICE', '', 'Où on la joue, elle vient.', 'Ne JAMAIS la passer', 'le soir du bal !', 'Miss Grace'] },
  programme: { titre: 'Le programme de l’an dernier', l: ['BAL D’HALLOWEEN', '20 h : concours de citrouilles', '22 h : ~~Alice danse pour nous~~', 'Minuit : dernière danse', '', 'Trop grande pour la scène.', 'Et personne ne l’a invitée.', 'Qui le lui dit ? Pas moi.'] },
};
export const GESTES = {
  photo: k => `L’appareil photo : ${k}. Il se recharge en douze secondes.`, silence: 'La musique s’arrête : ne plus faire un pas. Tourner la tête ne risque rien.', danse: 'Quand la musique joue, Alice danse les yeux fermés. Ne pas la frôler.', cache: 'Se cacher sans être vue.', platine: 'Poser le bras sur une platine : Alice y va.', bas: 'Accroupie, on ne m’entend presque pas.',
};
// conseil donné après une mort, selon ce qui s'est vraiment passé
export const CONSEILS = { mouvement: 'Quand la musique ralentit, arrête-toi avant la dernière note.', contact: 'Tu étais trop près d’elle. Même les yeux fermés, elle te sent.', ombre: 'Une ombre l’a prévenue. Le flash les efface.', cachette: 'Elle t’avait vue te cacher. Sème-la d’abord.', bruit: 'Elle t’a entendue. Accroupie, tu ne fais presque pas de bruit.' };
export const CARTONS = {
  debut: [['31 octobre.', 'Le bal de l’école.'], ['Tu es Bleuette.', 'Ce soir, tu es un vampire.']],
  minuit: [['Bleuette s’en est sortie.'], ['Alice a fini sa danse.', 'Il n’y a plus d’école pour la retenir.']],
  invitation: [['Bleuette s’en est sortie.'], ['Huit élèves ont pu sortir avec elle.']],
};
export const NOTE_AGETHA = 'Normalement cette porte est ouverte. Fen entre, elle ramène Alice dans sa chambre. Un tour de clé, ça change tout. — A.';
export const FINS = { minuit: 'Minuit passé', invitation: 'L’invitation' };
