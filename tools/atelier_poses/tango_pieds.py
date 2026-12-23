"""Tango (tangon, il regarde à droite) : jambes, esquives, coudes."""
from atelier import *


# ------------------------------------------------------------------ lot 1 : bras croisés, talon
@pose('tangon', 'bras_croises1', "flotte en l'air, bras croisés, jambes pendantes pointes vers le bas, menton haut, méprisant",
      refs=('tango:10_0', '5_0', 'tango:5_11'))
def _():
    b, j = src('tango', '10_0'), src('tangoc', '5_0')
    c = Toile(30, 46)
    c.met(rect(b, 0, 0, 26, 22), 1, 0)
    c.met(rect(j, 6, 20, 21, 39), 1, 3)
    # taille
    c.dessine(12, 21, """
 ##c####cc#
  ########
  ##Ggd
""")
    # paupière mi-close
    c.dessine(13, 9, """
dddd
""")
    return c.nettoie()


PIED = """
 #wvv#
 #nn##
#ccnvvvv##
#cCCCVVVVv#
#ccCCCCCCCc#
#nnnnnvvvvvn
############
"""                                                  # botte à plat, pointe à droite, flammes bien vertes (tango 10_0)


@pose('tangon', 'talon1', "jambe levée à la verticale, talon au-dessus de la tête, prêt à abattre",
      refs=('8_8', '8_6'))
def _():
    b = src('tangoc', '8_8')
    c = Toile(28, 46)
    y = 8
    c.met(sans(rect(b, 0, 0, 25, 30), (19, 0, 25, 30), (10, 22, 25, 30)), 1, y)   # tête, torse, bras avant
    c.met(rect(b, 19, 0, 25, 12), 1, 0)                                           # botte, 8 px plus haut
    c.px(*[(20, k, '.') for k in range(6, 11)], (20, 11, '#'), (20, 12, 'd'), (21, 12, 'G'), (22, 12, 'g'))
    c.px(*[(xx, yy, 'V') for xx, yy in ((23, 3), (24, 4), (24, 5), (25, 6), (25, 7), (25, 8))])
    c.dessine(18, 13, """
  dGg#
  dGgd
  dGgd
  dGgd
 #dGgd
  dGgd
  dGgd
   dGgd
   dGgd
   dGgd
O  dGgd
Oo#dGgd
O# dGgd
#  dGgd
 #dGGgd
 #GGGg#
""")
    c.dessine(12, 29, """
  #dGGGGgd
  #GGGGgd#
  #GGggd#
  #dGgd
  #dGgd
   #gd#
   #gd#
""")
    c.dessine(12, 36, PIED)
    return c


@pose('tangon', 'talon2', "talon abattu devant lui, jambe tendue vers le bas, buste penché en arrière",
      refs=('7_7', '10_7'), frappe=(39, 25))
def _():
    b = src('tangoc', '7_7')
    c = Toile(44, 34)
    c.met(sans(rect(b, 0, 0, 25, 32), (23, 16, 25, 24)), 0, 0)
    c.met(rect(b, 24, 0, 29, 13), 0, 0)                                   # main arrière
    c.met(sans(rect(b, 30, 8, 38, 20), (30, 8, 30, 11)), 2, 6)            # botte, semelle vers la droite
    c.dessine(17, 18, """
##Cc#Y#d
###GGGgdd
 dGGGGGGggdd
 dgGGggGGGGGgdd
  dGgd##ddgGGGGgd
   dgd    ##dgGGGG
  #dggd      ##dgg
""")
    c.px((32, 18, '.'), (32, 19, '.'), (33, 18, '#'), (33, 19, '#'), (30, 4, '#'), (30, 5, '#'), (30, 6, '#'), (30, 10, '#'), (30, 11, '#'), (29, 3, '#'))
    return c


# ------------------------------------------------------------------ lot 2 : balayage
def _botte_cote():
    """Botte vue de profil, semelle à droite, pointe en haut (celle de 10_7, retournée de haut en bas). 10 x 8, cheville en bas."""
    return bascule(rect(src('tangoc', '10_7'), 27, 19, 36, 26)[19:27, 27:37])


