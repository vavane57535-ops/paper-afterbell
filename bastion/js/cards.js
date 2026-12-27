// Cartes et héros. Une carte = données + une fonction d'effet `fx(x)` où x est le contexte (voir Ctx dans engine.js).
// Valeurs [base, améliorée]. Rareté : 0 départ, 1 commune, 2 peu commune, 3 rare, 9 jeton / état.
export const CARDS = {};
const C = (id, name, h, r, t, cost, tgt, v, txt, fx, o = {}) => {
  CARDS[id] = { id, name, h, r, t, cost: Array.isArray(cost) ? cost : [cost, cost], tgt, v, txt, fx, ...o };
};

export const HEROES = {
  simon: { n: 'Simon', full: 'Simon Misisipi', hp: 80, col: '#6d5cff', col2: '#1d1636', role: 'Vitesse et rédemption', st: 'elan',
    desc: 'Chaque carte jouée donne de l’Élan, qui nourrit ses gros coups. Ses discours donnent du Doute : un ennemi qui doute assez abandonne le combat.', diff: 1,
    relic: 'protheses', deck: ['s_frappe*4', 's_defense*4', 's_pas', 's_sig'], quote: 'On peut encore en parler, tu sais.' },
  lun: { n: 'Lun', full: 'Lun', hp: 70, col: '#8fa3b8', col2: '#20243b', role: 'Goudron et esquive', st: 'tar',
    desc: 'Son sang noir empoisonne : le Goudron ronge les ennemis à chaque tour. Fragile, mais l’Esquive annule des coups entiers.', diff: 2,
    relic: 'sang_noir', deck: ['l_frappe*4', 'l_defense*4', 'l_entaille', 'l_sig'], quote: 'Me touche pas.' },
  usayuko: { n: 'Usayuko', full: 'Usayuko Ikairon', hp: 84, col: '#d1263f', col2: '#35123d', role: 'Rage et riposte', st: 'rage',
    desc: 'Encaisse et rend. Chaque blessure, la sienne ou celle d’un ami, donne de la Rage : +1 dégât d’attaque par point. Ses plaques renvoient les coups.', diff: 1,
    relic: 'plaques', deck: ['u_frappe*4', 'u_defense*4', 'u_cherche', 'u_sig'], quote: 'Répète ça sur ma coupe, pour voir.' },
  ashura: { n: 'Ashura', full: 'Ashura', hp: 70, col: '#7f57d1', col2: '#17131f', role: 'Drones et stratégie', st: 'calib',
    desc: 'Déploie jusqu’à 3 drones qui agissent seuls à la fin du tour. Un drone de trop, et le plus ancien se déclenche à pleine puissance.', diff: 3,
    relic: 'casque', deck: ['a_frappe*4', 'a_defense*4', 'a_terrestre', 'a_sig'], quote: 'J’avais prévu ça il y a trois tours.' },
  silva: { n: 'Silva', full: 'Silva Archi', hp: 76, col: '#d9a441', col2: '#3b3b57', role: 'Gadgets et étoiles', st: 'star',
    desc: 'Ses gants lancent cailloux et pétards à 0 mana. Ses compétences allument des Étoiles, qui paient ses cartes les plus fortes.', diff: 2,
    relic: 'gants', deck: ['v_frappe*4', 'v_defense*4', 'v_lance', 'v_sig'], quote: 'Cette fois, je n’échouerai pas.' },
  lysia: { n: 'Lysia', full: 'Lysia Hyuto', hp: 80, col: '#d06a9c', col2: '#33274a', role: 'Batterie et soutien', st: 'batt',
    desc: 'Le mana qu’elle ne dépense pas recharge sa Batterie. Elle la vide en décharges, en boucliers pour l’équipe… ou en cuisine hasardeuse.', diff: 2,
    relic: 'prise', deck: ['y_frappe*4', 'y_defense*4', 'y_recharge', 'y_sig'], quote: 'Je peux aider ? Dis, je peux aider ?' },
  miles: { n: 'Miles', full: 'Miles Marker', hp: 70, col: '#e0202a', col2: '#1c1c1f', role: 'Viseur et festin', st: 'mark',
    desc: 'Pose des Viseurs : chaque coup sur une cible visée est critique. Il ne sent pas la douleur, qui arrive en retard, et reprend des forces en croquant.', diff: 2,
    relic: 'asymbolie', deck: ['m_frappe*4', 'm_defense*4', 'm_vise', 'm_sig'], quote: 'Bouge pas. Je mesure.' },
  daniel: { n: 'Daniel', full: 'Daniel', hp: 84, col: '#dda23b', col2: '#2b2119', role: 'Cultures et protection', st: 'plate',
    desc: 'Sème des cultures qui mûrissent tour après tour : blé, fraises, citrouilles, café. Protège sa maisonnée, puis fait payer ceux qui y touchent.', diff: 2,
    relic: 'couronne_fleurs', deck: ['d_frappe*4', 'd_defense*4', 'd_ble', 'd_sig'], quote: 'Mange d’abord. On se bat après.' },
};

const strike = (p, h, name, pz) => C(p + '_frappe', name, h, 0, 'A', 1, 'e', { d: [6, 9] }, 'Inflige {d} dégâts.', x => x.hit(x.v.d), { pz, ic: 'griffe', basic: 1 });
const guard = (p, h, name, ic) => C(p + '_defense', name, h, 0, 'S', 1, '', { b: [5, 8] }, 'Gagne {b} [Blocage].', x => x.block(x.v.b), { pz: 'garde', ic: ic || 'bouclier', basic: 1 });
[['s', 'simon', 'Coup rapide', 'poing', 'Appuis'], ['l', 'lun', 'Coup de pied', 'pied', 'Recul'], ['u', 'usayuko', 'Mandale', 'poing', 'Garde haute'], ['a', 'ashura', 'Coup de roller', 'pied', 'Anticiper'],
 ['v', 'silva', 'Coup de gant', 'poing', 'Manteau'], ['y', 'lysia', 'Semelle', 'pied', 'Coque'], ['m', 'miles', 'Règle à plat', 'taille', 'Garde à la règle'], ['d', 'daniel', 'Coup de manche', 'taille', 'Volets fermés']]
  .forEach(([p, h, a, pz, d]) => { strike(p, h, a, pz); guard(p, h, d); });

/* ───────── SIMON ───────── */
C('s_pas', 'Pas d’élan', 'simon', 0, 'S', 0, '', { e: [2, 3], c: 1 }, 'Gagne {e} [Élan]. Pioche {c} carte.', x => { x.me('elan', x.v.e); x.draw(1); }, { pz: 'course', ic: 'vent' });
C('s_sig', 'Poing de lumière', 'simon', 0, 'A', 2, 'e', { d: [16, 20], k: [3, 4] }, 'Inflige {d} dégâts, +{k} par [Élan]. Consomme ton Élan. [Épuise].',
  x => { x.hit(x.v.d); x.clear('elan'); }, { pz: 'poing', ic: 'eclat', ex: 1, cine: 'simon', dyn: x => ({ d: x.v.d + x.v.k * x.n('elan') }) });
