// Tous les textes de la cassette 08. Aucun import : outils/script_dialogues.mjs lit ce fichier tout seul.
// Règles : une réplique à la fois, douze mots au plus. On joue Simon, dans la tête d'Alice.
const S = { v: 'simon_avant', q: 'Simon', canal: 'moi' }, A = { v: 'alice', q: 'Alice' }, V = { v: 'fantome', q: 'Les voix' }, M = { v: 'miller', q: 'Miller' };
export const REPLIQUES = {
  // ── le seuil
  A01: { ...A, t: 'Tu es entré par où, bouffon ?', si: 'derrière la porte' }, S01: { ...S, t: 'Par toi. Tu dormais debout, la bouche ouverte.' }, A02: { ...A, t: 'L’éclat est au fond. Il ne veut pas qu’on avance.' }, S02: { ...S, t: 'Alors on avance. Donne ta main.' }, A03: { ...A, t: 'Si tu me lâches, je redeviens l’autre.', si: 'main dans la main' }, S03: { ...S, t: 'Je ne lâche pas.' },
  // ── la mauvaise main
  S04: { ...S, t: 'Tu as les doigts gelés.', si: 'dans le noir du couloir' }, A04: { ...A, t: 'Simon ? Pourquoi tu t’es arrêté ?', si: 'sa voix vient de devant' }, S05: { ...S, t: 'Je ne me suis pas arrêté. Je te tiens.' }, A05: { ...A, t: 'Non.' }, S06: { ...S, t: 'C’était la main de qui ?', si: 'il l’a lâchée' }, A06: { ...A, t: 'De ceux qui parlent. Reprends la mienne.' },
  // ── la chambre blanche
  A07: { ...A, t: 'C’est ma première chambre. Elle n’avait pas de poignée.', si: 'la chambre blanche' }, S07: { ...S, t: 'Il y a un levier, là-bas. Il me faut mes deux mains.' }, A08: { ...A, t: 'Fais vite. Ils parlent dès que tu lâches.' }, V01: { ...V, t: 'Il est parti.', si: 'quand on la lâche' }, V02: { ...V, t: 'Il ne reviendra pas te chercher.' }, V03: { ...V, t: 'Montre-lui ce que tu es.' }, A09: { ...A, t: 'Simon… dépêche-toi…' }, A10: { ...A, t: 'Tes yeux d’abord. Après, tes os.', si: 'juste avant de changer' }, S08: { ...S, t: 'Je suis là. Je te tiens.', si: 'il reprend sa main' }, A11: { ...A, t: 'Tu as été long.' },
  A12: { ...A, t: 'On me donnait un jouet quand j’étais sage.', si: 'le jouet sur le lit' }, S09: { ...S, t: 'Tu en as eu combien ?' }, A13: { ...A, t: 'Un.' },
  // ── le bal
  A14: { ...A, t: 'Le bal. Tu m’avais invitée.', si: 'la salle de bal' }, S10: { ...S, t: 'Et tu es venue avec des griffes.' }, A15: { ...A, t: 'Quand la musique s’arrête, on ne bouge plus.' }, A16: { ...A, t: 'Ils ont vu. Recommence, sans bouger.', si: 'il a bougé pendant le silence' }, A17: { ...A, t: 'Mon diadème. Je le croyais cassé.', si: 'le diadème' },
  // ── la mine
  A18: { ...A, t: 'Lui, je l’ai rêvé trop fort.', si: 'la mine' }, S11: { ...S, t: 'Miller. Le vrai dort, dehors.' }, A19: { ...A, t: 'Celui-là ne dort pas. Il écoute la pierre.' }, M01: { ...M, t: 'Alice… je croyais que t’étais morte.', si: 'il cherche' }, M02: { ...M, t: 'Ça a grincé. Par là.' }, M03: { ...M, t: 'Je vais creuser jusqu’à vous.' }, M04: { ...M, t: 'TROUVÉ.' }, S12: { ...S, t: 'Un treuil sur deux.', si: 'le premier treuil' }, S13: { ...S, t: 'La grille s’ouvre. Ta main !', si: 'le deuxième' },
  // ── l'éclat
  S14: { ...S, t: 'Je te fais toujours confiance. Et toi ?', si: 'devant l’éclat' }, A20: { ...A, t: 'Pourquoi toujours moi…' }, S15: { ...S, t: 'Ensemble. À trois.' }, V04: { ...V, t: 'Lâche-la, et tu rentres chez toi.', si: 'pendant qu’ils le cassent' }, S16: { ...S, t: 'Non.' }, V05: { ...V, t: 'Elle a déjà lâché, elle.' }, A21: { ...A, t: 'Simon… tu me fais mal. Lâche.' },
  A22: { ...A, t: 'Tu as lâché.', si: 'une seconde a suffi' }, S17: { ...S, t: 'Une seconde ! Juste une seconde !' },
  A23: { ...A, t: 'Il est cassé. On rentre ?', si: 'il n’a pas lâché' }, S18: { ...S, t: 'On rentre. Reste contre moi.' },
  // ── le retour
  A24: { ...A, t: 'Simon ?', si: 'une voix, loin derrière' }, A25: { ...A, t: 'Simon, attends-moi !' }, S19: { ...S, t: 'Tu as les doigts gelés…', si: 'devant la sortie' }, A26: { ...A, t: 'Avance, bouffon.', si: 'celle qu’il tient' }, A27: { ...A, t: 'C’est à moi, cette porte !', si: 'elle le poursuit' },
};
export const OBJECTIFS = { main: 'Prends la main d’Alice', couloir: 'Avance, sans lâcher sa main', lacheLa: 'Ce n’est pas sa main. Lâche !', reprends: 'Reprends la main d’Alice', levier: 'Tire le levier de la chambre', sas: 'Passe la porte avec Alice avant qu’elle se ferme', bal: 'Traverse le bal. Ne bouge pas dans le silence', diademe: 'Ramasse le diadème, ensemble', balP: 'Ouvre la porte du fond, ensemble', treuils: 'Tourne les deux treuils (0/2)', treuils1: 'Tourne les deux treuils (1/2)', grille: 'Passe la grille avec Alice', eclat: 'Cassez l’éclat, sans lâcher sa main', sors: 'Cours jusqu’à la sortie !', rentre: 'Ramène-la à la sortie', libere: 'Dégage-toi !' };
export const PISTES = { main: 'E sur Alice. G pour lâcher sa main, ou la reprendre.', levier: 'Le levier est sur le mur de gauche. Il faut lâcher Alice.', sas: 'La porte reste ouverte quelques secondes. Prends Alice, puis passe.', bal: 'La porte est tout au fond. Le diadème est sur l’estrade.', diademe: 'Il est sur l’estrade, à droite.', treuils: 'Un treuil à gauche au fond, un autre à droite près de l’entrée.', treuils1: 'L’autre treuil est de l’autre côté de la mine.', eclat: 'Tiens la main d’Alice, puis garde E sur l’éclat.' };
export const LETTRES = { mur: { titre: 'Écrit sur le mur', l: ['SUJET 01', '', 'Ne pas la regarder longtemps.', 'Ne pas lui parler gentiment.', 'Ne jamais, jamais', 'lui donner la main.', '', '(elle s’y habitue)'] } };
export const INDICES = { main: 'Tant que je tiens sa main, les voix se taisent.', fausse: 'Dans le noir, j’ai tenu une autre main que la sienne.', mur: 'On interdisait de lui donner la main.', jouet: 'Elle n’a eu qu’un seul jouet.', miller: 'Miller n’est qu’un souvenir. Il tue quand même.', froide: 'La main que je ramène est gelée.' };
export const CARTONS = [['13 décembre. Il neige sur ce qui reste de la ville.'], ['Tu es Simon.', 'Alice s’est endormie debout. Tu es entré.']];
export const CARTONS_FIN = {
  lachee: [['Simon est ressorti tout seul.', 'L’éclat était entier.'], ['La porte s’est rouverte derrière lui.'], ['Depuis, Alice ne dort plus.']],
  tenue: [['Simon est ressorti en tenant une main.', 'Ce n’était pas celle d’Alice.'], ['Il a mis trois jours à rouvrir les doigts.'], ['Alice est restée dedans, avec l’éclat.', 'Celle du dehors sourit beaucoup plus.']],
};
export const AIDES = { change: 'Ne la laisse jamais seule longtemps. Reprends sa main avec E ou G.', main: 'Quand la voix vient d’ailleurs que la main, lâche.', pris: 'Miller entend tout. Tourne le treuil, puis éloigne-toi avec Alice.', vraie: 'Ne t’arrête pas. Toutes les portes sont ouvertes.', cachette: 'Il t’a vu entrer.' };
export let NOTE_AGETHA = 'Normalement, il ne lâche pas. Ils cassent l’éclat à deux, et elle ressort avec lui. — A.';
export const FINS = { lachee: 'Une seconde', tenue: 'Les doigts gelés' };
