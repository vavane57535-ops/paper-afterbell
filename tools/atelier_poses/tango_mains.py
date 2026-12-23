"""Tango avec les mains : prises, projections, uppercut, au sol. Tango regarde à droite : l'adversaire est à droite."""
from atelier import *


@pose('tangon', 'saisit1', "tient quelqu'un par le cou au bout du bras tendu, sourire carnassier, l'autre poing serré",
      refs=('tango:12_6', '7_2'), frappe=(35, 9))
def _():
    s = src('tango', '12_6')
    c = Toile(44, 48)
    c.met(sans(rect(s, 0, 9, 24, 43), (22, 9, 24, 24), (20, 17, 24, 24)), 0, 0)
    c.dessine(17, 18, """
         ###
      ###CC#
    ##CCCcc#
  ##CCcccc##
  #CCccc###
 #CCcc##
cCcc##
cc##
""")
    c.dessine(28, 13, """
   ####
  #WWWW##
 #wWWWWWw#
C#WWWW###
C#WWWWWWWw#
##wWWW####
 #qWWWWWWq#
  #wwW####
   #qww#
    ###
""")
    c.px((2, 19, 'd'), (8, 26, '#'))
    return c.nettoie()


@pose('tangon', 'saisit2', "bras levé à la verticale : il porte quelqu'un d'une seule main au-dessus de lui, l'autre main à la hanche, méprisant",
      refs=('tango:10_0', '10_4'), frappe=(6, 3))
def _():
    s = src('tango', '10_0')
    c = Toile(46, 56)
    c.met(rect(s, 0, 0, 23, 14), 8, 10)                       # tête haute, méprisante
    c.met(rect(s, 0, 15, 6, 20), 8, 10)                       # mèches qui pendent
    c.met(rect(s, 8, 24, 27, 37), 8, 10)                      # jambes, pieds joints
    c.dessine(19, 25, """
##rf##ooO#
#Cc#OY#cC##
#C##OY#CCCc#
##c##O###cCC#
 ##c#O#  #cC#
  #######cCc#
  #Gg##ww#c##
  #Gd#wWwq##
  #Gg##wwq#
""")
    c.dessine(18, 34, '..')
    # bras levé, devant les piquants
    c.dessine(12, 9, """
 #####
 #cCc#
 #cCc#
 #cCc#
 #cCc#
 #cCc#
 #cCc#
 ##cCc#
  #cCc#
  #cCc#
  #cCc#
  ##cCc#
   #cCc#
   #cCc#
   ##cCc#
    #cCc#
    ##cCc#
     #cCc#
      ##c#
""")
    c.dessine(8, 0, """
 ##.##....##
#WW#WW#..#WW#
#Ww#WW#.#WWw#
#WW#WWW##WWw#
 #WWWWWWWWw#
 #wWWWWWWWq#
  #qWWWWwq#
   #qwwq##
    ####
""")
    return c.nettoie()


@pose('tangon', 'attrape_poing1', "arrête un coup de poing d'une seule paume, bras tendu, l'autre main à la hanche, décontracté",
      refs=('tango:13_1', 'tango:9_4', 'tango:6_7'), touche=(34, 9), frappe=(34, 9))
def _():
    t = src('tango', '9_4')
    s = src('tango', '13_1')
    c = Toile(46, 44)
    c.met(sans(rect(s, 0, 16, 27, 36), (0, 16, 8, 18), (18, 16, 27, 24)), 0, 4)
    c.met(sans(rect(t, 0, 0, 22, 18), (7, 15, 22, 18), (17, 14, 22, 14)), 1, 6)
    c.dessine(17, 16, """
             ##
          ###CC#
       ###CCCcc#
     ##CCCcccc##
 o#cCCccccc###
 ##CCccc###
 #cCcc##
 c####
##
""")
    c.dessine(29, 8, """
   ## ##
  #WW#WW##
  #WW#WW#W#
 ##Ww#WW#W#
 #WWw#Ww#W#
 #WWWWWWWW#
 #wWWWWWWW#
C#wWWWWWw##
C#qWWWWw#W#
 ##qwww##W#
   #### ##
""")
    return c.nettoie()


