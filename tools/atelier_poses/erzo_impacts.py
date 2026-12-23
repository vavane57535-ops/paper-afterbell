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
         RRRRRdRRR
   #    RRRRR##RRR
    ##  Rr###RRrrd
   dRR#r##RRRrOOd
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
    c.met(poly(src('erzo', '7_12'), [(8, 22), (9, 23), (9, 28), (0, 28), (0, 20), (5, 18), (9, 20)]), ox - 3, oy - 6)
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
    """Tête de 0_27 basculée en arrière (colonnes glissées, visage repris) : nez vers le ciel, œil serré, mâchoire qui claque."""
    return txt("""
.#..................
.##...ddddd.........
.###rrRRRRRdd.......
.oOodRRRRRRRRdd.....
oOYYOdR#RRRRRRRd....
oYYYYodR##RRRRRrd...
oYYYYYOrRR##RRRrRr..
#OYYYYYOoorRRdRRRRd.
do#WYYYYYYOrdRRRrRrd
d#W##WYYYYOrdRRRRdRr
droO##WW#YO#rRRRRdRr
.d#OOO###Y#drRRRRrRr
..##oOOOO#ddrrRRRrRr
....#####drd#rRRRrRr
.........rdrd#rRRdRr
.........rrrd#rRRdrr
..........rrd#drR#rd
..............drR#rd
...............rr#r#
...............dr#d#
................d..#
................#...
""")


@pose('erzon', 'tete_arriere1', "uppercut sous le menton : tête projetée en arrière, visage vers le ciel, torse cambré, talons qui quittent le sol, bras ballants derrière",
      refs=('0_27', '12_8', '5_18'), touche=(8, 12))
def _():
    c = Toile(56, 56)
    b = src('erzo', '12_8')
    # bras ballants derrière (5_18), l'autre plus sombre (18_15)
    c.met(rect(src('erzo', '5_18'), 25, 21, 39, 31), 0, 0)
    c.met(rect(b, 16, 15, 29, 40), 0, 4)
    c.met(tete_renversee(), 14, 0)
    return c.nettoie()
