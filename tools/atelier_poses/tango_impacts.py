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
gGGG##G#g##
go##OOOG###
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
ddggggggggddddccc
dgggdddddd  dcccc
dddd         ###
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
#cc##dggd
####gGGGgd
 #dgGGGGGgd
  ##dgGGGGGgdd
    ##dggGGGGGgd
      ##ddgGGGGgd
         ddggGGgd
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
    """Tête de tango 5_13 (baissée, piquants dressés) : 23 x 16, la corne raccourcie de 3 px ; le visage se redessine à partir
    de la ligne 12."""
    e = src('tango', '5_13')
    c = Toile(33, 19)
    c.met(sans(poly(e, [(5, 7), (11, 0), (15, 0), (24, 8), (27, 10), (27, 15), (24, 17), (23, 19), (13, 19), (13, 16), (9, 16), (5, 19)]),
               (0, 0, 32, 5), (13, 17, 23, 18), (5, 16, 12, 18)), 0, 0)
    c.dessine(12, 3, """
###g
 #GGGg
  #GGGGg
""")
    return serre(c.g)


DENTS_BAISSE = """
gG##GGG##d
gGGG##G#G#
oo##OOOG##
oOYYYOOYO#
oYO####OYo
oY#WWqWW#o
oO######oo
 ooOOOOo
"""


@pose('tangon', 'ventre2', "la suite : replié en V autour du poing, il décolle, dents serrées, bras et jambes tendus vers l'avant",
      refs=('8_21', 'tango:5_13', '8_8'), touche=(11, 22))
