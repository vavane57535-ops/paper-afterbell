"""Erzo : rafale, cri, mur, esquives, appui, états (il regarde à gauche)."""
from atelier import *


# ------------------------------------------------------------------ rafale
def _corps_garde(c, ox, oy):
    """Corps ancré de 24_3 (jambes très écartées, visage furieux) sans ses poings ; le bas du visage vient de 24_25."""
    g = src('erzo', '24_3')
    g = sans(g, (0, 9, 8, 19), (24, 3, 36, 4), (25, 5, 36, 7), (26, 8, 36, 8), (27, 9, 36, 14))
    c.met(g, ox, oy)
    c.dessine(ox + 6, oy + 9, """
dWRRRRRr
dWrRRRRr
#W#RRRrR
#WBrRRRr
.#BdRRrW
.#ooddWWWWr
.r#YYYOOOOOd
.##oOYYYOoo##
""")


COPIE = """
...####...
.##wwwq##.
#qwwwwq#q#
.#wwwwwq##
#wqqwwwq#.
.#wwqqwq#.
..#ww#q#..
...####...
"""


def _copie(c, x, y):
    """Poing « fantôme » en retrait : la forme de son vrai poing, plus petite, dans les gris de l'ombre du gant."""
    c.met(txt(COPIE), x, y)


@pose('erzon', 'rafale1', "rafale de poings à gauche, 1/3 : poing tendu à hauteur du visage, copies floues du poing en retrait, appuis ancrés", refs=('24_3', '9_18'), frappe=(0, 11))
def _():
    c = Toile(50, 31)
    _copie(c, 9, 23)
    c.dessine(17, 20, """
     #
   ##d
  #dd#
 #dd#
dd##
##
""")
    _copie(c, 4, 16)
    c.dessine(13, 18, """
#########
#dddddddd
#########
""")
    # le bras part de sous le menton, poing à hauteur du visage de l'adversaire
    c.met(rect(src('erzo', '9_18'), 0, 12, 13, 20), 0, -5)
    c.dessine(13, 8, """
##
#Rr#
#RRr#
##RRr#
 #dRRr#
  #dRRr#
  #dRRr#
   #dRRr
    #dRRRR
     ##ddRRR
""")
    _corps_garde(c, 12, 0)
    return c.nettoie()


@pose('erzon', 'rafale2', "rafale de poings à gauche, 2/3 : poing tendu à hauteur du torse, mêmes appuis et même visage", refs=('24_3', '9_18'), frappe=(0, 19))
def _():
    c = Toile(50, 31)
    _copie(c, 7, 6)
    c.dessine(15, 9, """
##
dd#
#dd#
 #dd#
 #dd#
  #dd
  #dd
   #d
""")
    _copie(c, 9, 22)
    c.dessine(17, 20, """
  ###d
 #ddd#
 dd##
 d#
""")
    _corps_garde(c, 12, 0)
    c.met(rect(src('erzo', '1_14'), 0, 12, 13, 20), 0, 3)
    c.dessine(14, 17, """
rrrrrrrRRd
RRRRRRRRRR
dddddddd##
""")
    return c.nettoie()


@pose('erzon', 'rafale3', "rafale de poings à gauche, 3/3 : poing tendu bas, au ventre, mêmes appuis et même visage", refs=('24_3', '9_18'), frappe=(0, 25))
def _():
    c = Toile(50, 31)
    _copie(c, 7, 3)
    c.dessine(15, 6, """
#
d#
dd#
#dd#
 #d#
 #dd#
 #dd#
  #dd#
  #ddd
""")
    _copie(c, 4, 12)
    c.dessine(13, 14, """
########
dddddddd
########
""")
    _corps_garde(c, 12, 0)
    # le bras part de sous le menton et descend vers le ventre de l'adversaire
    c.met(rect(src('erzo', '9_18'), 0, 12, 13, 20), 0, 9)
    c.dessine(13, 17, """
         #d##dd
      ##rRRRRRRr
    ##rRRRRRdddd
  ##rRRRRdd###
###rRRRdd##
#rRRRd##
#RRd##
###
""")
    return c.nettoie()