@pose('tangon', 'enserre1', "attrape quelqu'un par derrière : penché, les deux bras refermés devant lui en anneau, mains verrouillées",
      refs=('tango:6_8', '7_2'), frappe=(25, 16))
def _():
    s = src('tango', '6_8')
    c = Toile(46, 40)
    c.met(sans(s, (0, 0, 30, 18), (9, 18, 30, 19)), 0, 0)
    # bras éloigné : passe derrière la tête, au-dessus
    c.dessine(20, 12, """
  ########
 #cCCCCCc##
 #ccccccccc#
  ##########
""")
    c.dessine(9, 15, """
 ##########
##frCCc##Oo#
#cCCCcc##Yo#
#cCCCCcc##O#
 #cCCCCcc###########
 ###cCCCCCCCCCCCCCCC
  ###ccCCCCCCCCCcccc
  Gg###cccccccccc###
      ##########
""")
    c.met(sans(rect(s, 0, 0, 22, 16), (9, 14, 22, 16), (21, 8, 22, 16)), 2, 1)
    c.dessine(28, 10, """
    ###
  ##wwq##
 #qwwwwqq#
 #w#w#w#w#
##w#w#w#W#
###W#W#WW#
 #WWWWWWW#
 #WWWWWWWw#
C#WWWWWWw#
C#qWWWWq#
 ##qwwq#
   ####
""")
    return c.nettoie()


# mains ouvertes, doigts écartés (poignet à gauche) : paume poussée vers la droite ; main lancée vers le bas à droite
_PAUME = """
    ##.##
   #WW#Ww##
   #WW#Ww#W#
   #WWwWW#W#
 ##wWWWWWWW#
C#wWWWWWW###
C#wWWWWWWWWw#
C#wWWWWWWwwq#
###qWWWWW###
   #qwWWWw#
    ##qwWw#
      ####
"""
_LANCEE = """
       ##
    ###WW#
  ##WwWWw#
 #WWWWWW##
C#WWWWWWWW##
C#WWWWWWWWWw#
C#wWWWWWwwq#
 #wWWwWWw##
 ##ww#Wwqw#
   #qq##wq#
    ##  ##
"""


@pose('tangon', 'a_genoux1', "un genou à terre, une main au sol, l'autre sur le genou, reprend son souffle, regard mauvais vers la droite",
      refs=('tango:14_1', 'tango:10_2'))
def _():
    m = miroir(src('tango', '14_1'))
    t = src('tango', '10_2')
    c = Toile(40, 40)
    c.met(sans(rect(m, 0, 16, 26, 27), (19, 16, 26, 17), (6, 16, 8, 17)), 3, 8)
    # bras éloigné posé sur le genou
    c.dessine(17, 23, """
 ####
#cCCC###
 ##ccwwW#
  ##qwWWw#
    #qww#
     ###
""")
    c.met(sans(rect(t, 0, 0, 22, 18), (3, 15, 10, 18), (19, 14, 22, 18), (0, 17, 11, 18), (6, 14, 7, 14)), 4, 6)
    # bouche ouverte : il reprend son souffle
    c.dessine(15, 21, """
dYo##oYO
#oYmmYYO
""")
    return c.nettoie()


@pose('tangon', 'essuie1', "s'essuie la bouche du dos du gant, sourire en coin, l'autre poing relâché",
      refs=('tango:9_4', 'tango:10_8'))
def _():
    s = src('tango', '9_4')
    c = Toile(36, 40)
    c.met(sans(s, (17, 16, 23, 25)), 0, 0)
    c.dessine(9, 11, """
OYYYYOO
OooWwYY
#OOooYY
""")
    c.dessine(14, 9, """
   #qqq#
  #wWWWq#
 #WWWWWWw#
 #WWqWWWw#
 #wWWqWWw#
  #qwwWw##
 #####cCc#
 #cc###cCc#
 #cCc##cCCc#
 ##cCcccCCc#
   #cCCCCc#
    #cccc#
     ####
""")
    return c.nettoie()


@pose('tangon', 'paume1', "arme une paume d'énergie : ramassé, main en griffe ramenée derrière la hanche, l'autre paume en visée devant lui",
      refs=('tango:10_2', 'tango:2_3'), frappe=(4, 19))
