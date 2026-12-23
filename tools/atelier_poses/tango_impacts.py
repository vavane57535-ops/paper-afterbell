"""Tango REÇOIT un coup. Il regarde à droite : le coup vient de la DROITE, il part vers la GAUCHE."""
from atelier import *


# ------------------------------------------------------------------ morceaux communs
def tete_profil():
    """Tête de tangoc 8_21 (projeté), sans le corps : 22 x 21, visage à redessiner."""
    e = src('tangoc', '8_21')
    return poly(e, [(0, 9), (4, 4), (12, 0), (19, 0), (21, 5), (22, 9), (20, 14), (13, 14), (11, 20), (6, 20), (3, 18), (3, 10), (0, 11)])


BOUCHE_CRI = """
   GGG
gG##GGG#gdd
gGGG#G#g##
goOO##GG###
oYYYOOOOYo
oY#####OYo
oY#RRRR#o
oO#RrrR#o
 oO###Oo
  oooo
"""


def botte_semelle():
    """Botte de tangoc 8_21, la semelle vers l'adversaire : 9 x 14."""
    return serre(poly(src('tangoc', '8_21'), [(26, 14), (33, 14), (33, 27), (25, 27), (24, 21), (27, 18)]))


def loin(g):
    """Assombrit un membre éloigné (comme la planche : gant gris, vert foncé)."""
    o = g.copy()
    for a, b in (('w', 'q'), ('W', 'w'), ('G', 'g'), ('V', 'v')):
        o[g == a] = b
    return o


def main_ouverte():
    """Main avant de tangoc 8_19, doigts écartés vers la droite : 9 x 10."""
    e = src('tangoc', '8_19')
    return serre(poly(e, [(22, 14), (26, 10), (30, 10), (30, 16), (27, 19), (21, 19), (21, 15)]))


@pose('tangon', 'ventre1', "coup dans le ventre : plié en deux autour du poing, bouche grande ouverte, bras et jambes projetés vers l'avant",
      refs=('8_21', 'tango:5_14', 'tango:10_6'), touche=(11, 23))
def _():
    c = Toile(50, 46)
    # jambe et bras éloignés
    c.met(loin(botte_semelle()), 27, 20)
    c.dessine(12, 23, """
        dddddd
   ddddgggggggd##
ddggggggggdddcccc
dggggggddd  dcccc
dddddd       ###
""")
    c.met(loin(main_ouverte()), 27, 8)
    c.dessine(18, 13, """
         ##c#
       ##cCc#
    ###cccc##
    cCcc###
""")
    # dos rond, blouson ouvert sur le ventre creusé, bassin loin derrière
    c.dessine(3, 15, """
         ########
      ##cCcc##rf#
    ##cCCc####OY#
   #cCCc#####OY#
  #cCCc####OYg#
 #cCCc###OYg#
 #cCc###OOg#
#cCc###oOg#
#cCc##oOg#
#ccc#oOgd
#cc##dggdd
####gGGGgd
 #dgGGGGGgd
  #dgGGGGGGgdd
   ##dggGGGGGGgd
     ##dddggGGGGgd
         dddggGGgd
            ddggg
""")
    # jambe avant
    c.met(botte_semelle(), 20, 25)
    c.met(tete_profil(), 4, 0)
    c.dessine(16, 7, BOUCHE_CRI)
    # bras avant
    c.met(main_ouverte(), 24, 15)
    c.dessine(9, 17, """
    ########
  ##cCCCCccc####
 #cCCccccCCCCCc##
 #cc####ccccccc##
  ##   ########
""")
    # doigts : séparer les deux mains
    c.dessine(24, 15, """
     #ww#
 ####
     #
      ##..
       #..
        #.
""")
    return c


def tete_baissee():
    """Tête de tango 5_13 (baissée, piquants dressés) : 23 x 19 ; le visage se redessine à partir de la ligne 15."""
    e = src('tango', '5_13')
    return serre(sans(poly(e, [(5, 7), (11, 0), (15, 0), (24, 8), (27, 10), (27, 15), (24, 17), (23, 19), (13, 19), (13, 16), (9, 16), (5, 19)]), (13, 17, 23, 19)))


DENTS_BAISSE = """
gG##GGGG#d
gGGG##G#g#
ooOO##GO##
oOYYYOOYO#
oYqWWqWWqo
oOO#####Oo
 ooOOOOOo
   oooo
"""


@pose('tangon', 'ventre2', "la suite : replié en V autour du poing, il décolle, dents serrées, bras et jambes tendus vers l'avant",
      refs=('8_21', 'tango:5_13', '8_8'), touche=(11, 25))
