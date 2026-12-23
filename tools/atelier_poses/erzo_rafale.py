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


@pose('erzon', 'rafale1', "rafale de poings à gauche, 1/3 : poing tendu à hauteur du visage, copies floues du poing en retrait, appuis ancrés", refs=('24_3', '9_18'), frappe=(0, 9))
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


@pose('erzon', 'rafale2', "rafale de poings à gauche, 2/3 : poing tendu à hauteur du torse, mêmes appuis et même visage", refs=('24_3', '9_18'), frappe=(0, 19))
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


@pose('erzon', 'rafale3', "rafale de poings à gauche, 3/3 : poing tendu bas, au ventre, mêmes appuis et même visage", refs=('24_3', '9_18'), frappe=(0, 25))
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


@pose('erzon', 'accroche1', "accroché à un mur vertical placé à droite (non dessiné) : deux pieds à plat dessus, une main posée, corps ramassé, prêt à se détendre vers la gauche", refs=('7_18', '3_24', '20_5'))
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


@pose('erzon', 'accroche2', "détente depuis le mur de droite : les jambes se tendent, le poing part devant à gauche", refs=('7_19', '20_5'), frappe=(0, 14))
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
      ..######
RRRRRR####RRR
RRRRRRRRRRRRR
rrRRRRRRRRRrd
##rrrrrrrrrd#
  ##########
""")
    g = src('erzo', '7_19')
    c.met(poly(g, [(0, 0), (43, 0), (43, 8), (39, 9), (39, 15), (32, 15), (32, 20), (0, 20)]), 0, 0)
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


@pose('erzon', 'essuie1', "debout, s'essuie la bouche du dos du gant, demi-sourire, regard à gauche", refs=('26_16', '14_21', '1_1'))
def _():
    c = Toile(28, 38)
    g = src('erzo', '26_16')
    c.met(rect(src('erzo', '26_24'), 0, 22, 22, 35), 0, 0)
    c.met(sans(rect(g, 0, 0, 23, 25), (15, 19, 18, 25), (19, 22, 23, 25)), 0, 0)
    c.dessine(3, 22, """
.....#dR#rRRd#
.....#dR##rRd#
.....#dr#.#Rd#
.....#dR#.#Rd#
""")
    # bras proche replié, dos du gant sur la bouche
    c.dessine(9, 16, """
      RRr
      RRd#
     #RRd#
    ##RRr#
#rRRRRRr#
rrRRRrd#
 ######
""")
    c.met(sans(rect(src('erzo', '1_1'), 0, 11, 9, 20), (8, 11, 9, 12)), 1, 2)
    # coin de la bouche relevé : demi-sourire
    c.dessine(7, 13, """
#oYYYYYY
##YYY#YoO#
q####YYOd#
W##ooooo##
""")
    return c.nettoie()


def _ombre(g):
    """Version « bras éloigné » d'un gant : un ton plus sombre."""
    o = g.copy()
    o[g == 'W'] = 'w'
    o[g == 'w'] = 'q'
    return o


@pose('erzon', 'epuise1', "à bout de souffle : voûté, bras ballants, paupières lourdes, bouche entrouverte, face à l'adversaire", refs=('9_15', '13_27', '2_16'))
def _():
    c = Toile(32, 40)
    gant = rect(src('erzo', '2_16'), 5, 23, 12, 30)
    # jambes fléchies de 13_27
    c.met(sans(rect(src('erzo', '13_27'), 10, 23, 23, 36), (17, 23, 23, 24)), 3, 0)
    # bras éloigné, dans l'ombre
    c.met(_ombre(gant), 1, 0)
    c.dessine(8, 16, """
 #rd#
 #rd#
#rrd#
#rd#
#rd#
#rd#
#dd#
""")
    # torse penché en avant
    c.dessine(11, 17, """
#dr##RRr#
#WWRRRRRr#
.#WRRRRRRd#
..#dRRRRRd#
...#drRRRRd#
....#ddRRRr#
....#ddRrd#
....#dr#Rd#
""")
    # tête de 9_15, rentrée dans les épaules, paupière lourde, bouche entrouverte
    c.met(poly(src('erzo', '9_15'), [(4, 0), (27, 0), (27, 16), (17, 16), (15, 13), (9, 13), (9, 14), (6, 14)]), -1, 5)
    c.dessine(5, 8, """
rrRRRRrRRrRRR
d#rRR###RrRRr
dWdRr#WWrdRRr
""")
    c.dessine(4, 13, """
.oYYYYYYYOd
.oYYYYYYYYd
.dOYY###YO#
.ddOY#RR#O#
.#rdoo##Oo#
.#dd#oooo##
""")
    # bras proche ballant
    c.dessine(12, 18, """
  #RRr#
 #RRr#
 #RRr#
#RRr#
#RRr#
#RRd#
""")
    c.met(gant, 5, 1)
    # pointes des dreads
    c.dessine(21, 21, """
#.#.
""")
    return c.nettoie()