C('s_rafale', 'Rafale de pas', 'simon', 1, 'A', 1, 'e', { d: [4, 5], n: 3 }, 'Inflige {d} dégâts {n} fois.', x => x.hit(x.v.d, x.v.n), { pz: 'pied', ic: 'vent' });
C('s_glissade', 'Glissade', 'simon', 1, 'S', 1, '', { b: [8, 11], e: 2 }, 'Gagne {b} [Blocage] et {e} [Élan].', x => { x.block(x.v.b); x.me('elan', x.v.e); }, { pz: 'esquive', ic: 'vent' });
C('s_croche', 'Croche-pied', 'simon', 1, 'A', 1, 'e', { d: [8, 10], w: [1, 2] }, 'Inflige {d} dégâts. Applique {w} [Affaibli].', x => { x.hit(x.v.d); x.foe('weak', x.v.w); }, { pz: 'pied', ic: 'chaine' });
C('s_parole', 'Parle-moi', 'simon', 1, 'S', 1, 'e', { o: [10, 14] }, 'Applique {o} [Doute].', x => x.foe('doubt', x.v.o), { pz: 'parle', ic: 'bulle' });
C('s_sprint', 'Sprint', 'simon', 1, 'A', 0, 'e', { d: [3, 6] }, 'Inflige {d} dégâts, +1 par [Élan].', x => x.hit(x.v.d), { pz: 'course', ic: 'vent', dyn: x => ({ d: x.v.d + x.n('elan') }) });
C('s_moquerie', 'Moquerie', 'simon', 1, 'S', 0, 'e', { w: [1, 2] }, 'Applique {w} [Vulnérable]. Gagne 1 [Élan].', x => { x.foe('vuln', x.v.w); x.me('elan', 1); }, { pz: 'parle', ic: 'langue' });
C('s_souffle', 'Second souffle', 'simon', 1, 'S', 1, '', { c: [2, 3], b: [4, 5] }, 'Pioche {c} cartes. Gagne {b} [Blocage].', x => { x.draw(x.v.c); x.block(x.v.b); }, { pz: 'cast', ic: 'casque' });
C('s_discours', 'Discours émouvant', 'simon', 2, 'S', 2, 'all', { o: [13, 17] }, 'Applique {o} [Doute] à tous les ennemis.', x => x.foes('doubt', x.v.o), { pz: 'parle', ic: 'bulle' });
C('s_main', 'Main tendue', 'simon', 2, 'S', [1, 0], 'e', { o: 4 }, 'Applique {o} [Doute], puis double le Doute de la cible. [Épuise].', x => { x.foe('doubt', x.v.o); if (x.e.hp > 0 && !x.e.gone) x.foe('doubt', x.e.st.doubt || 0); }, { pz: 'cast', ic: 'coeur', ex: 1 });
C('s_50', '50 km/h', 'simon', 2, 'S', 1, '', { e: [5, 7] }, 'Gagne {e} [Élan] et 1 mana. [Épuise].', x => { x.me('elan', x.v.e); x.mana(1); }, { pz: 'course', ic: 'vent', ex: 1 });
C('s_toupie', 'Toupie bleue', 'simon', 2, 'A', 2, 'all', { d: [7, 10] }, 'Inflige {d} dégâts, +1 par [Élan], à tous les ennemis.', x => x.hitAll(x.v.d), { pz: 'saut', ic: 'spirale', dyn: x => ({ d: x.v.d + x.n('elan') }) });
C('s_chili', 'Chili dog', 'simon', 2, 'S', 0, '', { h: [4, 6] }, 'Soigne {h} PV. Gagne 1 mana. [Épuise].', x => { x.heal(x.v.h); x.mana(1); }, { pz: 'cast', ic: 'hotdog', ex: 1 });
C('s_cafard', 'Increvable', 'simon', 2, 'P', 1, '', { n: [4, 6] }, 'Quand tu perds des PV, gagne {n} [Blocage].', x => x.me('cafard', x.v.n), { pz: 'garde', ic: 'bouclier' });
C('s_musique', 'Musique à fond', 'simon', 2, 'P', 1, '', { n: [3, 4] }, 'Au début de ton tour, gagne {n} [Élan].', x => x.me('musique', x.v.n), { pz: 'cast', ic: 'note' });
C('s_instinct', 'Instinct', 'simon', 3, 'P', [3, 2], '', {}, 'Tes attaques infligent 50 % de dégâts en plus. À la fin de ton tour, perds 2 PV.', x => x.me('instinct', 1), { pz: 'garde', ic: 'oeil', cine: 'instinct' });
C('s_redemption', 'Rédemption', 'simon', 3, 'S', [2, 1], 'all', {}, 'Tout ennemi dont le [Doute] atteint la moitié de ses PV abandonne. Les boss perdent des PV égaux à leur Doute. [Épuise].',
  x => x.g.foes().slice().forEach(e => { const n = e.st.doubt || 0; if (!n) return; if (e.boss) x.g.hurt(e, n, { pierce: 1, src: x.p }); else if (n * 2 >= e.hp) x.g.redeem(e, x.p); }), { pz: 'parle', ic: 'coeur', ex: 1 });
C('s_avance', 'Dix pas d’avance', 'simon', 3, 'P', [2, 1], '', {}, 'Toutes les 4 cartes jouées dans un tour, gagne 1 mana et pioche 1 carte.', x => x.me('avance', 1), { pz: 'course', ic: 'eclair' });
C('s_amis', 'On est ensemble', 'simon', 3, 'S', 1, 'all', { c: [2, 3] }, 'Toute l’équipe pioche {c} cartes et gagne 1 mana. [Épuise].', x => x.g.up().forEach(p => { const y = x.as(p); y.draw(x.v.c); y.mana(1); }), { pz: 'parle', ic: 'coeur', ex: 1 });

/* ───────── LUN ───────── */
C('l_entaille', 'Entaille', 'lun', 0, 'S', 0, 'e', { t: [5, 7] }, 'Perds 2 PV. Applique {t} [Goudron].', x => { x.lose(2); x.foe('tar', x.v.t); }, { pz: 'cast', ic: 'goutte' });
C('l_sig', 'L’œil du losange', 'lun', 0, 'A', 2, 'all', { t: [4, 6], k: 2 }, 'Applique {t} [Goudron] à tous, puis chaque ennemi subit {k} fois son Goudron. [Épuise].',
  x => { x.foes('tar', x.v.t); x.g.foes().slice().forEach(e => x.g.hurt(e, (e.st.tar || 0) * x.v.k, { src: x.p })); }, { pz: 'cast', ic: 'losange', ex: 1, cine: 'lun' });
