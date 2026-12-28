"""Trousse du chapitre « La ferme » : accessoires de personnages, atelier de Voltage, casino sous la pluie, ferme (chargés par le script dans n'importe quel lieu)."""
import sys; from mobilier import *
m = Monde('ferme_objets', 6, couches=('normal',), volume=(2., 1.5)); P = Mobilier(m); m.zone('a', (-6, 0, -6), (6, 3, 6)); m.sol(-6, -6, 6, 6, 0, 'lino', '#8a8a92'); m.plafond(-6, -6, 6, 6, 3.); [m.mur(a, b, 3.) for a, b in (((-6, 6), (-6, -6)), ((-6, -6), (6, -6)), ((6, -6), (6, 6)), ((6, 6), (-6, 6)))]; m.lampe((0, 2.7, 0), force=2.)
FER, FERS, NO = '#9aa2b4', '#5a6278', '#14101c'
def cable(F, P_, r=.02, col='#1c1a26', n=6): F.tube(P_, r, n, 'plastique', col); return F
def vis(F, p, r=.03, d=(0, 0, .02), col=FER): F.cyl(p, tuple(np.add(p, d)), r, n=6, mat='metal', col=col)
# ── têtes, dos, mains ──
@meuble(None)
def licorne():
    """Serre-tête licorne (os tete)."""
    F = Forme(); F.tube([(math.cos(a) * .245, math.sin(a) * .3, 0) for a in np.linspace(.15, math.pi - .15, 15)], .022, 7, 'tissu', '#f2dbe8'); F.tour((0, .29, .03), [(.045, 0), (.034, .07), (.02, .16), (.002, .26)], 9, 'uni', '#ffe6a8', lueur=.25); [F.tube([(math.cos(a) * (.047 - .013 * h), .29 + h * .1 + .012 * math.sin(a), .03 + math.sin(a) * (.047 - .013 * h)) for a in np.linspace(0, 6.28, 9)], .006, 4, 'uni', '#e58ab8') for h in (.3, .9, 1.5)]
    for s in (-1, 1): F.mail([(s * .1, .28, .0), (s * .2, .22, .0), (s * .19, .39, -.01), (s * .15, .27, .04)], [(0, 1, 2), (0, 2, 1), (0, 3, 2), (1, 2, 3), (0, 2, 3), (1, 3, 2)], 'velours', '#f2dbe8', False)
    return F
@meuble(None)
def frange(col='#3f5688'):
    """Mèches en bataille devant les yeux (os tete)."""
    F = Forme(); q = np.random.default_rng(4)
    for i, x in enumerate(np.linspace(-.17, .17, 8)):
        z = math.sqrt(max(.02, .235 ** 2 - x * x)); L = .24 + .05 * math.sin(i * 2.3); F.tube([(x * .7, .33, z * .55), (x * .95, .25, z + .015), (x * 1.05 + q.uniform(-.02, .02), .31 - L * .8, z + .03), (x * 1.02 + q.uniform(-.03, .03), .31 - L, z + .012)], [.035, .034, .026, .004], 6, 'uni', nuance(col, .85 + .1 * (i % 3)))
    return F
@meuble(None)
def queue_poisson(col='#5fa8d8'):
    """Queue de poisson (os bassin), part vers l'arrière."""
    F = Forme(); F.tube([(0, -.02, -.1), (0, -.08, -.26), (0, -.24, -.42), (0, -.34, -.62), (0, -.3, -.82)], [.075, .07, .055, .038, .02], 9, 'uni', col); [F.tube([(math.sin(a) * .07, -.09 + .03 * math.cos(a) - k * .07, -.27 - k * .1) for a in np.linspace(-1.4, 1.4, 5)], .008, 4, 'uni', '#cfeaf6') for k in range(4)]
    F.mail([(0, -.3, -.78), (.26, -.08, -1.02), (.14, -.2, -1.06), (0, -.24, -.98), (-.14, -.2, -1.06), (-.26, -.08, -1.02), (.2, -.36, -1.0), (-.2, -.36, -1.0)], [t for a in ((0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 6, 3), (0, 3, 7)) for t in (a, a[::-1])], 'uni', '#8fd0ee', False); return F
@meuble(None)
def joues(col='#6fb8ff'): F = Forme(); [F.boule((s * .115, .075, .205), (.036, .02, .012), 8, 'uni', col, lueur=.45) for s in (-1, 1)]; return F
@meuble(None)
def epaule_robot():
    """Plaque d'épaule et moteur (os bras_G)."""
    F = Forme(); F.boule((0, 0, 0), (.1, .1, .1), 11, 'metal', FER); F.cyl((.05, 0, 0), (.1, 0, 0), .05, n=10, mat='metal', col='#c98a3a'); [vis(F, (math.cos(a) * .07, math.sin(a) * .07, .07), .012) for a in (0, 2.1, 4.2)]; cable(F, [(0, .06, -.05), (-.08, .12, -.1), (-.18, .02, -.12)], .014, '#c2303e'); return F
@meuble(None)
def avant_robot(L=.26):
    """Avant-bras mécanique (os avant_G), le long de -y au repos redressé."""
    F = Forme(); F.cyl((0, .02, 0), (0, -L * .5, 0), .062, .07, 10, 'metal', FER); F.cyl((0, -L * .5, 0), (0, -L, 0), .07, .05, 10, 'metal_peint', '#c98a3a'); [F.cyl((math.cos(a) * .078, .0, math.sin(a) * .078), (math.cos(a) * .07, -L, math.sin(a) * .07), .012, n=6, mat='metal', col=FERS) for a in (0, 2.1, 4.2)]; F.boule((0, -.05, .07), .02, 7, 'uni', '#ff8a3a', lueur=.9)
    for s in (-1, 0, 1): F.tube([(s * .035, -L, 0), (s * .065, -L - .07, .02), (s * .045, -L - .14, .035)], [.018, .016, .01], 6, 'metal', FER)
    return F
