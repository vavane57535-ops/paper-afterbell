"""Erzo projeté, plaqué contre un mur (à droite), au sol, à genoux. Il regarde à gauche : le coup vient de la gauche."""
from atelier import *


# ------------------------------------------------------------------ en vol, dos vers la droite
def _sombre(g):
    """Membre éloigné : mêmes pixels, une teinte de la planche plus sombre."""
    o = g.copy()
    for a, b in ('Rr', 'rd', 'Ww', 'wq', 'JA', 'Gg', 'AO'):
        o[g == a] = b
    return o


def _tete_vol(c, x, y):
    """Tête de 21_1 (visage vers le ciel, de trois quarts) et dreads de 17_17 rabattues vers la gauche par le vent ;
    œil serré, bouche ouverte sur les dents."""
    c.met(poly(src('erzo', '17_17'), [(6, 24), (27, 24), (27, 38), (6, 38)]), x - 8, y - 14)
    c.met(poly(src('erzo', '21_1'), [(17, 3), (30, 3), (37, 10), (37, 15), (22, 15), (17, 13)]), x - 17, y - 3)
    c.dessine(x - 2, y + 2, """
  ##dddrrRRRR
  o#drRRR##rR
  oOodR##RRRr
  #OYYr##RRrR
  #OYYORR##Rr
  #YYYYOrRRdR
 #OYYYYYYOrdR
 ##WWW##YYO#r
 #####r##YO#R
 ##drrr#OOo#R
  #drr##Ooo#R
  ##ooOOoo#RR
    #####
""")
    # mèches : les séparations des dreads continuent jusqu'aux pointes
    for a, b, v in ((14, 12, 'd'), (13, 13, 'd'), (12, 13, 'r'), (11, 14, 'd'), (10, 14, 'r'), (9, 15, 'd'), (8, 15, 'd'),
                    (17, 13, 'r'), (16, 14, 'd'), (15, 15, 'd'), (14, 15, 'r'), (13, 16, 'd'), (14, 16, 'd')):
        c.px((x + a, y + b, v))


_JAMBE_HAUT = serre(quart(rect(src('erzo', '15_1'), 14, 29, 26, 40), -1))
_JAMBE_LONGUE = serre(quart(rect(src('erzo', '21_10'), 0, 27, 11, 48), -1))
_JAMBE_LONGUE = sans(_JAMBE_LONGUE, (15, 8, 21, 12), (15, 3, 21, 4))
_JAMBE_BAS = serre(poly(src('erzo', '17_15'), [(0, 20), (18, 20), (20, 24), (10, 33), (0, 30)]))
_MAIN = serre(miroir(rect(src('erzo', '5_13'), 30, 13, 40, 20)))        # main molle, doigts vers la gauche
_MAIN[0, 8:] = list('##.')
_MAIN[1, 9:] = list('w#')
_MAIN[2, 10] = '#'


@pose('erzon', 'projete1', "projeté en arrière : vole sur le dos, dos vers la droite, bras, jambes et dreads qui traînent vers la gauche, hurle de douleur", refs=('21_1', '17_17', '17_16'), touche=(23, 15))
def _():
    c = Toile(54, 34)
    c.met(_sombre(_JAMBE_BAS), 0, 16)
    c.met(_sombre(_MAIN), 11, 21)
    _tete_vol(c, 29, 3)
    # torse de 21_1
    c.met(poly(src('erzo', '21_1'), [(11, 11), (19, 11), (19, 16), (11, 16)]), 8, 2)
    c.met(_JAMBE_HAUT, 5, 8)
    c.met(_MAIN, 11, 0)
    # cuisse, bras proche qui remonte devant l'épaule, bras éloigné sous le torse
    c.dessine(15, 12, """
 ###
 dddddr
 RRRRRR
 ###rRR
   #drR
   #rdd
""")
    c.dessine(21, 3, """
 ##
rRR#
rRRr#
##RRr#
 #RRr#
  #RRr#
   #RR#
   #RR#
   #RR#
  #rRr#
   RRRr#
   RRRr#
   RRRrd
""")
    c.dessine(20, 17, """
   ##rrd#
    #rd#
   #rd#
  #rdd#
 #qd##
""")
    return c


@pose('erzon', 'projete2', "le même vol une fraction plus tard : bras, jambes et dreads ont bougé (à alterner avec projete1, en calant les deux sur `touche`)", refs=('21_1', '17_17'), touche=(22, 13))
def _():
    c = Toile(54, 34)
    _tete_vol(c, 29, 3)
    # les pointes des dreads ondulent
    for y in range(20, 33):
        d = (y - 18) // 2
        l = c.g[y, 26:50].copy()
        c.g[y, 20:50] = '.'
        c.g[y, 26 - d:50 - d] = l
    c.met(_sombre(_JAMBE_BAS), 1, 17)
    c.met(_sombre(_MAIN), 13, 22, sous=True)
    c.met(poly(src('erzo', '21_1'), [(11, 11), (19, 11), (19, 16), (11, 16)]), 8, 2)
    c.met(_JAMBE_HAUT, 3, 9)
    c.met(_MAIN, 8, 2)
    c.dessine(13, 13, """
 ####
 ddddddr
 RRRRRRRR
 #####rRR
     #drR
     #rdd
""")
    c.dessine(18, 4, """
 ##
 rr##
 RRRr#
 #RRRr#
  ##RRr#
    #RRr#
     #RR#
     #RRr#
     #rRR#
      RRRr#
      RRRr#
      RRRrd
""")
    c.dessine(20, 17, """
   ##rrd#
    #rrd#
    #rd#
   #rrd#
   #rd#
  #qd#
""")
    return c


