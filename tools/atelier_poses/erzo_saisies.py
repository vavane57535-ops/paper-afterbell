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
    c.met(ombre(bascule(PRISE)), 6, 9, sous=True)
    c.dessine(14, 15, """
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


@pose('erzon', 'souleve1', "tenu en l'air par le cou : deux mains agrippées à hauteur du cou, jambes qui pendent, dents serrées, un œil fermé", refs=('9_9', '14_13', '0_4'), touche=(14, 16))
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
    bras_au_cou(c)
    return c.nettoie()


@pose('erzon', 'souleve2', "tenu par le cou, il s'épuise : tête qui part en arrière, yeux fermés, bouche ouverte, jambes qui battent dans le vide", refs=('9_9', '18_21', '9_15'), touche=(14, 16))
def _():
    c = Toile(44, 46)
    b = sans(src('erzo', '18_21'), (0, 0, 36, 17), (0, 18, 14, 21), (0, 22, 13, 25), (21, 18, 36, 18), (22, 19, 22, 19), (28, 19, 36, 20), (13, 18, 14, 18))
    c.met(b, 6, -1)
    c.met(tete_99(), 16, 2)
    # yeux qui se ferment, bouche ouverte qui cherche l'air
    c.dessine(18, 5, """
rrRRRRRd
dRRRrrRd
dRR###Rd
d##RRr##
###oRRRr
 #oooorR
""")
    c.dessine(19, 11, """
YYYYYYYO
OY###YYY
 Y#rr#YO
 O#rR#Yo
 dO##OOd
""")
    c.dessine(21, 16, """
dRwdd
 WWRr#
 RRRr#
 RRRd#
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
#WqWWWWWWW###
#wWWWWWWWWwqW#
 #WWWWWWWwwqWW
 #wWWWWWww##w#
  #qwWwwq# ##
   ######
""")


@pose('erzon', 'attrape_poing1', "arrête un coup de poing à mains nues : bras tendu, paume grande ouverte, solide sur ses appuis, l'autre poing armé", refs=('9_18', '5_2', '14_21'), touche=(4, 8), frappe=(4, 8))
def _():
    c = Toile(46, 40)
    c.met(sans(src('erzo', '9_18'), (0, 0, 13, 24), (14, 12, 16, 15)), 3, 1)
    c.met(PAUME, 1, 6)
    c.dessine(13, 13, """
 #####
rRRRRrr
rrRRRRR
#dddddd
 ######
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


@pose('erzon', 'lance1', "fin d'une projection : les deux bras jetés vers la gauche, mains qui viennent de lâcher, buste penché, jambe arrière en l'air", refs=('10_18', '5_2', '14_0'), frappe=(3, 15))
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
    c.dessine(12, 12, """
 #######
#rrddddd#
#dddddddd
""")
    c.met(ombre(LACHE), 4, 8)
    c.met(LACHE, 1, 13)
    c.dessine(11, 16, """
###################d
qRRRRRRRRRRRRRRRRRRr
qrrrrrrrrrrrrrrrrRR
###################
""")
    return c.nettoie()