# ------------------------------------------------------------------ cri
def _corps_cri(c, y0):
    """Corps de 24_11 (jambes écartées, poings le long du corps), sans tête ni dreads."""
    g = src('erzo', '24_11')
    g = sans(g, (0, 0, 27, 14), (17, 15, 27, 15), (22, 16, 27, 17), (4, 15, 8, 15))
    c.met(g, 0, y0)


TETE_CRI1 = """
..............dd#.............
............ddrr#.............
...........dRRr#........dd#...
..........dRRRr#......ddrr#...
.........dRRRr#.....ddRRr#....
.......rrRRRRr#...ddRRRr#.....
......rRRRRRRrdd#dRRRRr#......
.....rRRRRRRRRrddRRRRr#....dd#
....rRRRRRRRRRRRRRRRr#..dddrr#
...rRRRRRRRRRRRRRRRr##ddRRRr#.
..rRRRRRRrRRRRRRRRRrrRRRRrr#..
.rRRRRRRrRRRRrRRRRRRRRRrr##...
.rrRRRRrrWrRRRrRRRRRrrdd#.....
.dWrRRBdWWrRRrRRRrrrddddd###..
.dWdRr#WWWdRRrRRRRRRRRrrrrrd##
##oodWBWWrdRRrdRRRRrrrdddd###.
.##YYooorrdRRr#ddrrdd#####....
.oYYYYYYOodRRd#Rdd###.........
.oY####YYYdRRd#rr#............
.dY#dd##YYO#Rr#d#.............
.oO#rrr#YYO#Rd#...............
.#o#rRr#OYo#r##...............
..ro#RR#Ooo##RR#..............
...#o##oo##d#dRR#.............
"""


# 2e image : les mèches se redressent encore, tout le reste de la tête est identique
TETE_CRI2 = """
............dd#...............
...........drr#.........dd#...
..........dRRr#.......ddrr#...
..........dRRRr#....ddRRr#....
.........dRRRr#...ddRRRr#.....
.......rrRRRRr#..dRRRRr#...dd#
......rRRRRRRrdd#dRRRr#.dddrr#
.....rRRRRRRRRrddRRRRr#ddRRRr#
....rRRRRRRRRRRRRRRRRrrRRRrr#.
...rRRRRRRRRRRRRRRRRRRRRrr##..
..rRRRRRRrRRRRRRRRRRRRrr#.....
.rRRRRRRrRRRRrRRRRRRRrrdd#....
.rrRRRRrrWrRRRrRRRRRrrrddd###.
.dWrRRBdWWrRRrRRRRRRRRrrrrrd##
.dWdRr#WWWdRRrRRRRrrrrdddd###.
##oodWBWWrdRRrdRRrrrdd####....
.##YYooorrdRRr#dddd###........
""" + '\n'.join(TETE_CRI1.strip('\n').split('\n')[17:])


def _cri(tete, d):
    c = Toile(38, 46)
    _corps_cri(c, 9)
    if d:                                                # les deux poings s'écartent d'un pixel
        g = c.g.copy()
        c.g[25:33, 0:9] = '.'
        c.g[25:33, 15:24] = '.'
        c.met(g[25:33, 0:9], -1, 25).met(g[25:33, 15:24], 16, 25)
        c.dessine(8, 26, """
#
q
W
#
""")
        c.dessine(15, 25, """
#
#
#
R
#
R
R
#
""")
    c.met(txt(tete), 5, 0)
    c.dessine(6, 24, """
  ##ddRRr##dR#
 ##rrr#RW
  drr#WWr
  dr##RRR
""")
    return c.nettoie()


@pose('erzon', 'cri1', "hurle de rage : jambes écartées, poings serrés, bouche grande ouverte, dreads dressés", refs=('9_15', '24_11', '20_22'))
def _():
    return _cri(TETE_CRI1, 0)


