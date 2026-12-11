"""Génère story/power_levels/battle.json — modèle « le rôle donne la force ».

RÈGLE : puissance = puissance propre du perso × multiplicateur du RÔLE qu'il a DANS LE SERVEUR OÙ IL SE TROUVE
  membre ×1 · staff ×3,5 · fondateur ×5 · propriétaire ×6 × f(nombre de membres)   (hors de son serveur = membre ×1)
  sans rôle / banni = membre ×1. Transformations et grosses attaques multiplient ensuite.
Étapes retenues : apparitions, changements de rôle, transformations, entraînements, GROSSES attaques seulement.
    python3 -I story/power_levels/generer_battle.py
"""
import json, math, os

ICI = os.path.dirname(os.path.abspath(__file__))
ROLE = {'membre': 1, 'staff': 3.5, 'fondateur': 5}


def proprio(m):
    return 6 * (0.25 + 0.75 * math.log(m + 1) / math.log(1025))


def r(x):
    """arrondi lisible (3 chiffres significatifs)"""
    if x <= 0: return 0
    e = 10 ** max(0, int(math.floor(math.log10(x))) - 2)
    return int(round(x / e) * e)


# sprites (clé, image, regard sur la planche)
S = {
    'evan': ('evan', 'r13_18', 'G'), 'evan_debut': ('evan', 'r14_12', 'G'), 'evan_faible': ('evan', 'r8_20', 'G'),
    'evan_rage': ('evan', 'r34_23', 'G'), 'evan_mort': ('evan', 'r1_20', 'G'), 'evan_dore': ('superevan', 'r9_9', 'D'),
    'evan_dore2': ('superevan', 'r1_11', 'D'),
    'evan2': ('evan2', 'r2_0', 'D'), 'evan2_visiteur': ('evan2', 'r83_5', 'D'), 'evan2_aura': ('evan2', 'r62_2', 'D'),
    'evan2_temp': ('evan2', 'r16_3', 'D'), 'evan2_e1': ('evan2', 'r60_2', 'D'), 'evan2_e3': ('evan2', 'r45_3', 'D'),
    'evan2_e4': ('evan2', 'r20_4', 'D'), 'evan2_ent': ('evan2', 'r37_3', 'D'), 'evan2_sphere': ('evan2', 'r61_2', 'D'),
    'evan2_roles': ('evan2', 'r82_10', 'D'), 'darkevan': ('darkevan', 'r9_9', 'D'), 'superevan': ('superevan', 'r43_10', 'D'),
    'superevan2': ('superevan', 'r43_11', 'D'), 'kameha': ('superevan', 'r3_16', 'D'),
    'ink': ('ink', 'r4_0', 'D'), 'ink_pk': ('ink', 'r4_5', 'D'), 'ink_sl': ('ink', 'r4_7', 'D'), 'ink_f': ('ink', 'r4_4', 'D'),
    'superink': ('superink', 'r5_0', 'D'),
    'ashura': ('ashura', 'r19_4', 'D'), 'ashura_arr': ('ashura', 'r6_0', 'D'), 'ashura_sans': ('ashura', 'r0_0', 'D'),
    'ashura_blast_ch': ('ashura', 'r29_12', 'D'), 'ashura_blast': ('ashura', 'r29_21', 'D'), 'ashura_lance': ('ashura', 'r26_5', 'D'),
    'darkashura': ('darkashura', 'r37_0', 'D'), 'darkashura_blast': ('darkashura', 'r10_26', 'D'), 'superashura': ('superashura', 'r1_8', 'D'),
    'luna': ('luna', 'r13_0', 'D'), 'luna_arr': ('luna', 'r25_7', 'D'), 'luna_tornade': ('luna', 'r27_15', 'D'),
    'luna_f': ('luna', 'r24_16', 'D'), 'burningluna': ('luna', 'r18_14', 'D'),
    'erzo': ('erzo', 'r0_0', 'G'), 'erzo2': ('erzo', 'r27_19', 'G'), 'erzo_cachee': ('erzo', 'r0_11', 'G'), 'erzo_lance': ('erzo', 'r7_19', 'G'),
    'hypererzo': ('hypererzo', 'r24_6', 'G'),
    'hanane': ('hanane', 'r0_0', 'D'), 'hanane_cachee': ('hanane', 'r7_4', 'D'), 'hanane_f': ('hanane', 'r8_1', 'D'),
    'superhanane': ('superhanane', 'r8_1', 'D'),
    'sasaki': ('sasaki', 'r14_16', 'G'), 'sasaki2': ('sasaki', 'r0_0', 'G'), 'canon': ('sasaki', 'r14_2', 'G'),
    'darky': ('darky', 'r2_1', 'D'), 'darkymobile': ('darky', 'r14_1', 'D'), 'darky_banni': ('darky', 'r2_0', 'D'),
    'metallix_sil': ('metallix', 'r5_5', 'D'), 'metallix': ('metallix', 'r7_18', 'D'), 'metallix_copie': ('metallix', 'r2_10', 'D'),
    'metallix_tout': ('metallix', 'r0_0', 'D'), 'metallix_sans': ('metallix', 'r8_2', 'D'), 'metallix_vaincu': ('metallix', 'r7_17', 'D'),
    'metallix2': ('metallix2', 'r2_1', 'D'), 'metallix_serie': ('metallix2', 'r3_5', 'D'), 'supermetallix': ('supermetallix', 'r5_5', 'D'),
    'supermetallix_ch': ('supermetallix', 'r4_3', 'D'),
    'chronox': ('chronox', 'r4_0', 'D'), 'chronox_supp': ('chronox', 'r8_31', 'D'), 'chronox_simule': ('chronox', 'r14_6', 'D'),
    'chronox2': ('chronox2', 'r3_0', 'D'), 'chronox2_evo': ('chronox2', 'r30_7', 'D'), 'chronox2_fin': ('chronox2', 'r38_0', 'D'),
    'admin': ('sans', 'r0_0', 'D'), 'admin_membre': ('sans', 'r1_8', 'D'),
    'chann': ('chann', 'r0_0', 'G'), 'itsu': ('itsu', 'r8_4', 'D'), 'maitre': ('maitre', 'r6_0', 'D'),
    'fond_camp': ('fond2', 'r24_6', 'G'),
}