def _():
    c = Toile(50, 46)
    c.met(loin(botte_semelle()), 28, 19)
    c.dessine(12, 25, """
            ddddd
     ddddddgggggd##
 ddddggggggggddddccc
 dggggggdddd   #cc##
 dgggddd
 dddd
""")
    c.met(loin(main_ouverte()), 27, 12)
    c.dessine(21, 17, """
     ##c#
   ##cCc#
 ##cccc##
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
#ccc##dgggd
 #cc##dgGGGGgd
  ####dgGGGGGGgdd
     ##ddgGGGGGGGGgdd
        ##ddggGGGGGGGggd
            ddddggGGGGGgd
                 dddddddd
""")
    c.met(botte_semelle(), 21, 25)
    c.met(tete_baissee(), 6, 3)
    # nuque : les mèches retombent sur l'épaule, sans trou
    c.dessine(6, 15, """
ddgggggG
 ##ddd#d
  ##cC###
 ##cCCcc#
""")
    c.dessine(15, 15, DENTS_BAISSE)
    c.met(main_ouverte(), 23, 19)
    # bras avant : l'épaule, la manche passe devant le ventre, l'avant-bras
    c.dessine(7, 20, """
 cCCCc##
 cCCCCc##
#cccCCCc#
 ##ccCCCCc#######
   ##cCCCccCCCCCCc#
     ##ccccccccccc#
       ##########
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
       d#...
  gGGgdd##...
mG##GdoYO##..
GGG##OYYYo...
GG##OYYYYo...
gGGGOYYYYo...
 gGOYYYYYYo..
 OYYY#####o..
 OYY#WqWWqo..
 oOOO####o...
  oooOOoo....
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
      refs=('tango:10_6', 'tango:5_10', '5_2'), touche=(18, 13))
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


@pose('tangon', 'tete_arriere2', "la suite de l'uppercut : soulevé, le corps en arc part en arrière, tête renversée, bras et jambes qui traînent",
      refs=('tango:10_6', 'tango:5_10', 'tango:5_14'), touche=(17, 16))
def _():
    c = Toile(56, 52)
    b = src('tango', '5_10')
    # bras éloigné : part de derrière l'épaule, lancé en l'air
    c.met(loin(main_ouverte()), 26, 1)
    c.dessine(17, 7, """
         #ccc#
        #cCc#
       #cCc#
      #cCc#
     #cCc#
    #cCc#
   #cCc#
  #cCc#
 #cCc#
#ccc#
""")
    # jambe éloignée, qui pend
    c.met(loin(poly(b, [(6, 38), (6, 28), (9, 28), (15, 29), (15, 38)])), 14, 3)
    c.dessine(21, 25, """
 dgggd
 dgggd
  dggd
  dggd
  dggd
 dggd
 dggd
 dggd
""")
    # jambe avant, genou plié
    c.met(botte_pendante(), 31, 32)
    # torse cambré : épaule à gauche, poitrail vers le ciel, bassin, cuisse
    c.dessine(7, 16, """
  #########
 #cCCc#rfO##
#cCCCCc##OYY#
#cCCCCc###OYYY#
 #cCCCCc###OYYY#
 ##cCCCCc###OYYg#
  ##cCCCc####OYgGd
    ##cCCc###OgGGGgd
      ##ccc##gGGGGGGgd
        ####dgGGGGGGGGgd
            dddgGGGGGGGgd
              ddddggGGGGgd
                  dddgGGGd
                     dgGGd
                      dgGGd
                      dgGgd
                      dgGgd
                       dGgd
                       dgd#
""")
    # bras avant, qui pend
    c.dessine(2, 19, """
     #cCC
    #cCCc
    #cCc#
   #cCc#
   #cCc#
  #cCc#
  #cCc#
 #ccc#
 #####
""")
    c.met(main_pendante(), 0, 27)
    c.met(tete_en_arriere(), 0, 3)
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


@pose('tangon', 'joue2', "la suite : le buste est parti vers la gauche, déséquilibré, un pied qui décolle, les bras battent l'air",
      refs=('tango:10_7', '8_19', 'tango:7_1'), touche=(16, 17))
def _():
    c = Toile(56, 50)
    # bras éloigné, depuis l'épaule cachée par le museau
    c.met(loin(main_ouverte()), 29, 9)
    c.dessine(16, 15, """
            ###
         ###cCc#
      ###cCCCc##
  ##cCCCCCc###
 #ccccc####
 ######
""")
    # jambe levée, qui perd l'appui (jambe et botte de tango 7_1)
    j = src('tango', '7_1')
    c.met(rect(j, 22, 21, 34, 29), 10, 4)
    c.dessine(25, 23, """
 dddd
 ggggddd
 GGGGgggd
 dgGGGGgg
   dddgGgd
      ddd
""")
    # jambe d'appui
    c.met(botte_plate(), 23, 35)
    c.dessine(23, 27, """
dgGGGgd
 dgGGgd
  dgGGgd
   dgGGd
   dgGgd
  dgGgd
  dgGgd
  dgGd
""")
    c.dessine(10, 19, """
 ##########
#cCCcc##rf###
#ccCCCcc#fOO##
 ##cCCCCc##OYY###
   ##cCCCcc##OYYO#
     ##cCCcc###OYOg#
       ##cccc###OgGGd
         #######gGGGGgd
              ##dgGGGGgd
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


@pose('tangon', 'nuque1', "coup reçu d'en haut sur le crâne : tête enfoncée dans les épaules, genoux qui plient, yeux serrés, dents serrées",
      refs=('tango:10_2', 'tango:5_8'), touche=(14, 2))
def _():
    e = src('tango', '10_2')
    c = Toile(40, 40)
    # corps accroupi de 10_2 (bras, blouson, jambes), tête descendue dans les épaules
    c.met(sans(rect(e, 9, 20, 26, 29), (19, 20, 26, 20)), 4, 6)           # jambes
    c.met(poly(e, [(0, 18), (4, 13), (9, 13), (9, 18), (6, 24), (0, 24)]), 3, 3)
    c.met(rect(e, 19, 13, 24, 20), 6, 3)
    c.dessine(13, 17, """
##cC######cC#
#cCCc###OYcC#
#cCCcc##OYcC#
##cCcc##OYcc#
#ccCccc#OYcc#
 #ccCcc#OYc#.
 ##cccc#Og##.
  ###gGGg##
  dgGgddgGgd
  dGgd  dgGd
  #gd#   #gd
""")
    c.met(poly(e, [(1, 11), (1, 7), (4, 1), (13, 0), (18, 3), (22, 5), (22, 12), (20, 14), (11, 14), (9, 13), (4, 13), (3, 14)]), 4, 3)
    c.dessine(14, 15, """
mmGGGmmmggmm
GG##GGGG##d
 GGG##G##Gd
 d##OOOO##o
 oOYYYYYYYo#
 oOO####OOo
  o#WWqWW#o
  oO#####oo
   oooooo#
""")
    return c


DENTS_PROFIL = """
   GGG
gG##GGG#gdd
gGGG##G#g##
go##OOOG###
oYYYYOOOYo
oYO####OYo
oY#WWqWW#o
oO######oo
 ooOOOOo
"""


POING_GARDE = """
  ##qq#
 #wWWWw#
#WwWWWWq
#wWqWqWw#
#WqqwqWw#
 #Ww####
"""                                                  # poing levé de tango 6_1


@pose('tangon', 'garde1', "bloque : avant-bras croisés devant le visage, repoussé, dents serrées, il s'enfonce sur ses jambes",
      refs=('tango:6_0', 'tango:6_1', 'tango:5_9'), touche=(27, 13))
def _():
    c = Toile(50, 50)
    # jambes écartées de 6_5
    e = src('tango', '6_5')
    c.met(rect(e, 0, 22, 24, 32), 6, 3)
    # torse penché en arrière
    c.dessine(8, 17, """
  #########
 #cCCCc##rf#
 #cCCCCc##fOY#
 ##cCCccc##OYY#
  ##cCc####OYYg#
    #cc####OYYg#
     #####GGGgd#
      ###GGGGGgd
""")
    c.met(tete_profil(), 0, 3)
    c.dessine(12, 10, DENTS_PROFIL)
    # avant-bras éloigné : coude en bas à droite, poing gris devant le front
    c.met(loin(txt(POING_GARDE)), 15, 5)
    c.dessine(17, 11, """
 #ccc#
  #ccc#
   #ccc#
    #ccc#
     #ccc#
      #ccc#
       #ccc#
        #ccc#
    #####ccc#
    #cccccc#
    ########
""")
    # bras avant, par-dessus : épaule, coude en bas à gauche, avant-bras vers le haut à droite, poing blanc
    c.dessine(11, 11, """
              #cCc#
             #cCCc#
            #cCCc#
           #cCCc#
          #cCCc#
         #cCCc#
        #cCCc#
       #cCCc#
 ####c#cCCc#
#cCCccCCCc#
#ccCCCCCc#
 #ccccc##
  #####
""")
    c.met(txt(POING_GARDE), 23, 5)
    return c


@pose('tangon', 'projete1', "vole en arrière, le dos en avant vers la gauche, bras et jambes qui traînent vers la droite, grimace",
      refs=('8_21', 'tango:10_6', '5_4'), touche=(20, 22))
def _():
    c = Toile(56, 46)
    # membres éloignés
    c.met(loin(botte_semelle()), 33, 15)
    c.dessine(20, 22, """
          dddddd##
     dddddggggdccc
 ddddggggggggdcccc
 dggggggggddd####
 dgggdddddd
 dddd
""")
    c.met(loin(main_ouverte()), 29, 3)
    c.dessine(18, 9, """
          ##c#
         #cCc#
        #cCCc#
       #cCCc#
      #cCCc#
     #cCCc#
    #cCCc#
   #cCCc#
   #ccc#
""")
    # torse, le dos rond vers la gauche
    c.dessine(8, 17, """
    ########
  ##cCCc##rf#
 #cCCCc###fO##
 #cCCc#####OY#
#cCCc#####OYY#
#cCCc#####OYY#
#cCCcc####OYY#
 #cCCc####OYg#
 #ccCcc###OYg#
  #ccCc##OYgd
   ##cc##OgGd
    ####dgGGgd
       dgGGGGgd
        dgGGGGGgdd
         ddgGGGGGGgdd
           ddggGGGGGGgd
             dddggGGGggd
                ddddddd
""")
    c.met(botte_semelle(), 27, 24)
    c.met(tete_profil(), 0, 2)
    c.dessine(12, 9, DENTS_PROFIL)
    # bras avant
    c.met(main_ouverte(), 28, 13)
    c.dessine(11, 18, """
              ####
         #####cCCc#
    ######cCCCCccc#
  ##cCCCCCCCccc###
 #cCCccccccc###
 #ccccc#####
  #####
""")
    return c


@pose('tangon', 'projete2', "vole en arrière, renversé : la tête et le dos partent vers la gauche, semelles et mains traînent vers la droite",
      refs=('tango:10_6', '8_21', '8_14'), touche=(21, 24))
def _():
    c = Toile(56, 46)
    # bras éloigné, depuis l'épaule cachée par le museau
    c.met(loin(main_ouverte()), 26, 1)
    c.dessine(16, 8, """
         #cC#
        #cCc#
       #cCCc#
       #cCc#
      #cCCc#
      #cCc#
     #cCCc#
     #cCc#
    #cCCc##
   #cCCc#
  #cCc##
""")
    # torse renversé, ventre vers le haut ; jambe éloignée puis jambe avant
    c.dessine(8, 18, """
   #########
 ##cCCc##rfO#
 #cCCCc####OY##
 #cCCc#####OOYY#
 #cCCCc#####OYYg#
  #cCCcc#####OYgd    ddd
  ##cCCcc####OgGGddddgggd
   ##cCccc###gGGGdgggggdd
     ##cccc#dGGGGGdgggdd
       ####dgGGGGGGdddd
          ddgGGGGGGGGgddd
            ddggGGGGGGGGgd
               dddggGGGGgd
                  dddddddd
""")
    # les deux semelles de 10_6
    c.met(poly(src('tango', '10_6'), [(22, 15), (29, 13), (32, 14), (32, 20), (28, 26), (20, 27), (18, 24), (18, 18)]), 12, 7)
    c.met(tete_en_arriere(), 0, 5)
    # bras avant, en travers
    c.met(main_ouverte(), 28, 12)
    c.dessine(10, 18, """
             ######
           ####cCc#
         ####cCCCCc#
   ######cCCCCCccc#
 ##cCCCCCCCcccc###
#cCCCcccccc####
#cccccc####
 ######
""")
    return c


CRI_ARRIERE = """
gGGGOYYYYo
 gGOYY####o
 OYYY#RRR#o
 OYYY#RRR#o
 OYYY#RrR#o
 oOOYO###o
  oooOOoo
"""


@pose('tangon', 'incruste1', "le dos s'encastre dans le mur (à gauche, non dessiné) : tête cognée en arrière, il hurle, bras écartés, jambes en avant",
      refs=('tango:10_6', '5_3', '8_21'), touche=(18, 24))
def _():
    c = Toile(50, 50)
    # bras et jambe éloignés
    c.met(loin(main_ouverte()), 27, 5)
    c.dessine(18, 12, """
        #cC#
       #cCc#
      #cCCc#
     #cCCc#
    #cCCc#
   #cCCc#
  #cCCc#
  #ccc#
""")
    c.met(loin(botte_semelle()), 30, 22)
    c.dessine(18, 27, """
         ddddd##
    dddddgggggdcc
 dddggggggggggdcc
 dgggggggdddd###
 dgggdddd
""")
    # torse, le dos à plat contre le mur
    c.dessine(6, 18, """
   ##########
 ##cCCccc##rf#
 #cCCCc###fO##
#cCCCc####OY#
#cCCc#####OYY#
#cCCc#####OYY#
#cCCc#####OYY#
#cCCcc####OYY#
#cCCCc####OYg#
#ccCCc###OYgd
 #ccCc##OYggd
 ##cc###gGGGgd
  ####dgGGGGgdd
      dgGGGGGGggdd
       ddggGGGGGGGgdd
         dddggGGGGGGgd
            dddgggGGgd
                ddddd
""")
    c.met(botte_semelle(), 25, 28)
    c.met(sans(tete_en_arriere(), (0, 11, 3, 23)), 4, 5)
    c.dessine(14, 14, CRI_ARRIERE)
    # bras avant, plaqué vers le haut
    c.dessine(0, 13, """
 #cCc#
 #cCc#
  #cCc#
  #cCc#
   #cCc#
   #cCCc#
    #cCCc#
     #cCCc#
      #cCc##
      #cCCc#
""")
    c.met(quart(main_ouverte()), 0, 4)
    return c


VISAGE_SONNE = """
mmGGGmmmggmm
GGGGGGGGGgd
 g####GGG##
 gGGG##G#Od
 doOOOOYYYo
 oOYYYYYYOo#
 #oOY###YOo#
  #oO#R#Oo#
   #ooooo#
"""


@pose('tangon', 'incruste2', "la suite : assommé contre le mur (à gauche), la tête pend sur la poitrine, bras et jambes mous",
      refs=('tango:10_2', '8_16', 'tango:5_10'), touche=(13, 20))
def _():
    c = Toile(50, 54)
    e = src('tango', '10_2')
    # jambe éloignée, genou plié, pied qui pend
    c.met(loin(botte_pendante()), 26, 31)
    c.dessine(17, 25, """
    dddddddd
 dddggggggggd
 dgggggggggggd
 dggggdddddggd
          dggd
          dggd
           dgd
""")
    # torse, le dos à plat contre le mur
    c.dessine(6, 17, """
   ##########
 ##ccCCccc#rf#
 #cc#######fO##
#cCc##cc###OY#
#cCc#ccC###OY#
#cCc#ccC###OY#
#ccc##cc###OY#
#ccc##cc##OYg#
 #cc##c##OYgd
 ##cc###gGGgd
  ####dgGGGGGgdd
     dgGGGGGGGGggd
      ddggGGGGGGGGgd
        dddggggGGGGgd
            ddddgGGGd
                dgGGd
                 dGGd
                 dGgd
""")
    c.met(botte_pendante(), 21, 35)
    # bras éloigné, mou, qui pend devant les cuisses
    c.met(loin(main_pendante()), 13, 31)
    c.dessine(15, 23, """
#ccc#
#ccc#
#ccc#
#ccc#
 #ccc#
 #ccc#
 #ccc#
 #ccc#
""")
    c.met(poly(e, [(1, 11), (1, 7), (4, 1), (13, 0), (18, 3), (22, 5), (22, 12), (20, 14), (11, 14), (9, 13), (4, 13), (3, 14)]), 6, 4)
    c.dessine(16, 16, VISAGE_SONNE)
    # bras avant, qui pend le long du corps
    c.dessine(6, 18, """
   #cCCc#
  #cCCCc#
  #cCCc#
  #cCCc#
  #cCc#
 #cCCc#
 #cCc#
 #cCc#
 #cCc#
 #ccc#
""")
    c.met(main_pendante(), 3, 27)
    return c