@pose('erzon', 'projete3', "expulsé très fort : corps replié en C, dos en avant vers la droite, bras et jambes tendus ensemble vers la gauche", refs=('15_23', '21_10', '16_18'), touche=(24, 19))
def _():
    e = src('erzo', '15_23')
    c = Toile(46, 40)
    # membres éloignés, un peu décalés derrière les autres
    c.met(_sombre(_MAIN), 2, 7)
    c.met(_sombre(_JAMBE_LONGUE), 0, 20)
    c.met(_JAMBE_LONGUE, 4, 16)
    c.met(_MAIN, 5, 11)
    # dos rond, hanches ramenées vers l'avant, deux jambes fines
    c.dessine(18, 13, """
 #drr#ddRRr#rrd#
 #rWWr#d#RRr##rd#
 drRRRr#d#RRr#rd#
 #drRRRR##dRr#d#
  ##drRRRr#drd#
    #drRRRRr#d#
    ##drRRRRr#
 dddddrRRRRRRr#
 RRRRRRRRRRRrr#
 ######rRRRRRd#
  ####drRRRRrd#
dddddrrRRRRrd#
rrrrrrrrrrdd#
############
""")
    c.dessine(12, 25, """
 ddddddddd
rrrrrrrrrr
#########
""")
    # bras tendus
    c.dessine(12, 11, """
   #####
  #rrrrr#
   ddddd##
    #######
    RRRRRRRR
    rrRRRRRRd
    ######rd
""")
    c.px((22, 14, 'R'), (23, 15, 'd'), (24, 16, 'W'), (25, 16, 'W'), (24, 17, 'W'))
    tete = poly(e, [(12, 7), (13, 2), (17, 0), (25, 0), (31, 6), (31, 14), (28, 14), (27, 10), (22, 14), (19, 12), (16, 13), (12, 10)])
    c.met(tete, 6, 1)
    c.dessine(18, 4, """
rRRRRrrrrR
#RRRRrRR##
R##RR##RRR
#RRRRrRR##
""")
    c.px((26, 8, 'O'), (27, 8, 'O'), (34, 15, '#'), (35, 15, '.'), (36, 15, '.'), (37, 15, '.'),
         (17, 23, 'd'),
         (21, 26, 'd'), (22, 26, 'd'), (22, 27, '.'), (12, 28, '#'), (13, 28, '.'), (14, 28, '.'))
    return c


@pose('erzon', 'balaye1', "jambes fauchées : corps à l'horizontale au-dessus du sol, pieds partis en l'air vers la gauche, yeux écarquillés, bouche ouverte", refs=('21_1', '16_18'), touche=(9, 17))
def _():
    b = src('erzo', '21_1')
    c = Toile(46, 44)
    # main éloignée lancée vers le haut, derrière la tête
    c.met(_sombre(rect(src('erzo', '16_18'), 16, 0, 23, 9)), 11, 3)
    # jambe éloignée puis corps de 21_1 (tête, dreads, torse, jambe et bras proches)
    c.met(_sombre(poly(b, [(0, 0), (10, 0), (14, 12), (14, 15), (0, 15)])), 2, 17)
    c.met(sans(b, (28, 21, 36, 26), (12, 16, 17, 23)), 4, 8)
    c.dessine(21, 12, """
##dddrrRRRR
o#dWWWWrrrR
oOWWWWWWRRR
#OYWB#WWrRR
#OYYWWWrdRR
#YYYYOrrRRR
OYYYYYYOrdR
####YYYO#rR
#rrr#YYO#RR
##rr#OOo#R
 #OOOOo#
  #####
""")
    # poitrine, puis cuisse éloignée qui rejoint la hanche
    c.px((18, 20, 'W'), (19, 20, 'W'), (20, 20, 'r'), (19, 21, 'W'), (24, 25, '.'), (25, 25, '#'), (26, 25, 'd'))
    c.dessine(12, 24, """
     #ddr#
    #drrd#
   #drrd#
  #drrd#
 #drrd#.
rrrrd#..
dddd#...
####....
.....
""")
    return c