# puissance propre (sans rôle) — film 1 puis film 2 (le temps a passé : tout le monde a un peu progressé)
P1 = dict(evan=7000, ink=6500, ashura=6000, luna=5800, erzo=6000, hanane=4000, sasaki=1500, darky=1800)
P2 = dict(evan=9000, ink=8000, ashura=8500, luna=8000, erzo=9000, hanane=6000, sasaki=2000, darky=2200)
CACHEE = 6                       # force cachée réveillée (Erzo ; Hanane ×1,5 en plus)

CHAP, cur = [], None
etat = {'gauche': None, 'droite': None}


def chapitre(titre, sous=''):
    global cur
    cur = dict(titre=titre, sous_titre=sous, etapes=[]); CHAP.append(cur)
    etat['gauche'] = etat['droite'] = None


def perso(nom, sp, forme, moment, pl):
    k, i, g = S[sp]
    return dict(perso=nom, cle=k, image=i, regarde=g, forme=forme, moment=moment, pl=r(pl))


def G(nom, sp, forme, moment, pl, info=None): _pas('gauche', perso(nom, sp, forme, moment, pl), info)
def D(nom, sp, forme, moment, pl, info=None): _pas('droite', perso(nom, sp, forme, moment, pl), info)


def _pas(cote, p, info):
    etat[cote] = p
    if etat['gauche'] and etat['droite']:
        e = dict(gauche=dict(etat['gauche']), droite=dict(etat['droite']))
        if info: e['info'] = info
        cur['etapes'].append(e)