def _():
    s = src('tango', '10_2')
    m = src('tango', '2_0')
    c = Toile(44, 40)
    c.met(sans(s, (0, 15, 6, 23), (19, 14, 26, 20)), 6, 0)
    c.met(serre(rect(m, 0, 14, 8, 23)), 0, 14)
    c.dessine(8, 15, """
   #CCC
 ##cCCc#
#cCCc##
#cc##
""")
    c.dessine(24, 13, """
 ####
#cCCC###
##ccCCCc
  ##cccc
    ####
""")
    c.met(serre(rect(src('tango', '6_8'), 22, 9, 30, 18)), 31, 10)
    c.px((30, 18, '#'))
    return c.nettoie()


@pose('tangon', 'paume2', "lance la paume d'énergie : fendu vers la droite, bras tendu, main grande ouverte",
      refs=('tango:6_8', '8_6'), frappe=(36, 15))
def _():
    s = src('tango', '6_8')
    c = Toile(48, 40)
    c.met(sans(s, (23, 5, 30, 18), (22, 9, 22, 19), (20, 14, 22, 19), (25, 19, 25, 19)), 0, 0)
    c.dessine(9, 14, """
 ################
##frccccCCCCCCC#
####CCCCCCCCCCC#
##########ccccc#
          ######
""")
    c.dessine(25, 9, _PAUME)
    return c.nettoie()


@pose('tangon', 'lance1', "prêt à lancer : bras armé derrière la tête, main ouverte vers le haut, l'autre bras devant pour viser",
      refs=('10_5', '5_12'), frappe=(6, 3))
def _():
    s = src('tangoc', '10_5')
    c = Toile(44, 52)
    c.met(sans(s, (0, 9, 4, 19), (4, 10, 8, 16), (5, 17, 10, 20)), 9, 8)
    c.dessine(9, 17, """
     dgGG
    dgGGG
    ggGGG
   dgg#gG
   dg#dgGg
  dg#.dggd
  d#..dg##
      d#
""")
    c.dessine(6, 12, """
   #cCc#
   #cCc#
   #cCc#
  #cCc#
  #cCc#
  #cCc#
 #cCc#
 #cCc#
 #cCCc###
 #ccCCCcc###
  ##ccCCCCCc##
    ###ccCCCCCc
       ###ccCCc
          #####
""")
    c.dessine(5, 3, """
 ##.##....##
#WW#WW#..#WW#
#Ww#WW#.#WWw#
#WW#WWW##WWw#
 #WWWWWWWWw#
 #wWWWWWWWq#
  #qWWWWwq#
   #qwwq##
    ####
""")
    return c.nettoie()


@pose('tangon', 'lance2', "vient de lancer : buste jeté en avant, bras lancé vers la droite et vers le bas, main ouverte",
      refs=('7_2', '8_7', 'tango:1_6'), frappe=(38, 21))
def _():
    s = src('tangoc', '7_2')
    c = Toile(48, 40)
    c.met(sans(s, (19, 14, 38, 19), (25, 12, 38, 13)), 0, 0)
    c.dessine(17, 13, """
        #
 ####ccc###
frccCCCCcc##
c##ccCCCCCCcc#
c####ccCCCCCCc
c## ####ccCCCC
##     ##ccCCC
         ##ccc
           ###
""")
    c.dessine(29, 15, _LANCEE)
    return c.nettoie()


@pose('tangon', 'uppercut1', "uppercut, armé : ramassé très bas, poing au ras du sol, l'autre garde devant le visage",
      refs=('tango:10_5', 'tango:10_2'))
def _():
    s = src('tango', '10_5')
    c = Toile(44, 40)
    c.met(rect(s, 7, 18, 34, 27), 2, 4)
    c.met(sans(s, (7, 18, 34, 27)), 2, 6)
    return c.nettoie()


@pose('tangon', 'uppercut2', "uppercut, déplié : poing au ciel vers la droite, corps étiré, un pied qui décolle",
      refs=('10_1', '10_4'), frappe=(28, 2))
