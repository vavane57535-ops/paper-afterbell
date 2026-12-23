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


@pose('erzon', 'marteau1', "en l'air, cambré en arrière, les deux poings joints levés au-dessus de la tête, prêt à abattre",
      refs=('18_15', '14_0', '10_2'))
def _():
    c = Toile(48, 60)
    h = src('erzo', '18_15')
    j = src('erzo', '14_0')
    X, Y = -6, 14
    # poing éloigné et son bras, derrière la tête
    haut = rect(miroir(quart(poing(), -1)), 0, 0, 8, 10)
    c.dessine(18, 11, """
 #rrd
 #rrd
 #rrd
#rrd#
#rrd#
""")
    c.met(loin(haut), 17, 0)
    # jambes repliées vers l'arrière de 14_0
    c.met(sans(rect(j, 12, 18, 31, 33), (12, 18, 13, 18)), X + 4, Y + 1)
    # tête, mèches et torse bombé de 18_15 ; ses bras et ses jambes sont enlevés
    c.met(sans(h, (0, 0, 10, 24), (11, 12, 11, 24), (12, 13, 13, 24), (14, 14, 14, 24), (15, 17, 15, 22), (28, 17, 36, 27), (15, 20, 36, 44), (23, 19, 36, 44)), X, Y)
    # bras avant tendu vers le haut, de l'épaule au poing
    c.dessine(12, 11, """
           #RR#
           #RR#
           #RR#
           #RR#
          #RRr#
          #RRr#
         #RRr#
         #RRr#
        #RRr#
        #RRr#
       #RRr#
       #RRr#
      #RRr#
      #RRr#
     #RRr#
     #RRr#
    #RRr#
  ##RRRr#
 #rRRRr#
 rRRRr#
  RRR#
""")
    c.met(haut, 22, 0)
    return c.nettoie()


@pose('erzon', 'marteau2', "abat les deux poings joints devant lui vers le bas, corps plié en deux, traînée courte en arc",
      refs=('12_21', '12_22', '25_24'), frappe=(7, 32))
def _():
    c = Toile(56, 48)
    h = src('erzo', '12_21')
    X, Y = 13, 3
    # tête, dos et jambes de 12_21 ; le bras d'origine et le bras gris derrière la tête sont enlevés
    c.met(sans(h, (0, 0, 21, 3), (0, 24, 12, 38), (8, 23, 12, 23)), X, Y)
    # traînée courte : l'arc descend de devant le front jusqu'aux poings
    c.dessine(0, 9, """
             qq
           qww
          wWw
         wWw q
        wWWwqw
       wWWWwWw
      qWWWwWw
      wWWWWw q
     qWWWWWwqw
     wWWWWWwWw
    qWWWWWWww
    wWWWWWWw
    wWWWWWww
   qWWWWWWwq
   wWWWWWwwq
   wWWWWWwq
   qWWWWWwwq
   qWWWWWwwq
   qwWWWWwqq
    qwWWWwwwq
     qwwwwwwq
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
      refs=('2_1', '10_2', '12_21'))
def _():
    c = Toile(56, 34)
    h = src('erzo', '2_1')
    X = 11
    # jambe arrière de 2_1, éloignée, et sa cuisse
    c.met(sans(rect(h, 22, 15, 29, 25), (22, 15, 22, 16), (18, 15, 21, 25)), X + 6, 0)
    c.met(rect(h, 18, 20, 21, 25), X + 6, 0)
    c.dessine(X + 18, 16, """
######
rRRRddd###
rRRRRRRRdddd
d#drRRRRRRRrd
 ####dddrRr#
    #####dd#
""")
    # pied avant de 10_2, à plat sous le corps
    c.met(rect(src('erzo', '10_2'), 18, 26, 28, 34), 2, -9)
    # tête et dos de 2_1 ; ses mains ouvertes sont enlevées
    c.met(sans(h, (0, 17, 9, 25), (10, 18, 29, 25), (20, 15, 29, 18)), X, 0)
    c.px((X + 28, 16, '#'))
    # sourcil froncé
    c.px((X + 8, 8, 'r'), (X + 7, 9, 'r'), (X + 6, 10, 'r'), (X + 6, 9, 'R'))
    # les deux poings joints
    p = serre(sans(rect(src('erzo', '12_21'), 0, 29, 9, 38), (8, 29, 9, 29)))
    c.met(loin(p), 1, 15)
    c.met(p, 6, 16)
    # bras tendus sous le menton
    c.dessine(13, 16, """
         ##
      ##rRRr
   ##rRRRRr#
 ##rRRRRrd#
#qRRRrd##
##qr##
  ##
""")
    return c.nettoie()


@pose('erzon', 'genou1', "coup de genou vers la gauche : genou en avant, jambe repliée dessous, la main tire l'adversaire vers lui",
      refs=('18_15', '14_0'), frappe=(8, 18))
def _():
    c = Toile(52, 48)
    h = src('erzo', '18_15')
    X = 8
    # tête, torse, jambe d'appui et main arrière de 18_15 ; sa jambe levée et sa main avant sont enlevées
    c.met(sans(h, (0, 0, 10, 24), (11, 12, 11, 24), (11, 14, 14, 24), (15, 17, 15, 22)), X, 0)
    # pied de la jambe repliée (vraie image 14_0)
    c.met(sans(rect(src('erzo', '14_0'), 21, 20, 32, 33), (21, 25, 22, 33), (23, 25, 23, 33)), -3, 4)
    # cuisse vers la gauche, genou, tibia replié
    c.dessine(11, 15, """
  ###
 #rRr#####
#rRRRRrrrr###dr
#RRRRRRRRRRrrRR
#RRRRRRRRRRRRRR
#rRRRrddddrrRRR
 #rRRr#####ddrr
  #rRRd#  ####
  #drRRd
   #drrrGG
    ##dd#
""")
    # main avant qui tire l'adversaire, bras tendu depuis l'épaule
    c.met(sans(rect(h, 3, 4, 11, 13), (3, 9, 3, 13), (4, 13, 4, 13)), 0, 1)
    c.dessine(11, 11, """
##
RRr##
rRRRRr###
##rRRRRRr##d
  ##rrRRRRRrr
     ##rrRRRRR
       ####drRR
""")
    c.px((24, 18, 'W'), (25, 18, 'W'), (25, 17, 'w'))
    return c.nettoie()


# ------------------------------------------------------------------ fin
