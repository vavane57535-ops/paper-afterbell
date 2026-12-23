"""Erzo REÇOIT les coups. Il regarde à gauche, le coup vient de la gauche (sauf dos1 : de la droite) et le pousse vers la droite."""
import numpy as np
from atelier import *


# ------------------------------------------------------------------ morceaux communs
def penche(g, haut, bas, dx):
    """Fait glisser les rangées vers la droite : dx px au-dessus de `haut`, 0 en dessous de `bas`, en escalier entre les deux.
    Aucun pixel abîmé (c'est ainsi que le corps se penche sans tourner)."""
    o = np.full((g.shape[0], g.shape[1] + dx), '.')
    for j, l in enumerate(g):
        k = dx if j <= haut else 0 if j >= bas else int(round(dx * (bas - j) / (bas - haut)))
        o[j, k:k + len(l)] = l
    return o


def tete_baissee():
    """Tête de 14_6 (menton rentré, dreads soulevées), yeux serrés, dents serrées."""
    t = Toile(29, 20)
    t.met(rect(src('erzo', '14_6'), 0, 0, 28, 18), 0, 0)
    t.dessine(0, 10, """
          RrRRRr
  dr##rRrRRRR##R
  drRR##RRR##RRr
  dr##rRRRRRR##rd
   dRRrrrrRRRrOOd
   ddRRrrrrOOYYd
    ddd#OYYYYOO
     #OYW#W#YO
    ###oooo#
""")
    return t.g


@pose('erzon', 'nuque1', "coup reçu d'en haut sur le crâne : tête enfoncée, genoux qui plient, bras qui partent sur les côtés, yeux serrés",
      refs=('14_6', '5_2', '6_19'), touche=(20, 0))
def _():
    c = Toile(56, 40)
    b = src('erzo', '5_2')
    ox, oy = 14, 2
    # jambes de 5_2, genoux ouverts et pliés
    c.met(rect(b, 0, 26, 12, 34), ox, oy - 2)
    c.met(rect(b, 15, 26, 27, 33), ox + 2, oy - 2)
    c.dessine(ox + 7, oy + 18, """
       rRRRRRRr
     ##RRRRRRRr##
   #rRRrRRRRRRrRr#
  #rRr##dddd##rRr#
 #rRr#       #rRr#
 #rd#         #rd#
""")
    # bras droit de 5_2, main ouverte
    c.met(poly(b, [(20, 17), (26, 17), (37, 20), (37, 28), (25, 28), (24, 21), (21, 20)]), ox + 1, oy)
    # bras gauche rejeté sur le côté
    c.met(rect(b, 0, 11, 10, 19), ox - 7, oy + 6)
    c.dessine(ox + 2, oy + 17, """
 ######
##rrrRr
qRRRRRr
rddd###
##
""")
    c.met(tete_baissee(), ox + 2, oy + 1)
    return c.nettoie()


def tete_joue():
    """Tête de face (dôme et dreads de 7_12) : le museau part à droite, dents serrées, œil gauche fermé, œil droit plissé."""
    return txt("""
..........rrrrr.........
.......ddrRRRRRrr.......
......drRRRRRRRRRr......
.....dRRRRRRRRRRRRd.....
....drRRRRRRRRRRRRRd....
....dRRRrRRRRRRRRRRrd...
...drRRrRRRRrRRRRRRRrd..
...drRRrRRRrRrRRRRrRRd..
...drRd##RRRRRrRR###RRd.
..d#rrdR###RRRr##WB#RRd.
..d#rrdRRR##Rrr#d##rrRd.
..drrdrRRRrroooOOOooRRRd
.d#rr#rrRddOYYYYY##OO#Rd
.d#rd#rrd#oYYYYYYYYYOo#d
.d#r##r#d##WW#WW#WW#Oo#d
dd#d.#d..##O#######OOo#d
dd##.##....#ooOOOOOoo##d
dd#..#......########..dd
d.#....................d
""")


@pose('erzon', 'joue1', "poing dans la joue : museau écrasé vers la droite, dents serrées, un œil fermé, l'autre plissé, un pied qui décolle",
      refs=('23_24', '5_3', '16_10'), touche=(18, 12))
