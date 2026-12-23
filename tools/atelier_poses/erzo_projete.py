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
_JAMBE_BAS = serre(poly(src('erzo', '17_15'), [(0, 20), (18, 20), (20, 24), (10, 33), (0, 30)]))
_MAIN = serre(miroir(rect(src('erzo', '5_13'), 30, 13, 40, 20)))        # main molle, doigts vers la gauche
_MAIN[0, 8:] = list('##.')
_MAIN[1, 9:] = list('w#')
_MAIN[2, 10] = '#'


def _corps_vol(c, x, y):
    """Corps cambré de projete1/2, à dessiner AVANT la tête : petit torse rond et son croissant blanc, épaule proche, cou
    sombre qui passe derrière la mâchoire, bassin, départ des cuisses, bras éloigné qui pend dessous."""
    c.dessine(x, y, """
     ####RRr##
    #rRW#RRRrd#
 ####rRWWrRRRrdd#
 dddddrRRWrRRRdddd
 RRRRRRRRRRdrrRrdd
 ###rRRRRRRRRRRrdd#
    #rRRRRRRRRrrd#
    #ddrRRRRrrd##
   #rrd#dddddd#
  #rrdd# #rrd#
 #drrd# #rrd#
""")


@pose('erzon', 'projete1', "projeté en arrière : vole sur le dos, dos vers la droite, bras, jambes et dreads qui traînent vers la gauche, hurle de douleur", refs=('21_1', '17_17', '17_16'), touche=(23, 15))
def _():
    c = Toile(54, 34)
    c.met(_sombre(_JAMBE_BAS), 0, 16)
    c.met(_JAMBE_HAUT, 5, 8)
    c.met(_MAIN, 11, 0)
    # bras proche levé
    c.dessine(21, 3, """
 ##
rRR#
rRRr#
##RRr#
 #RRr#
  #RRr#
   #RR#
""")
    _corps_vol(c, 15, 10)
    _tete_vol(c, 29, 3)
    c.met(_sombre(_MAIN), 11, 21)
    c.dessine(20, 21, """
 #qd##
""")
    return c


@pose('erzon', 'projete2', "le même vol une fraction plus tard : bras, jambes et dreads ont bougé (à alterner avec projete1, en calant les deux sur `touche`)", refs=('21_1', '17_17'), touche=(22, 13))
def _():
    c = Toile(54, 34)
    c.met(_sombre(_JAMBE_BAS), 1, 17)
    c.met(_JAMBE_HAUT, 3, 9)
    c.met(_MAIN, 8, 2)
    # bras proche levé, un peu plus bas et plus tendu
    c.dessine(18, 4, """
 ##
 rr##
 RRRr#
 #RRRr#
  ##RRr#
    #RRr#
     #RRr#
""")
    _corps_vol(c, 15, 11)
    c.dessine(13, 13, """
 ##
 dd
 RR
 ##
""")
    t = Toile(54, 34)
    _tete_vol(t, 29, 3)
    # les pointes des dreads ondulent
    for y in range(22, 33):
        d = (y - 19) // 3
        l = t.g[y, 28:50].copy()
        t.g[y, 20:50] = '.'
        t.g[y, 28 - d:50 - d] = l
    t.g[:, :27][t.g[:, :27] != '.'] = '.'
    c.met(t.g, 0, 0)
    c.met(_sombre(_MAIN), 12, 22)
    c.dessine(20, 22, """
 #qd##
""")
    return c


