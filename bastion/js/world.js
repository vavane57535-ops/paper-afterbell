// Statuts, reliques, potions, ennemis, rencontres, événements. Données + petits effets.
// Crochets : start, turnStart, turnEnd, play, hurt, allyHurt, kill, combatEnd, pickup → (x, n, arg)
export const ST = {
  str: { n: 'Force', ic: 'poing', g: 1, d: 'Ses attaques infligent {n} dégâts de plus par coup.' },
  dex: { n: 'Agilité', ic: 'plume', g: 1, d: 'Ses cartes donnent {n} Blocage de plus.' },
  vuln: { n: 'Vulnérable', ic: 'fissure', g: 0, dec: 1, d: 'Subit 50 % de dégâts d’attaque en plus. {n} tour(s).' },
  weak: { n: 'Affaibli', ic: 'chaine', g: 0, dec: 1, d: 'Inflige 25 % de dégâts d’attaque en moins. {n} tour(s).' },
  frail: { n: 'Fragile', ic: 'papier', g: 0, dec: 1, d: 'Gagne 25 % de Blocage en moins. {n} tour(s).' },
  tar: { n: 'Goudron', ic: 'goutte', g: 0, d: 'Perd {n} PV au début de son tour, sans que le Blocage protège. Puis diminue de 1.' },
  doubt: { n: 'Doute', ic: 'bulle', g: 0, d: 'S’il atteint ses PV restants, l’ennemi abandonne le combat.' },
  mark: { n: 'Viseur', ic: 'cible', g: 0, d: 'Les {n} prochains coups sur cette cible sont critiques (+50 %).' },
  stun: { n: 'Étourdi', ic: 'spirale', g: 0, d: 'Passe son prochain tour.' },
  thorns: { n: 'Épines', ic: 'epine', g: 1, d: 'Renvoie {n} dégâts à chaque coup reçu.' },
  plate: { n: 'Blindage', ic: 'bouclier', g: 1, d: 'Gagne {n} Blocage à la fin de son tour.' },
  evade: { n: 'Esquive', ic: 'plume', g: 1, d: 'Annule totalement les {n} prochains coups.' },
  ritual: { n: 'Obsession', ic: 'flamme', g: 1, d: 'Gagne {n} Force à la fin de chaque tour.' },
  regen: { n: 'Régénération', ic: 'coeur', g: 1, d: 'Récupère {n} PV à la fin de son tour, puis diminue de 1.' },
  resil: { n: 'Résilience', ic: 'etoile', g: 1, d: 'Annule les {n} prochains malus.' },
  silence: { n: 'Silence', ic: 'croix', g: 0, d: 'Pioche {n} carte(s) de moins au prochain tour.' },
  elan: { n: 'Élan', ic: 'vent', g: 1, d: '+1 par carte jouée. Nourrit les cartes de Simon. Divisé par deux à la fin du tour.' },
  rage: { n: 'Rage', ic: 'flamme', g: 1, d: '+{n} dégâts par coup. Baisse de 2 à la fin du tour.' },
  calib: { n: 'Calibrage', ic: 'engrenage', g: 1, d: 'Les drones font {n} de plus.' },
  star: { n: 'Étoiles', ic: 'etoile', g: 1, d: '+1 par Compétence jouée. Paie les cartes à étoiles.' },
  batt: { n: 'Batterie', ic: 'batterie', g: 1, d: 'Charge électrique (12 au maximum). Paie les cartes à batterie.' },
  pain: { n: 'Douleur', ic: 'eclat', g: 0, d: 'À la fin de ton tour, perds la moitié de cette Douleur en PV.' },
  cafard: { n: 'Increvable', ic: 'bouclier', g: 1, d: 'Perdre des PV donne {n} Blocage.', h: { lose: (x, n) => x.block(n, null, 1) } },
  musique: { n: 'Musique à fond', ic: 'note', g: 1, d: '+{n} Élan au début du tour.', h: { turnStart: (x, n) => x.me('elan', n) } },
  instinct: { n: 'Instinct', ic: 'oeil', g: 1, one: 1, d: 'Attaques +50 %. Perd 2 PV à la fin du tour.', h: { turnEnd: x => x.lose(2) } },
  avance: { n: 'Dix pas d’avance', ic: 'eclair', g: 1, d: 'Toutes les 4 cartes jouées : +1 mana, pioche 1.', h: { play: (x, n) => { if (x.c.played % 4 === 0) { x.mana(n); x.draw(n); } } } },
  aduz: { n: 'Prothèse d’Aduz', ic: 'engrenage', g: 1, d: 'Chaque coup applique {n} Goudron.' },
  piquant: { n: 'Me touche pas', ic: 'epine', g: 1, d: 'Les agresseurs prennent {n} Goudron par coup ce tour-ci.' },
  vide: { n: 'Corps vide', ic: 'losange', g: 1, one: 1, d: '1 Esquive un tour sur deux.', h: { turnStart: x => { if (x.s.combat.turn % 2 === 0) x.me('evade', 1); } } },
  pacte: { n: 'Le pacte', ic: 'fragment', g: 1, one: 1, d: 'Le Goudron des ennemis ne diminue plus.' },
  intouch: { n: 'Intouchable', ic: 'plume', g: 1, one: 1, d: 'Aucun PV perdu au tour d’avant : +1 mana, pioche 1.', h: { turnStart: x => { if (x.s.combat.turn > 1 && !x.c.lostHp) { x.mana(1); x.draw(1); } } } },
  hyper: { n: 'Hyperactif', ic: 'eclair', g: 1, d: 'Gagner de la Rage donne {n} Blocage.' },
  tenace: { n: 'Fureur tenace', ic: 'flamme', g: 1, one: 1, d: 'La Rage ne baisse plus.' },
  amis: { n: 'Pas mes amis', ic: 'coeur', g: 1, d: 'Toi ou un allié blessé : +{n} Rage et 5 dégâts à l’agresseur.', h: { hurt: (x, n, a) => { x.me('rage', n); if (a.src && a.src.hp > 0) x.g.hurt(a.src, 5, { src: x.p }); }, allyHurt: (x, n, a) => { x.me('rage', n); if (a.src && a.src.hp > 0) x.g.hurt(a.src, 5, { src: x.p }); } } },
  newton: { n: 'Fluide non newtonien', ic: 'goutte', g: 1, d: 'Les coups de plus de 8 dégâts sont réduits de {n}.' },
  pioche: { n: 'Pioche +', ic: 'livre', g: 1, d: 'Pioche {n} carte(s) de plus par tour.' },
  piochep: { n: 'Prochaine pioche', ic: 'livre', g: 1, d: '+{n} cartes au prochain tour.' },
  manap: { n: 'Mana en réserve', ic: 'losange', g: 1, d: '+{n} mana au prochain tour.' },
  manaup: { n: 'Cœur étoilé', ic: 'etoile', g: 1, d: '+{n} mana à chaque tour.' },
  stratege: { n: 'Stratège', ic: 'livre', g: 1, one: 1, d: 'Les drones agissent aussi au début du tour.' },
  fronde: { n: 'Lanceur amélioré', ic: 'caillou', g: 1, d: 'Cailloux et Pétards : +{n} dégâts.' },
  lactee: { n: 'Voie lactée', ic: 'etoile', g: 1, d: '+{n} Étoile au début du tour.', h: { turnStart: (x, n) => x.me('star', n) } },
  lacher: { n: 'Ne rien lâcher', ic: 'bouclier', g: 1, d: 'Caillou ou Pétard joué : {n} Blocage.', h: { play: (x, n, c) => { if (c.id === 'v_caillou' || c.id === 'v_petard') x.block(n, null, 1); } } },
  gener: { n: 'Générateur', ic: 'batterie', g: 1, d: '+{n} Batterie au début du tour.', h: { turnStart: (x, n) => x.me('batt', n) } },
  utile: { n: 'Toujours utile', ic: 'coeur', g: 1, d: 'Carte à Batterie jouée : {n} Blocage à toute l’équipe.', h: { play: (x, n, c) => { if (x.def(c).bc) x.blockAll(n, 1); } } },
  reboot: { n: 'Redémarrage', ic: 'ecran', g: 1, d: 'Revient à 30 % PV en tombant à 0.' },
  image: { n: 'Image soignée', ic: 'cravate', g: 1, d: 'Poser un Viseur donne {n} Blocage.' },
  oeilv: { n: 'Œil-viseur', ic: 'cible', g: 1, d: '{n} Viseur sur tous les ennemis au début du tour.', h: { turnStart: (x, n) => x.foes('mark', n) } },
  festin: { n: 'Le festin', ic: 'croc', g: 1, d: 'Un ennemi tombe : +5 PV et 2 Force.', h: { kill: (x, n) => { x.heal(5 * n); x.me('str', 2 * n); } } },
  engourdi: { n: 'Engourdi', ic: 'oeil', g: 1, one: 1, d: 'Tous les dégâts deviennent de la Douleur, payée par tiers.' },
  perfec: { n: 'Perfectionniste', ic: 'regle', g: 1, one: 1, d: 'Critiques ×2.' },
  garde1: { n: 'Clôture', ic: 'bouclier', g: 1, d: 'Le Blocage reste au prochain tour.' },
  engrais: { n: 'Engrais', ic: 'fiole', g: 1, d: 'Récoltes : +{n}.' },
  fond: { n: 'Fondations', ic: 'maison', g: 1, one: 1, d: 'Le Blocage ne disparaît plus.' },
  maison: { n: 'Grande maisonnée', ic: 'maison', g: 1, d: 'Plante une culture au hasard au début du tour.', h: { turnStart: (x, n) => { for (let i = 0; i < n; i++) x.plant(x.g.rand(['ble', 'citrouille', 'fraise', 'cafe'])); } } },
  pere: { n: 'Figure paternelle', ic: 'coeur', g: 1, d: 'Toi ou un allié blessé : {n} Blocage pour vous deux.', h: { hurt: (x, n) => x.block(n, null, 1), allyHurt: (x, n, a) => { x.block(n, null, 1); x.block(n, a.who, 1); } } },
};