def _():
    c = Toile(56, 46)
    b = src('erzo', '5_3')
    ox, oy = 8, 5
    # torse, jambe d'appui et bras droit de 5_3
    c.met(poly(b, [(14, 17), (24, 17), (38, 19), (38, 28), (25, 28), (25, 24), (14, 24), (18, 23), (14, 22)]), ox, oy)
    c.met(rect(b, 14, 25, 27, 33), ox, oy + 1)
    c.dessine(ox + 17, oy + 23, """
.#rRd
..#rd
.##rd
""")
    # pied gauche qui a quitté le sol
    c.met(poly(b, [(6, 25), (12, 25), (12, 31), (10, 34), (1, 34), (1, 29)]), ox - 3, oy - 3)
    c.dessine(ox + 6, oy + 19, """
       #rRRRR
     #rRRRRr
   #rRRRrd##
  #rRrd#
 #rrd#
 ###
""")
    c.met(tete_joue(), ox + 7, oy)
    # bras gauche laissé en arrière du mouvement (main de 7_12)
    c.met(ombre(poly(src('erzo', '7_12'), [(8, 22), (9, 23), (9, 28), (0, 28), (0, 20), (5, 20), (9, 20)])), ox - 3, oy - 5)
    c.dessine(ox + 5, oy + 13, """
  ####rRR##
##rrRRRRRr#
qrRRRrdd##
#dd###
##
""")
    return c.nettoie()


@pose('erzon', 'joue2', "suite de joue1 : tête et buste partis à droite, bras gauche qui balaie, déséquilibré",
      refs=('5_3', '5_4'), touche=(21, 13))
def _():
    c = Toile(56, 46)
    b = src('erzo', '5_3')
    ox, oy = 8, 5
    # bras droit de 5_3, entraîné par le mouvement
    c.met(poly(b, [(23, 17), (38, 19), (38, 28), (26, 28), (24, 21)]), ox + 4, oy + 1)
    # corps penché ; la jambe gauche s'envole, semelle visible (16_18)
    b = penche(b, 17, 24, 3)
    c.met(sans(b, (0, 23, 13, 34), (21, 9, 33, 17), (24, 17, 40, 29)), ox, oy)
    c.met(poly(src('erzo', '16_18'), [(0, 19), (6, 19), (8, 20), (12, 20), (12, 28), (0, 28)]), ox, oy + 1)
    c.dessine(ox + 10, oy + 19, """
   ##RRR
 ##rRRRR
#rRRRrd
#rrd##
##
""")
    # visage de joue1 (cols 7 et +), glissé à droite dans le dôme de 5_3 ; les deux yeux serrés
    t = tete_joue()
    t[:8] = '.'
    t[:, :7] = '.'
    c.met(t, ox + 11, oy + 2)
    c.dessine(ox + 21, oy + 8, """
RRRRRrRRRRRr
RRRRRrRRRRRRr
RRRRRrRR###Rrd
""")
    c.dessine(ox + 26, oy + 11, """
r##RRRR
""")
    return c.nettoie()


def tete_renversee():
    """Tête basculée en arrière (dôme et dreads de 13_21, colonnes glissées ; museau de 0_27) : nez vers le ciel, œil serré,
    mâchoire qui claque."""
    return txt("""
.#....ddrrr.............
.##.drRRRRRrr...........
.###rRRRRRRRRrr.........
.oOodRRrRRRRRRRr........
oOYYOd#RRrRRRRRRr.......
oYYYYod##RRrRRRRRr......
oYYYYYOrR##RRRRRRRr.....
#OYYYYYOoorRRRRRRRRr....
do#WYYYYYYOrdRRRRRRRr...
d#W##WYYYYOrdRRRrRRRRr..
droO##WW#YO#rRRRRrRRRr..
.d#OOO###Y#drRRRRRrRRRr.
..##oOOOO#d#rRRRRRrRRRr.
....#####drd#rRRRRrRRRRr
.......rdrrd#rRRRddRRRRr
.......rRdrd#rRRRdrRRRRr
........rrdr##rRRddrRRrr
.........rd#d#rRR#dRRRdr
..........#d.#rrr#dRRRdr
.............#rrd#rRRr#r
.............#rd##rRRr#d
.............dr#.#rRrd##
..............#..#rrr.#.
.................#rrd.#.
.................#rrd.#.
..................#rd...
..................#dd...
...................#d...
...................#....
""")


