"""Erzo : suites de coups sans traînée, plongeons vers le bas, coups et garde en chute libre. Il regarde à gauche."""
from atelier import *


# ------------------------------------------------------------------ suites sans traînée
@pose('erzon', 'marteau4', "suite de marteau2, même dessin SANS la traînée : les deux poings joints restent enfoncés en bas à gauche, corps plié en deux",
      refs=('12_21', '12_22'), frappe=(7, 32))
def _():
    c = Toile(48, 36)
    g = grille('erzon', 'marteau2')
    c.met(sans(g, (0, 0, 12, 18), (0, 19, 3, 20), (8, 19, 12, 21)), 0, 0)
    # dessus du gant éloigné, que la traînée cachait
    c.dessine(0, 18, """
      ##
    ##qw#
  #qwwwqw#
 #qwwwwwq#
""")
    return c.g


@pose('erzon', 'crochet4', "suite de crochet2, même dessin SANS la traînée : poing tendu à gauche, bras arrondi, corps très fendu",
      refs=('25_24', '5_3', '10_2'), frappe=(1, 17))
def _():
    c = Toile(49, 32)
    c.met(grille('erzon', 'crochet2'), 0, 0)
    # sous le bras : le contour noir, puis la jambe avant que la traînée cachait
    c.dessine(6, 19, """
     ....#
 #.........####
 .............#####
..................#rr#
  .............. ###
    ............#G#
        .....
""")
    c.px((22, 23, '#'), (24, 22, '#'))
    return c.g


# ------------------------------------------------------------------ chute vue de dessus : il appuie sur l'adversaire
def _dessus_du_crane(c, x, y):
    """Le sommet de 12_22 sans le bout de gant gris qui en dépassait : crâne rond, première mèche couchée vers la droite."""
    c.dessine(x, y, """
......rrrrrrrrrrdd#
.....rRRRRRrddrrrrdd
""")


@pose('erzon', 'plonge1', "plonge sur l'adversaire, un poing tendu vers le bas à gauche, l'autre main cachée derrière la tête, jambes qui traînent derrière",
      refs=('12_22', '12_21'), frappe=(4, 34))
def _():
    c = Toile(36, 36)
    c.met(sans(src('erzo', '12_22'), (0, 0, 35, 4)), 0, -5)
    _dessus_du_crane(c, 0, 0)
    return c.g


_LOIN = {'W': 'w', 'w': 'q', 'R': 'r', 'r': 'd', 'G': 'g', 'J': 'A', 'O': 'o'}


def loin(g):
    """Un cran plus sombre : membre du côté opposé à nous (comme sur la planche)."""
    o = g.copy()
    for a, b in _LOIN.items():
        o[g == a] = b
    return o


@pose('erzon', 'plonge2', "suite de plonge1 : les DEUX poings enfoncés vers le bas à gauche, dents serrées, regard furieux, corps au-dessus qui appuie",
      refs=('12_21', '12_22', '3_24'), frappe=(7, 29))
def _():
    c = Toile(44, 42)
    h = src('erzo', '12_21')
    X, Y = 7, 0
    # poing éloigné, plus sombre, et le bout de bras qui sort de sous le menton
    p = serre(sans(rect(h, 0, 29, 9, 38), (8, 29, 9, 29)))
    c.met(loin(p), X - 6, Y + 25)
    c.dessine(X + 1, Y + 22, """
   #
  #rd
 #rd#
#rd#
qd#
""")
    # dos, jambes, bras proche et poing de 12_21
    c.met(sans(h, (0, 0, 35, 16), (0, 17, 10, 23), (24, 17, 26, 17)), X, Y)
    # tête furieuse de poings1 (dents serrées, sourcil froncé, mèches couchées par la chute)
    t = grille('erzon', 'poings1')
    t = sans(t, (0, 0, 14, 24), (0, 17, 55, 24), (28, 13, 55, 16), (35, 9, 55, 12), (29, 11, 34, 12), (15, 13, 16, 16))
    c.met(t, X - 14, Y + 6)
    return c.nettoie()


# ------------------------------------------------------------------ en chute libre : il frappe et se garde quand même
def poing():
    """Grand poing de profil, bras tendu vers la gauche (vraie image 10_2), 14 x 9, poignet à droite."""
    return serre(rect(src('erzo', '10_2'), 0, 12, 13, 20))


def _tete_chute(bouche):
    """Tête tournée vers l'adversaire (visage de 14_14, sa pose de chute), les deux mèches soulevées par le vent (20_22)."""
    t = Toile(28, 26)
    h = src('erzo', '20_22')
    t.met(rect(h, 0, 0, 20, 10), 0, 0)
    t.met(rect(src('erzo', '14_14'), 0, 10, 13, 19), 0, 1)
    t.met(rect(h, 12, 11, 17, 16), 0, 0, sous=True)
    t.dessine(12, 11, "dd")
    # la mèche sombre devant le museau ne pend plus : le vent la rabat
    t.dessine(0, 15, """
.dwR
 ..dd
 ..dd
 ..##
""")
    t.dessine(4, 18, bouche)
    return t.g


