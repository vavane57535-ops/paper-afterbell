"""Erzo saisi, ou qui saisit. Il regarde à gauche : l'adversaire est à gauche."""
from atelier import *


def ombre(g):
    """Main du côté éloigné : un ton plus sombre."""
    o = g.copy()
    o[g == 'W'], o[g == 'w'] = 'w', 'q'
    return o


def tete_99():
    """Tête 3/4 de 9_9, menton levé, avec ses dreads qui tombent (coin haut-gauche = (12, 5) de 9_9)."""
    e = src('erzo', '9_9')
    t = sans(e, (0, 0, 11, 37), (12, 14, 13, 37), (12, 19, 21, 37), (20, 20, 23, 37), (24, 22, 35, 37), (33, 0, 35, 11), (22, 0, 35, 4), (14, 18, 16, 18), (12, 15, 14, 18))
    t[15, 14] = 'O'
    return t[5:, 12:]


# main de 15_12, doigts repliés vers le haut : elle agrippe (gant 11 x 8, poignet à droite)
PRISE = serre(sans(rect(src('erzo', '15_12'), 0, 15, 11, 22), (10, 17, 11, 18), (11, 15, 11, 16)))


def bras_au_cou(c):
    """Main éloignée par-dessus le poignet de l'adversaire, main proche par-dessous ; coude proche replié derrière le torse."""
    c.met(ombre(bascule(PRISE)), 7, 10, sous=True)
    c.dessine(15, 16, """
rdd#
#rrd
""")
    c.met(PRISE, 9, 16)
    c.dessine(18, 16, """
       drRd
      #dRRd
      #rRR#
w#   #rRRr#
RRRRRRRRr#
rrrrrrrd#
########
""")


@pose('erzon', 'souleve1', "tenu en l'air par le cou : deux mains agrippées à hauteur du cou, jambes qui pendent, dents serrées, un œil fermé", refs=('9_9', '14_13', '0_4'), touche=(14, 18))
def _():
    c = Toile(44, 46)
    c.met(sans(src('erzo', '14_13'), (0, 0, 21, 19), (0, 20, 6, 30), (14, 20, 21, 25)), 13, -4)
    c.met(tete_99(), 16, 1)
    # œil proche serré, œil éloigné ouvert ; dents serrées
    c.dessine(21, 4, """
RRRr
rRR##
##RRr
rRR##
rrRr
""")
    c.dessine(20, 10, """
YYYYY
Y####Y
#WqWW#
Y####
""")
    # menton refermé, cou
    c.dessine(20, 14, """
#oOOOo#
 ###dr
""")
    bras_au_cou(c)
    return c.nettoie()


@pose('erzon', 'souleve2', "tenu par le cou, il s'épuise : tête qui part en arrière, yeux fermés, bouche ouverte, jambes qui battent dans le vide", refs=('0_26', '18_21', '15_3'), touche=(14, 16))
def _():
    c = Toile(44, 46)
    # jambe proche de 18_21, jambe éloignée de 15_3 (cuisse, chaussette, pied vers le bas)
    c.met(sans(rect(src('erzo', '15_3'), 15, 21, 26, 30), (15, 24, 18, 30)), 11, 2)
    c.dessine(22, 22, """
 #####
 rdd##
 ##ddd
   ###
""")
    c.met(sans(src('erzo', '18_21'), (0, 0, 36, 20), (20, 21, 36, 35)), 6, -1)
    # tête renversée de 0_26, avec ses dreads
    t = sans(src('erzo', '0_26'), (0, 0, 9, 31), (0, 12, 18, 31), (18, 16, 21, 31), (0, 20, 28, 31))
    c.met(t, 9, 3)
    # yeux serrés (le même trait en « < » que souleve1), bouche ouverte vers le bas, dents du haut visibles
    c.dessine(19, 5, """
#dRRrRrrrdR
##rRRRR##RRR
#oOR###RRrR
oOYYYOR##rR
oOYYYYYYOorR
#OYYYYYYOd#
#oY####YOd
d#O#WWW#O#
d#o#rrr#O#
 r#o#rR#od
  r#oOOo#r
""")
    # cou, poitrail
    c.dessine(20, 15, """
 r#####r
 dRwdrrRd
 #WWRrRr#
 #RRrRR#
  #RRr#
  dRRr##
""")
    bras_au_cou(c)
    return c.nettoie()