@pose('erzon', 'tete_arriere1', "uppercut sous le menton : tête projetée en arrière, visage vers le ciel, torse cambré, talons qui quittent le sol, bras ballants derrière",
      refs=('0_27', '12_8', '13_21'), touche=(8, 12))
def _():
    c = Toile(60, 60)
    ox = 6
    # jambes de 12_8, pointes de pieds vers le sol
    c.met(rect(src('erzo', '12_8'), 16, 28, 28, 40), ox - 6, 1)
    c.met(tete_renversee(), ox, 0)
    # torse cambré : poitrine et bassin en avant, jambes qui traînent
    c.dessine(ox + 3, 13, """
  ######
  #dWRRRr
 #dWWRRRr#
 dWWRRRRr#
 dRRRRRRrd#
 dRRRRRRrd#
 #dRRRRRrd#
  dRRRRRr#
  #rRRRRrd#
  #drRRRRrd#
   #drRRRRRrd#
    #drRRRRRRr#
     #dRRrdrRRr#
      #dRRd#dRRr#
       #drRd#dRRr#
        #drrd#rRd#
""")
    # bras ballant derrière, main ouverte (5_18), devant les dreads
    c.met(rect(src('erzo', '5_18'), 29, 21, 39, 31), ox - 6, 0)
    c.dessine(ox + 11, 15, """
#rRr##
#RRRRr##
 #dRRRRr##
  ##drRRRr##
    ##drRRRr#
      ##drRRr
        ##drq
          ##
""")
    return c.nettoie()


def tete_couchee():
    """Suite de tete_renversee : le visage regarde droit vers le ciel."""
    return txt("""
......#.............
.....##.............
....oO#.dddd........
...oOOo#rRRRrr......
..oYYYYdRRRRRRrr....
.#OYYYYd#RRRRRRRr...
d#OYYYYd#RRRRRRRRr..
d#W#YYYO##RRRRRRRr..
do#WYYYOr#RRRRRRRRr.
dO##WYYYo##RRRRRRRr.
#OO##WYYYorRRRRRRRRr
#OOO##YYYOrdRRRRRRRr
.#OOOO#YOordRRRRRRRr
..##OOOYOrdRRRRRRRRr
....####ddrRRRRRRRRr
......##ddrRRRRRRRR.
""")


@pose('erzon', 'tete_arriere2', "suite de tete_arriere1, en l'air : corps en arc, visage vers le ciel, jambes qui traînent dessous, dreads sous la nuque",
      refs=('17_16', '17_15', '12_8'), touche=(14, 13))
def _():
    c = Toile(64, 60)
    b = src('erzo', '17_16')
    ox, oy = 4, 6
    # jambes de 12_8, pointes de pieds vers le sol ; dreads et torse de 17_16
    c.met(rect(src('erzo', '12_8'), 16, 28, 28, 40), ox - 8, oy)
    c.met(poly(b, [(16, 15), (22, 15), (30, 15), (41, 15), (41, 35), (24, 35), (24, 24), (24, 21), (16, 21)]), ox, oy)
    c.met(tete_couchee(), ox + 20, oy + 1)
    c.dessine(ox + 9, oy + 16, """
       ##rrrr
     ##rRRRRWW
    #rRRRRRRRW
   #rRRRRRRRRr
  #rRRRRRRRRRr
 #rRRRRRRRRRd#
 #rRRRRRRRRd#.
#rRRRrRRRRd#..
#rRRrdrRRRr#
#rRRd##rRRr#
#rRr# #rRRd#
#rRd# #rRr#
#rrd# #rRd#
""")
    # bras ballant, main ouverte (5_18), devant les dreads
    c.met(rect(src('erzo', '5_18'), 29, 21, 39, 31), ox + 1, oy + 3)
    c.dessine(ox + 20, oy + 19, """
#rRRr##
#rRRRRr##
 #rRRRRRr##
  ##dRRRRRr#
    ##dRRRRr#
      ##dRRrq
        ##dqq
          ##
""")
    c.dessine(ox + 30, oy + 31, "..\n..\n..\n..\n..")    # pointes de dreads qui dépassaient sous la main
    return c.nettoie()


