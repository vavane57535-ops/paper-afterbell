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
    # dents serrées
    c.dessine(X + 5, 16, """
oYY#O
OY#W#
Y#W##
O##
""")
    # dos allongé jusqu'au bassin
    c.dessine(X + 9, 18, """
#dWRRRRdrrrd#
  dRRRRRRrdd##
   ddRRRRRRr#
    ##drRRRRr#
""")
    return c.nettoie()


def _missile(source, meches, pied=None):
    """Erzo à l'horizontale, les deux poings en avant (tête, torse et jambes de 7_19 / 7_20)."""
    e = src('erzo', source)
    c = Toile(60, 32)
    Y = 2
    # poing éloigné, gris, bras caché derrière la tête
    c.met(loin(poing()), 1, Y + 7)
    c.dessine(14, Y + 9, """
###
rrr
ddd
""")
    # tête, torse et jambes ; les deux bras d'origine sont enlevés
    c.met(sans(e, (0, 11, 14, 19), (15, 13, 16, 15), (32, 6, 42, 12), (31, 9, 32, 11), (31, 13, 39, 14)), 0, Y)
    # sourcil froncé, dents serrées
    c.dessine(20, Y + 7, """
rRRr
rRrW
rrWW
""")
    c.dessine(18, Y + 13, """
  OY###YYo#
 OYY#WWW#OO#
OYYYYo##OO#
""")
    c.dessine(28, Y + 6, meches)
    # dos tendu
    c.dessine(29, Y + 13, """
 ##############
 WRRRRRRRRRRRrR
#RWWRRRRRrrddd#
""")
    # bras avant tendu sous le menton, gros poing blanc
    c.dessine(13, Y + 17, """
 ##############dRW
 rRRRRRRRRRRRRRRRRr
 dddddddddddddddddd
""")
    c.met(poing(), 0, Y + 16)
    if pied is not None:                                # pied avant dans une autre position
        c.g[Y + 11:Y + 18, 43:56] = '.'
        c.g[Y + 16, 43:50] = list('g######')
        c.g[Y + 17, 43:50] = list('g#rrAA#')
        c.dessine(40, Y + 12, """
###
rRR#
RRr#
d###
""")
        c.met(pied, 42, Y + 7)
    return c.nettoie()


@pose('erzon', 'poings1', "vole à l'horizontale comme un missile, les deux poings tendus en avant, visage furieux",
      refs=('7_19', '7_2', '18_13'), frappe=(0, 20))
def _():
    return _missile('7_19', """
   drrrdd
    #drrrrdd
     #ddrrrrddd
  rrr##ddrrr##
  drrrd###dd#
 rddrrrd#
 ##d#dd#
""")


@pose('erzon', 'poings2', "vole à l'horizontale, les deux poings en avant, 2e image : mèches et pieds qui battent",
      refs=('7_20', '8_11', '7_19'), frappe=(0, 20))
def _():
    return _missile('7_20', """
    rrd
    #drrddd
     #drrrrdd#
  rrr#ddrrrrd
  drrrd##ddrd#
 rddrrrd###d#
 ##d#dd#
""", serre(rect(src('erzo', '8_11'), 30, 7, 43, 15)))


@pose('erzon', 'marteau1', "en l'air, cambré en arrière, les deux poings joints ramenés derrière le crâne, prêt à abattre",
      refs=('14_17', '14_14', '26_21'))