C('l_queue', 'Coup de queue', 'lun', 1, 'A', 1, 'e', { d: [4, 6], n: 2 }, 'Inflige {d} dégâts {n} fois.', x => x.hit(x.v.d, 2), { pz: 'tour', ic: 'griffe' });
C('l_faufiler', 'Se faufiler', 'lun', 1, 'S', [1, 0], '', {}, 'Gagne 1 [Esquive]. [Épuise].', x => x.me('evade', 1), { pz: 'esquive', ic: 'plume', ex: 1 });
C('l_collant', 'Goudron collant', 'lun', 1, 'S', 1, 'e', { t: [5, 7], w: 1 }, 'Applique {t} [Goudron] et {w} [Affaibli].', x => { x.foe('tar', x.v.t); x.foe('weak', 1); }, { pz: 'cast', ic: 'goutte' });
C('l_sarcasme', 'Sarcasme', 'lun', 1, 'S', 0, 'e', { w: [1, 2] }, 'Applique {w} [Affaibli]. Pioche 1 carte.', x => { x.foe('weak', x.v.w); x.draw(1); }, { pz: 'parle', ic: 'bulle' });
C('l_regard', 'Regard blasé', 'lun', 1, 'S', 1, 'e', { c: [2, 3] }, 'Applique 1 [Vulnérable]. Pioche {c} cartes.', x => { x.foe('vuln', 1); x.draw(x.v.c); }, { pz: 'garde', ic: 'oeil' });
C('l_talon', 'Talon de velours', 'lun', 1, 'A', 1, 'e', { d: [7, 10], b: [5, 6] }, 'Inflige {d} dégâts. Si la cible a du [Goudron], gagne {b} [Blocage].', x => { const k = x.e.st.tar; x.hit(x.v.d); if (k) x.block(x.v.b); }, { pz: 'pied', ic: 'lune' });
C('l_repli', 'Dans son coin', 'lun', 1, 'S', 1, '', { b: [8, 11] }, 'Gagne {b} [Blocage].', x => x.block(x.v.b), { pz: 'garde', ic: 'lune' });
C('l_hemo', 'Marée noire', 'lun', 2, 'S', 1, 'all', { t: [5, 7] }, 'Perds 3 PV. Applique {t} [Goudron] à tous les ennemis.', x => { x.lose(3); x.foes('tar', x.v.t); }, { pz: 'cast', ic: 'vague' });
C('l_lune', 'Dans la lune', 'lun', 2, 'S', 1, '', { b: [7, 10] }, 'Gagne {b} [Blocage]. Garde ta main ce tour-ci. +1 mana au prochain tour.', x => { x.block(x.v.b); x.c.keep = 1; x.me('manap', 1); }, { pz: 'garde', ic: 'lune' });
C('l_prothese', 'Prothèse d’Aduz', 'lun', 2, 'P', 1, '', { n: [1, 2] }, 'Tes coups appliquent {n} [Goudron].', x => x.me('aduz', x.v.n), { pz: 'poing', ic: 'engrenage' });
C('l_acide', 'Acidité', 'lun', 2, 'S', 1, 'e', { k: [2, 3] }, 'Multiplie par {k} le [Goudron] de la cible. [Épuise].', x => x.foe('tar', (x.e.st.tar || 0) * (x.v.k - 1)), { pz: 'cast', ic: 'fiole', ex: 1 });
C('l_touche', 'Me touche pas', 'lun', 2, 'S', 2, '', { b: [12, 16], t: [3, 4] }, 'Gagne {b} [Blocage]. Ce tour-ci, tes agresseurs prennent {t} [Goudron] par coup.', x => { x.block(x.v.b); x.me('piquant', x.v.t); }, { pz: 'garde', ic: 'epine' });
C('l_chouquette', 'Chouquettes', 'lun', 2, 'S', 0, '', { h: [5, 8] }, 'Soigne {h} PV. [Épuise].', x => x.heal(x.v.h), { pz: 'cast', ic: 'gateau', ex: 1 });
C('l_vide', 'Corps vide', 'lun', 2, 'P', [2, 1], '', {}, 'Au début d’un tour sur deux, gagne 1 [Esquive].', x => x.me('vide', 1), { pz: 'garde', ic: 'losange' });
C('l_pacte', 'Le pacte', 'lun', 3, 'P', [3, 2], '', {}, 'Le [Goudron] des ennemis ne diminue plus.', x => x.me('pacte', 1), { pz: 'cast', ic: 'fragment', cine: 'pacte' });
C('l_colore', 'Le monde coloré', 'lun', 3, 'A', 3, 'all', { d: [12, 16], t: [5, 7] }, 'Inflige {d} dégâts et applique {t} [Goudron] à tous les ennemis.', x => { x.hitAll(x.v.d); x.foes('tar', x.v.t); }, { pz: 'saut', ic: 'palette', cine: 'colore' });
C('l_intouchable', 'Intouchable', 'lun', 3, 'P', [2, 1], '', {}, 'Au début de ton tour, si tu n’as perdu aucun PV depuis le tour d’avant : pioche 1 carte et gagne 1 mana.', x => x.me('intouch', 1), { pz: 'esquive', ic: 'plume' });
C('l_fantome', 'Présence oubliée', 'lun', 3, 'S', 2, '', { n: [2, 3] }, 'Gagne {n} [Esquive]. [Épuise].', x => x.me('evade', x.v.n), { pz: 'esquive', ic: 'plume', ex: 1 });

/* ───────── USAYUKO ───────── */
C('u_cherche', 'Cherche pas', 'usayuko', 0, 'S', 1, '', { r: [2, 3], b: [5, 6] }, 'Gagne {r} [Rage] et {b} [Blocage].', x => { x.me('rage', x.v.r); x.block(x.v.b); }, { pz: 'garde', ic: 'flamme' });
C('u_sig', 'Colère noire', 'usayuko', 0, 'A', 2, 'e', { d: [10, 13], k: [3, 4] }, 'Inflige {d} dégâts, +{k} de plus par [Rage]. Consomme ta Rage. [Épuise].', x => { x.hit(x.v.d); x.clear('rage'); }, { pz: 'poing', ic: 'flamme', ex: 1, cine: 'usayuko', dyn: x => ({ d: x.v.d + x.v.k * x.n('rage') }) });
C('u_bitume', 'Bouffer le bitume', 'usayuko', 1, 'A', 2, 'e', { d: [13, 17], w: 2 }, 'Inflige {d} dégâts. Applique {w} [Vulnérable].', x => { x.hit(x.v.d); x.foe('vuln', 2); }, { pz: 'ecrase', ic: 'poing' });
C('u_boule', 'Coup de boule', 'usayuko', 1, 'A', 1, 'e', { d: [10, 13] }, 'Inflige {d} dégâts. Perds 2 PV.', x => { x.hit(x.v.d); x.lose(2); }, { pz: 'tete', ic: 'eclat' });
C('u_plaque', 'Plaque frontale', 'usayuko', 1, 'S', 1, '', { b: [6, 8], p: [1, 2] }, 'Gagne {b} [Blocage] et {p} [Blindage].', x => { x.block(x.v.b); x.me('plate', x.v.p); }, { pz: 'garde', ic: 'bouclier' });
C('u_tentacules', 'Tentacules', 'usayuko', 1, 'A', 1, 'all', { d: [5, 7] }, 'Inflige {d} dégâts à tous les ennemis.', x => x.hitAll(x.v.d), { pz: 'tour', ic: 'tentacule' });
C('u_chien', 'Le chien d’abord', 'usayuko', 1, 'A', 1, 'e', { d: [6, 9] }, 'Un chien fonce : {d} dégâts. Pioche 1 carte.', x => { x.hit(x.v.d); x.draw(1); }, { pz: 'siffle', ic: 'chien' });
C('u_loubard', 'Loubard', 'usayuko', 1, 'S', 0, 'e', { r: [1, 2] }, 'Gagne {r} [Rage]. Applique 1 [Vulnérable].', x => { x.me('rage', x.v.r); x.foe('vuln', 1); }, { pz: 'parle', ic: 'langue' });
C('u_encaisser', 'Encaisser', 'usayuko', 1, 'S', 1, '', { b: [8, 11] }, 'Gagne {b} [Blocage] et 1 [Rage].', x => { x.block(x.v.b); x.me('rage', 1); }, { pz: 'garde', ic: 'bouclier' });
C('u_chouette', 'La chouette', 'usayuko', 2, 'S', 1, 'all', { w: [1, 2] }, 'Applique {w} [Affaibli] à tous les ennemis. Pioche 1 carte.', x => { x.foes('weak', x.v.w); x.draw(1); }, { pz: 'siffle', ic: 'chouette' });
C('u_ours', 'L’ours', 'usayuko', 2, 'A', 3, 'e', { d: [18, 24] }, 'Un ours charge : {d} dégâts. Coûte 1 de moins par tranche de 3 [Rage].', x => x.hit(x.v.d), { pz: 'siffle', ic: 'ours', cf: x => -Math.floor(x.n('rage') / 3) });
C('u_pointes', 'Bracelets à pointes', 'usayuko', 2, 'P', 1, '', { n: [3, 5] }, 'Gagne {n} [Épines].', x => x.me('thorns', x.v.n), { pz: 'garde', ic: 'epine' });
C('u_hyper', 'Hyperactif', 'usayuko', 2, 'P', 1, '', { n: [2, 3] }, 'Chaque fois que tu gagnes de la [Rage], gagne {n} [Blocage].', x => x.me('hyper', x.v.n), { pz: 'saut', ic: 'eclair' });
C('u_speedrun', 'Speedrun', 'usayuko', 2, 'S', [1, 0], '', { c: 3 }, 'Pioche {c} cartes. [Épuise].', x => x.draw(3), { pz: 'course', ic: 'manette', ex: 1 });
C('u_represailles', 'Représailles', 'usayuko', 2, 'A', 2, 'all', { b: [8, 11], k: 2 }, 'Gagne {b} [Blocage]. Chaque ennemi subit {k} fois tes [Épines].', x => { x.block(x.v.b); const n = x.n('thorns') * 2; if (n) x.g.foes().slice().forEach(e => x.g.hurt(e, n, { src: x.p })); }, { pz: 'garde', ic: 'epine' });
C('u_legende', 'Fureur tenace', 'usayuko', 3, 'P', [2, 1], '', {}, 'Ta [Rage] ne baisse plus à la fin du tour. Gagne 2 Rage.', x => { x.me('tenace', 1); x.me('rage', 2); }, { pz: 'garde', ic: 'flamme' });
C('u_meute', 'La meute', 'usayuko', 3, 'A', 2, 'all', { d: [5, 6], n: [4, 5] }, 'Les animaux attaquent : {d} dégâts à un ennemi au hasard, {n} fois.', x => x.hitRand(x.v.d, x.v.n), { pz: 'siffle', ic: 'ours', cine: 'meute' });
C('u_amis', 'Pas mes amis', 'usayuko', 3, 'P', 1, '', { n: [2, 3] }, 'Quand toi ou un allié perd des PV sur une attaque, gagne {n} [Rage] et rends 5 dégâts à l’agresseur.', x => x.me('amis', x.v.n), { pz: 'poing', ic: 'coeur' });
C('u_rempart', 'Derrière moi !', 'usayuko', 3, 'S', 2, '', { b: [16, 21] }, 'Gagne {b} [Blocage] et 3 [Épines]. Tous les ennemis te visent ce tour-ci.', x => { x.block(x.v.b); x.me('thorns', 3); x.taunt(); }, { pz: 'garde', ic: 'bouclier' });

