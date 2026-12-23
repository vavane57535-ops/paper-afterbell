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
..##o#WWW#oo##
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


@pose('erzon', 'rafale1', "rafale 1", refs=('24_3', '9_18'), frappe=(1, 10))
def _():
    c = Toile(50, 31)
    _copie(c, 9, 20)
    c.dessine(18, 19, """
    #dd
  ##dd#
##dd##
dd##
##
""")
    _copie(c, 6, 14)
    c.dessine(15, 16, """
######
dddddd
######
""")
    # bras éloigné : part de derrière la joue, poing à hauteur des yeux de l'adversaire
    c.met(rect(src('erzo', '9_18'), 0, 12, 13, 20), 0, -7)
    c.dessine(13, 6, """
##
rr#
dRRr#
##dRRr
  ##dRR
    ##dR
      ##
""")
    _corps_garde(c, 12, 0)
    # poing proche armé contre le ventre
    c.met(poly(src('erzo', '9_18'), [(21, 16), (30, 16), (34, 16), (34, 19), (32, 21), (31, 23), (21, 23)]), 2, 1)
    return c.nettoie()


@pose('erzon', 'rafale2', "rafale 2", refs=('24_3', '9_18'), frappe=(0, 19))
def _():
    c = Toile(50, 31)
    _copie(c, 8, 6)
    c.dessine(17, 9, """
##
dd
##
""")
    _copie(c, 7, 20)
    c.dessine(16, 20, """
 #dddd
##dd##
ddd#
###
""")
    _corps_garde(c, 12, 0)
    c.met(rect(src('erzo', '1_14'), 0, 12, 13, 20), 0, 3)
    c.dessine(14, 17, """
rrrrrrrRRd
RRRRRRRRRR
dddddddd##
""")
    return c.nettoie()


@pose('erzon', 'rafale3', "rafale 3", refs=('24_3', '9_18'), frappe=(0, 25))
def _():
    c = Toile(50, 31)
    _copie(c, 9, 5)
    _copie(c, 6, 12)
    c.dessine(15, 14, """
###
ddd###
###ddd
   ###
""")
    _corps_garde(c, 12, 0)
    c.met(rect(src('erzo', '24_25'), 0, 17, 9, 24), 0, 3)
    c.dessine(9, 17, """
            ##d##dd
          rrrrRRRRr
       rrrrRRRRdddd
   ##rrRRRRddd##
###rrRRRddd##
qWqRRRdd##
wWqddd##
qw####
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


@pose('erzon', 'accroche1', "accroche 1", refs=('7_18', '3_24', '20_5'))
def _():
    c = Toile(42, 38)
    # bras éloigné derrière la tête, main à plat sur le mur, au-dessus des pieds
    c.met(txt(MAIN_MUR), 31, 0)
    c.dessine(20, 5, """
         ####
     ###rrrd#
   ##rrrrdd##
 ##rrrdd###
 #rdd##
 ###
""")
    # jambe éloignée
    c.met(txt(PIED_MUR_LOIN), 29, 10)
    c.dessine(23, 11, """
    ##
   #rd
  #rrd
 #rrd#
 #rd#
 #rd#
 #rdd#
""")
    c.met(txt(PIED_MUR_PRES), 28, 21)
    # corps ramassé : torse à l'horizontale, cuisse et tibia repliés
    c.dessine(12, 17, """
 ##rRRr#rrrrd##
 #dRRRrr#ddddrr#
#WRRRRRRRRRRRRr##
#WWRRRRRRRRRRRRr##
#drRRRRRRrrRRRRr##
 ##rrrrr##dRRRr#RR
  #####..dRRRr#RRR
       #dRRRr#RRd#
       #RRRr#RRr#
       #RRRrRRr#
       #rRRRRr#
        #dddr#
         ####
""")
    t = poly(src('erzo', '7_18'), [(10, 0), (35, 0), (35, 14), (31, 13), (23, 13), (24, 16), (20, 18), (10, 18)])
    c.met(t, -9, 4)
    # bras proche : poing serré, prêt, sous le menton
    c.met(sans(rect(src('erzo', '1_1'), 0, 11, 9, 20), (8, 11, 9, 12)), 3, 12)
    c.dessine(12, 21, """
  #RRR
 #RRRd
#RRRr#
RRRr#
RRr#
rd#
##
""")
    c.px((4, 22, '.'), (5, 22, '.'))
    return c.nettoie()


@pose('erzon', 'accroche2', "accroche 2", refs=('7_19', '20_5'), frappe=(0, 14))
def _():
    c = Toile(56, 32)
    c.met(txt(PIED_MUR_LOIN), 46, 3)
    c.dessine(35, 3, """
         ##
       ##rrd
     ##rrrrd
    #rrrrdd#
   #rrrdd##
  #rrdd##
 #rrd##
 rrd#
""")
    c.met(txt(PIED_MUR_PRES), 45, 14)
    c.dessine(33, 15, """
      ######
RRRRRRRRRRRR
RRRRRrRRRRRR
rrrrddrrrrrr
############
""")
    g = src('erzo', '7_19')
    c.met(poly(g, [(0, 0), (43, 0), (43, 8), (39, 9), (39, 15), (32, 15), (32, 20), (0, 20)]), 0, 0)
    return c.nettoie()