@meuble(None)
def pince():
    """Pince mécanique de Voltage (os avant_D)."""
    F = Forme(); F.cyl((0, .05, 0), (0, -.26, 0), .085, .1, 11, 'metal', FERS); F.cyl((0, -.26, 0), (0, -.36, 0), .13, .13, 12, 'metal_peint', '#d8742a'); F.boule((0, -.4, 0), .1, 11, 'metal', FER)
    for s in (-1, 1): F.prisme([(s * .02, -.4), (s * .2, -.5), (s * .24, -.72), (s * .1, -.92), (s * .04, -.86), (s * .13, -.7), (s * .1, -.56)][::s], .09, 'metal', FER, 'z'); F.cyl((s * .07, -.42, -.07), (s * .07, -.42, .07), .035, n=9, mat='metal', col='#c98a3a')
    [cable(F, [(math.cos(a) * .1, -.3, math.sin(a) * .1), (math.cos(a) * .15, -.1, math.sin(a) * .15), (math.cos(a) * .09, .06, math.sin(a) * .09)], .013, c) for a, c in ((1., '#c2303e'), (2.4, '#e0b84a'), (4.4, '#1c1a26'))]; F.boule((0, -.31, .13), .025, 8, 'uni', '#7bf0ff', lueur=1.); return F
@meuble(None)
def dos_voltage():
    """Batterie dorsale et départs de câbles (os torse)."""
    F = Forme(); F.boite((0, .06, -.2), (.34, .4, .16), 'metal_peint', '#4a4f62', .03); [F.boite((x, .08, -.285), (.08, .26, .02), 'uni', '#7bf0ff', .004, lueur=.6) for x in (-.09, .09)]; [F.cyl((x, y, -.27), (x * 1.3, y, -.36), .035, n=9, mat='metal', col=FER) for x in (-.13, .13) for y in (-.06, .2)]
    [cable(F, [(x, y, -.34), (x * 2.6, y + .16, -.5), (x * 3.6, y - .2, -.52), (x * 3., y - .62, -.44)], [.028, .026, .022, .014], c) for x, y, c in ((-.13, .2, '#1c1a26'), (.13, .2, '#c2303e'), (-.13, -.06, '#e0b84a'), (.13, -.06, '#1c1a26'))]; return F
@meuble(None)
def queue_prise():
    """Queue électrique terminée par une prise (os bassin)."""
    F = Forme(); Q = [(0, 0, -.1), (.02, -.12, -.36), (.12, -.4, -.6), (.24, -.5, -.92), (.2, -.3, -1.2), (.06, -.04, -1.32)]; F.tube(Q, [.05, .045, .04, .035, .032, .03], 8, 'plastique', '#1c1a26'); F.boite((.03, .04, -1.36), (.15, .15, .13), 'plastique', '#e0b84a', .03, (-40, 0, 0)); [F.cyl((.03 + s * .035, .1, -1.41), (.03 + s * .035, .2, -1.49), .012, n=6, mat='metal', col=FER) for s in (-1, 1)]; return F
@meuble(None)
def tignasse(col='#c9c6cf'):
    """Cheveux gris en pétard (os tete)."""
    F = Forme(); q = np.random.default_rng(7); F.boule((0, .2, -.045), (.262, .23, .235), 14, 'uni', nuance(col, .8), bruit=.1, graine=2)
    for i in range(34): a, h = i * 2.4, .1 + .9 * (i / 34); d = np.array((math.cos(a) * math.sqrt(1 - h * h), h, math.sin(a) * math.sqrt(1 - h * h))); d[2] -= .25; d /= np.linalg.norm(d); (d[2] < .55 or h > .7) and F.tube([tuple(np.array((0, .19, -.04)) + d * .19), tuple(np.array((0, .2, -.04)) + d * .31), tuple(np.array((0, .23, -.05)) + d * q.uniform(.38, .5))], [.06, .04, .003], 5, 'uni', nuance(col, q.uniform(.82, 1.08)))
    return F
@meuble(None)
def loupes():
    """Lunettes d'atelier (os tete)."""
    F = Forme(); [(F.cyl((s * .085, .115, .175), (s * .085, .115, .255), .07, .075, 14, 'metal', '#c98a3a'), F.cyl((s * .085, .115, .25), (s * .085, .115, .262), .058, n=14, mat='uni', col='#ffb45a', lueur=.75)) for s in (-1, 1)]; F.tube([(math.cos(a) * .235, .13, math.sin(a) * .215 - .01) for a in np.linspace(-3.6, .5, 13)], .018, 5, 'cuir', '#3a2a24'); return F
@meuble(None)
def noires(col='#0c0a14', cadre='#1c1a26'):
    """Lunettes de soleil (os tete)."""
    F = Forme(); [F.boite((s * .09, .115, .222), (.155, .1, .02), 'glace', col, .02, (0, s * 14, 0)) for s in (-1, 1)]; F.boite((0, .135, .235), (.05, .018, .015), 'metal', cadre, 0); [F.boite((s * .195, .13, .1), (.015, .024, .24), 'metal', cadre, 0, (0, s * -8, 0)) for s in (-1, 1)]; return F
@meuble(None)
def etoiles():
    """Lunettes en étoile de Disco (os tete)."""
    F = Forme()
    for s in (-1, 1):
        e = [(math.cos(a) * r, math.sin(a) * r) for i, a in enumerate(np.arange(10) * math.pi / 5 + math.pi / 2) for r in ((.1, .048)[i % 2],)]
        with F.la((s * .095, .115, .222), (0, s * 14, 0)): F.prisme(e, .02, 'uni', '#ff5ab0', 'z', lueur=.12)
    F.boite((0, .12, .235), (.05, .016, .012), 'metal', '#ffe08a', 0); return F
@meuble(None)
def houppe(col='#ffe45a'):
    """Banane de pop star (os tete)."""
    F = Forme(); F.boule((0, .24, -.05), (.25, .2, .24), 13, 'uni', nuance(col, .85), bruit=.08, graine=5); [F.tube([(x, .33, .1), (x * 1.15, .5 - abs(x) * .5, .2), (x * 1.1, .56 - abs(x) * .6, .05), (x * .8, .46, -.15), (x * .7, .3, -.26)], [.05, .075, .075, .06, .02], 7, 'uni', nuance(col, .92 + .07 * (i % 2))) for i, x in enumerate((-.14, -.07, 0, .07, .14))]; [F.tube([(s * .23, .22, .02), (s * .26, .06, .0), (s * .22, -.08, -.04)], [.05, .045, .01], 6, 'uni', nuance(col, .85)) for s in (-1, 1)]; return F