def _():
    c = Toile(40, 60)
    X, Y = 4, 10
    # torse bombé et jambes rejetées en arrière de 14_14
    c.met(rect(src('erzo', '14_14'), 0, 20, 20, 43), X, Y)
    # tête et mèches au vent de 14_17 ; ses deux mains ouvertes sont enlevées, le crâne est refermé
    c.met(sans(rect(src('erzo', '14_17'), 0, 0, 26, 19), (5, 0, 6, 3), (14, 0, 20, 2), (13, 3, 20, 6), (12, 5, 12, 6), (13, 7, 20, 7),
               (14, 8, 19, 10)), X, Y)
    c.dessine(X + 12, Y + 2, """
rrd
 RRrd
 RRRRd
RRRRRRd
RRRRRRr#
 rRRRRRr
  rRRRRR
  drRRRR
  #drRRR
""")
    # avant-bras qui sort des mèches, derrière le crâne
    c.dessine(X + 14, Y + 2, """
      #RRr#
     #RRr#
     #RRr#
    #RRr#
    #RRr#
   #RRr#
  ##Rr#
   #d#
""")
    # poing éloigné, dans l'ombre, noué derrière l'autre
    c.dessine(X + 13, Y - 7, """
  ######
 #qwwwqq##
#wwwwwwq
#wwqwww#
#wwwqqw
#qwwwww
 #qwwwq#
  #qqqqq#
   #####
""")
    # poing proche : le poing levé de 26_21
    p = serre(sans(rect(src('erzo', '26_21'), 14, 0, 23, 9), (14, 0, 16, 1), (14, 2, 14, 2), (14, 4, 14, 9), (15, 6, 15, 9), (16, 8, 16, 9), (17, 9, 17, 9)))
    c.met(p, X + 18, Y - 7)
    return c.nettoie()


@pose('erzon', 'marteau2', "abat les deux poings joints devant lui vers le bas, corps plié en deux, traînée courte en arc",
      refs=('12_21', '12_22', '25_9'), frappe=(7, 32))
def _():
    c = Toile(56, 48)
    h = src('erzo', '12_21')
    X, Y = 13, 3
    # tête, dos et jambes de 12_21 ; le bras d'origine et le bras gris derrière la tête sont enlevés
    c.met(sans(h, (0, 0, 21, 3), (0, 24, 12, 38), (8, 23, 12, 23)), X, Y)
    # traînée courte : celle de 25_9 retournée, l'arc descend de devant le front jusqu'aux poings
    c.dessine(1, 8, """
         q
       qwq
      qWwq
     wWwqq
    qWwwWq
    wWwwWwq
   wWWwWWwq
   qWwwWWwq
  wWWwwWWwq
  qWWwWWWwq
  wWwwWWWwq
 qWWwwWWWwq
 wWWwWWWWwq
 wWwwWWWwwq
qWWwwWWWwwq
wWWwWWWWwq
wWwwWWWwwq
qwwwWWwwqq
qwwwWwwwqq
 qwwwwwqq
""")
    # les deux poings joints
    p = serre(sans(rect(h, 0, 29, 9, 38), (8, 29, 9, 29)))
    c.met(loin(p), 1, 26)
    c.met(p, 5, 30)
    # bras tendus sous le menton
    c.dessine(11, 25, """
           ###
        ##rRRr
     ###rRRRrd
   ##rRRRRrd#
  #rRRRrdd#
  #qRrd##
  #Ww##
""")
    return c.nettoie()


@pose('erzon', 'marteau3', "arrivé au sol, accroupi, les deux poings joints plantés au sol devant lui, jambe arrière tendue",
      refs=('28_15', '1_20', '12_21'))
def _():
    c = Toile(56, 34)
    h = src('erzo', '28_15')
    X = 12
    # tête, mèches, jambe avant et jambe arrière tendue de 28_15 ; ses deux mains sont enlevées
    c.met(sans(h, (0, 11, 3, 12), (0, 13, 1, 13), (0, 14, 3, 15), (4, 15, 4, 15), (0, 16, 7, 21), (8, 16, 22, 21), (15, 14, 22, 21)), X, 0)
    # torse penché, poitrail, hanche
    c.dessine(X + 7, 14, """
      ##RRR###
  rrWrRRRRRRr#
  ##WRRRRRRRrd#
  #WRRRRRRRRRr#
  ##rRRRRRRRRr#
    #ddrRRRRR##
  #dR####rRRr#
  #dR#..##drRd#
  #dR#...##dr##
""")
    # les deux poings joints, posés au sol
    p = serre(sans(rect(src('erzo', '12_21'), 0, 29, 9, 38), (8, 29, 9, 29)))
    c.met(loin(p), 1, 19)
    c.met(p, 6, 20)
    # bras tendu vers le sol
    c.dessine(13, 16, """
        ##
      ##RRr
    ##RRRRr
  ##RRRRr##
 #RRRrd##
 qRrd##
 Ww##
 ##
""")
    return c.nettoie()