@pose('erzon', 'cri2', "suite de cri1 : les dreads se redressent encore, les poings vibrent", refs=('9_15', '24_11', '20_22'))
def _():
    return _cri(TETE_CRI2, 1)


# ------------------------------------------------------------------ mur (à droite, jamais dessiné)
MAIN_MUR = """
.....##.
....#Ww#
...#qWw#
...#qWw#
.##wqWw#
#wwwwWq#
#WwwwqW#
#wwWWWw#
#qwwWww#
.#qqwqq#
..#####.
"""
# pied éloigné, semelle verticale à droite, pointe en bas (d'après 3_24, semelle redressée)
PIED_MUR_LOIN = """
#####rrw#.
#ggg#rrrw#
#gggrrrrw#
#gggrAAAw#
#gg##AAAw#
#####rrrw#
....#wrrw#
....##rrw#
...#wdrrw#
..#rrrrrw#
..#wwwww#.
..######..
"""
# pied proche, même angle (d'après 13_28)
PIED_MUR_PRES = """
####.......
#GGg######.
#GGg#rRRRW#
#Ggg#RRRRW#
##g##JJJJW#
.####JJJJW#
....##rRRW#
.....WrdRW#
.....rdRRW#
.....#ddRW#
......WdRW#
......#rRW#
......#Rrw#
.......###.
"""


@pose('erzon', 'accroche1', "accroché à un mur vertical placé à droite (non dessiné) : deux pieds à plat dessus, une main posée, corps ramassé, prêt à se détendre vers la gauche", refs=('14_0', '3_24', '13_27'))
def _():
    c = Toile(44, 44)
    e = src('erzo', '14_0')
    X, Y = 4, 4
    # bras éloigné derrière la tête, main à plat sur le mur, au-dessus des pieds
    c.met(txt(MAIN_MUR), X + 25, Y - 4)
    c.dessine(X + 15, Y + 1, """
        ####
     ###rrrd
   ##rrrrdd#
  #rrrdd###
  rrd##
  d#
""")
    # jambe éloignée, dans l'ombre, de la hanche au mur
    c.met(txt(PIED_MUR_LOIN), X + 23, Y + 7)
    c.dessine(X + 15, Y + 8, """
      ####
     #rrrd
    #rrrdd
   #rrrd##
  #rrdd#
 #rrd#
 rrd#
 rd#
""")
    # jambe proche : cuisse repliée, genou, tibia, pied à plat (vraie image 14_0)
    c.dessine(19, 23, """
 RRRRr#
#rRRRr#
 #rRRRr#
 #rRRRr#
  #rRRr#  #
  #rRRRr##rR
   #rRRrrRRR
   #rRRRRRRr#
    #dRRRrd#
    #dddd##
     ###
""")
    c.met(serre(sans(rect(e, 21, 20, 30, 33), (21, 25, 22, 33), (23, 25, 23, 33))), X + 24, Y + 21)
    # tête, mèches et torse de 14_0 ; ses deux mains et ses jambes sont enlevées
    c.met(sans(rect(e, 0, 0, 21, 19), (19, 2, 21, 8), (20, 9, 21, 19), (19, 14, 19, 16), (6, 19, 8, 20), (18, 17, 21, 19)), X, Y)
    c.dessine(X + 18, Y + 3, """
d#
rd#
 rd#
""")
    # bras proche : poing serré, prêt, sous le menton
    c.met(sans(rect(src('erzo', '1_1'), 0, 11, 9, 20), (7, 11, 9, 11), (8, 12, 9, 14)), X - 1, Y + 9)
    c.dessine(X + 6, Y + 19, """
     #RR
   ##RRr
  #RRRr#
 #RRr##
 #rr#
  ##
""")
    c.dessine(X + 9, Y + 23, """

#
#
#
#
#
""")
    return c.nettoie()