export const DRONES = {
  T: { n: 'Drone terrestre', ic: 'droneT', d: 'Fin du tour : 3 Blocage. Déclenché : 7 Blocage.' },
  A: { n: 'Drone aérien', ic: 'droneA', d: 'Fin du tour : 4 dégâts à l’ennemi le plus faible. Déclenché : 9 dégâts.' },
  S: { n: 'Drone araignée', ic: 'droneS', d: 'Fin du tour : 2 dégâts et 1 Vulnérable au hasard. Déclenché : 1 Affaibli et 1 Vulnérable à tous.' },
};
export const CROPS = {
  ble: { n: 'Blé', ic: 'ble', t: 2, d: '10 Blocage pour toute l’équipe.' },
  citrouille: { n: 'Citrouille', ic: 'citrouille', t: 3, d: '20 dégâts à l’ennemi le plus solide.' },
  fraise: { n: 'Fraises', ic: 'fraise', t: 2, d: '3 PV pour l’équipe, pioche 1 carte.' },
  cafe: { n: 'Café', ic: 'cafe', t: 1, d: '+2 mana.' },
};
export const KEYWORDS = {
  'Blocage': 'Absorbe les dégâts jusqu’au début de ton prochain tour.', 'Épuise': 'Retirée du combat après usage.', 'Éphémère': 'S’épuise si elle est encore en main à la fin du tour.',
  'Étourdit': ST.stun.d, 'Cailloux': 'Attaque à 0 mana, 4 dégâts, s’épuise.', 'Pétards': 'Attaque à 0 mana, 3 dégâts à tous, s’épuise.', 'Étoile': ST.star.d,
  'Drones aériens': DRONES.A.d, 'Échec': 'Carte injouable qui encombre ta main.',
};
for (const s of Object.values(ST)) KEYWORDS[s.n] = s.d.replace('{n} tour(s).', 'Baisse de 1 par tour.').replace(/\{n\}/g, 'X');
for (const s of [...Object.values(DRONES), ...Object.values(CROPS)]) KEYWORDS[s.n] = s.d;