def _main_sol():
    """Main ouverte posée au sol derrière lui (tango 10_3), 10 x 6."""
    return rect(src('tango', '10_3'), 0, 22, 9, 27)[22:28, 0:10]


@pose('tangon', 'balayage1', "accroupi, une main au sol derrière lui, la jambe s'arme pour faucher",
      refs=('tango:10_2', 'tango:10_3'))
def _():
    b, a = src('tango', '10_2'), src('tango', '10_3')
    c = Toile(44, 32)
    c.met(sans(rect(b, 0, 0, 26, 29), (0, 15, 8, 29), (19, 13, 26, 29), (16, 20, 18, 29)), 6, 0)
    c.met(rect(a, 25, 9, 33, 15), 4, 4)                                       # bras avant levé (10_3)
    c.met(_main_sol(), 0, 23)
    c.dessine(5, 15, """
     ##CCCr#
    #CCCc##f
    #CCc#####
    #CC#
   #CC#
   #CC#
  #cC#
 ##cCC#
    cc#
""")
    # jambe qui s'arme : cuisse à l'horizontale, genou, botte
    c.met(_botte_cote(), 24, 20)
    c.dessine(16, 18, """
  ##oOOo##
   #d#dGGgggdd
   #G#dGGGGGGgd
   #gd##dddgGGGd
        #dgGGd#
       #dGGgd##
      #dGGd###
      #dGGG##
       #dgG#
        ####
""")
    c.px((29, 23, 'V'), (28, 24, 'V'), (29, 24, 'v'), (28, 25, 'V'))
    c.dessine(24, 13, """
###   ##
dcCCcccc#
###cccC#
   ####
""")
    return c


@pose('tangon', 'balayage2', "jambe tendue au ras du sol vers la droite, appuyé sur une main : il fauche les jambes",
      refs=('tango:10_3', '10_7'), frappe=(39, 20))
def _():
    b = src('tango', '10_3')
    c = Toile(44, 30)
    y = 4
    c.met(sans(rect(b, 0, 0, 37, 17), (9, 15, 12, 17)), 0, y)                 # tête, torse, bras levé
    c.met(rect(b, 15, 23, 23, 28), 0, 0)                                      # pied d'appui
    c.met(_main_sol(), 0, 22)
    c.dessine(4, 20, """
      ####
   ###CC#
 ##cCCC#
""")
    c.met(_botte_cote(), 30, 21)
    c.dessine(14, 22, """
  #dGGGGggd
  #dGg#dGGGGgd
       ##dgGGGgd#
         ##dgGGGGd
            #dgGGG
              #dgg
""")
    return c


# ------------------------------------------------------------------ lot 3 : coup de pied sauté
def _jambes_vol(c):
    """Jambe avant tendue à l'horizontale (10_7, intacte), jambe arrière repliée dessous (plus sombre), semelle vers la gauche."""
    j = src('tangoc', '10_7')
    c.met(miroir(rect(j, 27, 19, 36, 26)[19:27, 27:37]), 8, 23)               # botte arrière
    c.dessine(17, 20, """
  #dgdd#dd#
  ###dggggd#
    ##dgGGgd#
####dgggGGgd#
dgggggGGgdd#
#dggggddd#
 ########
""")
    c.met(rect(j, 17, 19, 36, 26), 4, -2)                                     # jambe + botte avant
    c.dessine(16, 17, """
##Cc#Y#
###cc#Ggdd
 ###GGGGgg
  #dgGgddd
""")


def _sourire(c, x, y):
    """Sourire dents serrées (comme tango 12_4) sur la tête de 7_7 / 7_8 : (x, y) = coin gauche du museau."""
    c.dessine(x, y, """
oYwYYYOoo
#OOWWwYOo
""")


@pose('tangon', 'pied_vol1', "coup de pied sauté à l'horizontale : jambe avant tendue, l'autre repliée, buste en arrière, sourire",
      refs=('7_7', '10_7'), frappe=(40, 20))