/* ───────── ASHURA ───────── */
C('a_terrestre', 'Drone terrestre', 'ashura', 0, 'S', [1, 0], '', {}, 'Déploie un [Drone terrestre] : il donne du Blocage.', x => x.drone('T'), { pz: 'cast', ic: 'droneT' });
C('a_sig', 'Échec et mat', 'ashura', 0, 'A', 2, 'all', { d: [6, 9], n: 2 }, 'Tous tes drones se déclenchent {n} fois. Inflige {d} dégâts à tous les ennemis. [Épuise].', x => { for (let i = 0; i < 2; i++) x.c.drones.slice().forEach(d => x.g.droneFire(x, d, 1)); x.hitAll(x.v.d); }, { pz: 'cast', ic: 'hexagone', ex: 1, cine: 'ashura' });
C('a_aerien', 'Drone aérien', 'ashura', 1, 'S', 1, '', { c: [0, 1] }, 'Déploie un [Drone aérien] : il tire sur l’ennemi le plus faible.{+ Pioche 1 carte.}', x => { x.drone('A'); if (x.v.c) x.draw(1); }, { pz: 'cast', ic: 'droneA' });
C('a_kick', 'Virage serré', 'ashura', 1, 'A', 1, 'e', { d: [7, 9], k: [1, 2] }, 'Inflige {d} dégâts, +{k} par drone déployé.', x => x.hit(x.v.d), { pz: 'pied', ic: 'roue', dyn: x => ({ d: x.v.d + x.v.k * (x.c.drones || []).length }) });
C('a_parefeu', 'Pare-feu', 'ashura', 1, 'S', 1, '', { b: [5, 6], k: [2, 3] }, 'Gagne {b} [Blocage], +{k} par drone.', x => x.block(x.v.b), { pz: 'garde', ic: 'hexagone', dyn: x => ({ b: x.v.b + x.v.k * (x.c.drones || []).length }) });
C('a_reperage', 'Repérage', 'ashura', 1, 'S', 0, 'e', { w: [1, 2] }, 'Applique {w} [Vulnérable]. Pioche 1 carte.', x => { x.foe('vuln', x.v.w); x.draw(1); }, { pz: 'cast', ic: 'oeil' });
C('a_piratage', 'Piratage', 'ashura', 1, 'A', 1, 'e', { d: [5, 7], w: [2, 3] }, 'Inflige {d} dégâts. Applique {w} [Affaibli].', x => { x.hit(x.v.d); x.foe('weak', x.v.w); }, { pz: 'cast', ic: 'ecran' });
C('a_planb', 'Plan B', 'ashura', 1, 'S', 1, '', { b: [7, 10] }, 'Gagne {b} [Blocage]. Choisis une carte à conserver pour le prochain tour.', x => { x.block(x.v.b); x.choose('retain', 'hand', 1, 'Garder quelle carte ?'); }, { pz: 'garde', ic: 'livre' });
C('a_graffiti', 'Graffiti', 'ashura', 1, 'A', 1, 'all', { d: [5, 7] }, 'Inflige {d} dégâts à tous les ennemis.', x => x.hitAll(x.v.d), { pz: 'taille', ic: 'spray' });
C('a_araignee', 'Drone araignée', 'ashura', 2, 'S', [1, 0], '', {}, 'Déploie un [Drone araignée] : il pirate les ennemis.', x => x.drone('S'), { pz: 'cast', ic: 'droneS' });
C('a_calib', 'Surcadençage', 'ashura', 2, 'P', 1, '', { n: [1, 2] }, 'Gagne {n} [Calibrage].', x => x.me('calib', x.v.n), { pz: 'cast', ic: 'engrenage' });
C('a_lrs', 'L.R.S.', 'ashura', 2, 'P', [1, 0], '', {}, 'Pioche 1 carte de plus à chaque tour.', x => x.me('pioche', 1), { pz: 'pied', ic: 'roue' });
C('a_autodestruct', 'Autodestruction', 'ashura', 2, 'S', 0, '', { n: [2, 3] }, 'Ton plus ancien drone se déclenche {n} fois, puis disparaît.', x => { const d = x.c.drones.shift(); if (d) for (let i = 0; i < x.v.n; i++) x.g.droneFire(x, d, 1); }, { pz: 'cast', ic: 'eclat' });
C('a_calcul', 'Calcul', 'ashura', 2, 'S', [1, 0], '', {}, 'Choisis une carte de ta pioche et mets-la dans ta main. [Épuise].', x => x.choose('fetch', 'draw', 1, 'Chercher quelle carte ?'), { pz: 'parle', ic: 'livre', ex: 1 });
C('a_newton', 'Fluide non newtonien', 'ashura', 2, 'P', [2, 1], '', { n: 4 }, 'Tout coup reçu de plus de 8 dégâts est réduit de {n}.', x => x.me('newton', x.v.n), { pz: 'garde', ic: 'goutte' });
C('a_moteur', 'Moteur électrique', 'ashura', 2, 'S', 0, '', { m: [1, 2] }, 'Gagne {m} mana. [Épuise].', x => x.mana(x.v.m), { pz: 'course', ic: 'eclair', ex: 1 });
C('a_essaim', 'L’essaim', 'ashura', 3, 'S', [3, 2], '', {}, 'Remplis tous tes emplacements libres de [Drones aériens], puis chaque drone se déclenche. [Épuise].', x => { while (x.c.drones.length < x.c.slots) x.drone('A'); x.c.drones.slice().forEach(d => x.g.droneFire(x, d, 1)); }, { pz: 'cast', ic: 'droneA', ex: 1, cine: 'essaim' });
C('a_stratege', 'Stratège', 'ashura', 3, 'P', [3, 2], '', {}, 'Tes drones agissent aussi au début de ton tour.', x => x.me('stratege', 1), { pz: 'parle', ic: 'livre' });
C('a_slot', 'Rack modulaire', 'ashura', 3, 'P', 1, '', { n: [1, 2] }, '+{n} emplacement de drone. Déploie un [Drone terrestre].', x => { x.c.slots += x.v.n; x.drone('T'); }, { pz: 'cast', ic: 'droneT' });
C('a_demon', 'Côté démoniaque', 'ashura', 3, 'A', 2, 'e', { d: [24, 31] }, 'Perds 4 PV. Inflige {d} dégâts.', x => { x.lose(4); x.hit(x.v.d); }, { pz: 'ecrase', ic: 'flamme', cine: 'demon' });