# poing levé (26_21) : phalanges en haut, poignet en bas
POING = txt("""
....##....
...#WW##..
.##WWqWw#.
#WqWWWWwq#
.#WqqWWWw#
.#WWWqWww#
..#wq#www#
..#qwwwwq#
...##qqq#.
""")
OMBRE = {'W': 'w', 'R': 'r', 'r': 'd'}


def ombre(g):
    """Membre éloigné : un ton plus sombre, comme sur la planche."""
    o = g.copy()
    for a, b in OMBRE.items():
        o[g == a] = b
    return o


def bras_croises(c, x, y):
    """Avant-bras en croix sous le menton, poings à hauteur des yeux ; (x, y) = coin haut gauche du poing gauche.
    Le regard passe dans le V."""
    c.met(ombre(miroir(POING)), x + 17, y)
    for j, k in enumerate((18, 17, 15, 14, 12, 11, 9, 8, 7)):
        c.dessine(x + k, y + 9 + j, '#wqq#' if j == 0 else '#dRRr#' if j < 8 else '#drr#')
    c.dessine(x + 7, y + 18, ' ###')
    c.met(POING, x, y)
    for j, k in enumerate((4, 4, 6, 7, 9, 10, 12, 13, 15)):
        c.dessine(x + k, y + 9 + j, '#qqw#' if j == 0 else '#rRRr#' if j < 8 else '#rRr#')
    c.dessine(x + 15, y + 18, ' ###')


@pose('erzon', 'garde1', "bras croisés devant le visage : encaisse un coup sans tomber, regard dur entre les bras",
      refs=('24_5', '26_21', '0_17'), touche=(6, 15))
def _():
    c = Toile(56, 48)
    b = src('erzo', '24_5')
    ox, oy = 12, 6
    c.met(sans(b, (0, 14, 1, 24), (0, 17, 8, 24)), ox, oy)
    c.dessine(ox + 6, oy + 20, """
  dRRRRRR
  rRRRRRRr
 #rRRr#dRRr
 #rRr#
 #rrr#
""")
    bras_croises(c, ox - 5, oy + 5)
    return c.nettoie()


@pose('erzon', 'garde2', "suite de garde1 : repoussé, buste penché en avant, les pieds patinent, les bras tiennent",
      refs=('24_24', '28_15', '8_17'), touche=(6, 14))
def _():
    c = Toile(60, 48)
    ox, oy = 12, 6
    # jambes de 28_15 : pied avant à plat, jambe arrière étirée, semelle qui frotte
    c.met(poly(src('erzo', '28_15'), [(8, 21), (13, 21), (15, 22), (19, 20), (26, 21), (32, 26), (32, 31), (3, 31), (3, 23)]), ox + 4, oy + 1)
    c.dessine(ox + 10, oy + 18, """
   dRRRRRRRRd
  #dRRRRRRRRRd#
  #rRRd#drRRRRr##
  #rRr#  ##rRRRRr#
  #rRr#    ##rRRr##
  #rRr#      #rRrr
""")
    c.met(sans(src('erzo', '24_5'), (0, 14, 1, 24), (0, 17, 8, 24), (0, 20, 29, 34)), ox, oy)
    bras_croises(c, ox - 5, oy + 6)
    # le cou, au fond du V
    c.dessine(ox + 7, oy + 17, """
##dr
 ##d
""")
    return c.nettoie()


@pose('erzon', 'dos1', "frappé dans le dos (le coup vient de la droite) : bassin projeté en avant, tête, dreads et bras rejetés en arrière, jambes qui traînent",
      refs=('14_0', '12_21', '18_3'), touche=(9, 20))
