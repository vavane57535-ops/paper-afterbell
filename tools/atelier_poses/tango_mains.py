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
      refs=('tango:10_0', '10_4'), frappe=(12, 3))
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
      refs=('tango:13_1', 'tango:9_4', 'tango:6_7'), touche=(34, 10), frappe=(34, 10))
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
      refs=('tango:6_8', '7_2'), frappe=(26, 17))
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
