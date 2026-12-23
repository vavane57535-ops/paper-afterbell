"""Poses modèles (le niveau attendu). Erzo regarde à gauche : le coup vient de la gauche."""
from atelier import *


@pose('erzon', 'ventre1', "coup dans le ventre : plié en deux autour du poing, yeux serrés, bouche ouverte, bras et jambes projetés vers l'avant", refs=('15_23', '16_0', '16_18'), touche=(24, 19))
def _():
    e = src('erzo', '15_23')
    c = Toile(46, 40)
    # tête de 15_23 (bouche grande ouverte), jamais tournée : seuls les yeux sont redessinés, serrés
    tete = poly(e, [(12, 7), (13, 2), (17, 0), (25, 0), (31, 6), (31, 14), (28, 14), (27, 10), (22, 14), (19, 12), (16, 13), (12, 10)])
    c.met(tete, 6, 1)
    c.dessine(18, 4, """
rRRRRrrrrR
#RRRRrRR##
R##RR##RRR
#RRRRrRR##
""")
    c.px((26, 8, 'O'), (27, 8, 'O'))
    # dos rond derrière les dreads, bassin loin à droite ; ventre creusé
    c.dessine(18, 14, """
   d#    #RRr#rrd#
  drWWr#d#RRr##rd#
 #drRRRr#d#RRr#rd#
  #drRRRR##dRr#d#
   ##drRRRr#drd#
     #drRRRr#d#
      #rRRRRd#
     #rRRRRd#
    #rRRdd##
""")
    # cuisse avant, chaussette, chaussure pendante (semelle vers nous)
    c.met(serre(poly(e, [(0, 15), (5, 15), (9, 21), (9, 25), (4, 23), (0, 19)])), 7, 26)
    c.met(serre(poly(e, [(7, 14), (12, 14), (17, 17), (16, 24), (12, 25), (6, 18)])), 13, 22)
    c.dessine(23, 21, """
#dRRR
#RRRr
RRrd#
rd##
##
""")
    # les deux bras partent vers l'avant, mains ouvertes
    c.met(serre(sans(rect(src('erzo', '20_2'), 0, 19, 10, 28), (10, 19, 10, 20))), 1, 15)
    c.dessine(11, 13, """
      ###
   ###rrrd
  #rrrrdd#
 #rrdd##
#dd##
##
""")
    c.px((22, 9, 'O'), (23, 9, 'O'), (35, 14, '#'), (36, 14, '.'), (37, 14, '.'), (35, 15, '.'))
    # creux entre le menton et l'épaule, pointe de la dernière mèche, pli de la cuisse
    c.dessine(23, 14, "dd##RRr#rrd#..")
    c.dessine(32, 15, "rd#..")
    c.px((21, 23, '#'))
    # chaussure éloignée d'un seul tenant : bord net, cheville qui passe derrière l'autre pied
    c.dessine(6, 26, """
      ..
 rrr..###
#WWRrr#gg#
#qqWWRr#g##
#qqqqwrO###
 #qqqqwO###
  #qqqqwO##
   ##qqqwr#
     ##qqw#
      #qqq#
       ###
""")
    # second gant (bras proche, caché par le premier) : il dépasse derrière, plus sombre
    m = serre(sans(rect(src('erzo', '20_2'), 0, 19, 10, 28), (10, 19, 10, 20)))
    m[m == 'w'] = 'q'
    m[m == 'W'] = 'w'
    c.met(m, 5, 10, sous=True)
    return c.nettoie()