# main grande ouverte face à l'adversaire (doigts vers le haut, pouce à gauche, poignet à droite), au gabarit de ses gants
PAUME = txt("""
   ##.##
  #WW#WW##
  #WW#WW#W#
 ##WWqWWqW#
#W#WWqWWqW#
#WqWWWWWwW###
#wWqwWWWwwwqW#
 #WWwqwwWwwqWW
 #wWWWWwwq##w#
  #qwwwqq# ##
   ######
""")


@pose('erzon', 'attrape_poing1', "arrête un coup de poing à mains nues : bras tendu, paume grande ouverte, solide sur ses appuis, l'autre poing armé", refs=('9_18', '5_2', '14_21'), touche=(4, 11), frappe=(4, 11))
def _():
    c = Toile(46, 40)
    c.met(sans(src('erzo', '9_18'), (0, 0, 13, 24), (14, 12, 16, 15)), 3, 1)
    c.met(PAUME, 1, 9)
    # bras tendu qui passe sous le menton jusqu'à l'épaule
    c.dessine(13, 15, """
 ######
rRRRRrr
rrRRRRRRrdd
#ddddddddd#
 ###########
""")
    return c.nettoie()


@pose('erzon', 'attrape_jambe1', "les deux mains serrées sur une cheville devant lui, buste en arrière, talon planté : il tire de toutes ses forces", refs=('10_14', '14_4', '9_18'), frappe=(6, 14))
def _():
    c = Toile(46, 40)
    c.met(sans(src('erzo', '10_14'), (30, 13, 45, 31), (32, 0, 45, 12), (0, 0, 9, 13), (10, 12, 14, 14)), 6, 1)
    # les deux poings de 14_4, serrés l'un derrière l'autre
    c.dessine(2, 12, """
   q#  q##qW#
q# qW##W#qW#
qW##wqqWWWWw#
#WWWwqwWWWWWw#
#wWWw#wWWWWwq#
 #wwqq#wwwwq#
  ####.######
""")
    c.dessine(14, 13, """
######
wdddddd#
wRRRRRRR
#rrrrrrr
 #######
""")
    return c.nettoie()


@pose('erzon', 'bloque_pied1', "bloque un coup de pied haut avec l'avant-bras dressé devant le visage, l'autre poing prêt, solide sur ses jambes", refs=('9_18', '18_4', '9_0'), touche=(2, 11))
def _():
    c = Toile(46, 42)
    c.met(sans(src('erzo', '9_18'), (0, 0, 13, 24), (14, 12, 17, 15)), 0, 3)
    c.met(quart(serre(rect(src('erzo', '1_0'), 0, 13, 9, 21)), -1), 7, 0)
    c.dessine(9, 9, """
#WW##.
.#WWw#
.#wwq#
  #RRd#
  #RRr#
  #RRr#
  #RRr#
  #RRr####
  #rRRRRrr#
   #drrRRR#
    ##dddd
      ###
""")
    c.px((15, 9, '.'))
    return c.nettoie()


# main ouverte, trois doigts écartés vers la gauche, poignet à droite (d'après 5_2)
LACHE = txt("""
   ####
 ##WWWW##
#WWqWWWWw##
 ##WWWWWWwq
#WWWqWWWWwq
 ###WWWWWwq
  #WWqWWwq#
  #W##wwq#
   #  ###
""")


@pose('erzon', 'lance1', "fin d'une projection : les deux bras jetés vers la gauche, mains qui viennent de lâcher, buste penché, jambe arrière en l'air", refs=('10_18', '5_2', '14_0'), frappe=(2, 18))
def _():
    c = Toile(52, 40)
    b = sans(src('erzo', '10_18'), (0, 0, 22, 44), (0, 29, 32, 38), (42, 0, 54, 26), (41, 20, 54, 26), (40, 23, 54, 26), (23, 28, 32, 28))
    c.met(b, -4, -12)
    c.dessine(35, 8, """
r#
d#
r#
r#
d#
rd#
d#
""")
    c.dessine(15, 12, """
 ####
#rddd#
#ddddd
""")
    c.met(ombre(LACHE), 8, 7)
    # bras proche : épaule ronde devant le poitrail, coude marqué, avant-bras un peu plus bas
    c.dessine(19, 16, """
   ########.#wR
 ####rRRRRRR#WR
RRRRRRrrrrdd#wR
drrrddd#####RRR
 #####......#RR
""")
    c.met(LACHE, 9, 14)
    return c.nettoie()


