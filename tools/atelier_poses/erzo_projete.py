"""Erzo projeté, plaqué contre un mur (à droite), au sol, à genoux. Il regarde à gauche : le coup vient de la gauche."""
from atelier import *


# ------------------------------------------------------------------ au sol
def _main_au_sol(c, x, y):
    """Bras éloigné allongé devant lui sur le sol : main ouverte à plat, doigts vers la gauche, avant-bras jusque sous le museau."""
    c.dessine(x, y, """
    qqq##ww##
  qqwWWwwqwwqr##
 qwWwwWWWwwqqrrrd
####qwWwwwqq#rrdd
  #qwwqwwqq######
  qwwqwqqq#
 #########
""")


def _bout_de_main():
    """La même main, sans l'avant-bras."""
    c = Toile(14, 7)
    _main_au_sol(c, 0, 0)
    return sans(c.g, (13, 0, 13, 6), (11, 5, 13, 5))


@pose('erzon', 'a_terre1', "étendu sur le ventre, joue contre terre, yeux fermés, un bras allongé devant", refs=('7_10', '2_3'))
def _():
    c = Toile(54, 20)
    c.met(src('erzo', '7_10'), 14, 0)
    c.dessine(14, 9, """
    RRRR
   RRRRR
   RRRRR
   #RRR#R
    ###Rooo
  rrRROO
""")
    _main_au_sol(c, 0, 12)
    return c


@pose('erzon', 'a_terre2', "au sol sur le ventre, relève la tête en serrant les dents et pousse sur un bras", refs=('7_1', '7_10'))
def _():
    c = Toile(54, 28)
    # jambe de 7_10, couchée au sol
    c.met(poly(src('erzo', '7_10'), [(25, 5), (38, 5), (38, 18), (25, 18)]), 14, 7)
    # torse en biais : la poitrine décolle, le bassin reste au sol
    c.dessine(22, 13, """
   ##dddd#
  #rRRrdddd#
  #WWRRRrddrd#
  #dWWRRRRRrrd#
  ##drRRRRRRRrd#
   ##drRRRRRRRrd#
     ##rRRRRRRRR#
      ##drRRRRRRRR#
       ##ddrRRRRRRr
         ##ddrrRRdd
           ###dddd#
             ####
""")
    # bras éloigné, main grise à plat devant
    c.dessine(12, 14, """
         #rrd
       ##rrd#
      #rrdd#
     #rrd##
    ##d##
""")
    c.met(_bout_de_main(), 3, 18)
    # bras proche tendu : il pousse sur le sol
    c.met(rect(src('erzo', '2_3'), 7, 17, 16, 21), 12, 4)
    c.dessine(21, 15, """
   #rRr#
   #rRr#
   #rRd#
   #rRd#
   #rRd#
  ##rd##
""")
    t = src('erzo', '7_1')
    c.met(poly(t, [(5, 0), (30, 0), (27, 9), (28, 12), (27, 16), (20, 17), (14, 15), (12, 13), (5, 12)]), 9, 0)
    c.dessine(14, 4, """
   rRrRrRRR
  dRrRr#RR
  dr##WdRR
  ddBWWdRR
##oWWWrd
 #YOoood
 oOYYYYYd
  oO#####O
  #o#WwW#d
   #oo###r
    ####
""")
    # restes de la main d'origine et du gant posé sur la cuisse
    c.dessine(38, 15, """
..##r##
..#r#RW#
.###rrRW#
#.
""")
    c.px((14, 11, '.'), (14, 12, '.'), (15, 12, '.'), (39, 18, '.'), (39, 19, '#'))
    return c