@meuble(None)
def col_paillettes():
    """Grand col et épaulettes brillantes (os torse)."""
    F = Forme(); [F.boule((s * .2, .2, 0), (.1, .055, .11), 10, 'uni', '#e8b52a', lueur=.0) for s in (-1, 1)]; [F.mail([(s * .02, .16, .14), (s * .2, .27, .06), (s * .19, .08, .16)], [(0, 1, 2), (0, 2, 1)], 'uni', '#e04a98', False, lueur=.0) for s in (-1, 1)]; [F.boule((s * .2 + math.cos(a) * .09, .21 + .02 * math.sin(a * 3), math.sin(a) * .1), .013, 5, 'uni', '#ffffff', lueur=.35) for s in (-1, 1) for a in np.arange(7) * .9]; return F
@meuble(None)
def queue_meca():
    """Queue mécanique segmentée de Lævateinn (os bassin)."""
    F = Forme(); Q = [np.array(p) for p in ((0, 0, -.12), (.03, -.05, -.32), (.09, -.18, -.52), (.18, -.26, -.76), (.26, -.18, -1.), (.28, .04, -1.2), (.22, .28, -1.3), (.12, .5, -1.24))]
    for i, (a, b) in enumerate(zip(Q[:-1], Q[1:])): r = .075 - .006 * i; F.cyl(tuple(a), tuple(b), r, r * .86, 9, 'metal', (FER, FERS)[i % 2]); F.boule(tuple(b), r * .8, 8, 'metal', '#c2303e' if i % 2 else FERS)
    F.tour(tuple(Q[-1]), [(.06, 0), (.085, .1), (.0, .34)], 6, 'metal', '#d5dae6'); return F
@meuble(None)
def casquette(col='#3d4438'):
    """Casquette d'officier (os tete)."""
    F = Forme(); F.tour((0, .24, 0), [(.232, -.03), (.236, .03), (.275, .09), (.265, .115), (0, .135)], 18, 'tissu', col); F.cyl((0, .215, 0), (0, .26, 0), .242, n=18, mat='uni', col='#1c1f1a'); F.mail([(math.cos(a) * r, .215 - (r - .24) * .5, math.sin(a) * r) for r in (.232, .33) for a in np.linspace(.45, 2.69, 10)], [t for i in range(9) for t in ((i, i + 1, i + 11), (i, i + 11, i + 10), (i, i + 11, i + 1), (i, i + 10, i + 11))], 'plastique', '#14141a'); F.boule((0, .295, .258), (.028, .03, .012), 8, 'metal', '#d8b06a'); return F
@meuble(None)
def gilet(col='#4a523f'):
    """Gilet militaire (os torse)."""
    F = Forme(); F.tour((0, -.14, 0), [(.175, 0), (.19, .06), (.19, .24), (.15, .33)], 14, 'tissu', col, dur=60); [F.boite((x, -.05, .175), (.085, .1, .05), 'tissu', nuance(col, .8), .012) for x in (-.1, 0, .1)]; [F.boite((x, -.0, .203), (.085, .03, .012), 'tissu', nuance(col, .65), .004) for x in (-.1, 0, .1)]; [F.tube([(s * .09, .17, .13), (s * .11, .235, 0), (s * .09, .16, -.13)], .024, 6, 'cuir', '#26281f') for s in (-1, 1)]; F.boite((-.09, .1, .172), (.07, .045, .012), 'uni', '#e2e6d6', .003); F.boite((0, .02, -.19), (.24, .28, .07), 'metal_peint', nuance(col, .8), .025); F.cyl((.09, .17, -.19), (.09, .42, -.2), .007, n=5, mat='metal', col=NO); return F
@meuble(None)
def bandeau_oeil():
    """Pansement sur l'œil gauche (os tete)."""
    F = Forme(); F.tube([(math.cos(a) * .238, .13 + .1 * math.cos(a), math.sin(a) * .222) for a in np.linspace(0, 6.283, 21)], .013, 5, 'tissu', '#cfc4b4', bouts=False); F.boite((.09, .115, .222), (.13, .1, .02), 'tissu', '#d8cdbd', .02, (0, 14, 0)); return F
@meuble(None)
def bandes(col='#efe9dc'): F = Forme(); [F.cyl((0, -.02 - i * .034, 0), (0, -.052 - i * .034, 0), .047 + .004 * (i % 2), n=9, mat='tissu', col=nuance(col, .94 + .06 * (i % 2)), plat=False) for i in range(5)]; F.tube([(.045, -.15, 0), (.07, -.22, .02), (.06, -.29, .01)], [.016, .014, .003], 4, 'tissu', col); return F
@meuble(None)
def tenue_neuve():
    """Le nouvel uniforme d'Ashura : col haut, bandoulière violette, ceinture (os torse)."""
    F = Forme(); F.tour((0, .12, 0), [(.15, 0), (.17, .05), (.155, .16), (.135, .155), (.13, .04)], 14, 'cuir', '#14121c'); F.tube([(-.15, .2, .1), (-.03, .05, .175), (.12, -.12, .15), (.19, -.18, 0), (.1, -.05, -.17), (-.08, .15, -.15), (-.15, .2, .02)], .026, 6, 'cuir', '#8a5ae0', bouts=False); [F.boite((x, y, z), (.05, .05, .02), 'metal', '#d5dae6', .006) for x, y, z in ((-.03, .05, .195), (.075, -.07, .18))]; [F.boule((s * .19, .15, 0), (.085, .05, .1), 10, 'cuir', '#1f1b2c') for s in (-1, 1)]; [F.boite((s * .19, .2, 0), (.09, .012, .02), 'uni', '#b48aff', .003, lueur=.5) for s in (-1, 1)]; return F
@meuble(None)
def crane(t=1.):
    """Porte-bonheur en tête de mort."""
    F = Forme(); F.boule((0, 0, 0), (.05, .048, .045), 11, 'uni', '#f2ecdf'); F.boite((0, -.042, .012), (.052, .034, .05), 'uni', '#e6dccb', .01); [F.boule((s * .02, .002, .038), (.013, .015, .012), 7, 'uni', NO) for s in (-1, 1)]; [F.boite((x, -.05, .038), (.004, .02, .004), 'uni', NO, 0) for x in (-.012, 0, .012)]; F.tube([(0, .046, 0), (.015, .1, 0), (0, .16, 0), (-.015, .1, 0), (0, .046, 0)], .006, 5, 'cuir', '#8a5ae0'); return F