/* ───────── RELIQUES ───────── r: 0 départ, 1, 2, 3, 4 boss */
export const RELICS = {
  protheses: { n: 'Prothèses militaires', r: 0, ic: 'prothese', d: 'Commence chaque combat avec 3 Élan. Une fois par acte, au lieu de tomber, Simon s’accroche à 1 PV et son Instinct se réveille.', h: { start: x => x.me('elan', 3) } },
  sang_noir: { n: 'Sang noir', r: 0, ic: 'goutte', d: 'Quand une attaque fait perdre des PV à Lun, l’agresseur prend 3 Goudron. Les ennemis commencent avec 1 Goudron.', h: { start: x => x.foes('tar', 1), hurt: (x, n, a) => { if (a.src && a.src.hp > 0) x.g.st(a.src, 'tar', 3, x.p); } } },
  plaques: { n: 'Plaques métalliques', r: 0, ic: 'bouclier', d: 'Commence chaque combat avec 2 Épines. Quand toi ou un allié perd des PV sur une attaque : +1 Rage.', h: { start: x => x.me('thorns', 2), hurt: x => x.me('rage', 1), allyHurt: x => x.me('rage', 1) } },
  casque: { n: 'Casque audio', r: 0, ic: 'casque', d: 'Commence chaque combat avec un Drone aérien déployé.', h: { start: x => x.drone('A') } },
  gants: { n: 'Gants spéciaux', r: 0, ic: 'gant', d: 'Commence chaque combat avec 3 Cailloux en main et 1 Étoile.', h: { start: x => x.me('star', 1), draw1: x => x.add('v_caillou', 'hand', 3) } },
  prise: { n: 'Queue-prise', r: 0, ic: 'prise', d: 'Commence chaque combat avec 4 Batterie. À la fin du tour, chaque mana restant donne 2 Batterie.', h: { start: x => x.me('batt', 4), turnEnd: x => { if (x.c.mana > 0) x.me('batt', x.c.mana * 2); } } },
  asymbolie: { n: 'Asymbolie', r: 0, ic: 'oeil', d: 'Un tiers des dégâts d’attaque subis devient de la Douleur, payée plus tard. Quand un ennemi tombe, efface 4 Douleur.', h: { kill: x => { if (x.p.st.pain) x.me('pain', -Math.min(4, x.p.st.pain)); } } },
  couronne_fleurs: { n: 'Couronne de fleurs', r: 0, ic: 'fleur', d: 'Commence chaque combat avec du Blé planté. Soigne 5 PV à la fin de chaque combat.', h: { start: x => x.plant('ble'), combatEnd: x => x.g.heal(x.p, 5) } },

  trombone: { n: 'Trombone tordu', r: 1, ic: 'trombone', d: 'Commence chaque combat avec 1 Force.', h: { start: x => x.me('str', 1) } },
  taillecrayon: { n: 'Taille-crayon de poche', r: 1, ic: 'taillecrayon', d: 'Ta première attaque de chaque combat inflige 8 dégâts de plus.' },
  gourde: { n: 'Gourde cabossée', r: 1, ic: 'gourde', d: 'Soigne 5 PV à la fin de chaque combat.', h: { combatEnd: x => x.g.heal(x.p, 5) } },
  brouillon: { n: 'Cahier de brouillon', r: 1, ic: 'livre', d: 'Commence chaque combat avec 10 Blocage.', h: { draw1: x => x.block(10, null, 1) } },
  billes: { n: 'Sac de billes', r: 1, ic: 'caillou', d: 'Au début du combat, applique 1 Vulnérable à tous les ennemis.', h: { start: x => x.foes('vuln', 1) } },
  lampe: { n: 'Lampe de poche', r: 1, ic: 'lampe', d: '+1 mana au premier tour de chaque combat.', h: { draw1: x => x.mana(1) } },
  sacados: { n: 'Sac à dos', r: 1, ic: 'sac', d: 'Pioche 2 cartes de plus au premier tour.', h: { draw1: x => x.draw(2) } },
  goulot: { n: 'Gomme porte-bonheur', r: 1, ic: 'gomme', d: 'Commence chaque combat avec 1 Résilience.', h: { start: x => x.me('resil', 1) } },
  ticket: { n: 'Ticket de cantine', r: 1, ic: 'ticket', d: '+10 PV max.', pickup: (g, p) => { p.max += 10; p.hp += 10; } },
  tirelire: { n: 'Tirelire', r: 1, ic: 'piece', d: '+30 % de pièces gagnées.' },
  metronome: { n: 'Métronome', r: 2, ic: 'metronome', d: 'Toutes les 3 attaques jouées dans un tour : 6 Blocage.', h: { play: (x, n, c) => { if (x.def(c).t === 'A' && x.c.atk % 3 === 0) x.block(6, null, 1); } } },
  encrier: { n: 'Encrier sans fond', r: 2, ic: 'encrier', d: 'Toutes les 8 cartes jouées : +1 mana et pioche 1 carte.', h: { play: x => { x.p.rc.encrier = ((x.p.rc.encrier || 0) + 1) % 8; if (!x.p.rc.encrier) { x.mana(1); x.draw(1); } } } },
  cle: { n: 'Clé du casier', r: 2, ic: 'cle', d: 'Une carte de plus au choix après chaque combat.' },
  sifflet: { n: 'Sifflet', r: 2, ic: 'sifflet', d: 'Au tour 2, gagne 15 Blocage.', h: { turnStart: x => { if (x.s.combat.turn === 2) x.block(15, null, 1); } } },
  photo: { n: 'Photo de groupe', r: 2, ic: 'photo', d: 'Contre les élites et les boss, commence avec 2 Force.', h: { start: x => { if (x.s.combat.kind !== 'combat') x.me('str', 2); } } },
  ciseaux: { n: 'Ciseaux à bouts ronds', r: 2, ic: 'ciseaux', d: 'Commence chaque combat avec 3 Épines.', h: { start: x => x.me('thorns', 3) } },
  the: { n: 'Thé glacé', r: 2, ic: 'gourde', d: 'Le mana non dépensé est gardé pour le tour suivant.' },
  licorne: { n: 'Pansement licorne', r: 2, ic: 'pansement', d: 'La première fois que tu passes sous 50 % PV dans un combat, soigne 10 PV.', h: { lose: x => { if (x.p.hp > 0 && x.p.hp < x.p.max / 2 && !x.c.licorne) { x.c.licorne = 1; x.heal(10); } } } },
  aile: { n: 'Aile en papier', r: 2, ic: 'plume', d: 'Commence chaque combat avec 1 Esquive.', h: { start: x => x.me('evade', 1) } },
  origami: { n: 'Cœur en origami', r: 3, ic: 'coeur', d: 'Une seule fois : au lieu de tomber à 0 PV, reviens à 50 %.' },
  plumeor: { n: 'Plume d’or', r: 3, ic: 'plume', d: 'Les cartes proposées après les combats sont améliorées.' },
  masque: { n: 'Masque souriant', r: 3, ic: 'masque', d: 'Au début de chaque tour : +1 Force, mais perds 1 PV.', h: { turnStart: x => { x.me('str', 1); x.lose(1); } } },
  livre: { n: 'Livre interdit', r: 3, ic: 'livre', d: 'Tes Pouvoirs coûtent 1 de moins.' },
  clocher: { n: 'Cloche fêlée', r: 3, ic: 'cloche', d: 'Tous les 3 tours, gagne 2 mana.', h: { turnStart: x => { if (x.s.combat.turn % 3 === 0) x.mana(2); } } },
  aiguille: { n: 'Aiguille à coudre', r: 3, ic: 'griffe', d: 'Commence chaque combat avec 4 Blindage.', h: { start: x => x.me('plate', 4) } },

  brisee: { n: 'Couronne brisée', r: 4, ic: 'couronne', d: '+1 mana par tour. Une carte de moins au choix après les combats.', mana: 1 },
  chaine: { n: 'Chaîne de casier', r: 4, ic: 'chaine', d: '+1 mana par tour. Se reposer ne soigne plus que 10 %.', mana: 1 },
  ombre: { n: 'Œil de l’ombre', r: 4, ic: 'oeil', d: '+1 mana par tour. Les ennemis commencent avec 1 Force.', mana: 1, h: { start: x => x.foes('str', 1) } },
  contrat: { n: 'Contrat d’Agetha', r: 4, ic: 'fragment', d: '+1 mana par tour. Ajoute 2 Devoirs en retard à ton deck.', mana: 1, pickup: (g, p) => { g.addDeck(p, 'retard'); g.addDeck(p, 'retard'); } },
  sablier: { n: 'Sablier renversé', r: 4, ic: 'sablier', d: 'Au début de ton tour, 5 dégâts à tous les ennemis.', h: { turnStart: x => x.g.foes().slice().forEach(e => x.g.hurt(e, 5, { src: x.p })) } },
  craie: { n: 'Craie infinie', r: 4, ic: 'craie', d: 'Pioche 2 cartes de plus par tour.', draw: 2 },
};

