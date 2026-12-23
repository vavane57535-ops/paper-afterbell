"""Erzo frappe vers la gauche : crochet, coup de boule, deux poings en vol, marteau à deux mains, coup de genou."""
from atelier import *

_LOIN = {'W': 'w', 'w': 'q', 'R': 'r', 'r': 'd', 'G': 'g', 'J': 'A', 'O': 'o'}


def loin(g):
    """Un cran plus sombre : membre du côté opposé à nous (comme sur la planche)."""
    o = g.copy()
    for a, b in _LOIN.items():
        o[g == a] = b
    return o


def poing():
    """Grand poing de profil, bras tendu vers la gauche (vraie image 10_2), 14 x 9, poignet à droite."""
    return serre(rect(src('erzo', '10_2'), 0, 12, 13, 20))


# ------------------------------------------------------------------ crochet
@pose('erzon', 'crochet1', "crochet, armé : poing ramené loin derrière la hanche, jambes écartées, regard fixé sur l'adversaire à gauche",
      refs=('5_2', '5_15', '10_2'))
def _():
    c = Toile(48, 40)
    e = miroir(src('erzo', '5_2'))
    X = 4
    # tête, torse et jambes de 5_2 (retournée) ; ses deux mains ouvertes sont enlevées
    c.met(sans(e, (0, 19, 12, 28), (24, 11, 36, 19), (22, 12, 24, 15), (10, 17, 13, 19)), X, 0)
    # mèches derrière la nuque (à la place du bras), puis le bras avant qui part vers l'arrière
    c.dessine(X + 20, 11, """
 ###r##rrd
  #rr#drd
  #dr##rd
  ##r#.dd
  .#d#..d
 #####..#
 rRRRr##
 RrdRRRRr##
 dd##ddRRRR#
 Rr#rrddddd#
""")
    c.met(miroir(poing()), X + 28, 17)
    # bras éloigné, à moitié plié, gant gris en garde vers l'adversaire
    c.met(serre(sans(rect(src('erzo', '17_3'), 0, 14, 10, 20), (8, 14, 10, 14))), X - 1, 15)
    c.dessine(X + 9, 16, """
 ###
 rrrrr
 dddrr
   #dd
""")
    return c.nettoie()


@pose('erzon', 'crochet2', "crochet, contact : grand crochet balancé par-devant, corps très fendu, traînée courte derrière le poing",
      refs=('25_24', '5_3', '24_3'), frappe=(1, 17))
def _():
    c = Toile(52, 40)
    e = miroir(src('erzo', '5_3'))
    X = 11
    # tête (mèches emportées par le mouvement) et torse de 5_3 retournée ; jambes très fendues de 24_3
    f = src('erzo', '24_3')
    c.met(rect(f, 7, 20, 17, 29), X, 1)
    c.met(poly(f, [(18, 19), (22, 19), (27, 20), (37, 22), (37, 30), (27, 30), (18, 22)]), X, 1)
    c.met(sans(rect(e, 8, 0, 37, 20), (0, 18, 13, 20)), X, 0)
    c.met(loin(rect(e, 26, 10, 37, 18)), X, 0)        # main éloignée, rejetée en arrière
    # bras arrondi autour de l'adversaire, traînée courte qui suit le poing (gris des gants)
    c.dessine(5, 15, """
         rrd
         RRRrd
         ddRRRrr
         #ddRRRRRRrrRRR#
      WWwqqdddRRRRRRRRdd
    wWWWWWwwqq#dddddddd
 qwWWWWWWWWWwwwqqqq
 qqwwWWWWWWWWwwwwqqqqq
   qqwwwwWWWwwwqqq
     qqqqwwwwwqqqqqq
         qqqqq
""")
    c.met(poing(), 0, 13)
    return c.nettoie()


@pose('erzon', 'crochet3', "crochet, fin du geste : le bras est passé devant, torse vrillé, appuis très bas, l'autre bras rejeté en arrière",
      refs=('25_25', '24_3', '5_3'))
def _():
    c = Toile(52, 40)
    e = miroir(src('erzo', '25_25'))
    f = src('erzo', '24_3')
    X = 6
    # jambes fendues de 24_3
    c.met(rect(f, 7, 20, 17, 29), X + 1, 2)
    c.met(poly(f, [(18, 19), (22, 19), (27, 20), (37, 22), (37, 30), (27, 30), (18, 22)]), X, 2)
    # main éloignée rejetée en arrière, sous les mèches
    c.met(loin(rect(miroir(src('erzo', '5_3')), 26, 10, 37, 18)), X - 1, 2)
    # tête, torse et bras croisé devant de 25_25 retournée
    c.met(sans(rect(e, 0, 0, 32, 21), (7, 19, 11, 20), (18, 21, 24, 21), (7, 21, 13, 21)), X, 0)
    # sourcil froncé
    c.dessine(X + 11, 9, """
rRRr
RrrW
rrBW
""")
    # avant-bras allongé, gant fermé loin devant le genou
    c.met(rect(e, 0, 22, 11, 28), X - 4, 0)
    c.dessine(X + 6, 20, """
   ##dRR#
 ##RRRRr#
#WRRRrd#
#q#dd##
""")
    return c.nettoie()