@pose('erzon', 'accroche2', "détente depuis le mur de droite : les jambes se tendent, le poing part devant à gauche", refs=('7_19', '20_5'), frappe=(0, 14))
def _():
    c = Toile(56, 32)
    # jambe éloignée, dans l'ombre : elle part de la hanche, derrière la main
    c.met(txt(PIED_MUR_LOIN), 46, 6)
    c.dessine(37, 8, """
      ###
    ##rrr
  ##rrrdd
 #rrrdd##
 rrdd##
 dd##
 ##
""")
    # jambe proche : cuisse, genou, tibia
    c.met(txt(PIED_MUR_PRES), 45, 14)
    c.dessine(33, 15, """
###        ##
RRR###   ##RRR
RRRRRR###RRRRR
drRRRRRRRRRRrr
##ddrRRRRrdd##
  ###dRRd###
     ####
""")
    g = src('erzo', '7_19')
    c.met(poly(g, [(0, 0), (43, 0), (43, 8), (39, 9), (39, 15), (32, 15), (32, 20), (0, 20)]), 0, 0)
    c.dessine(37, 8, 'dddd')
    return c.nettoie()


# ------------------------------------------------------------------ esquives
@pose('erzon', 'esquive1', "esquive : penché très en arrière, genoux fléchis, un coup lui passe au ras du museau ; calme", refs=('17_15', '24_11'), touche=(16, 9))
def _():
    c = Toile(44, 38)
    # jambe éloignée, pied arrière
    c.met(rect(src('erzo', '9_18'), 14, 27, 25, 34), 5, -3)
    c.dessine(20, 20, """
  r##
  rrr##
 drrrrr##
#ddrrrrrr#
.###ddrrr#
""")
    # jambe proche, pied avant
    c.met(rect(src('erzo', '24_11'), 0, 28, 11, 35), 0, -3)
    # tête, dreads, torse et gant de 17_15, penchés en arrière
    c.met(poly(src('erzo', '17_15'), [(17, 21), (17, 0), (43, 0), (43, 31), (28, 31), (24, 22), (22, 23)]), -4, 0)
    c.dessine(5, 20, """
         #d
      ###RR
    ##RRRRRRRRRrr
   #RRRRRRRRr##
###RRRr#####
""")
    return c.nettoie()


@pose('erzon', 'esquive2', "esquive : plonge sous le coup, genoux pliés, tête baissée, poing armé à la hanche", refs=('8_5', '24_3', '8_0'))
def _():
    c = Toile(44, 30)
    g = src('erzo', '24_3')
    c.met(poly(g, [(18, 19), (37, 19), (37, 31), (27, 31), (22, 23), (18, 21)]), 0, -7)        # jambe proche
    c.met(poly(g, [(6, 24), (17, 20), (17, 30), (6, 30)]), -2, -6)                              # pied éloigné
    c.met(poly(src('erzo', '8_5'), [(0, 0), (24, 0), (24, 11), (23, 13), (21, 13), (21, 16), (13, 18), (10, 17), (0, 17)]), 1, 1)
    # poing proche armé à la hanche, coude en arrière
    c.met(poly(src('erzo', '9_18'), [(21, 16), (30, 16), (34, 16), (34, 19), (32, 21), (31, 22), (21, 22)]), -8, -2)
    c.px((23, 13, 'r'), (23, 20, '.'), (22, 20, '.'), (23, 19, '.'), (24, 18, '#'), (25, 18, '#'), (24, 19, '#'))
    return c.nettoie()