def _():
    c = Toile(50, 46)
    c.met(loin(botte_semelle()), 32, 19)
    c.dessine(12, 25, """
              dddddd
        dddddggggggg##
   ddddggggggggddddccc
 dddggggggddddd  ##cc#
 dgggdddd
""")
    c.met(loin(main_ouverte()), 30, 12)
    c.dessine(22, 17, """
      ##c##
   ###cCc##
  #ccccc##
  #cc####
""")
    c.dessine(1, 17, """
          ########
        ##cCcc####
      ##cCCc####
    ##cCCc####rf
   #cCCc####OYY#
  #cCCc####OYg#
 #cCCc####OYg#
 #cCc####OYg#
#cCCc###OOg#
#cCc###oOg#
#ccc##ooOgd
#cc###dggggd
##c##dgGGGGggddd
 ###dgGGGGGGGGGggddd
  #ddgGGGGGGGGGGGGGgggd
   ##dddggggGGGGGGGGGggd
      ###dddddddggggggddd
               ddddddd
""")
    c.met(botte_semelle(), 25, 25)
    c.met(tete_baissee(), 6, 0)
    c.dessine(15, 15, DENTS_BAISSE)
    c.met(main_ouverte(), 26, 19)
    c.dessine(9, 22, """
      #   ##
   ###cCCCccc######
 ##cCCccccCCCCCCCcc##
 #cc####cccccccccc#
  ##   ###########
""")
    return c


def tete_en_arriere():
    """Tête de tango 10_6 (rejetée en arrière, lunettes de travers), main enlevée, visage redessiné : dents serrées, œil fermé.
    21 x 23, menton en (17, 12)."""
    e = src('tango', '10_6')
    c = Toile(24, 24)
    c.met(poly(e, [(0, 23), (0, 8), (5, 0), (16, 0), (17, 5), (17, 12), (12, 12), (9, 14), (6, 17), (4, 22)]), 0, 0)
    c.dessine(10, 1, """
         ....
      ........
      ........
       d##..
  gGGgdd###..
m#GGGdoYO##..
G##GgOYYYo...
GG#GOYYYYo...
gG#GOYYYYo...
 gGOY#WWWWo..
 OYYY#WqWo...
 OYYYO##o....
  ooOOoo.....
""")
    c.dessine(0, 14, """
   dgGgd#
  dggdg#
  dgd..
  dd...........
  .d...........
""")
    return sans(c.g, (0, 19, 23, 23), (8, 14, 23, 23))


@pose('tangon', 'tete_arriere1', "uppercut sous le menton : tête projetée en arrière, torse cambré, les pieds quittent le sol",
      refs=('tango:10_6', 'tango:5_10', '5_2'), touche=(17, 12))
def _():
    c = Toile(50, 52)
    b = src('tango', '5_10')
    # jambes de 5_10, pendantes
    c.met(poly(b, [(6, 38), (6, 27), (12, 23), (18, 23), (25, 30), (25, 38)]), 3, 1)
    # bras éloigné
    c.met(loin(poly(b, [(20, 17), (28, 17), (28, 24), (20, 24)])), 1, -3)
    c.dessine(10, 13, """
 ##cCc###
#cCCc#rfO#
#cCc###OY###
 #cCc###OY#c
 #cCcc###OYg#
  #cCCc##OYg#
   #cCc##OYg#
   ##cc##Ogd
   ####gGGd
   dgGGGGgd
   dGGGddgg
   dGGd  dgg
""")
    c.met(poly(b, [(0, 17), (11, 17), (11, 22), (8, 25), (0, 25)]), 0, -2)
    c.met(sans(tete_en_arriere(), (0, 16, 8, 23)), 2, 0)
    c.dessine(4, 16, """
 dgd
""")
    return c


def main_pendante():
    """Main de tangoc 8_16, doigts vers le bas : 10 x 8."""
    e = src('tangoc', '8_16')
    return serre(poly(e, [(33, 20), (35, 18), (39, 18), (41, 20), (42, 21), (40, 24), (36, 25), (33, 22)]))


def botte_pendante():
    """Botte droite de tango 5_10, la pointe vers le bas : 9 x 10."""
    return serre(poly(src('tango', '5_10'), [(17, 28), (21, 28), (25, 33), (25, 37), (21, 37), (16, 30)]))


@pose('tangon', 'tete_arriere2', "la suite de l'uppercut : en l'air, corps en arc, ventre vers le ciel, tête renversée, bras et jambes qui pendent",
      refs=('8_14', 'tango:10_6', 'tango:5_10'), touche=(17, 12))