F1, F2 = 'Film 1', 'Film 2'
M, ST, FO = ROLE['membre'], ROLE['staff'], ROLE['fondateur']
# =========================================================================================== FILM 1
e, i, a, l, z, h, s, d = (P1[k] for k in ('evan', 'ink', 'ashura', 'luna', 'erzo', 'hanane', 'sasaki', 'darky'))
chapitre('FILM 1 — Le Grand Raid · I. Les origines', 'le rôle dans le serveur fait la force')
G('Hanane', 'hanane', 'Créatrice du serveur (propriétaire)', f'{F1} — les débuts du serveur', h * proprio(40) * 2.6,
  info='propriétaire, et sa force cachée en plus')
D('Erzo', 'erzo', 'Membre', f'{F1} — les débuts du serveur', z * M)
G('Evan', 'evan_debut', 'Fondateur', f'{F1} — les débuts du serveur', e * FO)
D('Ink', 'ink', 'Fondateur', f'{F1} — les débuts du serveur', i * FO)
D('Ashura', 'ashura_arr', 'Membre (pas encore staff)', f'{F1} — il rejoint le serveur', a)
D('Luna', 'luna_arr', 'Membre (pas encore staff)', f'{F1} — elle rejoint le serveur', l)
G('Hanane', 'hanane', 'Membre (cède le serveur à Evan)', f'{F1} — la couronne transmise', h,
  info='sans son rôle, elle redevient une simple membre… en apparence')
G('Evan', 'evan', 'PROPRIÉTAIRE (1 024 membres)', f'{F1} — la couronne transmise', e * proprio(1024))
D('Darky', 'darky', 'Membre', f'{F1} — les débuts du serveur', d)
D('Sasaki', 'sasaki', 'Membre', f'{F1} — les débuts du serveur', s)

chapitre('FILM 1 — Le Grand Raid · II. L\'anniversaire', 'la hiérarchie du serveur FPE')
G('Evan', 'evan', 'Propriétaire (1 024 membres)', f'{F1} — l\'anniversaire du serveur', e * proprio(1024))
D('Ink', 'ink', 'Fondateur', f'{F1} — l\'anniversaire du serveur', i * FO)
D('Ashura', 'ashura', 'Staff', f'{F1} — l\'anniversaire du serveur', a * ST)
D('Luna', 'luna', 'Staff', f'{F1} — l\'anniversaire du serveur', l * ST)
D('Erzo', 'erzo', 'Membre (ancien staff)', f'{F1} — l\'anniversaire du serveur', z)
D('Hanane', 'hanane', 'Membre (force cachée)', f'{F1} — l\'anniversaire du serveur', h)
D('Darky', 'darky', 'Membre', f'{F1} — l\'anniversaire du serveur', d)
D('Sasaki', 'sasaki', 'Membre', f'{F1} — l\'anniversaire du serveur', s)
D('Metallix', 'metallix_sil', 'Le hacker (dans l\'ombre)', f'{F1} — l\'appli piégée', 22000)

chapitre('FILM 1 — Le Grand Raid · III. Le raid', 'les membres partent, le propriétaire faiblit')
G('Evan', 'evan', 'Propriétaire (612 membres)', f'{F1} — le raid commence', e * proprio(612))
D('Metallix', 'metallix', 'Robot complet', f'{F1} — le raid commence', 25000)
G('Evan', 'evan_faible', 'Propriétaire (8 membres)', f'{F1} — le serveur s\'est vidé', e * proprio(8))
D('Metallix', 'metallix_copie', 'COPIE n° 1 : Lance du chaos', f'{F1} — il copie Ashura', 28000)
D('Metallix', 'metallix_copie', 'COPIE n° 2 : Feu', f'{F1} — il copie Luna', 32000)
D('Metallix', 'metallix_copie', 'COPIE n° 3 : Vitesse du propriétaire', f'{F1} — il copie Evan', 45000)
G('Ink', 'ink_pk', 'Fondateur — PLEINE PUISSANCE', f'{F1} — il arrête la lance du chaos', i * FO * 1.6)
D('Metallix', 'metallix_copie', 'COPIE n° 4 : Psychokinésie', f'{F1} — il copie Ink', 60000)
G('Ink', 'ink', 'Rôle Fondateur RETIRÉ — banni', f'{F1} — Metallix le bannit', i, info='plus de rôle : il ne lui reste que sa puissance propre')