@pose('erzon', 'tete1', "coup de boule, armé : tête rejetée en arrière, les deux mains agrippent l'adversaire devant lui",
      refs=('13_20', '5_15', '9_13'), frappe=(1, 11))
def _():
    c = Toile(48, 44)
    h = src('erzo', '13_20')
    j = src('erzo', '5_15')
    X = 5
    # appuis écartés de 5_15
    c.met(sans(rect(j, 5, 19, 28, 33), (5, 19, 13, 23), (5, 24, 9, 27)), 4, 2)
    # tête renversée, dos et mèches pendantes de 13_20
    c.met(sans(rect(h, 9, 0, 28, 25), (9, 9, 9, 12), (10, 10, 10, 12), (9, 13, 13, 15), (9, 16, 11, 19), (12, 17, 13, 19), (9, 20, 18, 27)), X + 2, 1)
    # les deux mains de 13_20, bras tendus
    c.met(sans(rect(h, 0, 5, 11, 15), (9, 5, 11, 8), (11, 9, 11, 9), (11, 12, 11, 15), (10, 13, 11, 15)), 2, 1)
    c.dessine(11, 12, """
  #######
 ##rrrd##
 RRRRRRrr#
 rrddddRRr
 #######dr
""")
    return c.nettoie()


@pose('erzon', 'tete2', "coup de boule : le front lancé en avant à gauche, dos à l'horizontale, dents serrées, bras rejetés en arrière",
      refs=('3_24', '24_3', '3_19'), frappe=(0, 9))
def _():
    c = Toile(48, 44)
    h = src('erzo', '3_24')
    f = src('erzo', '24_3')
    X = 2
    # jambes très fendues de 24_3
    c.met(rect(f, 7, 20, 17, 29), X + 0, 2)
    c.met(poly(f, [(18, 19), (22, 19), (27, 20), (37, 22), (37, 30), (27, 30), (18, 22)]), X + 0, 2)
    # tête lancée, mèches et main arrière de 3_24
    c.met(rect(h, 0, 0, 32, 19), X, 0)
    # dos allongé jusqu'au bassin
    c.dessine(X + 9, 18, """
#dWRRRRdrrrd#
  dRRRRRRrdd##
   ddRRRRRRr#
    ##drRRRRr#
""")
    return c.nettoie()


def _missile(meches, pieds, dy=0):
    """Erzo à l'horizontale, les deux poings en avant (tête et torse de 7_19)."""
    e = src('erzo', '7_19')
    c = Toile(60, 32)
    Y = 2
    # poing éloigné, gris, derrière la tête
    c.met(loin(poing()), 1, Y + 7 - dy)
    c.dessine(14, Y + 9 - dy, """
###
rrr
ddd
""")
    # tête, torse et jambes ; le bras arrière et le bras avant d'origine sont enlevés
    c.met(sans(e, (0, 11, 14, 19), (15, 13, 16, 15), (33, 8, 39, 12), (31, 9, 32, 11), (31, 13, 39, 14)), 0, Y)
    # sourcil froncé, dents serrées
    c.dessine(20, Y + 7, """
rRRr
rRrW
rrWW
""")
    c.dessine(24, Y + 13, """
Y####
YWwW#
YY###
""")
    meches(c, Y)
    # épaule, dos tendu
    c.dessine(29, Y + 13, """
 #############
 WRRRRRRRRRRrR
#RWWRRRRrrddd#
""")
    # bras avant tendu sous le menton, gros poing blanc
    c.dessine(13, Y + 16, """
 #########
 rrrrrrrrrr#####RW
 RRRRRRRRRRRRRRRRR
 ddddddddddddddddr
""")
    c.met(poing(), 0, Y + 15 + dy)
    if pieds:
        pieds(c, Y)
    return c.nettoie()


@pose('erzon', 'poings1', "vole à l'horizontale comme un missile, les deux poings tendus en avant, visage furieux",
      refs=('7_19', '7_2', '18_13'), frappe=(0, 20))
def _():
    def m(c, Y):
        c.dessine(29, Y + 7, """
     #drrrrdd
    rr##drrrrdd
  rrrd###ddrrd##
  drrrdd###dd#
 rdddrrrdd###
 ##d##ddd##
""")
    return _missile(m, None)


# ------------------------------------------------------------------ fin