export const POTIONS = {
  soin: { n: 'Sirop d’Elly', ic: 'fiole', col: '#e0506a', tgt: 'ally', d: 'Soigne 25 % des PV max d’un allié (ou de toi).', fx: x => x.heal(Math.ceil((x.a || x.p).max * .25), x.a || x.p) },
  mana: { n: 'Soda bleu', ic: 'fiole', col: '#5b8cff', d: '+2 mana.', fx: x => x.mana(2) },
  force: { n: 'Boisson énergisante', ic: 'fiole', col: '#ff8a3c', d: '+2 Force pour ce combat.', fx: x => x.me('str', 2) },
  bloc: { n: 'Colle forte', ic: 'fiole', col: '#cfd8e6', d: '14 Blocage.', fx: x => x.block(14, null, 1) },
  feu: { n: 'Fiole acide', ic: 'fiole', col: '#9be24a', tgt: 'e', d: '22 dégâts à un ennemi.', fx: x => x.g.hurt(x.e, 22, { src: x.p }) },
  goudron: { n: 'Encre épaisse', ic: 'fiole', col: '#1d2036', tgt: 'e', d: '8 Goudron à un ennemi.', fx: x => x.foe('tar', 8) },
  pioche: { n: 'Pages volantes', ic: 'fiole', col: '#f3e3b0', d: 'Pioche 3 cartes.', fx: x => x.draw(3) },
  bombe: { n: 'Bombe à eau', ic: 'fiole', col: '#53c7d8', d: '11 dégâts à tous les ennemis.', fx: x => x.g.foes().slice().forEach(e => x.g.hurt(e, 11, { src: x.p })) },
  fumee: { n: 'Fumigène', ic: 'fiole', col: '#8f8aa3', d: '1 Esquive.', fx: x => x.me('evade', 1) },
  peur: { n: 'Sueur froide', ic: 'fiole', col: '#b06ad6', tgt: 'e', d: '3 Vulnérable et 3 Affaibli.', fx: x => { x.foe('vuln', 3); x.foe('weak', 3); } },
};

