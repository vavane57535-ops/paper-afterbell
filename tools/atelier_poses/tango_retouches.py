"""Tango, poses ajoutées après relecture : une autre éjection, le recul en titubant, les coups portés à califourchon
pendant la chute, et la prise au col avec l'autre poing armé. Tango regarde à droite : l'adversaire est à droite."""
from atelier import *


# ------------------------------------------------------------------ morceaux
def loin(g):
    """Assombrit un membre éloigné (comme la planche : gant gris, vert foncé)."""
    o = g.copy()
    for a, b in (('w', 'q'), ('W', 'w'), ('G', 'g'), ('V', 'v'), ('C', 'c')):
        o[g == a] = b
    return o


def main_ouverte():
    """Main avant de tangoc 8_19, doigts écartés vers la droite : 9 x 10."""
    return serre(poly(src('tangoc', '8_19'), [(22, 14), (26, 10), (30, 10), (30, 16), (27, 19), (21, 19), (21, 15)]))


def main_pendante():
    """Main de tangoc 8_16, doigts vers le bas : 10 x 8."""
    return serre(poly(src('tangoc', '8_16'), [(33, 20), (35, 18), (39, 18), (41, 20), (42, 21), (40, 24), (36, 25), (33, 22)]))


def tete_profil():
    """Tête de tangoc 8_21 (projeté), sans le corps : 22 x 21, visage à redessiner."""
    return poly(src('tangoc', '8_21'),
                [(0, 9), (4, 4), (12, 0), (19, 0), (21, 5), (22, 9), (20, 14), (13, 14), (11, 20), (6, 20), (3, 18), (3, 10), (0, 11)])


def tete_en_arriere():
    """Tête de tango 10_6 rejetée en arrière, main enlevée, œil fermé, bouche grande ouverte : 21 x 19."""
    c = Toile(24, 24)
    c.met(poly(src('tango', '10_6'), [(0, 23), (0, 8), (5, 0), (16, 0), (17, 5), (17, 12), (12, 12), (9, 14), (6, 17), (4, 22)]), 0, 0)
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
 gGOYY####o..
 OYYY#RRR#o..
 OYYY#RRR#o..
 OYYY#RrR#o..
 oOOYO###o...
  oooOOoo....
""")
    c.dessine(0, 14, """
   dgGgd#
  dggdg#
  dgd..
  dd...........
  .d...........
""")
    return sans(c.g, (0, 19, 23, 23), (8, 16, 23, 23))


# ------------------------------------------------------------------ 1. éjecté, bras en croix
@pose('tangon', 'projete3', "éjecté à l'horizontale vers la gauche : buste vrillé vers nous, bras en croix, jambes qui traînent l'une au-dessus de l'autre, il hurle",
      refs=('tango:10_6', 'tango:5_10', 'tango:5_14'), touche=(25, 20))
def _():
    c = Toile(58, 46)
    b = quart(serre(rect(src('tango', '5_10'), 0, 16, 28, 38)))          # corps de 5_10 couché : ses deux bottes
    # jambe éloignée, au-dessus
    c.met(loin(rect(b, 11, 4, 22, 11)), 31, 5)
    c.dessine(29, 12, """
               dd
           dddgggd
       ddddggggggd
   ddddgggggggddd
 ddggggggggddd
 ggggggddddd
 ggggdd
""")
    # jambe avant, en dessous : le genou plie un peu, le pied traîne
    c.met(rect(b, 12, 16, 22, 22), 32, 9)
    c.dessine(28, 19, """
 gGgd
 GGGGgdd
gGGGGGGgdd
 gGGGGGGGGgdddd
 ddgGGGGGGGGGGgdd
   ddgGGGGGGGGGGgdd
     ddddgggGGGGGgg
         ddddgggggd
             ddddd