def _():
    c = Toile(60, 56)
    ox, oy = 8, 4
    # jambes de 12_21, qui traînent derrière
    c.met(poly(src('erzo', '12_21'), [(17, 26), (24, 26), (28, 26), (36, 26), (36, 39), (19, 39), (17, 30)]), ox - 3, oy + 1)
    # torse : dos creusé, ventre projeté vers la gauche ; cuisse proche claire, cuisse du fond et queue plus sombres
    c.dessine(ox, oy + 14, """
     #########
    ##WWRRRr#
   #dWWRRRRr#
  #dRRRRRRr#
  #dRRRRRr#
 #dRRRRRr#
 #dRRRRr#
 #dRRRRr#    ddrrrd
 #dRRRRRd#ddrrrrdd
 #drRRRRRrrdd##
  #dRRRRRRrrrrdd##
  #drRRRRRrddrrrrrd###
   #drRRRRRRrd##ddrrrrd
    ##drRRRRRRRr
      ##drRRRRRr
        ##ddrrr#
          #####
""")
    t = tete_renversee()
    t[14:] = '.'
    c.met(t, ox, oy)
    # bouche grande ouverte : le cri (la mâchoire descend)
    c.dessine(ox, oy + 7, """
#OYYYYYOoor
d##WYYYYYYO
d#d##WYYYYO
dr#dd##W#YO
 d#Odrrd#YO
  #OOdrr#O#
   #OOO##O#
    ##oOO#
      ###
""")
    # dreads soulevées vers l'arrière
    c.dessine(ox - 1, oy + 8, """
              RRRRRRRRrd
              RRRrRRRRRRrd#
              RRRRrRRRRRRRrd##
              RRRRRrRRrrrdddd####
              RRRRRRrRRRd####
            #rRRRRRRrrRRRd#
            ##drRRRRd#drrRRrd#
             ###ddrrd###ddrrd#
                ####   ####
""")
    # bras rejeté derrière, main ouverte (14_0)
    c.met(poly(src('erzo', '14_0'), [(26, 4), (31, 4), (31, 12), (22, 12), (22, 7)]), ox + 3, oy + 7)
    c.dessine(ox - 1, oy + 14, """
           rRr##
           RRRRRr###
          #rRRRRRRRRr###
           #ddrrRRRRRRRwq
            ####ddrrRRRqqw
                ####ddrwq
                    ####
""")
    c.dessine(ox + 23, oy + 14, """
wW
qw
qw
""")
    return c.nettoie()


def baisse(g, k):
    """Incline une tête qui regarde à gauche : chaque colonne descend d'autant plus qu'elle est à gauche (pixels intacts)."""
    h, w = g.shape
    n = int(round((w - 1) * k))
    o = np.full((h + n, w), '.')
    for x in range(w):
        d = int(round((w - 1 - x) * k))
        o[d:d + h, x] = g[:, x]
    return o


@pose('erzon', 'ventre2', "suite de ventre1 : plié en deux autour du poing, le dos s'étire vers la droite, tête basse, bras et jambes tendus vers la gauche",
      refs=('15_23', '20_2', '16_17'), touche=(33, 18))
def _():
    c = Toile(64, 56)
    v = grille('erzon', 'ventre1')
    ox, oy = 20, 4
    # pieds de ventre1 (semelles vers le coup)
    c.met(poly(v, [(11, 21), (23, 21), (23, 35), (5, 35), (5, 25), (11, 25)]), ox - 7, oy + 2)
    # bras tendu
    c.met(poly(v, [(0, 12), (18, 12), (18, 17), (11, 18), (10, 23), (0, 23)]), ox - 16, oy + 2)
    # torse couché vers la droite, hanches au bout, cuisse qui revient vers la gauche
    c.dessine(ox + 4, oy + 9, """
          ###
       ###RRr###
      #RRRRRRRRr##
 ###  #rRRRRRRRRRrd#
#WWr###rRRRRRRRRRRrd#
#WWWRRRRRRRrrrRRRRRrd#
#dWWRRRRrd####rRRRRrd#
 ##drrrd##    #rRRRRRd#
   #####       #rRRRRd#
              #rRRRRrd#
             #rRRRRRrd#
           ##rRRRRrd##
          #rRRRRRrd#
         #rRRRRrd##
        #rRRRrdd#
        #rRrd###
""")
    t = poly(v, [(16, 0), (36, 0), (36, 17), (33, 17), (29, 14), (24, 12), (16, 12)])[:18, 16:]
    c.met(baisse(t, .14), ox, oy)
    # dreads couchées sur le dos
    c.dessine(ox + 17, oy + 5, """
rrd#
RRRrd##
rRRRRRrd##
drrRRRRRrd#
rd#drrRRRrd##
r#rrd##ddd##
#rRRRrd####
#ddrRRrd#
 ###ddd##
   ##
""")
    # visage redessiné après l'inclinaison : yeux serrés « > < »
    c.dessine(ox + 1, oy + 5, """
  RRRrrrRRd
r#RRrrR##R
rR##R##RRd
d#RRRrR##d
d###ooooWO
""")
    return c.nettoie()