chapitre('FILM 1 — Le Grand Raid · IV. La traversée', 'le staff tient bon… puis perd ses rôles')
G('Ashura', 'ashura', 'Staff', f'{F1} — la traversée du serveur', a * ST)
D('Metallix', 'metallix_copie', 'COPIE n° 5 : Chaos Control', f'{F1} — il copie Ashura', 64000)
G('Ashura', 'ashura_lance', 'CHAOS… ET FEU ! (avec Luna)', f'{F1} — la grosse attaque combinée du staff', (a + l) * ST * 1.5)
D('Metallix', 'metallix_copie', 'COPIE n° 6 : Chaos + Feu', f'{F1} — il la renvoie plus grosse', 70000)
G('Ashura', 'ashura_sans', 'Rôle Staff RETIRÉ', f'{F1} — en plein saut', a)
G('Luna', 'luna', 'Rôle Staff RETIRÉ', f'{F1} — la flamme meurt', l)
G('Darky', 'darkymobile', 'Darkymobile', f'{F1} — sa machine de combat', d * 4)
G('Darky', 'darky_banni', 'Banni du serveur', f'{F1} — « PAS LE GAMIN !!! »', d)

chapitre('FILM 1 — Le Grand Raid · V. Seul', 'le propriétaire sans membres')
G('Evan', 'evan_faible', 'Propriétaire (6 membres)', f'{F1} — seul face à Metallix', e * proprio(6))
D('Metallix', 'metallix_tout', 'Toutes ses copies', f'{F1} — seul face à Evan', 75000)
G('Evan', 'evan_rage', 'RAGE', f'{F1} — il explose de colère', e * proprio(6) * 3.6)
D('Metallix', 'metallix_tout', 'PROPRIÉTAIRE du serveur (vol)', f'{F1} — il prend le serveur', 90000)
G('Evan', 'evan_mort', 'Ex-propriétaire (plus aucun rôle)', f'{F1} — son aura s\'éteint', e,
  info='sans son rôle de propriétaire, Evan retombe à sa puissance propre')
G('Erzo', 'erzo_cachee', 'FORCE CACHÉE RÉVEILLÉE', f'{F1} — sur le toit', z * CACHEE)
G('Hanane', 'hanane_cachee', 'FORCE CACHÉE RÉVEILLÉE', f'{F1} — sur le toit, éclairs verts', h * CACHEE * 1.5)
D('Metallix', 'metallix_tout', 'Propriétaire + toutes ses copies', f'{F1} — il arrache la dalle du toit', 110000)

chapitre('FILM 1 — Le Grand Raid · VI. Tous ensemble', 'les rôles reviennent')
G('Evan', 'evan_faible', 'Redevenu PROPRIÉTAIRE (8 membres)', f'{F1} — le serveur récupéré', e * proprio(8))
D('Metallix', 'metallix_tout', 'Toutes ses copies', f'{F1} — le dernier combat', 100000)
G('Ink', 'ink', 'Débanni — Fondateur rendu', f'{F1} — le dernier combat', i * FO)
G('Ashura', 'ashura', 'Staff rendu', f'{F1} — le dernier combat', a * ST)
G('Luna', 'luna', 'Staff rendu', f'{F1} — la flamme se rallume', l * ST)
G('Erzo', 'erzo_lance', 'LANCE-ERZO !!! (lancé par Darky)', f'{F1} — la grosse attaque du final', z * CACHEE * 2.8)
G('Evan', 'evan_dore', 'EVAN DORÉ (les 1 024 membres reviennent)', f'{F1} — le serveur plein', e * proprio(1024) * 8)
G('Evan', 'evan_dore2', 'Homing attack dorée en spirale', f'{F1} — l\'attaque finale', e * proprio(1024) * 10)
D('Metallix', 'metallix_vaincu', 'Vaincu (noyau éteint)', f'{F1} — la fin du raid', 50)