/* ───────── SILVA ───────── */
C('v_caillou', 'Caillou', 'silva', 9, 'A', 0, 'e', { d: [4, 6] }, 'Inflige {d} dégâts. [Épuise].', x => x.hit(x.v.d), { pz: 'tir', ic: 'caillou', ex: 1, tok: 1, dyn: x => ({ d: x.v.d + x.n('fronde') }) });
C('v_petard', 'Pétard', 'silva', 9, 'A', 0, 'all', { d: [3, 5] }, 'Inflige {d} dégâts à tous les ennemis. [Épuise].', x => x.hitAll(x.v.d), { pz: 'tir', ic: 'bombe', ex: 1, tok: 1, dyn: x => ({ d: x.v.d + x.n('fronde') }) });
C('v_lance', 'Lance-cailloux', 'silva', 0, 'S', 1, '', { n: [2, 3] }, 'Ajoute {n} [Cailloux] à ta main.', x => x.add('v_caillou', 'hand', x.v.n), { pz: 'tir', ic: 'caillou' });
C('v_sig', 'Pluie de météores', 'silva', 0, 'A', 2, 'all', { d: [5, 6], n: 4 }, 'Dépense toutes tes [Étoiles]. {d} dégâts à un ennemi au hasard, {n} fois, +1 par Étoile. [Épuise].', x => { const n = x.v.n; x.clear('star'); x.hitRand(x.v.d, n); }, { pz: 'cast', ic: 'etoile', ex: 1, cine: 'silva', dyn: x => ({ n: x.v.n + x.n('star') }) });
C('v_grappin', 'Grappin', 'silva', 1, 'A', 1, 'e', { d: [6, 9] }, 'Inflige {d} dégâts. Pioche 1 carte.', x => { x.hit(x.v.d); x.draw(1); }, { pz: 'tir', ic: 'grappin' });
C('v_gravier', 'Poignée de gravier', 'silva', 1, 'S', 1, '', { n: [3, 4] }, 'Ajoute {n} [Cailloux] à ta main. [Épuise].', x => x.add('v_caillou', 'hand', x.v.n), { pz: 'tir', ic: 'caillou', ex: 1 });
C('v_voeu', 'Vœu', 'silva', 1, 'S', 0, '', { s: [1, 2] }, 'Gagne {s} [Étoile] de plus.', x => x.me('star', x.v.s), { pz: 'cast', ic: 'etoile' });
C('v_col', 'Col de fourrure', 'silva', 1, 'S', 1, '', { b: [8, 11] }, 'Gagne {b} [Blocage].', x => x.block(x.v.b), { pz: 'garde', ic: 'bouclier' });
C('v_petards', 'Boîte de pétards', 'silva', 1, 'S', 1, '', { n: [2, 3] }, 'Ajoute {n} [Pétards] à ta main.', x => x.add('v_petard', 'hand', x.v.n), { pz: 'tir', ic: 'bombe' });
C('v_reflexion', 'Réflexion', 'silva', 1, 'S', 1, '', { c: [3, 4] }, 'Pioche {c} cartes, puis défausse 1 carte au choix.', x => { x.draw(x.v.c); x.choose('discard', 'hand', 1, 'Défausser quelle carte ?'); }, { pz: 'parle', ic: 'livre' });
C('v_essai', 'Tir d’essai', 'silva', 1, 'A', 0, 'e', { d: [4, 6] }, 'Inflige {d} dégâts. Doublé si c’est ta première carte du tour.', x => x.hit(x.v.d), { pz: 'tir', ic: 'cible', dyn: x => ({ d: x.v.d * (x.c.played ? 1 : 2) }) });
C('v_filante', 'Étoile filante', 'silva', 2, 'A', 0, 'e', { d: [13, 17] }, 'Inflige {d} dégâts.', x => x.hit(x.v.d), { pz: 'tir', ic: 'etoile', sc: 2 });
C('v_ourse', 'Grande Ourse', 'silva', 2, 'S', 0, '', { b: [15, 20] }, 'Gagne {b} [Blocage].', x => x.block(x.v.b), { pz: 'garde', ic: 'ours', sc: 3 });
C('v_lactee', 'Voie lactée', 'silva', 2, 'P', 1, '', { n: [1, 2] }, 'Au début de ton tour, gagne {n} [Étoile].', x => x.me('lactee', x.v.n), { pz: 'cast', ic: 'etoile' });
C('v_fronde', 'Lanceur amélioré', 'silva', 2, 'P', 1, '', { n: [2, 3] }, 'Tes Cailloux et Pétards infligent {n} dégâts de plus.', x => x.me('fronde', x.v.n), { pz: 'tir', ic: 'engrenage' });
C('v_pari', 'Pari naïf', 'silva', 2, 'S', 0, '', { m: [2, 3] }, 'Gagne {m} mana. Ajoute un [Échec] à ta défausse.', x => { x.mana(x.v.m); x.add('echec', 'disc', 1); }, { pz: 'parle', ic: 'piece' });
C('v_justice', 'Justice', 'silva', 2, 'A', 2, 'e', { d: [11, 14], k: [4, 6] }, 'Inflige {d} dégâts, +{k} par malus différent sur la cible.', x => x.hit(x.v.d), { pz: 'ecrase', ic: 'balance', dyn: x => ({ d: x.v.d + x.v.k * (x.e ? ['vuln', 'weak', 'tar', 'mark', 'doubt'].filter(k => x.e.st[k]).length : 0) }) });
C('v_polyglotte', 'Polyglotte', 'silva', 2, 'S', 1, '', { n: [1, 2] }, 'Ajoute {n} carte d’un autre élève à ta main. Coût 0 ce tour-ci. [Épuise].', x => { for (let i = 0; i < x.v.n; i++) x.add(x.g.pickCard(x.g.rand(Object.keys(HEROES).filter(h => h !== x.p.hero)), c => !c.sc && !c.bc), 'hand', 1, { cz: 0, tmp: 1 }); }, { pz: 'parle', ic: 'bulle', ex: 1 });
C('v_lacher', 'Ne rien lâcher', 'silva', 2, 'P', 1, '', { n: [2, 3] }, 'Chaque Caillou ou Pétard joué donne {n} [Blocage].', x => x.me('lacher', x.v.n), { pz: 'garde', ic: 'bouclier' });
C('v_constellation', 'Constellation', 'silva', 3, 'A', 0, 'all', { d: [12, 16], n: 2 }, 'Inflige {d} dégâts à tous les ennemis, {n} fois.', x => x.hitAll(x.v.d, 2), { pz: 'cast', ic: 'etoile', sc: 5, cine: 'constellation' });
C('v_idealiste', 'Idéaliste', 'silva', 3, 'P', 2, 'all', { n: [1, 2] }, 'Toute l’équipe gagne {n} [Force] et {n} [Agilité].', x => x.g.up().forEach(p => { x.g.st(p, 'str', x.v.n); x.g.st(p, 'dex', x.v.n); }), { pz: 'parle', ic: 'soleil' });
C('v_depart', 'Nouveau départ', 'silva', 3, 'S', [1, 0], '', { c: 5 }, 'Défausse ta main. Pioche {c} cartes. Gagne 1 mana. [Épuise].', x => { x.g.discardHand(x.p, 1); x.draw(5); x.mana(1); }, { pz: 'cast', ic: 'soleil', ex: 1 });