# ── armes et outils ──
@meuble(None)
def hache():
    """Hache de combat : manche le long de +y, tranchant vers +x."""
    F = Forme(); F.cyl((0, -.08, 0), (0, .86, 0), .02, .024, 8, 'bois', '#4a3a34'); [F.cyl((0, y, 0), (0, y + .05, 0), .028, n=8, mat='cuir', col='#26281f') for y in (.0, .08, .16)]; F.prisme([(-.02, .62), (.12, .6), (.27, .5), (.33, .7), (.29, .9), (.12, .8), (-.02, .8)], .036, 'metal', '#8a93a4', 'z'); F.prisme([(.25, .52), (.275, .5), (.335, .7), (.295, .9), (.27, .88), (.3, .7)], .02, 'metal', '#e6ecf6', 'z'); F.prisme([(-.16, .71), (-.02, .66), (-.02, .77)], .03, 'metal', '#8a93a4', 'z'); return F
@meuble(None)
def grenade(): F = Forme(); F.cyl((0, -.06, 0), (0, .06, 0), .034, n=10, mat='metal_peint', col='#c9ced8'); [F.cyl((0, y, 0), (0, y + .012, 0), .036, n=10, mat='uni', col='#1c1f1a') for y in (-.03, .02)]; F.cyl((0, .06, 0), (0, .09, 0), .02, n=8, mat='metal', col=FERS); F.boite((.03, .05, 0), (.014, .1, .02), 'metal', FER, .003); F.boule((0, 0, .034), .01, 6, 'uni', '#ff4a3a', lueur=1.); return F
@meuble(None)
def ciseaux(ouvert=1):
    F = Forme(); a = 16 if ouvert else 2
    for s in (-1, 1):
        with F.la((0, 0, s * .004), (0, 0, s * a)): F.prisme([(-.012, -.02), (.012, -.02), (.014, .1), (0, .22)] if s > 0 else [(-.012, -.02), (.012, -.02), (0, .22), (-.014, .1)], .006, 'metal', '#d5dae6', 'z'); F.tube([(math.cos(t) * .034 + s * .02, -.075 + math.sin(t) * .045, 0) for t in np.linspace(0, 6.283, 11)], .009, 5, 'plastique', '#c2505a', bouts=False)
    F.cyl((0, 0, -.012), (0, 0, .012), .01, n=7, mat='metal', col=FERS); return F
@meuble(None)
def baguette(): F = Forme(); F.cyl((0, -.3, 0), (0, .42, 0), .022, .014, 8, 'bois', '#ffe08a'); F.cyl((0, -.3, 0), (0, -.12, 0), .028, n=8, mat='tissu', col='#ff5ab0'); F.boule((0, .43, 0), .024, 8, 'uni', '#ffffff', lueur=.8); return F
@meuble(None)
def burette(): F = Forme(); F.tour((0, 0, 0), [(.1, 0), (.1, .1), (.03, .2), (.02, .24)], 12, 'metal_peint', '#c2303e'); F.tube([(0, .22, 0), (.02, .32, 0), (.13, .4, 0)], [.014, .011, .006], 6, 'metal', '#d8b06a'); F.tube([(-.08, .1, 0), (-.17, .14, 0), (-.15, .24, 0), (-.03, .22, 0)], .012, 6, 'metal', FERS); return F
# ── l'atelier de Voltage ──
@meuble()
def etabli(l=2.4):
    F = Forme(); F.boite((0, .84, 0), (l, .09, .8), 'bois', '#8a6246', .016, bois=0); [F.boite((x, .4, z), (.1, .8, .1), 'bois', '#5d4638', .012, bois=1) for x in (-l / 2 + .12, l / 2 - .12) for z in (-.3, .3)]; F.boite((0, .22, 0), (l - .3, .04, .6), 'bois', '#6d4a3c', .008, bois=0); F.boite((-l / 2 + .3, .97, .3), (.2, .16, .26), 'metal_peint', '#4a6a7a', .02); F.cyl((-l / 2 + .3, .97, .42), (-l / 2 + .3, .97, .62), .018, n=7, mat='metal', col=FER); F.cyl((-l / 2 + .2, .97, .6), (-l / 2 + .4, .97, .6), .012, n=6, mat='metal', col=FER)
    [F.cyl((x, .885, z), (x, .885 + h, z), r, n=10, mat='metal', col=c) for x, z, h, r, c in ((.1, -.1, .06, .07, '#c98a3a'), (.32, .12, .12, .04, FER), (.5, -.2, .04, .1, FERS), (.75, .1, .16, .05, '#c2303e'))]; [cable(F, [(.6 + .3 * math.cos(a) * k, .9 + .02 * k, -.05 + .14 * math.sin(a) * k) for a in np.linspace(0, 6.28, 14)], .013, c) for k, c in ((.6, '#1c1a26'), (.45, '#c2303e'))]; F.boite((-.15, .9, .2), (.28, .02, .06), 'metal', FER, .004, (0, 24, 0)); F.boite((-.4, .9, -.1), (.4, .012, .3), 'papier', '#8fb4d8', 0, (0, -8, 0)); [F.boite((x, .43 - .1 * (i % 2), 0), (.4, .3, .4), 'metal_peint', ('#5a6a5a', '#6a5a4a', '#4a5468')[i % 3], .01) for i, x in enumerate(np.arange(-l / 2 + .5, l / 2 - .3, .5))]; return F
@meuble('propre')
def tapis_roulant(l=3.2):
    F = Forme(); F.boite((0, .7, 0), (l, .1, .7), 'plastique', '#1f1c28', .04); [F.cyl((x, .7, -.36), (x, .7, .36), .07, n=10, mat='metal', col=FER) for x in np.linspace(-l / 2, l / 2, 9)]; [F.boite((0, .73, z), (l + .1, .12, .05), 'metal_peint', '#d8a02e', .01) for z in (-.39, .39)]; [F.boite((x, .34, z), (.08, .68, .08), 'metal_peint', '#4a5468', .01) for x in (-l / 2 + .2, 0, l / 2 - .2) for z in (-.32, .32)]; F.boite((l / 2 - .1, .95, .5), (.3, .4, .12), 'metal_peint', '#4a5468', .02); [F.cyl((l / 2 - .1, y, .56), (l / 2 - .1, y, .59), .035, n=10, mat='uni', col=c, lueur=.7) for y, c in ((1.04, '#4ae08a'), (.9, '#ff4a3a'))]
    [(F.boite((x, .83, 0), (.24, .16, .2), 'metal', c, .02), F.boule((x, .96, .02), .075, 8, 'metal', c), [F.boule((x + s * .028, .97, .09), .013, 6, 'uni', '#7bf0ff', lueur=.8) for s in (-1, 1)], [F.cyl((x + s * .13, .86, 0), (x + s * .17, .78, .03), .02, n=6, mat='metal', col=FERS) for s in (-1, 1)]) for x, c in ((-1.1, FER), (-.3, '#c98a3a'), (.6, FER))]; F.solide((0, .5, 0), (l, 1., .9)); return F