# =========================================================================================== FILM 2
e, i, a, l, z, h, s, d = (P2[k] for k in ('evan', 'ink', 'ashura', 'luna', 'erzo', 'hanane', 'sasaki', 'darky'))
EV = e * proprio(106)                                   # Evan propriétaire avant l'entraînement
chapitre('FILM 2 — Le Dernier Fondateur · I. Le serveur se vide', 'avant l\'entraînement : ça reste serré')
G('Evan', 'evan2', 'Propriétaire (106 membres)', f'{F2} — le serveur FPE', EV)
D('Ink', 'ink', 'Fondateur', f'{F2} — le serveur FPE', i * FO)
D('Ashura', 'ashura', 'Staff', f'{F2} — le serveur FPE', a * ST)
D('Luna', 'luna', 'Staff', f'{F2} — le serveur FPE', l * ST)
D('Erzo', 'erzo2', 'Membre (n\'est plus staff)', f'{F2} — le serveur FPE', z, info='sa force cachée est en sommeil')
D('Hanane', 'hanane', 'Membre (force cachée en sommeil)', f'{F2} — le serveur FPE', h)
D('Sasaki', 'sasaki2', 'Membre', f'{F2} — le serveur FPE', s)
D('Darky', 'darky', 'Membre', f'{F2} — le serveur FPE', d)
D('Chann', 'chann', 'Membre (sécurité)', f'{F2} — le serveur FPE', 5000)

chapitre('FILM 2 — Le Dernier Fondateur · II. Chronox', 'hors de chez soi, on n\'est qu\'un membre')
G('Evan', 'evan2_visiteur', 'Simple membre (serveur Undertale)', f'{F2} — en visite chez l\'Administrateur', e,
  info='hors de son serveur, Evan n\'a que le rôle membre')
D('Administrateur', 'admin', 'Propriétaire (8 421 membres)', f'{F2} — son serveur Undertale', 6000 * proprio(8421))
G('Ashura', 'ashura', 'Simple membre (serveur Undertale)', f'{F2} — en visite chez l\'Administrateur', a,
  info='membre ici, alors qu\'il est staff chez lui')
D('Chronox', 'chronox', 'Base (le vrai hacker)', f'{F2} — il apparaît dans le serveur Undertale', 400000)
D('Administrateur', 'admin_membre', 'Rétrogradé MEMBRE', f'{F2} — Chronox lui retire ses rôles', 6000)
G('Ashura', 'ashura_blast', 'CHAOS BLAST ! (en simple membre)', f'{F2} — contre Chronox, serveur Undertale', a * 3,
  info='même sa plus grosse attaque, en simple membre, reste sous sa force de staff')
D('Chronox', 'chronox_supp', 'Suppression d\'utilisateur', f'{F2} — l\'attaque qui efface un membre', 500000)
G('Evan', 'evan2_aura', 'Propriétaire chez lui (aura bleue)', f'{F2} — retour sur FPE', EV)
D('Metallix', 'metallix2', 'ULTIMATE METALLIX (bridé à 50 %)', f'{F2} — l\'attaque de l\'école', 150000)
G('Ashura', 'ashura', 'Staff (de retour chez lui)', f'{F2} — retour sur FPE', a * ST,
  info='de retour sur FPE, il retrouve son rôle de staff')
D('Metallix', 'metallix_serie', 'Metallix en série', f'{F2} — l\'armée de copies', 40000)

chapitre('FILM 2 — Le Dernier Fondateur · III. Le camp des fondateurs', 'l\'entraînement d\'Evan')
G('Evan', 'evan2_visiteur', 'Visiteur du camp (membre)', f'{F2} — l\'arrivée au camp', e)
D('Fondateur du camp', 'fond_camp', 'Fondateur (serveur de 10 000+ membres)', f'{F2} — le camp des fondateurs', 13000 * FO)
D('Le Maître', 'maitre', 'Le Maître du camp', f'{F2} — le camp des fondateurs', 2500000)
G('Evan', 'evan2_temp', 'RÔLE TEMPORAIRE : FONDATEUR', f'{F2} — l\'épreuve du camp', e * FO)
D('Chronox', 'chronox_simule', 'Chronox simulé', f'{F2} — dernière épreuve', 400000)
ENT = [15000, 26000, 45000, 80000, 170000]
for n, (pp, sp, quoi) in enumerate(zip(ENT, ['evan2_e1', 'evan2_temp', 'evan2_e3', 'evan2_e4', 'evan2_ent'],
                                       ['concentration d\'énergie', 'contrôle de la puissance', 'déviation de projectiles',
                                        'accélérations éclair', 'aura bleue stable']), 1):
    G('Evan', sp, f'APRÈS L\'ENTRAÎNEMENT {n}', f'{F2} — le camp : {quoi}', pp * proprio(106),
      info='puissance une fois rentré chez lui, avec son rôle de propriétaire' if n == 1 else
      ('c\'est l\'entraînement qui le met loin devant les autres' if n == 5 else None))
