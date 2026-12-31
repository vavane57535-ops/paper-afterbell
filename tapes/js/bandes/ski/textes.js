// Tous les textes de la cassette 03. Aucun import : outils/script_dialogues.mjs lit ce fichier tout seul.
// Règles : une réplique à la fois, douze mots au plus. Fen et ∆iden n'ont aucune réplique : ni l'un ni l'autre ne parle.
const H = { v: 'shoda', q: 'Shoda' }, S = { v: 'simon_avant', q: 'Simon' }, L = { v: 'lysia', q: 'Lysia' }, U = { v: 'usayuko', q: 'Usayuko' }, E = { v: 'elly', q: 'Elly' }, W = { v: 'werewolf', q: 'Werewolf' };
export const REPLIQUES = {
  // ── le bus
  S01: { ...S, t: 'Shoda… t’es sûre que tu veux y aller ?', si: 'au début, dans le bus' },
  H01: { ...H, t: 'Fen court vite, mais elle parle pas. Faut lui écrire l’adresse.' },
  L01: { ...L, t: 'Elle t’attend à la cabane. Suis les rubans rouges.' },
  E01: { ...E, t: 'Évite la clairière tant que ça brille. Là-haut, ça tire.' },
  H02: { ...H, t: 'Je suis une ombre. Personne me voit.' },
  U01: { ...U, t: 'Elle a pas besoin de te voir. Elle suit les traces.', si: 'le mot « elle » : Werewolf' },
  U02: { ...U, t: 'Sur la roche et dans l’eau, t’en laisses pas.' },
  U03: { ...U, t: 'Au retour, prends le ruisseau. Sinon tu la ramènes ici.', carnet: true },
  S02: { ...S, t: 'Reviens, hein.' }, S03: { ...S, t: 'Ça devait être des vacances.', si: 'on lui reparle' }, L02: { ...L, t: 'J’ai compté les biscuits. Il en reste quatre.', si: 'on lui reparle' }, U04: { ...U, t: 'Dans l’eau, t’en laisses pas. Oublie pas.', si: 'on lui reparle' }, E02: { ...E, t: 'Si ça brille, tu te caches. Si ça claque, tu cours.', si: 'on lui reparle' },
  H03: { ...H, t: 'Route 99, kilomètre 14. Voilà. C’est là qu’on est.', si: 'le panneau est lu' },
  H00: { ...H, t: 'L’adresse d’abord. Le panneau est au bord de la route.', si: 'on part sans avoir lu le panneau' },
  H04: { ...H, t: 'Bon. La cabane, maintenant.', si: 'le mot est écrit' },
  // ── la forêt
  H05: { ...H, t: 'C’est pas un ours, ça.', si: 'les premières traces de Werewolf' },
  H06: { ...H, t: 'Mes pas. Elle va les voir.', si: 'elle trouve la piste' },
  W01: { ...W, t: 'Cache-cache… sauf que cette fois on va jouer avec mes règles…', si: 'première fois qu’elle suit la piste' },
  W04: { ...W, t: 'Ça sent encore chaud.' }, W05: { ...W, t: 'Des petits pas. Tout petits.' }, W06: { ...W, t: 'Où t’es passée ?', si: 'la piste s’arrête' }, W07: { ...W, t: 'Arrête de tourner.', si: 'on lui tourne autour' }, W08: { ...W, t: 'Sors. Je sais que t’es là.', si: 'on reste caché trop longtemps' }, W09: { ...W, t: 'Trouvée.', si: 'elle tire Shoda de sa cachette' },
  // ── la clairière
  H07: { ...H, t: 'Ça brille, là-haut. Pas bouger.', si: 'premier éclat de la lunette' },
  H08: { ...H, t: 'Ça recharge. Maintenant.', si: 'premier clic du fusil' },
  H09: { ...H, t: 'Des tas de neige tout ronds. Bizarre.', si: 'premier piège vu de près' },
  // ── la cabane
  H10: { ...H, t: 'Fen ! T’as un pansement neuf, dis donc.', si: 'on arrive à la cabane' },
  H11: { ...H, t: 'Tiens. Tu cours à l’école et tu donnes ça.' },
  H12: { ...H, t: 'Le mot ! Reste là, Fen. Bouge pas, je reviens.', si: 'un tir, une bourrasque : le mot s’envole' },
  // ── la grotte
  H13: { ...H, t: 'Dans une grotte. Évidemment.' },
  H14: { ...H, t: 'Ça pue le chien mouillé.', si: 'au fond' },
  H15: { ...H, t: 'Je l’ai.', si: 'le mot est ramassé' },
  H16: { ...H, t: 'Elle rentre. Elle rentre chez elle.', si: 'des pas dans l’entrée' },
  W02: { ...W, t: 'Quel honneur… de me ramener de la nourriture en bon état…', si: 'elle renifle devant la cachette' },
  // ── la cabane, vide
  H17: { ...H, t: 'Fen ?' }, H18: { ...H, t: 'Du sang. Et ses pas. Elle a dû filer.', si: 'devant la cabane vide' }, H19: { ...H, t: 'Sans le mot.' },
  W03: { ...W, t: 'VOUS !!!', si: 'elle est derrière' },
  // ── le lac et le retour
  H20: { ...H, t: 'La glace. Elle est trop lourde pour la glace.' },
  H21: { ...H, t: 'Le ruisseau part d’ici.', si: 'de l’autre côté du lac' },
  H22: { ...H, t: 'J’ai laissé des traces jusqu’ici…', si: 'elle remet le pied dans la neige' },
  H23: { ...H, t: 'Elle est ressortie.', si: 'un hurlement, derrière' },
  // ── les fins
  S10: { ...S, t: 'T’es revenue ! Alors ? Fen est partie ?' }, H30: { ...H, t: 'Oui.' }, L10: { ...L, t: 'Avec le mot ?' }, H31: { ...H, t: '… Non.', si: 'elle le sort de sa poche' },
  U10: { ...U, t: 'Shoda. T’es rentrée par où ?' }, H32: { ...H, t: 'Par la forêt.', si: 'fin « traces »' }, H33: { ...H, t: 'Par le ruisseau.', si: 'fin « hiver »' },
  E10: { ...E, t: 'Alors on attend.' }, S11: { ...S, t: 'Ils vont venir quand même. Hein ?', si: '5 janvier' }, L11: { ...L, t: 'C’est l’heure où ils devaient arriver.', si: '9 janvier' }, U11: { ...U, t: 'La batterie est morte.', si: '12 janvier' }, S12: { ...S, t: 'Maman, j’ai froid…', si: 'dernière image' },
};
export const CARTONS = [['Une route de montagne.', 'Nuit du 3 janvier.'], ['Les bus sont coincés depuis treize jours.', 'Personne ne sait où ils sont.']];
export const CARTONS_FIN = { traces: ['Au matin, il n’y avait plus personne dans le bus.'], hiver: ['On a retrouvé les bus au printemps.'] };
export const OBJECTIFS = {
  panneau: 'Sors lire le panneau de la route', ecris: 'Écris l’adresse sur le mot', foret: 'Suis les rubans rouges jusqu’à la cabane', clairiere: 'Traverse la clairière sans te faire viser', donne: 'Donne le mot à Fen',
  mot: 'Rattrape le mot', grotte: 'Trouve le mot au fond de la grotte', cache: 'Cache-toi !', sors: 'Sors sans faire de bruit', fen: 'Rapporte le mot à Fen', lac: 'Cours sur le lac !', bus: 'Rentre au bus', degage: 'Dégage-toi du piège !',
};
export const LETTRES = {
  panneau: { titre: 'Un panneau à moitié sous la neige', l: ['ROUTE 99', 'COL DES SAPINS', 'km 14'] },
  mot: { titre: 'Le mot', l: ['Les bus sont ici :', 'route 99, km 14.', 'On est vivants.', 'Venez vite.', '', 'Shoda'] },
  carnet: { titre: 'Un carnet gelé', l: ['Troisième nuit.', 'Elle suit mes pas.', 'J’ai marché dans', 'le ruisseau, elle est', 'passée sans me voir.', '', 'Demain je rentre.'] },
};
// ce qui reste dans le carnet, page « Ce que je sais »
export const INDICES = { traces: 'Werewolf suit les pas dans la neige.', ruisseau: 'Dans l’eau et sur la roche, on ne laisse pas de traces.', lunette: 'Quand la lunette s’éteint, ∆iden recharge.', pieges: 'Les tas de neige tout ronds cachent des pièges.', carnet: 'Un randonneur est mort dans la grotte.', glace: 'La glace du lac ne porte pas Werewolf.' };
export const AIDES = { loup: 'Marche sur la roche : elle perd ta trace.', tir: 'Avance seulement quand la lunette s’éteint.', piege: 'Contourne les tas de neige tout ronds.', glace: 'Ne t’arrête pas sur la glace.', trouvee: 'Une cachette ne sert à rien si tes pas y mènent.' };
export let NOTE_AGETHA = 'Normalement, Fen part avec le mot. Les secours arrivent le 9. — A.';
export const NOTES_AGETHA = { hiver: NOTE_AGETHA, traces: 'Normalement, elle rentre par le ruisseau. Et le mot est déjà loin. — A.' };
export const choisitNote = id => { NOTE_AGETHA = NOTES_AGETHA[id] || NOTE_AGETHA; };
export const FINS = { traces: 'Elle a suivi tes traces', hiver: 'Personne n’est venu' };