# ------------------------------------------------------------------ à genoux
def _corps_a_genoux(c, dy=0):
    """Un genou à terre (jambe proche), pied éloigné à plat devant, poing éloigné au sol, main proche sur le ventre.
    Sol en y = 31 + dy ; la tête se pose ensuite par-dessus."""
    # chaussure proche, dressée sur la pointe
    c.met(rect(src('erzo', '1_20'), 23, 17, 31, 28), 6, 3 + dy)
    # torse, cuisse, genou au sol et tibia
    c.dessine(12, 17 + dy, """
     #wWWwdd#rr#
     #rRRRd##dRr#
     #RRRRd###dRr#
     #RRRRRd##dRRd#
     #RRRRRRd##RRd#
     #RRRRRRRdrRRd#
     #drRRRRRRRdd#  #r
      ##drRRRRRRd##rRr
        #rRRRRRRRdRRRr
        #RRRRRRddRRRd#
       #RRRRRRd#drrd#
       #RRRRRd# ####
       #dRRRrd#
        ##ddd#
          ###
""")
    # main proche à plat sur le ventre
    c.dessine(16, 20 + dy, """
  #qwqq#
 #wWWwWw##
#qWWWwWWWr
#WWwWWwWWr
#qWWwWWw##
 ##qwwq#
   ####
""")
    # jambe éloignée : genou plié devant, chaussette, chaussure à plat
    c.dessine(9, 21 + dy, """
    ##rr#
   #rrrrr#
  #rrrddd#
  #rrd###
  #rrd#
  ##dgg#
 ##ggd##
#w#wrrA#
#rrrrrw#
#wwwwqq#
########
""")
    # bras éloigné tendu jusqu'au poing posé au sol
    c.dessine(0, 18 + dy, """
            #rr
           #rrd
          #rrd#
         #rrd#
        #rrd#
       #rrd#
      #rrd#
     ##dd#
   ##wWw##
  #W#wW#wq#
 #wWwqwwqwq
 #wwwqwwwqq
 #qwwwqqqq#
  ########
""")


@pose('erzon', 'a_genoux1', "un genou à terre, une main sur le ventre, l'autre poing au sol, tête baissée, essoufflé", refs=('26_9', '1_20', '1_19'))
def _():
    c = Toile(40, 34)
    _corps_a_genoux(c)
    c.met(poly(src('erzo', '26_9'), [(4, 0), (23, 0), (23, 21), (21, 21), (18, 18), (15, 17), (8, 17), (5, 14), (4, 12)]), 6, 0)
    # yeux fermés sous les mèches, bouche ouverte : il halète
    c.dessine(10, 10, """
 dRrRRRrRRRR
 dRRRRRRRRRr
 r###RR###RO
 RRRRRRRRROO
##oOYYYYYYYO
###YYYYYYYO#
 #dOY###YOd#
  r#O#r#Oo#d
   ##ooo##rd
""")
    return c


@pose('erzon', 'a_genoux2', "toujours un genou à terre, une main sur le ventre : relève la tête, regard noir vers la gauche", refs=('0_21', '1_20'))
def _():
    c = Toile(40, 34)
    _corps_a_genoux(c)
    c.met(_tete_noire(), 9, 3)
    c.dessine(11, 16, """
 ##rr##d
 ##rrrr#
 #rrrdd#
""")
    return c


def _tete_noire():
    """Tête 3/4 de 0_21, sourcils froncés, regard noir vers la gauche (origine en x = 8 de la planche)."""
    return poly(src('erzo', '0_21'), [(8, 0), (28, 0), (28, 18), (24, 18), (20, 15), (18, 13), (10, 13), (8, 9)])[:19, 8:]


@pose('erzon', 'se_releve1', "se redresse, une main appuyée sur le genou, l'autre poing serré, regard noir", refs=('5_13', '0_21', '1_18'))
def _():
    c = Toile(44, 36)
    b = src('erzo', '5_13')
    c.met(rect(b, 13, 15, 28, 32), 0, 0)                       # torse et jambe arrière
    c.met(rect(b, 5, 26, 15, 33), 0, 0)                        # chaussure avant
    # bras proche : main à plat sur le genou, cuisse et genou avant
    c.dessine(5, 16, """
         rRRr
      #rrRdrR
    ##rRRd##d
   #qww#d####
  #wWWWw##ddr
 #wWWwWWw#RRR
 #qWwWWwq#RRR
  ##ww##RRRrd
   #RRRRRRrd#
   #RRRrrdd#
    #rrdd#
    #gGGg#
""")
    c.g[23:28, 3:7] = '.'                                     # reste de la main d'origine
    c.met(_tete_noire(), 10, 1)
    # l'autre bras, devant les dreads, poing serré
    c.met(serre(miroir(rect(src('erzo', '0_21'), 0, 10, 9, 18))), 29, 18)
    c.dessine(23, 14, """
 ####
#rRRr##
 #rRRRr#
  ##rRRr#
    ##rRrw
      ##
""")
    return c