@meuble(None)
def bras_usine():
    """Bras articulé suspendu au plafond (origine au plafond, 3,4 m)."""
    F = Forme(); F.cyl((0, 0, 0), (0, -.24, 0), .2, .14, 12, 'metal_peint', '#d8742a'); F.cyl((0, -.24, 0), (.42, -.9, 0), .075, .06, 9, 'metal_peint', '#d8742a'); F.boule((.42, -.9, 0), .1, 10, 'metal', FERS); F.cyl((.42, -.9, 0), (.06, -1.4, .1), .055, .045, 9, 'metal_peint', '#d8742a'); F.boule((.06, -1.4, .1), .07, 9, 'metal', FERS); [F.tube([(.06, -1.42, .1), (.06 + s * .1, -1.52, .1), (.06 + s * .05, -1.64, .1)], [.02, .018, .008], 6, 'metal', FER) for s in (-1, 1)]; cable(F, [(.1, -.1, .1), (.6, -.6, .16), (.5, -1., .12), (.12, -1.34, .16)], .018); return F
@meuble(None)
def cables_plafond(l=4., n=5, graine=0): F = Forme(); q = np.random.default_rng(graine); [cable(F, [(-l / 2 + l * t, -q.uniform(.5, 1.1) * k * 4 * t * (1 - t) - .03, (i - n / 2) * .16 + .1 * math.sin(t * 6 + i)) for t in np.linspace(0, 1, 9)], q.uniform(.012, .028), ('#1c1a26', '#c2303e', '#1c1a26', '#e0b84a', '#3a5a86')[i % 5], 5) for i in range(n) for k in (q.uniform(.5, 1.),)]; return F
@meuble(None)
def cables_sol(l=3., graine=0): F = Forme(); q = np.random.default_rng(graine); [cable(F, [(-l / 2 + l * t, .02, .16 * i - .2 + .22 * math.sin(t * 5 + i * 2 + graine)) for t in np.linspace(0, 1, 9)], .018, c, 5) for i, c in enumerate(('#1c1a26', '#c2303e', '#e0b84a'))]; return F
@meuble()
def maquette():
    """Ville miniature en cours de montage."""
    F = Forme(); q = np.random.default_rng(5); F.boite((0, .74, 0), (1.3, .06, .9), 'bois', '#6d4a3c', .01, bois=0); [F.boite((x, .36, z), (.07, .72, .07), 'bois', '#4a3a34', 0) for x in (-.58, .58) for z in (-.38, .38)]; F.boite((0, .78, 0), (1.2, .02, .8), 'uni', '#6a8a6a', 0); [(F.boite((x, .79 + h / 2, z), (.13, h, .13), 'uni', c, .004), F.mail([(x - .08, .79 + h, z - .08), (x + .08, .79 + h, z - .08), (x + .08, .79 + h, z + .08), (x - .08, .79 + h, z + .08), (x, .87 + h, z)], [(0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0)], 'uni', '#8a3a44', False)) for x in np.arange(-.5, .56, .2) for z in (-.28, .02, .28) for h, c in ((q.uniform(.08, .26), ('#e2d0b8', '#8ea2c8', '#d59a92', '#d8a868')[int(q.integers(4))]),) if q.random() < .8]; return F