""")
    # bras éloigné, vers le haut, freiné par l'air
    c.met(loin(quart(main_ouverte())), 25, 1)
    c.dessine(20, 9, """
        #ccc#
       #ccc#
       #ccc#
      #ccc#
     #ccc#
    #cccc#
   #ccccc#
""")
    # buste de face
    c.dessine(18, 15, """
   ########
 ##cCCCCCc##
 #rcCCCCCCcc#
 ##fcCCCCcccc#g
 #O###cccc####Og
 #YO#######OOYgG
 #YYYOOOYYYYYYgG
 #OOOYYYYYYYYYgG
 ###OOOOOOOYYOgg
 ##f####ccc##OOg
 #rfcCCCCCCcc#
 ##cCCCCCCCc#
  ##cCCCCCc#
    ######
""")
    # bras avant : coude plié, l'avant-bras et la main traînent derrière lui
    c.dessine(20, 26, """
 #cCCCCc#
 #cCCCCc#
 #cCCCc#
 #cCCCc#
 #cCCCCc##
 #ccCCCCCc##
  #ccCCCCCCc##
   ##ccCCCCCc#
     ##ccccc#
       #####
""")
    c.met(main_ouverte(), 31, 30)
    c.met(sans(tete_en_arriere(), (7, 14, 10, 18)), 0, 6)
    return c


# ------------------------------------------------------------------ 2. il titube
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


@pose('tangon', 'titube1', "recule en titubant : buste parti en arrière, un pied décollé, une main sur la mâchoire, l'autre bras battant l'air",
      refs=('tango:7_1', '8_21', '5_2'), touche=(25, 12))
def _():
    c = Toile(54, 48)
    j = src('tango', '7_1')
    c.met(rect(j, 9, 24, 18, 33), 14, 9)                                  # pied d'appui
    c.met(rect(j, 22, 21, 34, 29), 14, 9)                                 # pied levé
    c.dessine(14, 19, """
      ########
     #cCCCc##rf#
     #cCCCCc##fO#
     #ccCCCCc##OY#
      #ccCCCCc##OY#
       ##cCCCcc##OY#
         #cCCCcc#OYg#
          ##cCCcc#OYg#
            ##cccc#OGgdd
              ####gGGGGggdd
                 dgGGGgGGGGgd
                 dgGGd dddgGGd
                 dgGd     ddgd
                 dGGd        dd
                 dGgd
""")
    # bras avant, jeté vers l'arrière
    h = src('tangoc', '5_2')
    c.met(rect(h, 0, 9, 9, 20), 2, 9)
    c.dessine(10, 22, """
  ########
 cccCCCCCCc#
 cccccCCCc#
 #########
""")
    c.met(tete_profil(), 8, 4)
    c.dessine(20, 11, DENTS_PROFIL)
    # bras éloigné : coude dehors, la main plaquée sur la mâchoire
    c.dessine(25, 12, """
    ####
  ##wWWWq#
 #WWWWWWWw#
  #qqWWWWw#
 #WWWWqWWw#
  ##qwWWw##
    #qwwq#cc#
   ####q##ccc#
   #cccc##ccc#
    #cccccccc#
     ##ccccc#
       #####
""")
    return c


@pose('tangon', 'titube2', "il se rattrape : jambes écartées, plié, tête basse, dents serrées, une main sur le genou, l'autre bras qui pend",
      refs=('tango:6_7', '10_14', 'tango:10_7'), touche=(18, 13))
def _():
    c = Toile(50, 46)
    j = src('tango', '6_7')
    c.met(rect(j, 0, 25, 29, 33), 11, 8)
    t = src('tangoc', '10_14')
    # bras éloigné, appuyé sur le genou
    c.dessine(25, 24, """
 #####
 #ccccc##
  ##ccccc#
    ##cccc#
      #ccc#
      #ccc#