def _():
    s = src('tangoc', '10_1')
    j = miroir(src('tangoc', '10_4'))
    c = Toile(44, 60)
    c.met(sans(rect(s, 0, 0, 28, 22), (23, 5, 28, 13), (20, 10, 28, 17), (19, 14, 28, 17), (13, 18, 28, 22)), 0, 8)
    c.met(sans(rect(j, 8, 22, 22, 41), (17, 22, 22, 26)), 2, 5, sous=True)
    c.met(rect(j, 5, 30, 10, 41), 2, 5)
    c.dessine(18, 8, """
        ####
       #cCc#
      #cCCc#
      #cCc#
     #cCCc#
     #cCc#
    #cCCc#
    #cCc#
   #cCCc#
  #cCCc#
 #cCCc#
#cCCc#
#CCc#
#cc#
 ##
""")
    c.dessine(24, 0, """
   ####
  #WWWW#
 #WWWWWW#
 #WwWWWW#
 #wqWWWWq
 #w#WWWw#
 #qwWWw#
  ##qq##
""")
    # torse étiré, bassin, haut des cuisses
    c.dessine(12, 23, """
  YO#cCc#
 YO#cCC#
##Y#cC##
##O####
 #gGGgd
 #GGdgGGd
#Gg.dgGGg#
Gg..#dgGg#
""")
    return c.nettoie()


def _couche(c):
    """Corps couché sur le ventre : bottes (semelles à gauche), jambes, veste. Le sol est à y = 23."""
    c.met(sans(rect(src('tangoc', '8_18'), 0, 14, 14, 23), (11, 14, 14, 14)), 0, 0)
    c.dessine(11, 14, """
     #####
   ##ccCCcc##
  #cCCCCCCCCc##
  #cCCCCCCCCCcc#
 #ccCCCCCCCCCccc#
 #cccCCCCCCCcccc#
 ##ccccCCCcccccc#
g###cccccccccccc#
GGG##############
""")


@pose('tangon', 'a_terre1', "étendu au sol sur le ventre, joue contre terre, œil fermé, un bras allongé devant lui",
      refs=('8_16', '8_18'))
def _():
    c = Toile(54, 26)
    _couche(c)
    c.dessine(33, 18, """
        ###
      ##WWW##
 #####wWWWWWW##
#cCCC#wWWWWWWWW#
#cccc#qwWWWqwWw#
################
""")
    # tête penchée, joue au sol, les piquants retombent sur le dos
    c.dessine(17, 7, """
        gggggg
   ddgGGGGGGGGgg   d
  dgGGGGGGGGGGGGgdGd
    ddddgGGGGGGddYGd
   dgGGGGGGGGGGdOYGgd
 ddgGGGGmmGGmmmGgYGGGddd
 dgggggGGGmmRRRmGGgGGGGd
dgg#dddgGGGGmmmmmmmmmGGd
d#  dgGGGGGGgGGGmmRrmGgd
   dgGGGGGGGgddddgmmmGd
  dggGGGGgGG#GGGG#GGGGd
  dgggggd#oogd####dGGGd
  dd#ddd##oYYogGGgOodGd
   d ####oOYOYYYYYYo##
       ##OoYYYYooYO#
        ##oOOYYYOo##
          #########
""")
    return c.nettoie()


@pose('tangon', 'a_terre2', "au sol sur le ventre : relève la tête, furieux, et pousse sur un bras",
      refs=('8_18', 'tango:10_2'))
def _():
    c = Toile(54, 26)
    _couche(c)
    c.dessine(32, 18, """
      ####
 ####qwwww##
#cCc#wwwwwww#
#ccc#qwwqwwqw#
 ############
""")
    c.met(sans(rect(src('tango', '10_2'), 0, 0, 22, 18), (3, 15, 10, 18), (19, 14, 22, 18), (0, 17, 11, 18), (6, 14, 7, 14)), 14, 1)
    c.dessine(18, 15, """
  ###
 #cCc#
 #cCCc#
 #cCCc#
 #ccCc###
  #wWWWW##
 #WWWWWWWW#
 #qWWqWWqW#
  #########
""")
    c.px((25, 16, 'o'), (26, 16, 'W'), (27, 16, 'w'), (28, 16, 'W'))      # dents serrées
    return c.nettoie()