@pose('erzon', 'ecrase1', "s'écrase sur le dos : dos et dreads écrasés au sol, jambes et bras qui rebondissent en l'air, visage vers le ciel, bouche ouverte", refs=('17_16', '17_17', '21_1'), touche=(20, 20))
def _():
    c = Toile(58, 46)
    # bras éloigné levé derrière la tête
    c.met(_sombre(sans(rect(src('erzo', '16_18'), 16, 0, 23, 9), (23, 9, 23, 9))), 25, 17)
    _tete_vol(c, 29, 26)
    c.g[43:] = '.'
    # dreads étalées à plat sur le sol
    c.dessine(27, 40, """
  #drrrrRddRRrrrdRRRr#dd##
 ##ddddrrrrrrrrdddRRRRRRrrd#
#############################
""")
    # jambe éloignée à la verticale, jambe proche vers la gauche
    j = src('erzo', '17_17')
    c.met(_sombre(rect(j, 0, 0, 14, 11)), 11, 17)
    c.met(_sombre(rect(j, 0, 10, 5, 17)), 11, 18)
    c.met(poly(src('erzo', '17_16'), [(0, 0), (8, 0), (15, 14), (15, 18), (0, 15)]), 3, 20)
    c.met(_MAIN, 17, 23)
    # bras proche levé, torse à plat, cuisse
    c.dessine(24, 29, """
  ##
 rRR#
 RRRr#
 #RRr#
 #RRr#
 #RRr#
 RRRr#
""")
    c.dessine(15, 36, """
Rr#.##rrRRRr#
dRr#rrRRRWWRr
#dRrRRRRRRWRr
.#dRRRRRRRRRr
..#drRRRrrrrrr
...#dddrrddddd
....##########
""")
    return c


@pose('erzon', 'plaque1', "dos plaqué violemment contre un mur situé à droite : dos, dreads et mains à plat contre le mur, tête renversée, œil serré, bouche ouverte", refs=('16_18', '7_7'), touche=(14, 17))
def _():
    e = src('erzo', '16_18')
    c = Toile(38, 44)
    # jambes de 16_18 (la jambe pendante un peu ramenée vers l'avant), torse et tête
    c.met(rect(e, 0, 19, 13, 28), 5, 2)
    c.met(rect(e, 15, 20, 24, 32), 1, 3)
    c.met(rect(e, 7, 5, 22, 19), 6, 2)
    # main basse à plat contre le mur
    c.met(serre(rect(src('erzo', '7_7'), 19, 17, 28, 25)), 24, 22)
    # tête renversée, dreads aplaties contre le mur, main haute
    c.dessine(5, 2, """
                    #q....q#
                    #Wq..qW#
                    #qwqqww#
                    qWWWWWw#
                    qWWWWWq#
            ddrrrrr.qwWWWqw#
           dRR##RRrr##qq#ww#
           r##RRRRRRr#WW#ww#
        ##ooo##RdRRRr##q##r#
        ##YYYYYOdRRr#ww#rRr#
        oYYYYYYYdrRr###RRRr#
        oYY####YddOdRdRRRRr#
        oY#rrr#YdOOdRdRrRRr#
        dO#drr#OOOdR#RRdRRr#
        dOY###OrddR#dRR#RRr#
         #OOOrWWrR#r#Rd#RRr#
         #oOdWRRRr#r#r#drRr#
         d#odRRRRr#r##rdrRr#
         dd#dRRRRr#r#rdd#Rr#
         ddd#rRRrr#drdd#RRd#
""")
    for y, v in ((25, 'q'), (26, 'w'), (27, 'q')):
        c.px((31, y, v), (32, y, '#'), (33, y, '.'))
    return c


@pose('erzon', 'plaque2', "encastré dans le mur : la tête retombe, un œil entrouvert, bras et jambes ballants", refs=('7_7', '11_21'))
def _():
    b = src('erzo', '7_7')
    t = src('erzo', '11_21')
    c = Toile(38, 44)
    c.met(rect(b, 0, 14, 18, 37), 2, 4)
    c.met(rect(b, 19, 26, 28, 37), 2, 4)
    c.met(rect(b, 19, 16, 28, 25), -1, 6)
    c.met(poly(t, [(2, 0), (23, 0), (23, 19), (17, 19), (14, 15), (2, 16)]), 3, 3)
    # paupière lourde, bouche entrouverte
    c.dessine(9, 11, """
   RR
   rR
 rrrdr
 R###O
d#WBWOY
oOOOOOY
OY##rYO
""")
    # dreads aplaties contre le mur
    c.dessine(19, 8, """
    rRr#
  RRRRr#
  RRRRr#
   dRRr#
  RdRrd#
  rRdrr#
  rddRr#
  rr#Rr#
#ddr#dr#
#d#r#dr#
RR#d#dr#
####d#d#
   #dd#
""")
    for y, v in ((25, 'q'), (26, 'w'), (27, 'q')):
        c.px((25, y, v), (26, y, '#'), (27, y, '.'))
    c.px((27, 28, '.'))
    return c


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
    # restes de l'ancienne main autour de la chaussette
    c.px((5, 28, '.'), (7, 26, '.'), (8, 26, '.'), (9, 26, '#'), (7, 27, '.'), (8, 27, '.'), (9, 27, '#'))
    return c