/* ───────── LYSIA ───────── */
C('y_recharge', 'Recharge', 'lysia', 0, 'S', 0, '', { e: [4, 6] }, 'Gagne {e} [Batterie].', x => x.me('batt', x.v.e), { pz: 'cast', ic: 'batterie' });
C('y_sig', 'Surtension', 'lysia', 0, 'A', 2, 'all', { d: [8, 11], k: 2 }, 'Vide ta [Batterie] : {d} dégâts à tous les ennemis, +{k} par charge. [Épuise].', x => { x.hitAll(x.v.d); x.clear('batt'); }, { pz: 'cast', ic: 'eclair', ex: 1, cine: 'lysia', dyn: x => ({ d: x.v.d + x.v.k * x.n('batt') }) });
C('y_natte', 'Coup de natte', 'lysia', 1, 'A', 1, 'e', { d: [8, 11] }, 'Inflige {d} dégâts. Gagne 1 [Batterie].', x => { x.hit(x.v.d); x.me('batt', 1); }, { pz: 'tour', ic: 'noeud' });
C('y_sourire', 'Grand sourire', 'lysia', 1, 'S', 1, 'all', { b: [7, 9] }, 'Toute l’équipe gagne {b} [Blocage].', x => x.blockAll(x.v.b), { pz: 'parle', ic: 'coeur' });
C('y_decharge', 'Décharge', 'lysia', 1, 'A', 0, 'e', { d: [9, 13] }, 'Inflige {d} dégâts.', x => x.hit(x.v.d), { pz: 'cast', ic: 'eclair', bc: 2 });
C('y_bricolage', 'Rafistolage', 'lysia', 1, 'S', 1, '', { b: [6, 8], h: [2, 3] }, 'Gagne {b} [Blocage]. Soigne {h} PV.', x => { x.block(x.v.b); x.heal(x.v.h); }, { pz: 'garde', ic: 'engrenage' });
C('y_cable', 'Câble tendu', 'lysia', 1, 'A', 1, 'e', { d: [6, 8] }, 'Inflige {d} dégâts. Applique 1 [Affaibli]. Gagne 1 [Batterie].', x => { x.hit(x.v.d); x.foe('weak', 1); x.me('batt', 1); }, { pz: 'taille', ic: 'prise' });
C('y_fleurs', 'Bouquet', 'lysia', 1, 'S', 0, 'all', { h: [1, 2] }, 'Toute l’équipe se soigne de {h} PV. Pioche 1 carte.', x => { x.g.up().forEach(p => x.heal(x.v.h, p)); x.draw(1); }, { pz: 'cast', ic: 'fleur' });
C('y_semelles', 'Semelles compensées', 'lysia', 1, 'A', 2, 'e', { d: [13, 17] }, 'Inflige {d} dégâts. Applique 1 [Vulnérable].', x => { x.hit(x.v.d); x.foe('vuln', 1); }, { pz: 'ecrase', ic: 'chaussure' });
C('y_cuisine', 'Cuisine chaotique', 'lysia', 2, 'S', 1, 'all', { n: [2, 3] }, '{n} effets au hasard : soin, explosion, mana, pioche, ou brûlure.', x => { for (let i = 0; i < x.v.n; i++) x.g.cuisine(x); }, { pz: 'cast', ic: 'marmite' });
C('y_turbo', 'Mode turbo', 'lysia', 2, 'S', 0, '', { c: [2, 3] }, 'Gagne 1 mana. Pioche {c} cartes.', x => { x.mana(1); x.draw(x.v.c); }, { pz: 'course', ic: 'eclair', bc: 3 });
C('y_thermique', 'Blindage thermique', 'lysia', 2, 'S', 0, '', { b: [15, 20] }, 'Gagne {b} [Blocage].', x => x.block(x.v.b), { pz: 'garde', ic: 'bouclier', bc: 4 });
C('y_generateur', 'Générateur', 'lysia', 2, 'P', 1, '', { n: [2, 3] }, 'Au début de ton tour, gagne {n} [Batterie].', x => x.me('gener', x.v.n), { pz: 'cast', ic: 'batterie' });
C('y_piece', 'Pièce détachée', 'lysia', 2, 'S', 0, '', { e: [3, 5] }, 'Épuise une carte de ta main. Gagne {e} [Batterie] et pioche 1 carte.', x => { x.me('batt', x.v.e); x.draw(1); x.choose('exhaust', 'hand', 1, 'Démonter quelle carte ?'); }, { pz: 'taille', ic: 'engrenage' });
C('y_calin', 'Câlin électrique', 'lysia', 2, 'A', 1, 'e', { d: [5, 8] }, 'Inflige {d} dégâts et [Étourdit] la cible. Un boss est seulement Affaibli 3. [Épuise].', x => { x.hit(x.v.d); if (x.e.hp > 0) x.e.boss ? x.foe('weak', 3) : x.foe('stun', 1); }, { pz: 'poing', ic: 'coeur', bc: 4, ex: 1 });
C('y_utile', 'Toujours utile', 'lysia', 2, 'P', 1, '', { n: [4, 6] }, 'Quand tu joues une carte à [Batterie], toute l’équipe gagne {n} [Blocage].', x => x.me('utile', x.v.n), { pz: 'parle', ic: 'coeur' });
C('y_coeur', 'Cœur étoilé', 'lysia', 3, 'P', [3, 2], '', {}, 'Gagne 1 mana de plus à chaque tour.', x => x.me('manaup', 1), { pz: 'cast', ic: 'etoile' });
C('y_court', 'Court-circuit', 'lysia', 3, 'A', 0, 'e', { d: [36, 46] }, 'Inflige {d} dégâts.', x => x.hit(x.v.d), { pz: 'ecrase', ic: 'eclair', bc: 8, cine: 'court' });
C('y_reboot', 'Redémarrage', 'lysia', 3, 'P', [2, 1], '', {}, 'La prochaine fois que tu tomberais à 0 PV ce combat, reviens à 30 % de tes PV.', x => x.me('reboot', 1), { pz: 'garde', ic: 'ecran', ex: 1 });