def corps_flotte():
    """Corps de 24_0 sans la tête : un bras jeté vers la droite, une semelle en avant, l'autre jambe qui pend."""
    c = Toile(44, 44)
    c.met(sans(src('erzo', '24_0'), (0, 0, 30, 17), (0, 18, 12, 19), (19, 18, 30, 26), (15, 23, 24, 31), (13, 18, 18, 18)), 0, 0)
    c.met(serre(rect(src('erzo', '14_10'), 23, 13, 33, 21)), 23, 17)
    c.dessine(18, 18, """
 ####
#RRRRR
#RRRrr
rR####
RR#
RRr#
dRRr#
 dRRr#
 #dRRr#
 ##gGg#w#
  #gGGg#w#
   #ggg#Ow#
    ##rJrrw#
     #qWRrw#
""")
    c.px((13, 22, '#'), (14, 22, '#'), (15, 22, '#'))
    return c.g


PANIQUE = """
rrRRRRRrrRRRr
drWrRRrWWWWr
dWWWrrWWWWWd
#WWWrrWWWWWd
#WBWrrWWBWWd
##O#OrrO#OWr
 oOOYYYYOOOo
 dOY####YYO#
 #dO#rr#YO#d
  #o#RR#Oo#
   #o##o###
"""


@pose('erzon', 'flotte1', "perd son poids : les pieds quittent le sol, il regarde vers le bas, paniqué, les bras moulinent (gauche en haut, droit en bas)", refs=('24_0', '16_12', '14_10'))
def _():
    c = Toile(46, 44)
    c.met(corps_flotte(), 2, 1)
    c.met(sans(src('erzo', '24_0'), (0, 19, 30, 37), (19, 18, 22, 18)), 2, 1)
    # yeux écarquillés qui regardent le sol, bouche grande ouverte
    c.dessine(11, 11, PANIQUE)
    return c.nettoie()


@pose('erzon', 'flotte2', "perd son poids, suite : bras et jambes à l'opposé (gauche en bas, droit en haut)", refs=('24_1', '24_0', '14_11'))
def _():
    c = Toile(46, 44)
    c.met(miroir(corps_flotte()), -6, 1)
    c.met(sans(src('erzo', '24_1'), (0, 20, 28, 36), (7, 19, 17, 19)), 8, 0)
    c.dessine(13, 11, PANIQUE)
    c.dessine(17, 22, "RRWWRrd")
    return c.nettoie()


# main à plat qui griffe le sol, bouts des doigts plantés vers le bas (poignet à gauche, 12 x 8)
GRIFFE = txt("""
...#####....
.##WWWWW##..
#wWWWWWWWW#.
#wWWwWWWWWw#
#qwWWqWWqWW#
.#qww#Ww#Ww#
..###qw#qw#.
.....##.##..
""")


@pose('erzon', 'traine1', "tiré par un pied vers la gauche, à plat ventre, il s'accroche au sol des deux mains", refs=('7_19', '20_2', '7_6'), touche=(9, 9))
def _():
    c = Toile(60, 32)
    v = miroir(src('erzo', '7_19'))
    X, Y = 1, 3
    # jambe éloignée qui traîne à plat sur le sol
    j = rect(v, 0, 11, 16, 17)
    j = sans(j, (12, 16, 16, 17), (8, 17, 12, 17))
    j[j == 'R'], j[j == 'r'] = 'r', 'd'
    j[j == 'g'] = 'G'
    c.met(j, X, Y + 1)
    # tête, dreads, buste
    c.met(sans(v, (0, 9, 11, 22), (12, 18, 14, 22), (12, 9, 28, 14), (40, 9, 55, 18), (12, 8, 22, 8)), X, Y)
    c.dessine(X + 12, Y + 8, """
#####ddrrrrrrrrd
   ##ddrrRRrrrdr
      #drrRRrd#
   ####ddrrrrd#
 ####ddddddr##r
##rrrr#######rR
rRRRRRRRRRRRRRw
RRRRRRRRRRRRRWW
drrrrRRRRRRRRWW
#ddddrrrrrrrrww
""")
    # jambe proche : l'adversaire la tient par la cheville
    c.met(sans(miroir(rect(src('erzo', '20_2'), 25, 6, 44, 20)), (0, 19, 44, 30), (17, 0, 25, 17)), X - 2, Y - 5)
    # raccords : jambe levée, bas des dreads, épaule
    c.dessine(X + 7, Y + 2, """
     ....
     ....
     ....
     ....
     ....
      ..
 dggrw#
#GGGgg#
##gGGr#..
 .##rRRr#.
   #rRRRr#
    #rRRRr##
    ##rRRRRR
  G##drRRRR
   GGdd##rrr
      #####
""")
    c.dessine(X + 22, Y + 9, """
rrrdrRRd
rrrd#RRd
rrrd#Rr#
dddd#rR#o
####rR#oo
   RRw#Y
   RWW#O
""")
    c.px((X + 9, Y + 13, 'g'), (X + 10, Y + 13, 'G'))
    # dents serrées
    c.dessine(X + 28, Y + 13, """
OYYYYYOOrr#
OY#####YO#
OY#WqWW#Y#
oOY####OO#
""")
    # bras proche allongé sous le menton
    c.dessine(X + 24, Y + 17, """
wrRRRRRRRRRRR
##drrrrrrrrrr
  ###########
""")
    # mains
    c.dessine(X + 39, Y + 13, """
drrrr
drrrr
""")
    c.met(ombre(GRIFFE), X + 44, Y + 10)
    c.met(GRIFFE, X + 36, Y + 14)
    return c.nettoie()