def _():
    c = Toile(56, 50)
    # bras éloigné, lancé en l'air
    c.met(loin(main_ouverte()), 25, 0)
    c.dessine(19, 6, """
      #ccc#
     #cCc#
    #cCc#
   #cCc#
  #ccc#
 #ccc#
""")
    # jambe éloignée
    c.met(loin(botte_pendante()), 29, 26)
    c.dessine(26, 18, """
dggggd
ddggggd
 ddgggd
  ddggd
   dggd
   dggd
    dgd
    dgd
""")
    # torse cambré, le ventre en haut
    c.dessine(15, 12, """
      #######
    ##OYYYYO###
  ##OYYO####OgGGd
 #fO######cc#gGGGGd
#rf#cCCCCCCc#dgGGGGGd
##ccCCCCCCcc##dggGGGGGd
#ccCcc##ccccc#dddggGGGGd
#cccc# ##cccc#   ddgGGGGd
#cc##   #####     ddgGGGd
                    dgGGd
                     dgGd
                     dgGd
                     dgGd
                      dGd
""")
    c.met(botte_pendante(), 36, 25)
    # bras avant, qui pend sous la tête
    c.dessine(10, 18, """
      #cC#
     #cCc#
    #cCCc#
    #cCc#
   #cCCc#
   #cCc#
  #cccc#
  #####
""")
    c.met(main_pendante(), 7, 25)
    c.met(tete_en_arriere(), 0, 4)
    return c


def tete_frappee():
    """Tête de tango 10_7 (de face, piquants qui traînent à droite, lunettes de travers) ; visage redessiné, tourné vers la
    gauche par le poing : yeux serrés, bouche tordue. 28 x 22, joue frappée en (17, 16)."""
    e = src('tango', '10_7')
    c = Toile(30, 24)
    c.met(poly(e, [(5, 9), (18, 0), (25, 0), (22, 5), (27, 8), (26, 13), (19, 15), (8, 15), (6, 12)]), 0, 0)
    c.dessine(4, 11, """
   mRRRmdmmmmGgGmmd
   dmmmgGGGgGGgGGGgdd
   gG##GGGG##gGGGGgdd.....
  dgGGG#GG#GGGgGgd#......
 ##oG##GG##GGGOgg#...
 oOOOYYYOGGGOYYO#....
oOY####YYOOOYYYo#
oY#WqWW#OYYYYYo#.
oO#RRRR#oYYYOo#..
 oO####oOOOo##...
  oooooo####.....
""")
    return c.g


@pose('tangon', 'joue1', "poing dans la joue : la tête part vers la gauche, lunettes de travers, bouche tordue, bras lâchés",
      refs=('tango:10_7', '8_19'), touche=(18, 16))
def _():
    c = Toile(48, 48)
    b = src('tangoc', '8_19')
    c.met(rect(b, 0, 21, 30, 33), 4, 6)
    c.met(loin(poly(b, [(17, 14), (22, 13), (26, 10), (30, 10), (30, 19), (21, 19), (17, 16)])), 3, 5)
    c.dessine(18, 18, """
 #####
 #cccc
##CCCc
 #####
""")
    c.dessine(8, 19, """
 #########
#cCCc##rf###
#cCCcc##fO##
 #ccCcc##OY#
 #ccCCcc##OY#
  ##ccCc##OY#
   ##cCcc#OYg#
    ##ccc##OgG#
      ####gGGgg
""")
    c.met(poly(b, [(0, 14), (10, 13), (10, 18), (7, 20), (0, 20)]), 0, 6)
    c.met(tete_frappee(), 1, 0)
    return c


def botte_plate():
    """Botte avant de tangoc 8_19, à plat, avec sa chaussette : 13 x 8."""
    return serre(rect(src('tangoc', '8_19'), 17, 25, 30, 32))


@pose('tangon', 'joue2', "la suite : le buste est parti vers la gauche, déséquilibré, un pied en l'air, les bras battent l'air",
      refs=('tango:10_7', '8_19', '8_21'), touche=(18, 17))
def _():
    c = Toile(56, 50)
    # bras éloigné, puis jambe levée
    c.met(loin(main_ouverte()), 29, 9)
    c.dessine(20, 15, """
        ###
     ###cCc#
  ###cCCCc##
  #cCCCc###
  #cc###
""")
    c.met(loin(botte_semelle()), 38, 18)
    c.dessine(26, 24, """
       ddggd##
   dddgggggdcc
 dggggggggddcc
 dggggddd###
 dddd
""")
    # jambe d'appui
    c.met(botte_plate(), 20, 35)
    c.dessine(23, 27, """
dgGGGgd
dGGGgd
dGGgd
dGGgd
dgGgd
 dGgd
 dgGd
  dGd
""")
    c.dessine(10, 19, """
 ##########
#cCCcc##rf###
#ccCCCcc#fOO##
 ##cCCCCc##OYY###
   ##cCCCcc##OYYO#
     ##cCCcc###OYOg#
       ##cccc###OgGGd
         #######gGGGGd
              ##dgGGGGd
               #ddgGGgd
""")
    # bras avant, lâché vers le bas
    c.dessine(6, 21, """
     ###
    #cCc#
   #cCCc#
   #cCc#
  #cCc#
  #ccc#
  #####
""")
    c.met(main_pendante(), 3, 27)
    c.met(tete_frappee(), 0, 1)
    return c