def _():
    b = src('tangoc', '7_7')
    c = Toile(46, 34)
    c.met(rect(b, 0, 0, 24, 18), 0, 0)
    c.met(rect(b, 24, 0, 29, 13), 0, 0)
    c.px((29, 3, '#'), *[(30, k, '#') for k in (4, 5, 6, 10, 11)])
    _jambes_vol(c)
    _sourire(c, 16, 13)
    return c


@pose('tangon', 'pied_vol2', "même vol : mèches et bras ont bougé, pour alterner avec pied_vol1",
      refs=('7_8', '10_7'), frappe=(38, 20))
def _():
    b = src('tangoc', '7_8')
    c = Toile(46, 34)
    c.met(rect(b, 0, 0, 21, 19), 2, 0)
    c.met(rect(b, 22, 0, 30, 14), 2, 0)
    c.px((32, 9, '#'), *[(x, y, '.') for x in (31, 32) for y in range(10, 15)])
    _jambes_vol(c)
    _sourire(c, 16, 13)
    return c


# ------------------------------------------------------------------ lot 4 : écrase à pieds joints, genou, coude
@pose('tangon', 'ecrase_pieds1', "tombe à pieds joints sur quelqu'un : jambes serrées, genoux souples, bras levés écartés, regard vers le bas, sourire",
      refs=('8_12', 'tango:5_9'), frappe=(22, 42))
def _():
    b = src('tangoc', '8_12')
    c = Toile(44, 46)
    y = 1
    c.met(sans(rect(b, 0, 0, 30, 24), (0, 15, 9, 21), (6, 15, 8, 15)), 1, y)
    c.met(rect(b, 0, 15, 6, 21), 1, y - 7)                                    # poing arrière, levé
    c.dessine(4, 15, """
#cC#
#cCC#
 #cCCc###
  #cCCCCc#
   ##cCCCc
     ##CCC
       ###
""")
    # deux jambes serrées et fines, genoux un peu pliés ; bottes côte à côte, semelles inclinées vers le bas
    c.dessine(12, 25, """
  ##GGgd#
  dGGGggd
  dGGggdgd
   dGggddgd
    dGgd#dgd
     dGgd#dgd
     dGgd#dgd
     dGgd##dgd
     dGgd.#dgd
    #dGg#.#dg#
    #dg##.#d##
    #wvv###qnn#
   #ccnnv##ncnv#
   #cCCVVv#ccvvn#
   #ccCCVVn#ccvvvn#
   #nccCCCCn#cccccc#
    #vvncCCcc#nvvccc#
     ##vVVVvv###nvvv#
       #######  #####
""")
    c.px((18, 21, 'Y'), (19, 21, 'W'), (20, 21, 'W'), (21, 21, 'w'))
    return c


def _botte_pend():
    """Botte qui pend, pointe vers le bas à droite (jambe levée de 10_5). Cheville en haut à gauche."""
    g = src('tangoc', '10_5')
    return serre(poly(g, [(14, 24), (19, 24), (20, 26), (22, 28), (22, 33), (18, 33), (16, 30), (16, 29), (14, 27), (13, 26), (14, 25)]))


@pose('tangon', 'genou1', "coup de genou vers la droite : cuisse à l'horizontale, bras rejetés en arrière",
      refs=('tango:10_3', '11_0', '10_7'), frappe=(33, 17))