@pose('erzon', 'projete3', "expulsé très fort : plié en deux, bassin en tête vers la droite, bras, jambes et dreads qui traînent ensemble vers la gauche, hurle", refs=('15_24', '17_15', '16_18'), touche=(27, 25))
def _():
    c = Toile(52, 48)
    # dreads de 17_17, retournées : le vent les rabat par-dessus la tête
    d = bascule(poly(src('erzo', '17_17'), [(6, 23), (27, 23), (27, 38), (6, 38)]))
    c.met(sans(serre(d), (0, 8, 8, 9)), 20, 0)
    c.dessine(18, 6, """
#dd
.#ddrrrrd#
  ##drrRRrrr
""")
    c.met(_sombre(_JAMBE_BAS), 4, 30)
    c.met(_sombre(_MAIN), 8, 7)
    c.dessine(18, 10, """
##
#r#
rrd
drd
##
""")
    c.met(_JAMBE_HAUT, 7, 22)
    # torse plié, dos rond, bassin, cuisse proche ; cuisse éloignée dessous
    c.dessine(17, 20, """
              rRRRr##
           WWrRRRRRrr#
           #WWRRRRRRr#
            #RRRRRRRr#
            #drRRRRrd#
      ##    #ddRRRRrd#
 #######    #drRRRRRrd#
 ddddrrr####ddrRdRRRRrd#
 RRRRRRRrrrrrRRrdRRRRrd#
 ####rRRRRRRRRRRrRRRrd#
     ##drrrRRRRrrrrdd#
       ##dddddddddd##
       #rrdd#######
      #rrd#
     #rrd#
""")
    t = poly(src('erzo', '15_24'), [(12, 3), (14, 2), (17, 0), (25, 0), (30, 6), (30, 10), (27, 12), (22, 11), (21, 13), (16, 13), (12, 10)])
    c.met(t, 9, 8)
    # yeux serrés de douleur
    c.dessine(21, 11, """
ddRRRrrrRr
drRRRRrRRR
###RR###RR
rRRRRRRRRR
###ooooOOd
""")
    # nuque, menton
    c.dessine(37, 14, """
RRRr
#Rrd
#rd#
#d#.
##..
..
..
""")
    c.dessine(24, 19, """
O#rr#Odr#dRR
#O###O#d#rRRRr##
 #####
""")
    # bras proche, sous le menton, jusqu'à la main
    c.met(_MAIN, 9, 16)
    c.dessine(19, 20, """
###
rRRr###
rRRRRRr##
##rRRRRRRr
  ##rrRRRr#
    ##drrd#
      ####
""")
    c.px((31, 3, 'd'), (18, 7, '#'), (22, 20, '#'), (23, 20, '#'))
    return c


def _main_levee():
    """Main ouverte levée de 16_19 (doigts vers le haut, pouce vers la gauche) et son poignet : l'avant-bras part en (8, 10)."""
    return serre(sans(rect(src('erzo', '16_19'), 6, 0, 15, 9), (15, 9, 15, 9)))