@pose('erzon', 'enserre1', "attrapé par derrière : bras plaqués au corps, soulevé sur la pointe des pieds, surpris, il regarde par-dessus son épaule vers la droite", refs=('12_7', '4_26', '16_12'), touche=(16, 21))
def _():
    c = Toile(40, 48)
    X, Y = 7, 2
    e = src('erzo', '12_7')
    # cuisses et jambes qui pendent, pointes de pieds vers le bas
    c.met(sans(miroir(e), (0, 0, 22, 25)), X - 1, Y - 1)
    # torse de face ; bras proche plaqué le long du corps, poing à la cuisse ; bras éloigné coincé derrière le dos (pas de main visible)
    c.dessine(X, Y + 16, """
    #ddr######rRr#
   #dr#rRWWRr#RRRr#
   #dr#rRRWRr#rRRr#
   #dr#rRRRRr#drRr#
    #dd#rRRr####www##
     ###dRRr##wWWWWw#
       #dRRRr#WWwWWWq#
       #drRRr#WwWWwWq#
        #drRRr#wWwWwq#
        #dr##Rr##qqq#
""")
    # tête tournée vers la droite, par-dessus l'épaule
    c.met(sans(e, (0, 19, 22, 39), (4, 16, 22, 18), (9, 15, 22, 15)), X - 1, Y)
    c.dessine(X + 7, Y + 6, """
drWWdRddrr
dWWWWdrWrd
dWWWWdWWWd
dWWWBdWWBd
dWWW#dWW#d
YYooOOOO###
YYYY###YO#
oYY#rr#YO#
#oY#RR#O#
 #oO##O#
  #####
""")
    return c.nettoie()


@pose('erzon', 'souleve3', "porté à bout de bras au-dessus de l'adversaire : corps cambré à l'horizontale, visage vers le ciel, dreads, bras et jambes qui pendent", refs=('21_1', '14_13', '16_19'), touche=(23, 13))
def _():
    c = Toile(56, 48)
    X, Y = 2, 5
    # jambes molles de 14_13, pieds qui pendent vers le bas
    j = miroir(sans(src('erzo', '14_13'), (0, 0, 21, 27), (0, 28, 8, 29)))
    c.met(j, X + 23, Y - 13)
    # tête renversée et dreads de 21_1
    t = miroir(src('erzo', '21_1'))
    c.met(sans(t, (27, 0, 36, 28), (19, 11, 36, 28), (12, 17, 18, 29), (8, 23, 11, 29), (11, 22, 11, 22)), X, 2)
    # main ouverte de 16_19, doigts vers le bas
    m = bascule(serre(sans(rect(src('erzo', '16_19'), 6, 0, 15, 9), (15, 9, 15, 9))))
    c.met(m, X + 11, Y + 17)
    # buste cambré : poitrail, taille, hanches
    c.dessine(X + 17, Y + 6, """
   ######
  #rRRRRR##
 #rRWRRRRRr##
 RWWRRRRRRRRr#
rWWRRRRRRRRRRr##
#RrRRRrrrRRRRRRr#
#ddrrdd##ddrRRRRr#
 ######.. ##drRRr#
            #drRr#
""")
    # bras proche qui pend, coude un peu plié
    c.dessine(X + 13, Y + 13, """
 #rRR#
  #rRR#
  #drR#
 #drR#
#drR#
""")
    c.px((X + 18, Y + 17, '#'), (X + 19, Y + 17, '.'))
    return c.nettoie()