def _():
    h, a, j = src('tango', '10_3'), src('tangoc', '5_4'), src('tangoc', '10_7')
    c = Toile(44, 40)
    x, y = 4, 2
    c.met(sans(rect(h, 0, 0, 24, 17), (9, 14, 12, 17)), x, y)                 # tête, torse
    c.met(sans(rect(a, 0, 10, 15, 16), (7, 10, 15, 12)), x - 2, y + 1)        # bras arrière (5_4)
    c.met(rect(j, 7, 24, 18, 35), x + 3, y - 3)                               # jambe d'appui
    c.met(_botte_pend(), x + 20, y + 21)
    c.dessine(x + 16, y + 14, """
           ###
        ###gGG##
     ##dgGGGGGGg#
   #ggGGGGggGGGd#
  #GGGGgddddGGgd#
  #dGGgd###dGGd#
 #dGgd# #dGGgd#
 dGgd# #dGgd##
""")
    # contour de la joue, sans le reste du bras de 10_3
    c.px((28, 11, '.'), (28, 12, '.'), (28, 13, '.'), (27, 13, 'd'), (26, 13, 'g'), (27, 14, '.'), (26, 14, 'd'), (26, 15, '.'), (25, 15, '#'))
    # bras éloigné, plus sombre, lui aussi rejeté en arrière
    c.dessine(x + 3, y + 17, """
          ##
  ####  ##c#
 #wwqq##ccc#
 #wwwqq#c##
 #qwqqq##
  ####
""")
    return c


@pose('tangon', 'coude1', "coup de coude vers la droite : buste lancé, avant-bras replié, poing contre la poitrine",
      refs=('7_2', '8_7'), frappe=(34, 17))
def _():
    b = src('tangoc', '7_2')
    c = Toile(40, 34)
    c.met(sans(b, (19, 14, 38, 19), (25, 13, 38, 19), (32, 12, 38, 19)), 0, 0)
    # bras à l'horizontale (clair dessus), coude en pointe, avant-bras replié dessous, poing contre la poitrine
    c.dessine(14, 13, """
           ####
 ##########CCCC###
 frccCCCCCCCCCCCCc##
 ##ccccccccccccCCCCc#
 ############..#ccCc#
  ##qqq#......#cccc#
  #WWWWq##..##cccc#
 #WWwWWWw###cccc##
 #WWWwWWwcccc###
  #qWWWq#####
   ####
""")
    return c



# ------------------------------------------------------------------ lot 5 : coup de pied retourné
@pose('tangon', 'tournant1', "coup de pied retourné, armé : le dos tourné, regard par-dessus l'épaule, genou contre la poitrine, semelle vers l'adversaire",
      refs=('tango:9_2', '8_8', '7_7'))
def _():
    h, a, j, k = src('tango', '9_2'), src('tangoc', '8_8'), src('tangoc', '10_7'), src('tangoc', '7_7')
    c = Toile(46, 46)
    c.met(rect(j, 7, 24, 18, 35), 2, 3)                                        # jambe d'appui
    # torse de dos : épaules, omoplates, bas de veste arrondi
    c.dessine(8, 15, """
  ###########
 #ccCCcccCCrf#
#cCCCCc#cCCcf#
#cCCCc##cCCCc#
#ccCCcc#ccCCc#
 #cccCc##ccCc#
 #ccccc#ccccc#
  #ccc##cccc##
   #########
""")
    # botte de tournant2 (7_7), semelle à droite
    c.met(sans(rect(k, 30, 8, 38, 20), (30, 8, 30, 13), (31, 12, 32, 13)), 1, 5)
    # jambe armée : cuisse remontée contre le corps, genou, tibia vers l'adversaire
    c.dessine(15, 13, """
       ####
      #GGGg##
     #GGGGGGg##
     #GGGGGGGGg##
     #GGGggGGGGGGg
    #GGGgd#dgGGGGg
    #GGGgd# #dgGGg
    #GGGgd#   #dgg
   #GGGgd#      ##
   #GGGgd#
  #dGGGgd#
 #dGGGgd#
#dGGGGgd#
#dGGGgd#
 #dGGd#
 #dGgd
""")
    c.met(sans(rect(h, 0, 0, 22, 14), (9, 14, 22, 14)), 4, 2)
    c.px((33, 17, '#'), (33, 18, '#'))
    # bras avant ramené contre le corps
    c.dessine(5, 17, """
   ####
  #cCCc#
 #cCCc#
 #cCc#
#cCCc#
#cCc#
 #cc##
""")
    c.met(serre(rect(a, 3, 25, 10, 30)), 6, 23)
    return c


@pose('tangon', 'tournant2', "coup de pied retourné, contact : jambe tendue à hauteur de tête, buste penché à gauche",
      refs=('8_8', '7_7'), frappe=(36, 8))
