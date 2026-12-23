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
    """Tête de face (dôme et dreads de 7_12) : museau ovale de 23_24 poussé à droite, dents serrées de travers, yeux fermés."""
    return txt("""
..........rrrrr.........
.......ddrRRRRRrr.......
......drRRRRRRRRRr......
.....dRRRRRRRRRRRRd.....
....drRRRRRRRRRRRRRd....
....dRRRrRRRRRRRRRRrd...
...drRRrRRRRrRRRRRRRrd..
...drRRrRRRrRrRRRRRRRd..
...drRd##RRRRRrRRRR##rd.
..d#rrdR###RRRrRR###RRd.
..d#rrdRRR##RrrR##RRrrRd
..drrdrRRRrroOOOOoorRRRd
.d#rr#rrRddoOYYYYYO##rRd
.d#rd#rrd#oOYYYY###YOo#d
.d#r##r#d#oOY###WW#YOo#d
dd#d.#d..##oO#WW##YOo##d
dd##.##....#ooO##OOo#..d
dd#..#......########..dd
d.#....................d
""")


@pose('erzon', 'joue1', "poing dans la joue : museau écrasé vers la droite, dents serrées de travers, yeux fermés, un pied qui décolle",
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
    c.met(poly(src('erzo', '7_12'), [(8, 22), (9, 23), (9, 28), (0, 28), (0, 20), (5, 20), (9, 20)]), ox - 3, oy - 5)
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
    # visage de joue1, plus incliné, dans le dôme de 5_3 abaissé d'un pixel ; museau déporté, bouche de travers
    c.g[oy:oy + 20, ox + 12:ox + 40] = '.'
    c.met(rect(src('erzo', '5_3'), 9, 0, 28, 6), ox + 3, oy + 1)
    c.dessine(ox, oy + 8, """
           dRRr#RRRRdRRRRRrRRRr
          dRR##RRR##RRRRRrRRRRRr
...#qqq.drd#.dRRr#R###RRRrRRR##Rr
....#WWwqqq#####d#RRr##RRrR###RRrd
.....#qqWWWqWWdRr#RRroooorr##RRRRd
.....qWwWWWWqWdRR#rRroYYYOOoorRRRd
....#WWwWWWWq###r##rdoOYYYYYYO##Rd
...###qWWwwW#..#rr#d#oOYYYYY##YOo#d
......#W##W#....dRd###oOY###WW#Oo#d
.......##W#.....dRWR###oO#WW#OOo#d
........##......drRWWW##oO##OOo#.d
             ###RRRRRRRd.#######.d
         #####rRRRRRRRRr.....ddRRRq#
""")
    return c.nettoie()


@pose('erzon', 'tete_arriere1', "uppercut sous le menton : tête projetée en arrière, visage vers le ciel, bouche ouverte, torse cambré, talons qui quittent le sol, bras ballants derrière",
      refs=('0_27', '12_8', '17_14', '17_15'), touche=(9, 12))
def _():
    c = Toile(60, 60)
    # dreads qui pendent dans le dos (mèches de 0_27 et 17_15), derrière tout le reste
    c.dessine(17, 10, """
   rRRdrRRr#
   #rRRdrRRrd
   #rRRr#RRRrd
   d#rRRr#rRRrd
  #r#rRRrd#rRRd
  #r#rRRRd#rRRrd
  #rr#rRRrd#rRrd
  #rr#rRRrd#rRr#
   #rd#rRrd#rrr#
   #rd#rRrd.#rd#
   #r#.#rrd.#rd
   #d#.#rrd..#d
    #...#rd..#d
    #...#rd...#
        #r#
        #d
         #
         #
""")
    # jambes de 12_8, pointes de pieds vers le sol
    c.met(rect(src('erzo', '12_8'), 16, 23, 28, 40), -8, -2)
    # tête de 0_27 : œil fermé, bouche ouverte ; torse bombé vers l'avant, reins creusés (17_14)
    c.dessine(0, 0, """
         #..ddddddddd
         ###orRRRRRRrrd
         ##OOdR##RRRrRrd
        oOYYYOoR###RdRRrd
        oOYYYYYOoRRrdRRRrd
        oOYYYYYYYOrRdRRRRd
        #OYY####YYOrdRRrRrd
        #oYY#WWW#YO#rRRrRr#
        d#OY#rrr#YO#rRRrRrr#
        d#oO##r#YOo#rRRrRRr#
        drr##oOOOo##
         ddr######d
        rRRrd#rd#
      rrRWWRRrd
      rRWWRRRrd
      dRRRRRRr#
      dRRRRRr#
      dRRRRRr#
       dRRRRr#
       #rRRRRr#d
         #rrRRr#
          dr#Rr#
""")
    # bras ballant derrière, main ouverte (5_18), devant les dreads
    c.met(rect(src('erzo', '5_18'), 29, 21, 39, 31), -4, -1)
    c.dessine(14, 13, """
#rr##
#RRRr##
 #dRRRRr##
  ###rRRRr##
     ##drRRr#
       ##drRr
         ##dq
           ##
""")
    return c.nettoie()


@pose('erzon', 'tete_arriere2', "suite de tete_arriere1, en l'air : corps en arc, visage vers le ciel, bouche ouverte, bras et jambes qui pendent, dreads sous la nuque",
      refs=('17_16', '17_15', '12_8', '12_21'), touche=(13, 11))
def _():
    c = Toile(64, 60)
    # torse et dreads de 17_16, jambes de 12_8 qui pendent
    c.met(poly(src('erzo', '17_16'), [(14, 15), (22, 15), (41, 15), (41, 35), (24, 35), (24, 23), (14, 21)]), 0, 0)
    c.met(rect(src('erzo', '12_8'), 16, 22, 28, 40), -8, -1)
    # tête de 17_16, face au ciel, œil fermé, bouche ouverte
    c.dessine(8, 5, """
              #....rrrrr
              #..rrRRRRRrr
              o#rRRRRRRRRRr
             oO#RR##RRRdRRRRr
             oYYORR###RRdRRRRRr
             oYYYOoRRRRrdRRrRRRr
            #oYYYYYorRRrdRRRrRRRr
            #OY###YYOrrdRRRRrRRRr
            #O#WW#YYOrdRRRRrRRRRr
             ##rr#YOo#dRRRrRRRRRr
              ##oOOo##dRRRrrRRRRr
        drrrrd##dRRrddRR
      drRRRRWr##drddrRR
     drRRRRRWWr#ddrRRrddd
    drRRRRRRRrrRr#r
   #drRRRRRrd#rRr#
  dr##RRRrd###rRr#
  dr#.#rRr#.dd#rR#
 drd# #rRd   d#rR#
 drd. .#Rd.....#dr#
 drd. .#rRd
""")
    # bras ballant : main de 12_21
    c.met(miroir(poly(src('erzo', '12_21'), [(3, 27), (9, 27), (9, 38), (0, 38), (0, 28)])[:, :14]), 19, -4)
    c.px((30, 34, '.'), (30, 35, '.'))
    # pointe de la grande mèche, qui passe à droite de la main ; ombre sous le menton
    c.dessine(32, 27, """
#rrd#
#rrd#
#rd##
 #rd
 #d#
  #
""")
    c.px((21, 14, 'd'), (21, 15, 'r'), (22, 15, 'd'), (21, 16, 'd'))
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
        c.dessine(x + k, y + 9 + j, '#wqq#' if j == 0 else '#drrd#' if j < 8 else '#ddr#')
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
    # le cou, au fond du V ; bassin et cuisse arrière, fine, qui part de sous le ventre
    c.dessine(ox + 7, oy + 17, """
##dr
 ##d
""")
    c.dessine(ox - 5, oy + 18, """
                   #Rr##d#..
                   #R#Rr#........
                   RRRd#.............
                 #rRRRr##..........
                  #RrdRRr##.....###
                  #r#.##rRRr####wqq#...
                       .##dRrggrrwqq#.
                          ###ggrOW####
""")
    return c.nettoie()


@pose('erzon', 'dos1', "frappé dans le dos (le coup vient de la droite) : bassin projeté en avant, tête, dreads et bras rejetés en arrière, jambes qui traînent",
      refs=('18_3', '12_21', '0_27', '14_0'), touche=(8, 19))
def _():
    c = Toile(60, 56)
    # jambes de 12_21, qui traînent derrière
    c.met(poly(src('erzo', '12_21'), [(17, 26), (36, 26), (36, 39), (19, 39), (17, 30)]), -1, -3)
    # tête de 0_27 qui hurle vers le ciel, dreads de 18_3 soulevées, torse court et creusé dans les reins, cuisse fine
    c.dessine(0, 0, """
         #..ddddddddd
         ###orRRRRRRrrrrdd
         ##OOdR##RRRRRRRrrrddd
        oOYYYOoR###RRRRRRRRRrrrdd
        oOYYYYYOoRRrRRRRRRRRRdd####
        oOYYYYYYYOrRrRRRRrRRRRrrd
        #OY####YYOrRRrRRRRrRRRRRrrd
        #o#WWWW#YOdRRRrRRRdrrrRRRrrrrd
        d##rrrrr#Yo#RRRrRRRr##ddrrrrrd###
        d#O#rrr#YOo#rRRRrRRRr#  ####ddd####
        drr#O##OOo##rRRrdrRRrr#     ###
         ddr######d##rRrd#drRRr#
        rRRRr##RRr####rrd#.#drrr#
       rRWWRRr#RRRRRr#####  ##dd#
      rRWWRRRr##rRRRRRRRrr##
      dRWRRRRRr##ddrRRRRRRr#
      dRRRRRRRr# ####ddrrRRrq
      drRRRRRRr#    ####ddrq
       drRRRRRr#  dd     ####
       #drRRRRr#ddd
        #ddrRRRrdrrdd
          ##rRRRrddrrrd##
            #drRRRr##ddrrrd##
             ##drR#GG#
               ##d#GG
                 #
""")
    # bras rejeté derrière, main ouverte (14_0)
    c.met(poly(src('erzo', '14_0'), [(26, 4), (31, 4), (31, 12), (22, 12), (22, 7)]), 4, 7)
    return c.nettoie()


@pose('erzon', 'ventre2', "suite de ventre1 : plié en deux autour du poing, le dos s'étire vers la droite, tête basse, bras et jambes tendus vers la gauche",
      refs=('15_23', '18_3', '16_17'), touche=(30, 19))
def _():
    c = Toile(64, 56)
    v = grille('erzon', 'ventre1')
    # pieds et gants de ventre1 (semelles vers le coup)
    c.met(poly(v, [(11, 20), (22, 20), (24, 24), (24, 35), (4, 35), (4, 25), (11, 25)]), 9, 1)
    c.met(poly(v, [(0, 8), (16, 8), (13, 14), (11, 17), (10, 23), (0, 23)]), 0, 1)
    c.dessine(0, 0, """
                          rrr
                       rrrRRRrr
                     rrRRRrRRRRrr
                   rrRRRRrRrRRRRRrrdd
                   RRRrrrRRdRRRRRrRRRrrrd
                 r#RRrrR##RdRRRRrRRRRRrrrdd###
                 rR##R##RRddRRRRRrRRRRrd####
                 d#RRRrR##ddRRRdRRrRRRRRrrd
                 d###ooooWOdRRdrRRrrRRRRRRrrrd
                 ###YOOYOodrRRdRRr#rRrddddrrrrrd
                 d#YYYYYYOdRR#dRRr#rRRrd###ddrrrd#
                 ddOY###OOdRr#rRRrd#rrRrrd# #######
                 dddO#rr#Orr#d#rRRrd#rrrd###
                #####O#R#d##RRRr#rrd##d###
             ####rrdd#rWWrRRRRRr#ddrd#
            #rrrrrddddrWWRRRRRRRr##dd#
           #rrdddd###drRRRRRRRRRRr##
          #dd####  ###ddrRRRRRRRRRr#
          ##           ##ddrRRRRRRrd#
                          ###drRRrRRd#
                            ##rrRRRRd#
                             #rRRRRr#ddd
                            ##rRRRrd#  ddr
                            #rRRRd##     d
                           ddRRRr#
                           ddRRr##
""")
    return c.nettoie()