/* ───────── ENNEMIS ─────────
 move: a:[dégâts, coups], all, b: blocage, me:[[st,n]] sur soi, pl:[[st,n]] sur les cibles, add:[carte,n], fx(x), charge: annonce, cine */
export const ENEMIES = {};
const E = (id, n, hp, mv, ai, o = {}) => { ENEMIES[id] = { id, n, hp, mv, ai, w: 150, ht: 170, ...o }; };

// Acte 1 : l'école après la cloche
E('avion', 'Avion de papier', [12, 15], { pique: { n: 'Piqué', a: [5] }, boucle: { n: 'Looping', a: [2, 2], b: 3 } }, { rnd: { pique: 3, boucle: 2 } }, { w: 110, ht: 90, fly: 90 });
E('gomme', 'Gomme vorace', [36, 41], { mordre: { n: 'Mordre', a: [10] }, effacer: { n: 'Effacer', a: [6], wipe: 1 }, miettes: { n: 'Miettes', b: 7, me: [['str', 2]] } }, { open: 'mordre', rnd: { mordre: 3, effacer: 2, miettes: 2 } }, { w: 170, ht: 140 });
E('cisaille', 'Cisaille', [28, 33], { clac: { n: 'Clac clac', a: [4, 2] }, aiguiser: { n: 'Aiguiser', b: 5, me: [['str', 2]] }, coupe: { n: 'Couper net', a: [9] } }, { rnd: { clac: 3, aiguiser: 2, coupe: 2 } }, { w: 130, ht: 170, fly: 40 });
E('griffes', 'Taille-griffes', [34, 39], { copeaux: { n: 'Copeaux', a: [7], add: ['tache', 1] }, carapace: { n: 'Carapace', b: 9, me: [['thorns', 1]] }, pince: { n: 'Pince', a: [11] } }, { rnd: { copeaux: 3, carapace: 2, pince: 2 } }, { w: 170, ht: 130 });
E('agrafo', 'Agrafosaure', [42, 47], { agrafer: { n: 'Agrafer', a: [8], pl: [['frail', 1]] }, rafale: { n: 'Rafale d’agrafes', a: [3, 3] }, croque: { n: 'Croquer', a: [12] } }, { seq: ['agrafer', 'rafale', 'croque'] }, { w: 190, ht: 150 });
E('compas', 'Le Compas', [84, 90], { pointe: { n: 'Pointe', a: [15] }, tour: { n: 'Révolution', a: [5, 2], all: 1 }, trace: { n: 'Tracer', pl: [['vuln', 2]], me: [['str', 2]] } }, { seq: ['trace', 'pointe', 'tour'] }, { w: 170, ht: 260, elite: 1 });
E('surveillant', 'Le Surveillant', [92, 98], { silence: { n: 'Silence !', pl: [['weak', 2], ['frail', 2]], b: 8 }, colle: { n: 'Heure de colle', a: [17] }, regle: { n: 'Coups de règle', a: [6, 2] }, appel: { n: 'Faire l’appel', call: 'avion', b: 6 } }, { seq: ['silence', 'colle', 'regle', 'appel'] }, { w: 170, ht: 290, elite: 1 });
E('cloche', 'La Grande Cloche', [168, 168], { tinte: { n: 'Tintement', a: [7, 2] }, resonne: { n: 'Résonance', b: 12, me: [['str', 2]] }, sonne: { n: 'Sonnerie', a: [12], all: 1, pl: [['vuln', 1]] }, charge: { n: 'Elle prend son élan…', charge: 1, b: 14 }, driing: { n: 'DRIIIING', a: [24], all: 1, cine: 'cloche' } }, { seq: ['tinte', 'sonne', 'resonne', 'charge', 'driing'] }, { w: 300, ht: 330, boss: 1 });
// Acte 2 : le monde coloré
E('baveur', 'Encrier baveur', [46, 52], { crache: { n: 'Cracher', a: [9], add: ['tache', 1] }, flaque: { n: 'Flaque', b: 10, me: [['regen', 4]] }, vomi: { n: 'Débordement', a: [5, 2], all: 1 } }, { rnd: { crache: 3, flaque: 2, vomi: 2 } }, { w: 160, ht: 150 });
E('pinceau', 'Pinceau fou', [40, 46], { peinture: { n: 'Coup de peinture', a: [10], pl: [['vuln', 1]] }, couche: { n: 'Trois couches', a: [4, 3] }, vernis: { n: 'Vernis', b: 8, me: [['str', 2]] } }, { rnd: { peinture: 3, couche: 3, vernis: 2 } }, { w: 120, ht: 220 });
E('crayon', 'Crayon-soldat', [28, 33], { charge: { n: 'Charge', a: [8] }, rang: { n: 'Serrer les rangs', ballb: 7 }, mine: { n: 'Mine cassée', a: [5], add: ['agrafe', 1] } }, { rnd: { charge: 4, rang: 2, mine: 2 } }, { w: 100, ht: 190 });
E('seringue', 'Seringue ailée', [30, 35], { pique: { n: 'Piqûre', a: [7], pl: [['vuln', 1]] }, dope: { n: 'Dopage', balls: 2 }, vide: { n: 'Prise de sang', a: [9], leech: 1 } }, { rnd: { pique: 3, dope: 2, vide: 2 } }, { w: 130, ht: 120, fly: 100 });
E('prototype', 'Prototype raté', [68, 76], { bras: { n: 'Bras-masse', a: [15] }, surchauffe: { n: 'Surchauffe', a: [22], self: 6 }, reboot: { n: 'Mise à jour', b: 12, me: [['str', 2]] } }, { seq: ['bras', 'reboot', 'surchauffe'] }, { w: 190, ht: 230 });
E('bocal', 'Spécimen n° 7', [132, 140], { tentacule: { n: 'Tentacules', a: [7, 2] }, bulle: { n: 'Formol', pl: [['weak', 2], ['tar', 3]], b: 12 }, eclate: { n: 'Éclats de verre', a: [13], all: 1, add: ['agrafe', 1] } }, { seq: ['bulle', 'tentacule', 'eclate', 'tentacule'] }, { w: 210, ht: 280, elite: 1 });
E('epouvantail', 'L’Épouvantail', [126, 134], { terreur: { n: 'Terreur', pl: [['frail', 2], ['weak', 1]], add: ['murmure', 1] }, corbeaux: { n: 'Corbeaux', a: [3, 5] }, faux: { n: 'Coup de faux', a: [21] } }, { seq: ['terreur', 'faux', 'corbeaux', 'faux'] }, { w: 220, ht: 300, elite: 1 });
E('hyuto', 'L’Ombre de Hyuto', [270, 270], { scalpel: { n: 'Scalpel', a: [8, 2], pl: [['vuln', 1]] }, experience: { n: 'Expérience', me: [['str', 2]], b: 14, add: ['echec', 1] }, anesthesie: { n: 'Anesthésie', a: [10], all: 1, pl: [['silence', 2]] }, prepare: { n: 'Il enfile ses gants…', charge: 1, b: 18 }, dissection: { n: 'Dissection', a: [32], cine: 'hyuto' }, assistant: { n: 'Assistant', call: 'seringue' } }, { seq: ['assistant', 'scalpel', 'experience', 'anesthesie', 'prepare', 'dissection'] }, { w: 260, ht: 370, boss: 1 });
// Acte 3 : la dimension ténébreuse
E('oeil', 'Œil d’encre', [54, 60], { rayon: { n: 'Rayon', a: [15] }, fixe: { n: 'Fixer', pl: [['vuln', 2], ['frail', 1]] }, larmes: { n: 'Larmes noires', a: [6, 2], all: 1 } }, { rnd: { rayon: 3, fixe: 2, larmes: 2 } }, { w: 160, ht: 160, fly: 70 });
E('main', 'Main noyée', [72, 80], { ecrase: { n: 'Écraser', a: [20] }, agrippe: { n: 'Agripper', a: [9], pl: [['weak', 2]], b: 8 }, griffe: { n: 'Griffer', a: [6, 3] } }, { rnd: { ecrase: 3, agrippe: 3, griffe: 2 } }, { w: 190, ht: 230 });
E('masque', 'Masque rieur', [48, 54], { rire: { n: 'Fou rire', add: ['tache', 2], me: [['str', 2]] }, grimace: { n: 'Grimaces', a: [5, 3] }, crache: { n: 'Rictus', a: [13], pl: [['weak', 1]] } }, { open: 'rire', rnd: { rire: 1, grimace: 3, crache: 3 } }, { w: 140, ht: 170, fly: 60 });
E('page', 'Page arrachée', [36, 42], { coupure: { n: 'Coupures', a: [6, 2] }, pli: { n: 'Se replier', b: 12, me: [['str', 1]] }, lame: { n: 'Lame de papier', a: [13] } }, { rnd: { coupure: 3, pli: 2, lame: 3 } }, { w: 120, ht: 190, fly: 30 });
E('juge', 'Le Juge plié', [176, 184], { verdict: { n: 'Verdict', pl: [['vuln', 2], ['weak', 2]], b: 14 }, sentence: { n: 'Sentence', a: [11, 2] }, marteau: { n: 'Marteau', a: [28] }, code: { n: 'Code pénal', me: [['str', 3]], add: ['retard', 1] } }, { seq: ['verdict', 'marteau', 'code', 'sentence'] }, { w: 220, ht: 310, elite: 1 });
E('double', 'Double d’encre', [166, 174], { copie: { n: 'Imitation', a: [8, 3] }, reflet: { n: 'Reflet', b: 18, me: [['str', 2]] }, vole: { n: 'Voler la vedette', a: [18], leech: 1 }, toi: { n: '« Je suis toi »', pl: [['frail', 2], ['vuln', 1]], add: ['murmure', 1] } }, { seq: ['toi', 'copie', 'vole', 'reflet'] }, { w: 160, ht: 300, elite: 1 });
E('yiero', 'Yiero', [400, 400], { griffes: { n: 'Griffes', a: [10, 2] }, sourire: { n: 'Le sourire', pl: [['weak', 2], ['frail', 2]], b: 16 }, murmure: { n: 'Murmures', a: [7, 2], all: 1, add: ['murmure', 1] }, inspire: { n: 'Il avale la lumière…', charge: 1, b: 22 }, nuit: { n: 'Nuit totale', a: [34], all: 1, cine: 'yiero' }, pacte: { n: 'Le pacte', me: [['str', 3]], add: ['tache', 2] } }, { seq: ['griffes', 'sourire', 'murmure', 'pacte', 'inspire', 'nuit'] }, { w: 460, ht: 460, boss: 1, phase2: { hp: .5, st: [['str', 3], ['resil', 2]], say: 'Hm hm hm… Encore un peu de lumière ?' } });