def _chute(X):
    """Haut du corps en chute : tête, main éloignée qui bat l'air derrière lui, au bout d'une manche sombre."""
    c = Toile(56, 46)
    c.met(loin(sans(rect(miroir(src('erzo', '5_3')), 26, 10, 37, 18), (26, 10, 27, 11), (26, 14, 28, 18))), X - 7, 7)
    c.met(_tete_chute("""
 oOYYOd
OYY##Yd
oY#rr#d
#oO##o#
 #ooo#
"""), X, 1)
    return c


@pose('erzon', 'cherche_appui1', "en chute libre, donne quand même un direct vers la gauche : jambes qui pédalent dans le vide, mèches soulevées vers le haut, air surpris",
      refs=('20_22', '28_4', '10_2'), frappe=(0, 25))
def _():
    X = 11
    c = _chute(X)
    f = src('erzo', '28_4')
    # jambes qui courent dans le vide, queue (28_4)
    c.met(sans(f, (0, 0, 33, 19), (0, 20, 14, 24)), X - 2, 7)
    c.met(rect(f, 21, 16, 27, 19), X - 2, 7)
    # épaule, poitrail, taille
    c.px((X + 13, 18, 'd'), (X + 14, 18, '#'), (X + 15, 18, '#'))
    c.dessine(X + 11, 19, """
     rRd##
   #rRRRd
   rRRRRr#
  #rRRRRR#
 #rRWRRRr#
 RRRRRRRr#
RRRRRRRRr#
dddrRRRRd
  #drRRRd
""")
    c.dessine(X + 10, 22, """
 ##
##
""")
    # bras tendu sous le menton, gros poing
    c.met(poing(), 0, 22)
    c.dessine(14, 24, """
rrrdddd##
RRRRRRRRRRR
ddddddddd
""")
    return c.nettoie()


@pose('erzon', 'cherche_appui2', "suite de cherche_appui1 : emporté par son propre direct, il bascule en avant, une jambe part derrière lui, l'autre pend, mèches vers le haut",
      refs=('18_14', '20_23', '20_22'), frappe=(0, 28))
def _():
    c = Toile(48, 44)
    e = src('erzo', '18_14')
    X, Y = 9, 7
    # main éloignée rejetée derrière, dans l'ombre
    c.met(loin(rect(e, 20, 5, 30, 12)), X, Y)
    # tête, torse et jambes de 18_14 ; ses deux mains et ses mèches couchées sont enlevées
    c.met(sans(e, (0, 0, 33, 4), (0, 12, 2, 13), (0, 14, 3, 14), (0, 15, 4, 15), (0, 16, 5, 16), (0, 17, 12, 19), (20, 5, 33, 12)), X, Y)
    # mèches dressées de 20_23
    c.met(rect(src('erzo', '20_23'), 0, 0, 20, 11), X + 3, 0)
    # bouche ouverte, surpris ; le bout de gant qui restait contre la joue devient mèche
    c.dessine(13, 17, """
         YYOd
         YYYO
      Y###YO
 dd  Y#rr#O#
 dd  YY##YO#
        YYO#
""")
    # bras tendu qui l'entraîne vers le bas à gauche, gros poing
    c.met(poing(), 0, 24)
    c.dessine(14, 24, """
     ###rRR
  ###rRRRRRr
#rRRRRRddddr
RRRdddd   ##
ddd
""")
    return c.nettoie()


@pose('erzon', 'garde_chute1', "en chute libre, se protège : avant-bras croisés devant lui, regard dur dans le V, genoux remontés, mèches soulevées vers le haut",
      refs=('13_20', '20_22', '24_5'), touche=(6, 21))
def _():
    c = Toile(50, 50)
    X, Y = 4, 8
    j = rect(src('erzo', '13_20'), 3, 16, 18, 30)
    # jambe éloignée, dans l'ombre, puis genou proche, remontés sous les coudes
    c.met(loin(rect(src('erzo', '20_15'), 14, 27, 22, 44)), X + 3, Y - 5)
    c.met(j, X + 3, Y + 3)
    # tête, buste et bras croisés de garde1, sans les mèches qui pendent
    c.met(sans(grille('erzon', 'garde1'), (0, 0, 33, 4), (24, 3, 33, 6), (26, 7, 33, 10), (25, 11, 33, 12), (23, 13, 33, 33), (0, 23, 33, 33)), X, Y)
    # mèches dressées de 20_22
    c.met(rect(src('erzo', '20_22'), 0, 0, 20, 10), X + 6, Y - 6)
    return c.nettoie()