# ------------------------------------------------------------------ états
@pose('erzon', 'ramasse1', "appui bas juste avant un bond : accroupi, un poing au sol, dreads tombants, regard à gauche", refs=('1_19', '12_21', '6_19'))
def _():
    c = Toile(36, 34)
    g = src('erzo', '1_19')
    dx = 2
    # jambes de 1_19 : pied avant à plat, jambe arrière repliée sur la pointe
    c.met(poly(g, [(9, 22), (14, 21), (18, 17), (31, 17), (31, 30), (9, 30)]), dx, 0)
    c.dessine(13, 18, """
#WWRRRRr#
#WRRRRRRr#
#drRRRRRr#
 #drrrRRr#
""")
    # tête et dreads, plus basses de deux pixels
    c.met(poly(g, [(4, 0), (31, 0), (31, 17), (21, 17), (17, 16), (13, 16), (8, 17), (4, 14)]), dx, 2)
    # bras proche tendu vers le sol, poing planté
    c.met(poly(src('erzo', '12_21'), [(0, 29), (9, 28), (10, 38), (0, 38)]), 0, -8)
    c.dessine(9, 19, """
.#####RRr#
...##RRRd#
W#.#RRRr##
WW#RRRd##
q#RRd##Rrrr
w#dd#
""")
    c.px((10, 20, '.'), (11, 20, '.'), (8, 20, '#'), (8, 21, 'w'), (9, 21, 'W'))
    return c.nettoie()


@pose('erzon', 'essuie1', "debout, s'essuie la bouche du dos du gant, demi-sourire, regard à gauche", refs=('26_16', '2_10', '14_21'))
def _():
    c = Toile(30, 38)
    g = src('erzo', '26_16')
    X = 3
    # debout, tête et bras droit de 26_16 ; la main de gauche est enlevée
    c.met(sans(g, (3, 21, 8, 26), (5, 17, 7, 20)), X, 0)
    # le gant et l'avant-bras de 2_10, remontés sur la bouche
    m = sans(rect(src('erzo', '2_10'), 0, 10, 15, 20), (7, 10, 15, 11), (9, 12, 15, 16), (6, 10, 7, 10), (12, 20, 15, 20))
    c.met(m, X + 1, 1)
    # coin de la bouche relevé
    c.px((X + 12, 15, '#'), (X + 13, 15, '#'), (X + 14, 14, '#'))
    return c.nettoie()


@pose('erzon', 'epuise1', "à bout de souffle : dos voûté, tête basse, yeux fermés, bouche entrouverte, une main appuyée sur le genou, l'autre qui pend, jambes écartées", refs=('28_6', '23_17', '6_19'))
def _():
    c = Toile(40, 42)
    j = src('erzo', '23_17')
    h = src('erzo', '28_6')
    # pieds écartés de 23_17, cuisses fléchies
    c.met(sans(rect(j, 11, 21, 31, 32), (11, 21, 19, 24)), 4, 3)
    c.dessine(13, 24, """
     #rRRRRr##
    #rRRRRRrrrd##
   #rRRr####drrrd#
   #RRd#   ##drrd
  #dRr#      ##dr
""")
    # tête basse, mèches et torse de 28_6 ; son bras levé est enlevé, le crâne est refermé
    c.met(sans(rect(h, 0, 8, 25, 27), (15, 8, 25, 13), (0, 25, 7, 27), (18, 14, 18, 14)), 9, -6)
    c.dessine(23, 3, """
r
RRr
RRRr
rRRRr
RrRRRr
 drRRRr
  dRRRRd
""")
    # bouche entrouverte, à bout de souffle
    c.dessine(12, 17, """
##OY##Od
 ##OOOo#
   ####
""")
    # bras éloigné qui pend, dans l'ombre
    c.met(sans(rect(j, 5, 19, 11, 28), (5, 19, 7, 20), (11, 19, 11, 20)), 3, 1)
    c.dessine(11, 19, """
  ##rd#
 #rrd#
 #dd#
""")
    # bras proche tendu, main appuyée sur le genou
    c.dessine(16, 19, """
  #dWRRRr#
  #RRRRRr#
 #RRr#RRRr#
 ####dRRRRr#
   ##rRRRRr#
""")
    p = serre(sans(rect(src('erzo', '6_19'), 15, 15, 22, 23), (15, 15, 17, 15), (22, 15, 22, 16), (15, 21, 15, 23)))
    c.met(p, 13, 22)
    return c.nettoie()