export const ACTS = [
  { n: 'L’école après la cloche', bg: 'ecole', easy: [['gomme'], ['avion', 'avion', 'avion'], ['cisaille'], ['griffes']], hard: [['agrafo'], ['cisaille', 'avion'], ['gomme', 'avion', 'avion'], ['griffes', 'cisaille'], ['agrafo', 'avion']], elite: [['compas'], ['surveillant']], boss: ['cloche'] },
  { n: 'Le monde coloré', bg: 'colore', easy: [['baveur'], ['crayon', 'crayon'], ['pinceau']], hard: [['prototype'], ['crayon', 'crayon', 'crayon'], ['pinceau', 'seringue'], ['baveur', 'seringue'], ['baveur', 'pinceau']], elite: [['bocal'], ['epouvantail']], boss: ['hyuto'] },
  { n: 'La dimension ténébreuse', bg: 'vide', easy: [['oeil'], ['page', 'page'], ['masque']], hard: [['main'], ['masque', 'oeil'], ['page', 'page', 'page'], ['main', 'masque'], ['oeil', 'page', 'page']], elite: [['juge'], ['double']], boss: ['yiero'] },
];

/* ───────── ÉVÉNEMENTS ───────── fx(g,p) → texte de résultat */
export const EVENTS = {
  stand: { n: 'Le stand de chili dogs', ic: 'hotdog', t: 'Un stand encore chaud, au milieu du couloir. Personne derrière le comptoir. Une odeur de paradis.', o: [
    { l: 'Manger de tout', d: 'Soigne 30 % des PV', fx: (g, p) => { g.heal(p, Math.ceil(p.max * .3)); return 'Tu repars le ventre plein et la moustache orange.'; } },
    { l: 'En emporter', d: 'Gagne 2 potions', fx: (g, p) => { g.gainPotion(p); g.gainPotion(p); return 'Les sauces ont une drôle de couleur. Tant mieux.'; } },
    { l: 'Vider la caisse', d: '+70 pièces, ajoute un Devoir en retard', fx: (g, p) => { g.gold(p, 70); g.addDeck(p, 'retard'); return 'Le ticket de caisse indique ton nom. Bizarre.'; } }] },
  piano: { n: 'Le piano désaccordé', ic: 'note', t: 'Dans la salle de musique, les touches s’enfoncent toutes seules. Il manque une note à la fin.', o: [
    { l: 'Jouer la note', d: 'Améliore 1 carte', fx: (g, p) => { g.pick(p, 'upgrade', 1); return 'La mélodie se termine enfin.'; } },
    { l: 'Improviser', d: 'Améliore 2 cartes au hasard, perds 7 PV', fx: (g, p) => { g.loseOut(p, 7); g.upRand(p, 2); return 'Le couvercle s’est refermé sur tes doigts. Mais quel solo.'; } },
    { l: 'Partir', d: 'Rien', fx: () => 'La note manquante te suit dans l’escalier.' }] },
  agetha: { n: 'Une amie trop gentille', ic: 'fragment', t: 'Agetha te sourit et te tend un contrat déjà rempli. « Entre amis, on ne lit pas les petites lignes, si ? »', o: [
    { l: 'Signer', d: 'Gagne une relique, ajoute un Murmure', fx: (g, p) => { g.addDeck(p, 'murmure'); return 'Tu reçois : ' + g.gainRelic(p) + '. Le sourire ne bouge plus.'; } },
    { l: 'Lire les petites lignes', d: '+35 pièces', fx: (g, p) => { g.gold(p, 35); return 'Une clause te devait de l’argent. Agetha fait la moue.'; } }] },
  labo: { n: 'Le laboratoire d’Aduz', ic: 'fiole', t: 'Des notes partout, une écriture serrée. Sur l’établi, une machine attend encore quelqu’un.', o: [
    { l: 'Lancer la machine', d: 'Duplique 1 carte', fx: (g, p) => { g.pick(p, 'dup', 1); return 'Deux feuilles sortent, identiques jusqu’aux ratures.'; } },
    { l: 'Se brancher dessus', d: '+8 PV max, perds 10 PV', fx: (g, p) => { p.max += 8; g.loseOut(p, 10); return 'Ça pique. Ça tient.'; } },
    { l: 'Lire les notes', d: 'Retire 1 carte', fx: (g, p) => { g.pick(p, 'remove', 1); return 'Certaines pages valent mieux arrachées.'; } }] },
  village: { n: 'Le village à repeindre', ic: 'palette', t: 'Des maisons de travers, des volets qui grincent. Il suffirait d’un peu de couleur.', o: [
    { l: 'Donner un coup de main', d: 'Perds 6 PV, retire 1 carte', fx: (g, p) => { g.loseOut(p, 6); g.pick(p, 'remove', 1); return 'Une façade de moins à faire peur.'; } },
    { l: 'Se reposer sur un banc', d: 'Soigne 20 % des PV', fx: (g, p) => { g.heal(p, Math.ceil(p.max * .2)); return 'Quelqu’un t’observe depuis le toit. Sans bouger. Depuis longtemps.'; } }] },
  casier: { n: 'Le casier qui frappe', ic: 'cle', t: 'Toc. Toc. Toc. Ça vient de l’intérieur du casier 113.', o: [
    { l: 'Ouvrir', d: '50 % : une relique. 50 % : perds 12 PV', fx: (g, p) => { if (g.r() < .5) return 'Un cadeau attendait là : ' + g.gainRelic(p) + '.'; g.loseOut(p, 12); return 'C’était un poing. Au bout, un bras. Au bout, rien.'; } },
    { l: 'Frapper en retour', d: '+45 pièces', fx: (g, p) => { g.gold(p, 45); return 'Trois pièces, puis dix, puis toute la monnaie glissent sous la porte.'; } }] },
  distrib: { n: 'Le distributeur maudit', ic: 'ecran', t: 'Il ne prend pas les pièces. Il prend autre chose. L’écran affiche ton prénom.', o: [
    { l: 'Payer 40 pièces', d: 'Une carte rare au choix', ok: (g, p) => p.gold >= 40, fx: (g, p) => { g.gold(p, -40); g.offer(p, 3); return 'La trappe s’ouvre.'; } },
    { l: 'Payer avec du sang', d: 'Perds 9 PV, une carte rare au choix', fx: (g, p) => { g.loseOut(p, 9); g.offer(p, 3); return 'Il en rend la monnaie. Tu préfères ne pas regarder.'; } },
    { l: 'Le débrancher', d: 'Une potion', fx: (g, p) => { g.gainPotion(p); return 'Il tombe quand même une canette.'; } }] },
  fragment: { n: 'Un caillou qui parle', ic: 'fragment', t: 'Il est par terre. Il est joli. Il connaît ton nom, et il a une proposition à te faire.', o: [
    { l: 'Le ramasser', d: '+2 cartes rares dans ton deck, ajoute 2 Murmures', fx: (g, p) => { for (let i = 0; i < 2; i++) g.addDeck(p, g.pickCard(p.hero, c => c.r === 3)); g.addDeck(p, 'murmure'); g.addDeck(p, 'murmure'); return '« Hm hm hm… » Tu te sens plus fort. Tu te sens moins seul.'; } },
    { l: 'Le jeter très loin', d: 'Soigne 15 % des PV', fx: (g, p) => { g.heal(p, Math.ceil(p.max * .15)); return 'Quelque part, un fou rire vexé.'; } }] },
  photo: { n: 'La photo de classe', ic: 'photo', t: 'Tout le monde y est. Un visage est gratté. Au dos, une date qui n’est pas encore arrivée.', o: [
    { l: 'La garder', d: '+6 PV max', fx: (g, p) => { p.max += 6; p.hp += 6; return 'Tu la glisses contre ton cœur.'; } },
    { l: 'La recoller', d: 'Améliore 1 carte', fx: (g, p) => { g.pick(p, 'upgrade', 1); return 'Le visage gratté sourit un peu.'; } }] },
};

export const BLESSINGS = [
  { l: '+8 PV max', fx: (g, p) => { p.max += 8; p.hp += 8; } },
  { l: '100 pièces', fx: (g, p) => g.gold(p, 100) },
  { l: 'Retire 1 carte de ton deck', fx: (g, p) => g.pick(p, 'remove', 1) },
  { l: 'Améliore 1 carte', fx: (g, p) => g.pick(p, 'upgrade', 1) },
  { l: 'Une relique commune', fx: (g, p) => g.gainRelic(p, 1) },
  { l: 'Une carte rare au choix', fx: (g, p) => g.offer(p, 3) },
  { l: 'Trois potions', fx: (g, p) => { for (let i = 0; i < 3; i++) g.gainPotion(p); } },
  { l: 'Une relique rare, mais −10 PV max', fx: (g, p) => { p.max -= 10; p.hp = Math.min(p.hp, p.max); g.gainRelic(p, 3); } },
];