/* ───────── MILES ───────── */
C('m_vise', 'Dans le viseur', 'miles', 0, 'S', 0, 'e', { m: [2, 3] }, 'Applique {m} [Viseur].', x => x.foe('mark', x.v.m), { pz: 'vise', ic: 'cible' });
C('m_sig', 'En plein centre', 'miles', 0, 'A', 2, 'e', { d: [18, 24] }, 'Applique 1 [Viseur]. Inflige {d} dégâts. [Épuise].', x => { x.foe('mark', 1); x.hit(x.v.d); }, { pz: 'vise', ic: 'cible', ex: 1, cine: 'miles' });
C('m_regle', 'Coup de règle', 'miles', 1, 'A', 1, 'e', { d: [9, 12] }, 'Inflige {d} dégâts.', x => x.hit(x.v.d), { pz: 'taille', ic: 'regle' });
C('m_millimetre', 'Au millimètre', 'miles', 1, 'A', 1, 'e', { d: [6, 8] }, 'Inflige {d} dégâts. Triplés si les PV de la cible sont un multiple de 5.', x => x.hit(x.v.d), { pz: 'taille', ic: 'regle', dyn: x => ({ d: x.v.d * (x.e && x.e.hp % 5 === 0 ? 3 : 1) }) });
C('m_bully', 'Petit bully', 'miles', 1, 'S', 1, 'e', { w: [2, 3] }, 'Applique {w} [Affaibli] et {w} [Vulnérable].', x => { x.foe('weak', x.v.w); x.foe('vuln', x.v.w); }, { pz: 'parle', ic: 'langue' });
C('m_ricane', 'Ricanement', 'miles', 1, 'S', 0, 'e', { c: [1, 2] }, 'Applique 1 [Viseur]. Pioche {c} carte.', x => { x.foe('mark', 1); x.draw(x.v.c); }, { pz: 'parle', ic: 'croc' });
C('m_billes', 'Pistolet à billes', 'miles', 1, 'A', 1, 'e', { d: 2, n: [4, 5] }, 'Inflige {d} dégâts {n} fois.', x => x.hit(x.v.d, x.v.n), { pz: 'vise', ic: 'pistolet' });
C('m_parade', 'Mesurer la distance', 'miles', 1, 'S', 1, '', { b: [8, 11] }, 'Gagne {b} [Blocage].', x => x.block(x.v.b), { pz: 'garde', ic: 'regle' });
C('m_croc', 'Croc', 'miles', 1, 'A', 1, 'e', { d: [6, 8], h: [2, 3] }, 'Inflige {d} dégâts. Soigne {h} PV.', x => { x.hit(x.v.d); x.heal(x.v.h); }, { pz: 'tete', ic: 'croc' });
C('m_devorer', 'Dévorer', 'miles', 2, 'A', 2, 'e', { d: [13, 18] }, 'Inflige {d} dégâts. Si ça achève la cible : soigne 7 PV et gagne 2 PV max. [Épuise].', x => { x.hit(x.v.d); if (x.e.hp <= 0) { x.p.max += 2; x.heal(9); } }, { pz: 'tete', ic: 'croc', ex: 1 });
C('m_echecs', 'Partie d’échecs', 'miles', 2, 'S', 1, '', { b: [6, 9] }, 'Gagne {b} [Blocage]. Pioche 2 cartes de plus au prochain tour.', x => { x.block(x.v.b); x.me('piochep', 2); }, { pz: 'garde', ic: 'pion' });
C('m_pasmal', 'Même pas mal', 'miles', 2, 'S', 1, '', { b: [5, 9] }, 'Efface toute ta [Douleur]. Gagne {b} [Blocage].', x => { x.clear('pain'); x.block(x.v.b); }, { pz: 'garde', ic: 'croc' });
C('m_image', 'Image soignée', 'miles', 2, 'P', 1, '', { n: [3, 4] }, 'Quand tu poses un [Viseur], gagne {n} [Blocage].', x => x.me('image', x.v.n), { pz: 'garde', ic: 'cravate' });
C('m_oeil', 'Œil-viseur', 'miles', 2, 'P', [2, 1], '', {}, 'Au début de ton tour, applique 1 [Viseur] à tous les ennemis.', x => x.me('oeilv', 1), { pz: 'vise', ic: 'cible' });
C('m_double', 'Double décimètre', 'miles', 2, 'A', 2, 'e', { d: [8, 11], n: 2 }, 'Inflige {d} dégâts {n} fois. Pioche 1 carte par critique.', x => { const k = Math.min(2, x.e.st.mark || 0); x.hit(x.v.d, 2); if (k) x.draw(k); }, { pz: 'tour', ic: 'regle' });
C('m_potes', 'Pour mes potes', 'miles', 2, 'S', 0, 'ally', { m: [1, 2] }, 'Un allié (ou toi) gagne {m} mana et pioche 1 carte. [Épuise].', x => { const y = x.as(x.a || x.p); y.mana(x.v.m); y.draw(1); }, { pz: 'parle', ic: 'coeur', ex: 1 });
C('m_festin', 'Le festin', 'miles', 3, 'P', [2, 1], '', {}, 'Quand un ennemi tombe, soigne 5 PV et gagne 2 [Force].', x => x.me('festin', 1), { pz: 'tete', ic: 'croc' });
C('m_headshot', 'Tir parfait', 'miles', 3, 'A', 3, 'e', { d: [22, 28], k: [6, 8] }, 'Inflige {d} dégâts, +{k} par [Viseur]. Consomme tous les Viseurs.', x => { x.hit(x.v.d); delete x.e.st.mark; }, { pz: 'vise', ic: 'cible', cine: 'tir', dyn: x => ({ d: x.v.d + x.v.k * (x.e ? x.e.st.mark || 0 : 0) }) });
C('m_sentir', 'Ne plus rien sentir', 'miles', 3, 'P', [2, 1], '', {}, 'Tous les dégâts subis deviennent de la [Douleur], qui se paie un tiers à la fois.', x => x.me('engourdi', 1), { pz: 'garde', ic: 'oeil' });
C('m_perfection', 'Perfectionniste', 'miles', 3, 'P', [2, 1], '', {}, 'Tes critiques infligent le double de dégâts, au lieu de +50 %.', x => x.me('perfec', 1), { pz: 'vise', ic: 'regle' });