@pose('erzon', 'genou1', "coup de genou vers la gauche : genou en avant, jambe repliée dessous, la main tire l'adversaire vers lui",
      refs=('18_15', '14_0'), frappe=(6, 19))
def _():
    c = Toile(52, 48)
    h = src('erzo', '18_15')
    X = 8
    # tête, torse, jambe d'appui et main arrière de 18_15 ; sa jambe levée et sa main avant sont enlevées
    c.met(sans(h, (0, 0, 10, 24), (11, 12, 11, 24), (11, 14, 14, 24), (15, 17, 15, 22)), X, 0)
    # pied de la jambe repliée (vraie image 14_0), talon ramené sous la cuisse
    c.met(sans(rect(src('erzo', '14_0'), 21, 20, 32, 33), (21, 25, 22, 33), (23, 25, 23, 33)), -4, 2)
    # main avant qui tire l'adversaire, bras tendu depuis l'épaule
    c.met(sans(rect(h, 3, 4, 11, 13), (3, 9, 3, 13), (4, 13, 4, 13)), 0, 1)
    c.dessine(11, 11, """
##
RRr##
rRRRRr###
##rRRRRRr##d
  ##rrRRRRRrr
    ###rrRRRRR
       ####drRR
""")
    # cuisse, genou en pointe, tibia replié dessous
    c.dessine(9, 17, """
  #######
 #rRRRRRR####
#rRRRRRRRRRRRRrr
#RRRRRRRRRRRRRRR
#rRRrddddddrrRRR
 #rRRr#######ddr
  #rRRr##
   #rrRRr
    ##ddr
      ###
""")
    c.px((24, 18, 'W'), (25, 18, 'W'), (25, 17, 'w'))
    return c.nettoie()


_TETE_CONTRE = """
...................rrrrrrrr............
.................rrRRRRRRRRrd..........
...............drRRRRRRRRRRRRd.........
..............drRRRRRRRRRRRRRRd........
.............drRRRrrRRRRRRRrRRRdd......
............dRrRRrRRRRRrRRRRdRRrdd.....
............drRRRRRrRrRRrRRRdrRR#dd#...
............drRRRRrRrRrRRrRRR#RRR#.....
"""


@pose('erzon', 'contre1', "contre-frappe croisée : son poing part à gauche dans la joue de l'autre au moment où un poing lui écrase la joue ; un œil fermé, dents serrées, il tient sur ses jambes",
      refs=('10_2', '25_29', '1_14'), frappe=(0, 17), touche=(23, 15))
def _():
    c = Toile(56, 44)
    b = src('erzo', '10_2')
    Y = 3
    # bras tendu, torse et jambes très écartées de 10_2
    c.met(poly(b, [(0, 12), (14, 12), (14, 14), (27, 14), (30, 18), (31, 20), (38, 21), (44, 26), (44, 35), (18, 35), (18, 30), (23, 22), (23, 17), (0, 21)]), 0, Y)
    c.dessine(13, 17, """
 #############
#RRRRRRRRRRRRR
#RRRRRRRRRRRRR
#dddddddddrRRR
 ##########wWRRRRr#
           #WRRRRRr#
           #drRRRRd#
""")
    # tête repoussée vers l'arrière, mèches emportées : 25_29, visage redessiné
    t = Toile(28, 21)
    e = src('erzo', '25_29')
    t.met(sans(rect(e, 0, 0, 27, 19), (0, 16, 14, 19), (15, 16, 15, 16), (15, 17, 15, 19), (0, 13, 3, 15), (0, 11, 1, 12)), 0, 0)
    t.dessine(0, 7, """
.drRRRRrRrRrRRr
.d#RRRrR###RdRRd
.dR##RrRRW##dRRR
.d#RRrRr#BWWrrRR
..#dddrr##ddrdRRR
...#ooooooooodrRR
...#oYYYYYYYYOodR
....##oYYYYYYYYOo#
.....#Y#WW#WW#WYOo#
.....#oO#######OOo#
....##ooOOOOOOoo##
     ##########
""")
    c.met(t.g, 19, 2)
    return c.nettoie()


# ------------------------------------------------------------------ fin