def _():
    b, k = src('tangoc', '8_8'), src('tangoc', '7_7')
    c = Toile(42, 40)
    c.met(sans(rect(b, 0, 0, 19, 30), (17, 0, 19, 5), (19, 16, 19, 30), (10, 19, 19, 30)), 0, 0)
    c.dessine(17, 5, """
  d
 gGd
dGOd
gGOd
Gggd
""")
    c.px((19, 16, '#'), (18, 17, '#'))
    c.met(sans(rect(k, 30, 8, 38, 20), (30, 8, 30, 13), (31, 12, 32, 13)), -1, -5)
    c.px((31, 7, '#'), (31, 8, '#'))
    c.dessine(0, 13, """
                          dgGG
                         dGGGgd
                        dGGgd
                       dGGgd
                      dGGgd
                     dGGgd
         cCrf##YO#  dGGGd
         Cc#CCc#YO##dGGgd
         ###cCCc#YOdGGGgd
             ##CCc#GGGGgd
              ####dGGGgd
                 #dGGgd
                 #dGgd
                 #dgd#
                  #gd#
                  #gd#
""")
    c.dessine(14, 29, PIED)
    return c


# ------------------------------------------------------------------ lot 6 : esquives
@pose('tangon', 'esquive1', "se penche très en arrière, le poing adverse lui passe au ras du nez, sourire",
      refs=('tango:10_6', 'tango:10_3'))
def _():
    b, a = src('tango', '10_6'), src('tango', '10_3')
    c = Toile(44, 38)
    x, y = 2, 2
    c.met(sans(rect(b, 0, 0, 20, 25), (17, 18, 20, 25), (10, 21, 20, 25), (20, 0, 20, 12), (18, 1, 19, 5), (16, 1, 19, 3)), x, y)
    c.met(rect(a, 24, 9, 33, 15), x - 7, y + 4)
    # lunettes (2e verre), pointe du nez, sourire
    c.dessine(x + 13, y + 1, """
Gdmm
gmrm
mRmd
GGGgd#
""")
    c.px((x + 18, y + 5, '#'), (x + 20, y + 7, '#'), (x + 20, y + 8, '#'), (x + 20, y + 9, '#'), (x + 20, y + 6, '#'))
    c.dessine(x + 11, y + 9, """
WWOYYYYOO#
gOwYYYYO#
OYWWWWY##
OYOYYO##
""")
    # main arrière qui pend, doigts ouverts (elle ne touche pas le sol)
    c.dessine(x + 2, y + 21, """
.#wwqq#..
.#wWWWq#.
.#WWwWWq#
.#WqWqW#.
.#W#W#W#.
..#.#.#..
""")
    # jambe éloignée puis jambe proche, genoux pliés vers l'avant
    c.dessine(x + 22, y + 19, """
###
ddd##
ggddd#
 gggdd#
    dgd#
    #gd#
    #gd#
   #cnc#
   #n##
  #cccnn##
  #ccccdddd##
  #cccccccccc#
  #ddddnnnnnnd
  ############
""")
    c.dessine(x + 14, y + 18, """
YgGGgd##
#GGGGGGgd##
#dgGGGGGGGgd#
 ##ddgGGGGGGgd#
    ##ddgGGGGGd#
       ###dGGGd#
         #dGGgd#
        #dGGgd#
       #dGGd#
       #dgd#
""")
    c.dessine(x + 18, y + 28, PIED)
    return c


@pose('tangon', 'esquive2', "plonge sous le coup : tête baissée, genoux pliés, sourire",
      refs=('tango:10_5', 'tango:10_2'))
def _():
    b, j = src('tango', '10_5'), src('tango', '10_2')
    c = Toile(42, 34)
    c.met(sans(rect(j, 9, 19, 26, 29), (18, 18, 26, 20)), 2, -1)
    c.met(sans(rect(b, 0, 0, 34, 22), (13, 18, 34, 22)), 3, 1)
    c.dessine(15, 17, """
  oYYYOOo
###OWWWWo##
 ###OYYO##
""")
    return c