""")
    c.dessine(12, 22, """
   ##########
  #cCCCc##rf##
 #cCCCCCc##fO#
 #ccCCCCcc##OY#
  #ccCCCCcc##OY#
   ##ccCCCcc##OY#
     #ccCCcc##OYg#
      ##ccCcc#OYgd
        ##ccc#OGGgd
          ###gGGGGgdd
           dgGGgddgGGgd
          dgGgd   ddgGgdd
""")
    c.met(rect(t, 0, 0, 27, 13), 5, 9)
    c.dessine(17, 17, """
 gGGGGGGGGG
 gG##GGG##d
 gGGG##G#Gd
 go##OOG##o
 oYYYYOOYYo
oYO####OYYo
oY#WWqW#Oo
oO#####Oo
 oooooo#
""")
    c.dessine(32, 29, """
 ####
#wwwq#
#wwwwq#
#wqwqw#
 #q##q#
""")
    # bras avant, qui pend
    c.dessine(9, 23, """
     #cCC
    #cCCCc
    #cCCc#
   #cCCc#
   #cCc#
   #cCc#
  #cCc#
  #cCc#
  #ccc#
""")
    c.met(main_pendante(), 7, 32)
    return c


# ------------------------------------------------------------------ 3. à califourchon sur l'adversaire, pendant la chute
def accroupi(c):
    """Jambes des deux poses : accroupi, genoux vers la droite, les pieds AU MÊME ENDROIT. Bas des semelles : y = 50."""
    b = serre(rect(src('tangoc', '8_7'), 10, 25, 21, 31))
    # jambe éloignée
    c.met(loin(b), 14, 41)
    c.dessine(12, 30, """
   dddddddddddd
  dggggggggggggd
  dgggggggggggggd
  ddddddddddggggd
           dgggd
          dgggd
         dgggd
        dggd
       dggd
      dggd
     dggd
""")
    c.met(b, 7, 44)
    c.dessine(6, 33, """
   dddddddddddd
  dgGGGGGGGGGGGgd
 dgGGGGGGGGGGGGGgd
 dggGGgggggggGGGgd
  ddddddddddgGGgd
          dgGGgd
          dgGGgd
         dgGGgd
        dgGGgd
       dgGGd
      dgGGd
      dGGd
""")


def bras_qui_tient(c):
    """Bras éloigné tendu vers le bas à droite, poing fermé sur l'adversaire ; même endroit sur les deux poses."""
    c.dessine(24, 25, """
 ###
#cccc##
 #ccccc##
  ##ccccc#
    ##cccc#
      #cccc#
       #ccc#
        #ccc#
        #ccc#
         #ccc#
         #ccc#
""")
    c.dessine(33, 36, """
  #####
 ##qqqq#
#qwwwwwq#
#wwwwwwwq#
#wwwwqwwqq#
#wq#ww#wwq#
#wq#wq#wq#
 #w#qq##q#
  ###  ##
""")


def tete_penchee(c, x, y):
    """Tête de tango 10_2, penchée vers le bas ; sourire carnassier."""
    e = src('tango', '10_2')
    c.met(sans(poly(e, [(1, 11), (1, 7), (4, 1), (13, 0), (18, 3), (22, 5), (22, 12), (20, 14), (11, 14), (9, 13), (4, 13), (3, 14)]),
               (19, 13, 26, 17)), x, y)
    c.dessine(x + 10, y + 13, """
  WWWWe#gGd
 gWWWWeoOOo##
 oYooooYYYYo#
oYO#######Oo
oY#WqWWqWW#o
 oO#WqWqW#o
  oO#####o
   ooooo#
""")


@pose('tangon', 'cogne_bas1', "accroupi sur l'adversaire : le poing armé très haut derrière la tête, l'autre main le tient sous lui, sourire carnassier",
      refs=('tango:10_2', '10_4', '8_7'), frappe=(34, 42))