ET = ENT[-1] * proprio(106)                             # Evan entraîné, propriétaire

chapitre('FILM 2 — Le Dernier Fondateur · IV. Cinquante pour cent', 'la bande contre Metallix')
G('Luna', 'luna', 'Staff', f'{F2} — l\'école attaquée', l * ST)
D('Metallix', 'metallix2', 'Modèle 02 (bridé à 50 %)', f'{F2} — l\'école attaquée', 150000)
G('Erzo', 'erzo2', 'Membre', f'{F2} — l\'école attaquée', z, info='à plusieurs, en visant le noyau, ils le mettent hors service')
D('Metallix', 'supermetallix', 'MODE SUPER METALLIX (100 %)', f'{F2} — le limiteur saute', 300000)
D('Metallix', 'supermetallix_ch', 'Charge qui peut détruire le serveur', f'{F2} — sa plus grosse attaque', 340000)
G('Hanane', 'hanane_cachee', 'LA CHARGE D\'UNE MINUTE', f'{F2} — contre Chronox', h * CACHEE * 6,
  info='une minute de charge : sa force cachée d\'un coup, dans un rayon géant')
D('Chronox', 'chronox', 'Base', f'{F2} — face à Hanane', 400000)

chapitre('FILM 2 — Le Dernier Fondateur · V. Les derniers défenseurs', 'Ink et Ashura au relais')
G('Ink', 'ink', 'Fondateur', f'{F2} — la mission au relais', i * FO)
D('Chronox', 'chronox', 'Puissance augmentée', f'{F2} — au relais', 600000)
G('Ink', 'ink_sl', 'SANS LIMITES', f'{F2} — l\'aura cyan : il le tient un moment', i * FO * 12)
G('Ink', 'ink', 'Englouti par le rayon noir', f'{F2} — au relais', 2000)
G('Evan', 'evan2_ent', 'Entraîné — propriétaire', f'{F2} — il quitte le camp', ET)

chapitre('FILM 2 — Le Dernier Fondateur · VI. Le propriétaire', 'Evan contre Chronox')
G('Evan', 'evan2_ent', 'Entraîné — propriétaire', f'{F2} — le retour d\'Evan', ET)
D('Metallix', 'supermetallix', 'Super Metallix', f'{F2} — le retour d\'Evan', 310000)
D('Chronox', 'chronox', 'Accélère ses attaques', f'{F2} — le duel', 800000)
D('Chronox', 'chronox_supp', 'RAYON DE SUPPRESSION', f'{F2} — sa grosse attaque', 900000)
G('Evan', 'evan2_sphere', 'RAYON BLEU RENVOYÉ', f'{F2} — il absorbe et renvoie le rayon', ET * 1.9)
G('Ashura', 'darkashura', 'DARK ASHURA', f'{F2} — la colère prend le dessus', a * ST * 12)
G('Ashura', 'darkashura_blast', 'CHAOS BLAST SOMBRE', f'{F2} — sa plus grosse attaque', a * ST * 18)
G('Evan', 'darkevan', 'DARK EVAN', f'{F2} — la colère prend le dessus', ET * 1.4)
D('Chronox', 'chronox2', 'FORME CRISTAL (nourri par la rage)', f'{F2} — sa vraie forme', 1500000)
G('Evan', 'evan2_roles', 'Propriétaire — il distribue les rôles', f'{F2} — « je vous donne le rôle Fondateur »', ET)
PART = 0.25 * ET              # un rôle donné par un propriétaire entraîné porte une part de sa puissance
G('Ashura', 'ashura', 'RÔLE FONDATEUR (donné par Evan)', f'{F2} — staff → fondateur', a * FO + PART,
  info='un rôle donné par un propriétaire entraîné porte une part de sa puissance')