/* ───────── DANIEL ───────── */
C('d_ble', 'Semer du blé', 'daniel', 0, 'S', [1, 0], '', {}, 'Plante du [Blé] : dans 2 tours, 10 Blocage pour toute l’équipe.', x => x.plant('ble'), { pz: 'seme', ic: 'ble' });
C('d_sig', 'Touche pas à ma famille', 'daniel', 0, 'A', 2, 'e', { d: [10, 15] }, 'Inflige {d} dégâts, plus ton [Blocage]. [Épuise].', x => x.hit(x.v.d), { pz: 'ecrase', ic: 'maison', ex: 1, cine: 'daniel', dyn: x => ({ d: x.v.d + (x.p.block || 0) }) });
C('d_citrouille', 'Citrouille', 'daniel', 1, 'S', [1, 0], '', {}, 'Plante une [Citrouille] : dans 3 tours, 20 dégâts à l’ennemi le plus solide.', x => x.plant('citrouille'), { pz: 'seme', ic: 'citrouille' });
C('d_fraises', 'Fraisiers', 'daniel', 1, 'S', [1, 0], '', {}, 'Plante des [Fraises] : dans 2 tours, l’équipe se soigne de 3 PV et tu pioches 1 carte.', x => x.plant('fraise'), { pz: 'seme', ic: 'fraise' });
C('d_arrosoir', 'Arrosoir', 'daniel', 1, 'S', 1, '', { b: [6, 9] }, 'Gagne {b} [Blocage]. Tes cultures avancent d’un tour.', x => { x.block(x.v.b); x.g.grow(x); }, { pz: 'cast', ic: 'arrosoir' });
C('d_fourche', 'Fourche', 'daniel', 1, 'A', 1, 'e', { d: [8, 11], k: 2 }, 'Inflige {d} dégâts, +{k} par culture plantée.', x => x.hit(x.v.d), { pz: 'taille', ic: 'fourche', dyn: x => ({ d: x.v.d + x.v.k * (x.c.crops || []).length }) });
C('d_fenetres', 'Fermer les fenêtres', 'daniel', 1, 'S', 1, 'all', { b: [7, 9] }, 'Toute l’équipe gagne {b} [Blocage].', x => x.blockAll(x.v.b), { pz: 'garde', ic: 'maison' });
C('d_plat', 'Plat chaud', 'daniel', 1, 'S', 1, 'ally', { h: [6, 9] }, 'Soigne un allié (ou toi) de {h} PV. [Épuise].', x => x.heal(x.v.h, x.a || x.p), { pz: 'cast', ic: 'marmite', ex: 1 });
C('d_pelle', 'Coup de pelle', 'daniel', 1, 'A', 2, 'e', { d: [13, 17], w: 2 }, 'Inflige {d} dégâts. Applique {w} [Affaibli].', x => { x.hit(x.v.d); x.foe('weak', 2); }, { pz: 'ecrase', ic: 'pelle' });
C('d_cafe', 'Café serré', 'daniel', 2, 'S', 0, '', { c: [0, 1] }, 'Plante du [Café] : au prochain tour, +2 mana.{+ Pioche 1 carte.}', x => { x.plant('cafe'); if (x.v.c) x.draw(1); }, { pz: 'seme', ic: 'cafe' });
C('d_autorite', 'Autorité', 'daniel', 2, 'S', 1, 'all', { w: [1, 2] }, 'Applique {w} [Affaibli] et {w} [Vulnérable] à tous les ennemis.', x => { x.foes('weak', x.v.w); x.foes('vuln', x.v.w); }, { pz: 'parle', ic: 'oeil' });
C('d_cloture', 'Clôture', 'daniel', 2, 'S', 2, '', { b: [14, 18] }, 'Gagne {b} [Blocage]. Ton Blocage reste au prochain tour.', x => { x.block(x.v.b); x.me('garde1', 1); }, { pz: 'garde', ic: 'bouclier' });
C('d_engrais', 'Engrais', 'daniel', 2, 'P', 1, '', { n: [3, 5] }, 'Tes récoltes de blé et de citrouille donnent {n} de plus, les fraises 2.', x => x.me('engrais', x.v.n), { pz: 'seme', ic: 'fiole' });
C('d_neutre', 'Regard neutre', 'daniel', 2, 'S', 0, '', { b: [3, 5], c: 1 }, 'Gagne {b} [Blocage]. Pioche {c} carte.', x => { x.block(x.v.b); x.draw(1); }, { pz: 'garde', ic: 'oeil' });
C('d_recolte', 'Récolte anticipée', 'daniel', 2, 'S', [1, 0], '', {}, 'Récolte tout de suite toutes tes cultures. [Épuise].', x => x.g.harvest(x, 1), { pz: 'taille', ic: 'ble', ex: 1 });
C('d_mur', 'Mur de la ferme', 'daniel', 2, 'A', [1, 0], 'e', { d: 0 }, 'Inflige des dégâts égaux à ton [Blocage] ({d}).', x => x.hit(x.v.d), { pz: 'poing', ic: 'maison', dyn: x => ({ d: x.p.block || 0 }) });
C('d_fondations', 'Fondations', 'daniel', 3, 'P', [3, 2], '', {}, 'Ton [Blocage] ne disparaît plus au début du tour.', x => x.me('fond', 1), { pz: 'garde', ic: 'maison' });
C('d_juger', 'Juger trop vite', 'daniel', 3, 'A', 2, 'e', { d: [20, 26] }, 'Inflige {d} dégâts. +50 % si la cible s’apprête à attaquer.', x => x.hit(x.v.d), { pz: 'ecrase', ic: 'pelle', cine: 'juger', dyn: x => ({ d: Math.floor(x.v.d * (x.e && x.e.next && x.e.next.a ? 1.5 : 1)) }) });
C('d_maisonnee', 'Grande maisonnée', 'daniel', 3, 'P', [2, 1], '', {}, '+1 parcelle. Au début de ton tour, une culture au hasard est plantée.', x => { x.c.plots++; x.me('maison', 1); }, { pz: 'parle', ic: 'maison' });
C('d_pere', 'Figure paternelle', 'daniel', 3, 'P', 1, '', { n: [3, 5] }, 'Quand toi ou un allié perd des PV, vous gagnez tous les deux {n} [Blocage].', x => x.me('pere', x.v.n), { pz: 'garde', ic: 'coeur' });

/* ───────── NEUTRES ───────── */
C('n_boulette', 'Boulette de papier', 'neutre', 1, 'A', 0, 'e', { d: [5, 8] }, 'Inflige {d} dégâts.', x => x.hit(x.v.d), { pz: 'tir', ic: 'boulette' });
C('n_antiseche', 'Antisèche', 'neutre', 2, 'S', 0, '', { c: [2, 3] }, 'Pioche {c} cartes. [Épuise].', x => x.draw(x.v.c), { pz: 'cast', ic: 'livre', ex: 1 });
C('n_encre', 'Bombe d’encre', 'neutre', 2, 'A', 1, 'all', { d: [7, 10] }, 'Inflige {d} dégâts à tous. Applique 1 [Affaibli] à tous.', x => { x.hitAll(x.v.d); x.foes('weak', 1); }, { pz: 'tir', ic: 'bombe' });
C('n_pansement', 'Pansement', 'neutre', 2, 'S', 0, 'ally', { h: [5, 8] }, 'Soigne un allié (ou toi) de {h} PV. [Épuise].', x => x.heal(x.v.h, x.a || x.p), { pz: 'cast', ic: 'pansement', ex: 1 });
C('n_equipe', 'Travail d’équipe', 'neutre', 2, 'S', 1, 'all', { b: [8, 11] }, 'Toute l’équipe gagne {b} [Blocage]. [Épuise].', x => x.blockAll(x.v.b), { pz: 'parle', ic: 'coeur', ex: 1 });
C('n_recre', 'Récréation', 'neutre', 3, 'S', 0, '', { m: [2, 3] }, 'Gagne {m} mana. [Épuise].', x => x.mana(x.v.m), { pz: 'saut', ic: 'cloche', ex: 1 });
C('n_heritage', 'Dernier exemplaire', 'neutre', 3, 'S', [2, 1], '', {}, 'Choisis une carte de ta défausse et remets-la dans ta main. [Épuise].', x => x.choose('fetch', 'disc', 1, 'Reprendre quelle carte ?'), { pz: 'cast', ic: 'livre', ex: 1 });
C('n_cocotte', 'Cocotte en papier', 'neutre', 2, 'P', 1, '', { n: [1, 2] }, 'Gagne {n} [Agilité].', x => x.me('dex', x.v.n), { pz: 'cast', ic: 'plume' });

/* ───────── ÉTATS ET MALÉDICTIONS ───────── */
C('tache', 'Tache d’encre', 'etat', 9, 'X', -1, '', {}, 'Injouable. [Éphémère].', null, { ic: 'goutte', eth: 1 });
C('echec', 'Échec', 'etat', 9, 'X', -1, '', {}, 'Injouable.', null, { ic: 'croix' });
C('agrafe', 'Agrafe', 'etat', 9, 'X', 1, '', {}, 'Ne fait rien. [Épuise].', () => { }, { ic: 'chaine', ex: 1 });
C('retard', 'Devoir en retard', 'maudit', 9, 'X', -1, '', {}, 'Injouable. Si tu la gardes en main à la fin du tour, perds 1 PV.', null, { ic: 'livre', curse: 1 });
C('murmure', 'Murmure', 'maudit', 9, 'X', -1, '', {}, 'Injouable. Quelqu’un rit dans la marge.', null, { ic: 'bulle', curse: 1 });

export const TOK = CARDS;