def _():
    c = Toile(52, 54)
    accroupi(c)
    poing = serre(rect(src('tangoc', '7_2'), 28, 12, 38, 19))
    # bras éloigné, qui tient l'adversaire
    bras_qui_tient(c)
    c.dessine(7, 23, """
       ##########
      #cCCCc##rf#
     #cCCCCCc#fO#
     #cCCCCCc##OY#
     #cCCCCCc##OY#
    #cCCCCcc##OY#
    #cCCCcc###OY#
    #ccCCcc##OYg#
    #cccccc##OYg
     #######gGGg
     dgGGGGGGGG
""")
    tete_penchee(c, 7, 9)
    # bras avant levé
    c.dessine(1, 9, """
     #cCc#
     #cCc#
     #cCc#
    #cCCc#
    #cCCc#
    #cCc#
   #cCCc#
   #cCCc#
   #cCCc#
   #cCCCc#
   #ccCCCc##
    #ccCCCCcc#
     #ccCCCCCc#
      ##ccCCCCc#
        ###cccc#
           ####
""")
    c.met(quart(poing)[:9], 4, 0)
    return c


@pose('tangon', 'cogne_bas2', "la suite : le poing s'abat droit vers le bas, buste jeté dessus, sourire carnassier (mêmes pieds que cogne_bas1)",
      refs=('tango:10_5', 'tango:10_2', '8_7'), frappe=(25, 35))
def _():
    c = Toile(54, 54)
    accroupi(c)
    bras_qui_tient(c)
    c.dessine(8, 24, """
              #######
           ###cCCCCc#rf
         ##cCCCCCCCc##fO
       ##cCCCCCCCCcc##OY#
      #cCCCCCCCCcc##OOY#
     #cCCCCCCCcc##OYY#
    #cCCCCCCcc##OYYg#
    #cCCCCcc##OYYgg
    #ccccc##OYYggg
     ####gGGGGGg
     dgGGGGG
""")
    tete_penchee(c, 18, 11)
    c.dessine(22, 26, """
    ####
  ##cCCc##
 #cCCCCCCc#
 #cCCCCCCc#
 #ccCCCCCc#
  #ccCCCCc#
   #cCCCCc#
    #cCCCc#
     #cCCc#
     #cCCCc#
      #cCCc#
      #cCCc#
""")
    c.met(quart(serre(rect(src('tangoc', '7_2'), 28, 12, 38, 19)), 3)[1:], 28, 38)
    return c


# ------------------------------------------------------------------ 4. il le retient par le col et arme l'autre poing
@pose('tangon', 'retient1', "tient l'adversaire par le col à bout de bras et arme l'autre poing derrière lui, buste ouvert, sourire carnassier",
      refs=('tango:12_4', '4_2', '7_2'), frappe=(41, 14))
def _():
    c = Toile(54, 46)
    c.met(sans(rect(src('tango', '2_6'), 0, 21, 27, 32), (0, 21, 9, 21), (0, 22, 8, 22)), 8, 6)
    # bras éloigné tendu, poing fermé sur le col
    c.dessine(23, 14, """
          ####
      ####cccc
  ####cccccccc
 #ccccccccc###
 #cccccc###
 #####
""")
    c.dessine(35, 12, """
    ###
#c##qwq##
cc#wwwwqw#
cc#wwwwww##
#c#wwwwqwwq#
###wwwwww##
  #wwwwqwq#
   #qqwqq#
    #####
""")
    # buste ouvert, de trois quarts
    c.dessine(16, 17, """
  ########
 #cCc#rfOO###
 #cCCc##YO#cc#
 #cCCcc#YO#cc#
 #cCCcc#OY#cc#
  #cCcc#OY#cc#
  #ccCc#OY#c#
   #ccc#OY##
   ####gOgg#
    dgGGGGgd
""")
    c.met(rect(src('tango', '12_4'), 0, 0, 25, 15), 6, 1)
    # bras avant armé derrière lui
    c.met(rect(src('tangoc', '4_2'), 0, 11, 16, 19), 2, 5)
    return c