@meuble()
def baie(): F = Forme(); F.boite((0, 1., 0), (1., 2., .5), 'metal_peint', '#3a4050', .02); [F.boite((x, 1.62, .255), (.36, .28, .02), 'uni', c, 0, lueur=.8) for x, c in ((-.22, '#1f5a4a'), (.22, '#5a3a1a'))]; [F.boite((-.4 + .1 * k, 1.62 + .08 * math.sin(k * 1.7), .268), (.09, .012, .004), 'uni', '#7bf0c8', 0, lueur=1.) for k in range(4)]; [F.cyl((-.36 + .18 * (i % 5), 1.26 - .14 * (i // 5), .25), (-.36 + .18 * (i % 5), 1.26 - .14 * (i // 5), .28), .035, n=8, mat='uni', col=('#ff4a3a', '#4ae08a', '#e0b84a')[i % 3], lueur=.7 * (i % 4 == 0)) for i in range(15)]; F.cyl((.28, .5, .25), (.28, .5, .34), .13, n=14, mat='plastique', col='#1c1a26'); [F.boite((.28 + s * .04, .5, .345), (.02, .05, .01), 'metal', '#d8b06a', 0) for s in (-1, 1)]; cable(F, [(-.3, .3, .26), (-.36, .05, .4), (-.7, .02, .7)], .03, '#c2303e'); return F
@meuble('propre')
def chariot():
    """Chariot à treuil : plateau, poignée vers -z (on pousse vers +z), roues à part."""
    F = Forme(); F.boite((0, .36, .1), (.82, .07, 1.7), 'metal_peint', '#4a6a7a', .02); F.boite((0, .4, .1), (.76, .03, 1.6), 'bois', '#7a5a46', .006, bois=2, decoupe=.6); [F.boite((s * .41, .42, .1), (.04, .1, 1.7), 'metal_peint', '#d8a02e', .008) for s in (-1, 1)]; F.tube([(-.36, .38, -.74), (-.36, 1.0, -.94), (.36, 1.0, -.94), (.36, .38, -.74)], .024, 8, 'metal', FER); F.cyl((-.3, 1.0, -.94), (.3, 1.0, -.94), .034, n=8, mat='tissu', col='#c2303e')
    F.boite((.28, .56, -.55), (.24, .3, .26), 'metal_peint', '#d8742a', .03); F.cyl((.02, .58, -.55), (.18, .58, -.55), .09, n=12, mat='metal', col=FERS); [F.cyl((.03 + .025 * i, .58, -.55), (.05 + .025 * i, .58, -.55), .1, n=10, mat='plastique', col='#1c1a26') for i in range(5)]; F.cyl((-.3, .38, -.6), (-.3, 1.5, -.6), .03, n=8, mat='metal', col=FERS); F.tube([(-.3, 1.46, -.6), (-.1, 1.62, -.4), (.0, 1.6, -.1)], .026, 7, 'metal', FERS); cable(F, [(0, 1.6, -.1), (.02, 1.2, -.25), (.1, .66, -.5)], .008, '#cfd3e2', 4)
    [F.boite((x, .28, z), (.06, .14, .08), 'metal', FERS, 0) for x in (-.33, .33) for z in (-.6, .8)]; F.solide((0, .45, .1), (.8, .6, 1.8)); return F
@meuble(None)
def roue(): F = Forme(); F.cyl((-.035, 0, 0), (.035, 0, 0), .15, n=16, mat='plastique', col='#24222e'); F.cyl((-.042, 0, 0), (.042, 0, 0), .07, n=10, mat='metal', col='#d8a02e'); [F.boite((0, math.sin(a) * .1, math.cos(a) * .1), (.076, .03, .08), 'metal', FERS, 0, (math.degrees(-a), 0, 0)) for a in np.arange(4) * math.pi / 2]; return F
@meuble(None)
def bache(col='#6a7f8a'):
    """Bâche sur un corps couché (le long de z, tête vers -z), posée à y=0."""
    F = Forme(); xs, zs = np.linspace(-.5, .5, 13), np.linspace(-.95, .95, 21); H = lambda x, z: (.36 * math.exp(-(x / .24) ** 2) * (1. if z > -.45 else .9) * (.9 + .1 * math.cos(z * 5)) + .06 * math.exp(-((x - .18) / .1) ** 2) * (z > 0)) * min(1, (.97 - abs(z)) * 6) - .09 * (abs(x) > .42) + .012 * math.sin(x * 31 + z * 17); V = [(x, H(x, z) + .02, z) for z in zs for x in xs]; F.mail(V, [t for j in range(20) for i in range(12) for a in (j * 13 + i,) for t in ((a, a + 13, a + 14), (a, a + 14, a + 1), (a, a + 14, a + 13), (a, a + 1, a + 14))], 'tissu', col, angle=70); return F
@meuble(None)
def bache_pliee(): F = Forme(); [F.boite((0, .03 + .05 * i, 0), (.6 - .04 * i, .05, .42 - .03 * i), 'tissu', nuance('#6a7f8a', .9 + .06 * i), .02, (0, 4 * i, 0)) for i in range(3)]; return F
@meuble(None)
def sweat(col='#a9c8ee'): F = Forme(); coussin(F, (0, .06, 0), (.4, .12, .28), col=col, gonfle=.6); F.tube([(-.18, .06, .1), (-.3, .05, .02), (-.22, .1, -.1)], [.045, .04, .03], 7, 'tissu', nuance(col, .92)); F.boite((.05, .125, 0), (.12, .006, .08), 'uni', '#e989b8', 0); return F
@meuble()
def armoire_outils(): F = Forme(); F.boite((0, 1.1, 0), (1.5, 1.5, .1), 'bois', '#6d5a46', .012, bois=0); [(F.cyl((x, 1.6, .07), (x, 1.6 - h, .07), .014, n=6, mat='bois', col='#8a5a34'), F.boite((x, 1.62, .08), (.12, .06, .04), 'metal', FER, .006)) for x, h in ((-.6, .36), (-.4, .3), (-.2, .42))]; [F.tube([(x + math.cos(a) * .06, 1.55 + math.sin(a) * .06, .07) for a in np.linspace(.6, 5.7, 10)], .014, 5, 'metal', FER) for x in (.1, .3, .5)]; [F.cyl((x, 1.5, .07), (x, 1.15, .07), .013, n=5, mat='metal', col=FER) for x in (.1, .3, .5)]; [cable(F, [(x + math.cos(a) * .13, .75 + math.sin(a) * .17, .08 + .01 * a) for a in np.linspace(0, 12.5, 26)], .014, c, 5) for x, c in ((-.45, '#c2303e'), (0, '#1c1a26'), (.45, '#e0b84a'))]; F.boite((0, .32, .06), (1.5, .1, .3), 'bois', '#5d4638', .01); return F
@meuble(None)
def cable_vif(l=1.):
    """Tronçon de câble vivant, le long de +z, longueur 1."""
    F = Forme(); F.cyl((0, 0, 0), (0, 0, l), 1., n=7, mat='plastique', col='#1c1a26'); [F.cyl((0, 0, z), (0, 0, z + .06), 1.15, n=7, mat='metal', col='#d8a02e') for z in (.2, .7)]; return F
@meuble(None)
def gyrophare(): F = Forme(); F.cyl((0, 0, 0), (0, .04, 0), .09, n=12, mat='metal_peint', col='#2a2f3a'); F.tour((0, .04, 0), [(.07, 0), (.07, .09), (.03, .13), (0, .135)], 12, 'uni', '#ff8a2a', lueur=1.); return F
# ── casino ──
@meuble(None)
def buse():
    """Système incendie : tuyau rouge et tête, origine au plafond."""
    F = Forme(); F.cyl((-2.4, -.12, 0), (2.4, -.12, 0), .05, n=9, mat='metal_peint', col='#c2303e'); [F.cyl((x, -.12, 0), (x, .06, 0), .03, n=7, mat='metal', col=FERS) for x in (-2., 0, 2.)]; F.cyl((0, -.12, 0), (0, -.34, 0), .035, n=8, mat='metal', col='#d8b06a'); F.tour((0, -.42, 0), [(.12, 0), (.13, .015), (.03, .08)], 12, 'metal', '#d8b06a'); F.cyl((0, -.41, 0), (0, -.34, 0), .014, n=6, mat='uni', col='#ff4a3a', lueur=1.); return F
@meuble(None)
def verre(): F = Forme(); F.tour((0, 0, 0), [(0, 0), (.035, 0), (.045, .11), (.04, .11), (.032, .02), (0, .02)], 10, 'glace', '#bfe0f0'); F.cyl((0, .02, 0), (0, .07, 0), .035, n=10, mat='uni', col='#ffb45a', lueur=.4); return F
@meuble(None)
def plateau(): F = Forme(); F.tour((0, 0, 0), [(0, 0), (.24, 0), (.26, .025), (.24, .02), (0, .015)], 16, 'metal', '#a9a4b8'); F.tour((-.08, .02, 0), [(0, 0), (.05, 0), (.085, .06), (.075, .06), (0, .02)], 12, 'faience', '#efe6d6'); F.boule((-.08, .07, 0), (.06, .03, .06), 8, 'uni', '#c98a4a'); F.cyl((.1, .02, .05), (.1, .2, .05), .035, n=10, mat='glace', col='#9ad0f0'); F.boule((.08, .05, -.1), (.06, .04, .05), 8, 'uni', '#e0ae6a'); return F
@meuble(None)
def silhouette_oeil(): F = Forme(); F.boule((0, 0, 0), (.16, .07, .03), 12, 'uni', '#cfe0ff', lueur=1.); F.boule((0, 0, .02), (.04, .06, .02), 9, 'uni', '#0a0b26'); return F
# ── ferme ──
@meuble(None)
def grelots(n=5):
    """Corde à boîtes de conserve et grelots, 2,4 m, tendue le long de x à hauteur 0."""
    F = Forme(); f = lambda t: (-1.2 + 2.4 * t, -.22 * 4 * t * (1 - t), 0); F.tube([f(t) for t in np.linspace(0, 1, 11)], .008, 4, 'tissu', '#c9b08a')
    for i in range(n): t = (i + .7) / (n + .4); x, y, z = f(t); F.tube([(x, y, z), (x, y - .1, z)], .004, 3, 'tissu', '#c9b08a'); F.cyl((x, y - .26, z), (x, y - .1, z), .05, n=10, mat='metal', col=(FER, '#c98a5a')[i % 2]) if i % 2 else F.boule((x, y - .15, z), .05, 9, 'metal', '#d8b06a')
    [F.cyl((s * 1.2, -.62, 0), (s * 1.2, .06, 0), .025, n=6, mat='bois', col='#6a5a50') for s in (-1, 1)]; return F
@meuble(None)
def cloche_vache(): F = Forme(); F.tour((0, -.16, 0), [(.085, 0), (.09, .02), (.07, .12), (.045, .16), (0, .165)], 10, 'metal', '#d8b06a'); F.boule((0, -.17, 0), .022, 7, 'metal', FERS); F.boite((0, .02, 0), (.12, .035, .012), 'cuir', '#7a4a3c', .004); return F
@meuble(None)
def seau(plein=1): F = Forme(); F.tour((0, 0, 0), [(.12, 0), (.16, .28), (.15, .28), (.11, .02), (0, .02)], 14, 'metal', FER); F.tube([(math.cos(a) * .16, .28 + math.sin(a) * .17, 0) for a in np.linspace(0, math.pi, 9)], .008, 5, 'metal', FERS); plein and F.boule((0, .22, 0), (.145, .05, .145), 10, 'paille', '#d8b060', bruit=.2); return F
@meuble(None)
def rideau_tire(l=2., col='#6a4a4a'): F = Forme(); n = 13; F.cyl((-l / 2 - .1, 1.9, .06), (l / 2 + .1, 1.9, .06), .02, n=7, mat='bois', col='#4a342c'); xs = np.linspace(-l / 2, l / 2, n * 2); F.mail([(x, y, .06 + .035 * (-1) ** i) for y in (0, 1.9) for i, x in enumerate(xs)], [t for i in range(n * 2 - 1) for t in ((i, i + 1, i + n * 2 + 1), (i, i + n * 2 + 1, i + n * 2), (i, i + n * 2 + 1, i + 1), (i, i + n * 2, i + n * 2 + 1))], 'tissu', col, False); return F
@meuble(None)
def bol(): F = Forme(); F.tour((0, 0, 0), [(.04, 0), (.05, .01), (.095, .07), (.085, .07), (.0, .02)], 14, 'faience', '#e6d2b8'); F.cyl((0, .045, 0), (0, .055, 0), .076, n=14, mat='uni', col='#c9743a'); [F.boule((x, .057, z), (.018, .01, .018), 6, 'uni', c) for x, z, c in ((.02, .02, '#e0b84a'), (-.03, 0, '#6a8a4a'), (0, -.03, '#e08a4a'))]; return F
@meuble(None)
def flaque_eau(graine=0): q = np.random.default_rng(graine); F = Forme(); n = 22; R0 = [1 + .18 * math.sin(i / n * 18.8 + graine) + q.uniform(-.1, .1) for i in range(n)]; F.mail([(0, .012, 0)] + [(math.cos(i / n * 6.283) * R0[i], .01, math.sin(i / n * 6.283) * R0[i]) for i in range(n)], [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)], 'glace', '#2a3450'); return F
@meuble(None)
def photo_amis(): F = Forme(); F.boite((0, 0, 0), (.22, .17, .01), 'bois', '#6d4a3c', .004); F.boite((0, 0, .007), (.19, .14, .002), 'papier', '#efe6d6', 0); [(F.boule((x, .0, .01), (.018, .02, .003), 8, 'uni', c), F.boite((x, -.04, .01), (.04, .05, .003), 'uni', c, 0)) for x, c in ((-.06, '#2f3a6a'), (-.02, '#d87ab0'), (.02, '#e0a03a'), (.06, '#6a4a9a'))]; return F
@meuble(None)
def feuillet(graine=0): F = Forme(); q = np.random.default_rng(graine); e = [(math.cos(a) * q.uniform(.07, .13), 0, math.sin(a) * q.uniform(.07, .13)) for a in np.linspace(0, 5.6, 7)]; F.mail([(0, .02, 0)] + e, [t for i in range(7) for t in ((0, 1 + i, 1 + (i + 1) % 7), (0, 1 + (i + 1) % 7, 1 + i))], 'papier', '#f2ece2', False); return F
@meuble(None)
def telephone(col='#b0323c'):
    """Vieux téléphone à cadran."""
    F = Forme(); F.prisme([(-.11, 0), (.11, 0), (.085, .075), (-.085, .075)], .17, 'plastique', col, 'z'); F.boite((0, .09, -.02), (.07, .03, .05), 'plastique', col, .01); F.cyl((0, .05, .075), (0, .062, .09), .052, n=14, mat='metal', col='#efe6d6'); F.tube([(-.12, .125, -.02), (-.06, .15, -.02), (.06, .15, -.02), (.12, .125, -.02)], .019, 8, 'plastique', nuance(col, .85)); [F.cyl((s * .115, .09, -.02), (s * .115, .13, -.02), .034, n=10, mat='plastique', col=nuance(col, .85)) for s in (-1, 1)]; F.tube([(-.12, .1, -.02), (-.2, .02, .03), (-.15, .015, .09), (-.09, .02, .06)], .007, 5, 'plastique', '#1c1a26'); return F
@meuble('propre', portee=110.)
def fourgon(ouverte=1, col='#59654f'):
    """Camionnette de l'armée, avant vers +z, portes arrière ouvertes vers -z."""
    F = Forme(); c = col; k = nuance(c, .72); F.boite((0, .62, -.4), (1.9, .16, 4.), 'metal_peint', k, .02); [F.boite((s * .97, 1.5, -.7), (.06, 1.66, 3.1), 'metal_peint', c, .02) for s in (-1, 1)]; F.boite((0, 2.34, -.7), (2., .08, 3.14), 'metal_peint', c, .03); F.boite((0, 1.5, .84), (1.9, 1.66, .06), 'metal_peint', k, .01)
    with F.la((-.99, 0, 0)): F.prisme([(-.86, 2.38), (-1.36, 2.3), (-1.78, 1.42), (-2.52, 1.26), (-2.68, .95), (-2.62, .5), (-.86, .5)], 1.98, 'metal_peint', c, 'x')
    F.quad((-.86, 1.46, 1.8), (.86, 1.46, 1.8), (.8, 2.22, 1.44), (-.8, 2.22, 1.44), 'glace', '#121728', double=True); [F.quad((s * 1.0, 1.44, .98), (s * 1.0, 1.44, 1.62), (s * 1.0, 2.16, 1.3), (s * 1.0, 2.16, .98), 'glace', '#121728', double=True) for s in (-1, 1)]; [F.boite((s * .7, .95, 2.66), (.34, .22, .05), 'uni', '#fff0cc', .02, lueur=1.) for s in (-1, 1)]; F.boite((0, .95, 2.68), (.86, .26, .03), 'metal', '#2a2f2a', .01); F.boite((0, .5, 2.68), (2., .2, .16), 'plastique', '#24222e', .03); F.boite((0, .5, -2.4), (2., .16, .14), 'plastique', '#24222e', .03)
    [(F.cyl((s * .74, .38, z), (s * 1., .38, z), .38, n=18, mat='plastique', col='#1c1924'), F.cyl((s * .98, .38, z), (s * 1.02, .38, z), .2, n=10, mat='metal', col='#8a8f80')) for s in (-1, 1) for z in (-1.5, 1.85)]; [F.boite((s * .86, 1.02, -2.29), (.14, .34, .04), 'uni', '#e0303a', .01, lueur=.8) for s in (-1, 1)]
    [(F.boite((s * .72, 1.02, -.75), (.42, .08, 2.7), 'cuir', '#3d4438', .03), F.boite((s * .9, 1.4, -.75), (.06, .5, 2.7), 'cuir', '#3d4438', .03), F.boite((s * .72, .85, -.75), (.3, .3, 2.6), 'metal_peint', nuance(c, .5), 0)) for s in (-1, 1)]; F.boite((0, 2.27, -.7), (.24, .04, 1.2), 'uni', '#cfe0ff', 0, lueur=.75)
    for s in (-1, 1):
        with F.la((s * .97, 0, -2.27), (0, (s * 118 if ouverte else 0), 0)): F.boite((-s * .485, 1.5, 0), (.96, 1.64, .05), 'metal_peint', c, .02); F.boite((-s * .48, 1.85, -.03), (.5, .42, .02), 'glace', '#121728', .004); F.boite((-s * .84, 1.4, -.04), (.05, .22, .05), 'metal', '#a9a4b8', .01)
    with F.la((0, 0, 0)): [F.boite((s * 1.006, 1.62, -.7), (.012, .5, .12), 'uni', '#e2e6d6', 0) for s in (-1, 1)]; [F.boite((s * 1.006, 1.62, -.7), (.012, .12, .5), 'uni', '#e2e6d6', 0) for s in (-1, 1)]
    [F.solide(q, t) for q, t in (((0, 1.2, 1.7), (2., 2.4, 1.9)), ((-.96, 1.4, -.7), (.14, 1.9, 3.2)), ((.96, 1.4, -.7), (.14, 1.9, 3.2)), ((0, .4, -.6), (1.9, .56, 3.4)), ((0, 2.36, -.7), (2., .1, 3.2)))]; return F
POSES = dict(telephone={}, licorne={}, frange={}, queue_poisson={}, joues={}, epaule_robot={}, avant_robot={}, pince={}, dos_voltage={}, queue_prise={}, tignasse={}, loupes={}, noires={}, etoiles={}, houppe={}, col_paillettes={}, queue_meca={}, casquette={}, gilet={}, bandeau_oeil={}, bandes={}, tenue_neuve={}, crane={}, hache={}, grenade={}, ciseaux={}, baguette={}, burette={}, etabli={}, tapis_roulant={}, bras_usine={}, cables_plafond={}, cables_sol={}, maquette={}, baie={}, chariot={}, roue={}, bache={}, bache_pliee={}, sweat={}, armoire_outils={}, cable_vif={}, gyrophare={}, buse={}, verre={}, plateau={}, silhouette_oeil={}, grelots={}, cloche_vache={}, seau={}, rideau_tire={}, bol={}, flaque_eau={}, photo_amis={}, feuillet={}, etagere=dict(l=1.6, h=2.2, livres=.5), caisse={}, carton={}, lampe_table={}, suspension={}, chaise_ecole={}, matelas={}, paravent={}, poubelle={}, bougie={}, table=dict(l=1.8, prof=.9), baril={})
[P.cle(n, _nom=n if n not in ('caisse', 'carton', 'table', 'etagere') else 'f_' + n, **k) for n, k in POSES.items() if k is not None]
P.cle('fourgon', _nom='fourgon'); P.cle('fourgon', _nom='fourgon_ferme', ouverte=0)
if 'expo' in sys.argv: [P(n, (-5.4 + 1.2 * (i % 10), 0 if n not in ('bras_usine', 'cables_plafond', 'buse') else 2.9, -5 + 1.9 * (i // 10)), 0, **(k or {})) for i, (n, k) in enumerate(POSES.items()) if k is not None]
m.cuire(apercu='apercu' in sys.argv)