@pose('erzon', 'balaye1', "jambes fauchées : corps à l'horizontale au-dessus du sol, pieds partis en l'air vers la gauche, yeux écarquillés, bouche ouverte", refs=('21_1', '16_19'), touche=(9, 21))
def _():
    b = src('erzo', '21_1')
    c = Toile(46, 46)
    # jambe éloignée puis corps de 21_1 (tête, dreads, torse, jambe et bras proches)
    c.met(_sombre(poly(b, [(0, 0), (10, 0), (14, 12), (14, 15), (0, 15)])), 2, 21)
    # bras éloigné lancé vers le haut, de l'épaule à la main
    c.met(_sombre(_main_levee()), 9, 1)
    c.dessine(14, 10, """
  #rd#
  #rrd#
   #rrd#
   #rrd#
    #rrd#
    #rrd#
    #rrd#
    #rrd#
    #rrd#
    #rrd#
   #rrd#
   #rrd
  #rrd
  #rrd
""")
    c.met(sans(b, (28, 21, 36, 26), (12, 16, 17, 23)), 4, 12)
    c.dessine(21, 16, """
##dddrrRRRR
o#ddWWWrrrR
oOdWWWWWrRR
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
    c.px((20, 21, '#'), (18, 24, 'W'), (19, 24, 'W'), (20, 24, 'r'), (19, 25, 'W'), (24, 29, '.'), (25, 29, '#'), (26, 29, 'd'))
    c.dessine(12, 28, """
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
    # pointes des dreads
    c.dessine(29, 31, """
 #drRRr#rrd
 #drRr#rrd#
 #drrd#rrd#
 #drrd#rd#
  #drd#rd#
   #d##d#
    #.##
""")
    return c


@pose('erzon', 'ecrase1', "s'écrase sur le dos : dos et dreads aplatis au sol, bras étalés de chaque côté, jambes qui rebondissent en l'air, visage vers le ciel, hurle", refs=('16_5', '17_17', '21_1'), touche=(21, 19))
def _():
    b = src('erzo', '16_5')
    c = Toile(66, 46)
    # bras éloigné étalé au sol, derrière les jambes
    _main_au_sol(c, 8, 30)
    # tête vers le ciel
    _tete_vol(c, 34, 18)
    c.g[35:] = '.'
    # jambes de 16_5, un peu repliées (tibias vers l'avant), et bassin
    j = sans(rect(b, 0, 0, 18, 21), (12, 6, 18, 21), (17, 4, 18, 6), (0, 20, 6, 21))
    c.met(rect(j, 0, 13, 18, 21), 16, 13)
    c.met(rect(j, 0, 10, 18, 12), 15, 13)
    c.met(rect(j, 0, 0, 18, 9), 14, 13)
    c.px((23, 25, '#'), (23, 26, '#'))
    # torse cambré, cou, bras proche étalé devant les dreads
    c.dessine(22, 28, """
             .
  #R    ####
  #Rd##rRRWW##
 ##rRRRRRRRWWrd##
 #rRRRRRRRRRRRrdd#
 #rRRRRRRRRrdRRRR####
 #drRRRRRRRrdRRRRRRRRR
 ##ddrrrrrrrddrrrrrrrr
   ###################
""")
    # dreads écrasées, pointes étalées sur le sol
    c.dessine(44, 32, """
 RRRRrdRRRrRr#
 RRRrrdRRRRRr##
RRRRrdRRRRRRrrdd##
rrrrrddrrrrrdddddd##
####################
""")
    # main proche à plat, doigts vers la droite
    m = miroir(_bout_de_main())
    m[m == 'w'], m[m == 'q'] = 'W', 'w'
    c.met(serre(m), 42, 30)
    return c


def _corps_sur_dos(c, x, y, b=None):
    """Torse, tête et bras proche d'`ecrase1` (sans les jambes ni le bras éloigné), à plat sur le sol."""
    b = grille('erzon', 'ecrase1') if b is None else b
    c.met(poly(b, [(16, 18), (22, 17), (22, 12), (24, 4), (56, 4), (56, 24), (16, 24)]), x, y)


def _jambes_retombees(c, x, y):
    """Jambe éloignée allongée au sol, bout du pied vers le ciel ; jambe proche pliée, genou en l'air, pied à plat (sol = y + 23)."""
    loin = _JAMBE_HAUT.copy()
    for u, v in (('R', 'r'), ('W', 'w'), ('w', 'q'), ('G', 'g'), ('J', 'A'), ('r', 'd')):
        loin[_JAMBE_HAUT == u] = v
    c.dessine(x + 15, y + 18, """
###########
rrrrrrrrrrr
ddddddddddd
###########
""")
    c.met(rect(loin, 0, 0, 10, 10), x + 4, y + 13)
    c.dessine(x + 15, y + 8, """
   ####
  #RRRR##
  #RRRRRR#
 #RRr#RRRR##
 #Rr#.#rRRRR##
 #Rr#  #rRRRRR#
#RRr#  #drRRRRR
#Rr#    #drRRRR
#Rr#     #drRRR
          #drRR
           #rRR
""")
    c.met(serre(rect(src('erzo', '0_0'), 5, 26, 14, 32)), x + 11, y + 17)


@pose('erzon', 'sur_dos1', "étendu sur le dos après l'écrasement, un genou en l'air, l'autre jambe à plat, bras étalé, hurle vers le ciel", refs=('16_5', '0_0'))
def _():
    c = Toile(74, 30)
    _corps_sur_dos(c, 15, 1)
    _jambes_retombees(c, 7, 1)
    c.px((37, 14, '#'), (37, 15, 'R'), (38, 15, '#'), (37, 16, 'R'), (38, 16, 'R'), (39, 16, '#'), (37, 17, 'R'), (38, 17, 'R'))        # haut de la hanche fermé
    return c


@pose('erzon', 'sur_dos2', "étendu sur le dos : décolle la tête et les épaules en serrant les dents, appuyé sur une main", refs=('16_5', '0_0'))
def _():
    b = grille('erzon', 'ecrase1')
    c = Toile(74, 34)
    _corps_sur_dos(c, 15, 6, poly(b, [(16, 17), (30, 17), (30, 24), (16, 24)]))
    # épaules décollées, dreads qui retombent jusqu'au sol derrière la main
    c.dessine(32, 18, """
     #RRRRRR
    #RRRRRRRR
   #RRRRRRRRRR
  #RRRRRRRRRRRr
 ##RRRRRRRRRRRrr
#RRRRRRRRRRRRrrdd
RRRRRRRRRRRrrdddd#
RRRRRRRRRrrrdd###
RRRRRRrrrrdd##
rrrrrrddddd##
################
""")
    c.dessine(47, 20, """
rrRRRrrRRd
drrRRrrRRr#
#drrRRdrRRr#
##drrRRdrRRr##
 #ddrrRRddrRRr##
 ##ddrrrddrrRRrd#
  ##ddrrrddrrrddd##
   ##ddddd##ddddddd#
 ####################
""")
    c.met(poly(b, [(24, 4), (46, 4), (46, 16), (35, 18), (23, 18)]), 14, 2)
    c.dessine(38, 16, """
 #YYYYYYO#
.#WqWqW#YO#
.#WWWWW#OOo#
.##qWq#OOo#
  ####Ooo#
""")
    m = miroir(_bout_de_main())
    m[m == 'w'], m[m == 'q'] = 'W', 'w'
    c.met(serre(m), 47, 23)
    _jambes_retombees(c, 7, 6)
    c.px((36, 18, '#'), (36, 19, 'R'), (37, 19, 'R'), (38, 19, '#'))
    # finitions : pixels égarés, creux sous la tête, menton
    c.dessine(37, 16, """
.
.
#
""")
    c.dessine(52, 18, """
rRRRr
rRRr#
rRRrr#
""")
    c.px((45, 25, 'd'), (43, 26, '#'), (44, 26, 'd'), (45, 26, '#'), (46, 26, '#'))
    return c


def _main_haute():
    """Main de 18_4, bras tendu vers le haut : doigts et pouce bien visibles, poignet en bas (9 x 11)."""
    return serre(rect(src('erzo', '18_4'), 7, 0, 15, 10))


@pose('erzon', 'plaque1', "dos plaqué violemment contre un mur situé à droite : dreads écrasées contre le mur, un bras projeté en l'air, l'autre main à plat, tête renversée, bouche ouverte", refs=('16_18', '18_4'), touche=(15, 21))
def _():
    e = src('erzo', '16_18')
    c = Toile(38, 46)
    # main éloignée à plat contre le mur, à hauteur de hanche
    c.met(_sombre(bascule(_main_haute())), 20, 25)
    # jambes de 16_18 (la jambe pendante un peu ramenée vers l'avant), torse
    c.met(rect(e, 15, 20, 24, 32), -5, 6)
    c.met(rect(e, 0, 19, 12, 28), 1, 5)
    c.met(rect(e, 7, 14, 17, 20), 1, 5)
    # tête renversée qui hurle, bras proche levé devant les dreads écrasées
    c.dessine(8, 10, """
    ddrrrrr
   dRR##RRrr   #RRr#
   r##RRRRRRr #RRr#..
##ooo##RdRRRr#RRr##rd
##YYYYYOdRRr#RRr#rRr#
oYYYYYYYdrR#RRr#rRRrd
oYY####YddO#RRr#RRd#.
oY#rrr#YdO#RRrdrRr#rd
dO#drr#OOd#RRr#RRdrRd
dOY###OrddrRR#rRr#Rr#
 #OOOrWWrRRRr#RRdrRrd
 #oOdWRRRrRr#rRr#RRrd
 d#odRRRRRr##RRdrRrd#
 dd#dRRRRrr#rRr#RRd#.
 ddd#rRRrrd#RRd#Rrd#
   #ddrrrd##rr##rd#.
    ####rrd##drr#d#
         ###d#rrd#
            ##
""")
    c.met(_main_haute(), 20, 0)
    return c


@pose('erzon', 'plaque2', "sonné, encore collé au mur : la tête tombe sur la poitrine, les bras et les jambes pendent, les dreads restent écrasées contre le mur", refs=('26_14', '14_13'), touche=(11, 20))
def _():
    b = src('erzo', '26_14')
    c = Toile(40, 48)
    # jambes molles de 14_13, pointes des pieds vers le bas
    c.met(sans(rect(src('erzo', '14_13'), 0, 25, 21, 43), (12, 25, 16, 27)), 5, 0)
    # torse et bras éloigné de 26_14
    c.met(sans(rect(b, 0, 18, 12, 25), (7, 22, 12, 25)), 3, 2)
    # tête tombée sur la poitrine
    c.met(rect(b, 0, 0, 22, 17), 2, 2)
    # dreads étalées contre le mur, pointes en haut et en bas
    c.dessine(21, 5, """
     #
    #d
   #rd
 rd#rrd
 RrrRr#
 RrdRrd
 rr#Rrd
 dr#Rr#
 dRdRrd
 #RdRrd
 #RdRr#
 #rrRrd
 r#rRrd
 r#rRr#
 r##rrd
 rd#rd#
  #.#d
    ##
""")
    # épaule et bras proche qui pend, ventre qui rejoint les cuisses
    c.dessine(11, 20, """
      drRRr#
      dd#RRr#
  rRRRd##rRr#
  drRRRd##rRr#
   drRRd#.#rRd#
   .#RRd# ###
""")
    # main éloignée, molle
    c.dessine(4, 23, """
.. #wWw##
. ##wWw#
.#WqWw#...
.#WWww#...
. #qw#.
   ##.
""")
    c.met(poly(b, [(15, 23), (19, 23), (20, 25), (20, 30), (13, 30), (13, 26)]), 6, 2)
    c.px((16, 20, 'R'), (16, 21, 'R'))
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
    # bras éloigné d'une seule épaisseur, de l'épaule au poignet
    c.dessine(14, 16, """
 #rrrd##
#rrrd##
#rrrd#
rrd##
d##
""")
    # pli entre la fesse et la cuisse, reste gris dans les dreads
    c.px((28, 14, 'r'), (37, 18, 'd'), (36, 19, 'd'), (35, 20, 'd'), (35, 21, 'r'), (36, 20, 'r'), (34, 21, 'd'))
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


def _creux_du_cou(c, x, y):
    """Ferme le trou entre le bras éloigné, le menton et la poitrine."""
    c.dessine(x, y, """
#rRR
###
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
    # yeux serrés qui plongent vers le nez
    c.dessine(10, 11, """
 RRRRRRRR#
 R##RRR##R
 #RRRR#RR
""")
    _creux_du_cou(c, 14, 19)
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
    _creux_du_cou(c, 14, 19)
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