G('Luna', 'luna_f', 'RÔLE FONDATEUR', f'{F2} — staff → fondateur', l * FO + PART)
G('Erzo', 'erzo2', 'RÔLE FONDATEUR', f'{F2} — membre → fondateur', z * FO + PART)
G('Hanane', 'hanane_f', 'RÔLE FONDATEUR', f'{F2} — membre → fondateur', h * FO + PART)
G('Ink', 'ink_f', 'Fondateur renforcé par Evan', f'{F2} — le rôle surchargé', i * FO + PART)

chapitre('FILM 2 — Le Dernier Fondateur · VII. Jamais seul', 'les transformations')
G('Evan', 'evan2_ent', 'Entraîné + DISPOSITIF ANTI-RAID', f'{F2} — l\'anti-raid installé', ET * 1.15,
  info='un petit plus sur sa forme de base')
D('Chronox', 'chronox2_evo', 'Cristal (évolution sans fin)', f'{F2} — le dernier combat', 3000000)
G('Ashura', 'superashura', 'SUPER ASHURA', f'{F2} — fondateur + transformation', (a * FO + PART) * 3.5)
G('Erzo', 'hypererzo', 'HYPER ERZO', f'{F2} — fondateur + force cachée', (z * FO + PART) * 4)
G('Luna', 'burningluna', 'BURNING LUNA', f'{F2} — fondateur + transformation', (l * FO + PART) * 3)
G('Ink', 'superink', 'SUPER INK', f'{F2} — fondateur + transformation', (i * FO + PART) * 3.5)
G('Hanane', 'superhanane', 'SUPER HANANE', f'{F2} — fondateur + force cachée', (h * FO + PART) * 3.8,
  info='à cinq transformés, ils tiennent Chronox')
G('Evan', 'superevan', 'SUPER EVAN', f'{F2} — la transformation', 3000000)
G('Evan', 'superevan2', 'SUPER EVAN + ÉNERGIE DES MEMBRES', f'{F2} — tout le serveur lui donne son énergie', 5000000)
G('Evan', 'kameha', 'KAMEHAMEHA', f'{F2} — sa plus grosse attaque', 6000000)
G('Sasaki', 'canon', 'CANON CHARGÉ (énergie des cinq)', f'{F2} — 220 %, limite dépassée', 3000000,
  info='la puissance vient des cinq transformés, pas de Sasaki')
D('Chronox', 'chronox2_evo', 'Cristal (régénération)', f'{F2} — il se reforme', 8000000)
G('Evan', 'superevan2', 'SUPER EVAN — LIBÉRATION INTÉGRALE', f'{F2} — avec le canon de Sasaki', 10000000)
D('Chronox', 'chronox2_fin', 'Désintégré', f'{F2} — la fin de Chronox', 0)

# classement : maximum de chacun
best = {}
for c in CHAP:
    for e_ in c['etapes']:
        for p in (e_['gauche'], e_['droite']):
            nm = p['perso']
            if nm == 'Fondateur du camp' or p['forme'].startswith('CANON'): continue
            if nm not in best or p['pl'] > best[nm]['pl']: best[nm] = p
json.dump(dict(titre='FPE — Tous les Power Levels (Film 1 + Film 2)', regle='le rôle dans le serveur fait la force',
               chapitres=CHAP, classement_final=sorted(best.values(), key=lambda p: -p['pl'])),
          open(os.path.join(ICI, 'battle.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(sum(len(c['etapes']) for c in CHAP), 'étapes')
for p in sorted(best.values(), key=lambda p: -p['pl']): print(f"  {p['perso']:16s} {p['forme'][:40]:40s} {p['pl']:,}")
