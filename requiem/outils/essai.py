"""Petite salle de classe et un couloir pour régler le rendu."""
import sys; from decor import *
m = Monde('essai', 11, couches=('normal', 'nuit', 'alarme'), ciel={'nuit': (('#26305a', .10), ('#39406a', .07), ('#0a0a12', .0))})
H = 3.1; m.zone('couloir', (-8, 0, -1.6), (8, H, 1.6)); m.zone('classe', (-5, 0, 1.6), (4, H, 8.6))
m.z = 0; m.sol(-8, -1.6, 8, 1.6, 0, 'carrelage', '#b4aec4'); m.plafond(-8, -1.6, 8, 1.6, H); m.z = 1; m.sol(-5, 1.6, 4, 8.6, 0, 'parquet', '#8d8399'); m.plafond(-5, 1.6, 4, 8.6, H)
bas = (1.05, 'bois', '#6b6180'); por = [(4., 5., 0, 2.15)]
m.mur((-8, -1.68), (8, -1.68), H, A=('platre', '#d9d3e2'), bas=(1.05, 'platre', '#6f6787')); m.mur((8, 1.6), (-8, 1.6), H, trous=por, A=('platre', '#d9d3e2'), B=('platre', '#d2ccdc'), bas=((1.05, 'platre', '#6f6787'), bas))
m.mur((-8, 1.6), (-8, -1.68), H, bas=(1.05, 'platre', '#6f6787')); m.mur((8, -1.68), (8, 1.6), H, bas=(1.05, 'platre', '#6f6787'))
m.mur((-5, 8.6), (-5, 1.6), H, bas=bas); m.mur((4, 1.6), (4, 8.6), H, bas=bas); m.mur((4, 8.6), (-5, 8.6), H, trous=[(1, 3, 1, 2.6), (3.6, 5.6, 1, 2.6), (6.2, 8.2, 1, 2.6)], bas=bas)
b = Forme()
with b.la(): b.boite((0, .735, 0), (.7, .03, .5), 'bois', '#b79f8f', .008, bois=0); b.boite((0, .64, .02), (.6, .12, .4), 'metal_peint', '#5d5670', .006); [b.cyl((x, 0, z), (x, .72, z), .014, n=8, mat='metal', col='#77718a') for x in (-.31, .31) for z in (-.2, .2)]
m.objet('bureau', b)
c = Forme(); c.boite((0, .44, 0), (.4, .025, .4), 'bois', '#a8907f', .008); c.boite((0, .74, -.19), (.38, .22, .02), 'bois', '#a8907f', .008); [c.cyl((x, 0, z), (x, .43 if z > 0 else .84, z), .011, n=8, mat='metal', col='#77718a') for x in (-.17, .17) for z in (-.18, .18)]; m.objet('chaise', c)
t = Forme(); t.boite((0, 0, 0), (3.2, 1.2, .04), 'bois', '#5d4f5a', .01); t.boite((0, 0, .015), (3.08, 1.08, .03), 'uni', '#23202b', .004); t.boite((0, -.6, .06), (3., .03, .1), 'bois', '#5d4f5a', .006); m.objet('tableau', t)
n = Forme(); n.boite((0, 0, 0), (1.24, .06, .2), 'metal_peint', '#cfcad8', .01); n.boite((0, -.035, 0), (1.16, .02, .12), 'uni', '#ffffff', .004, lueur=1.); m.objet('neon', n, solide=None, ombre=False)
k = Forme(); k.boite((0, .95, 0), (.4, 1.9, .45), 'metal_peint', '#8a84a0', .012); k.boite((0, .97, .228), (.36, 1.78, .012), 'metal_peint', '#9d97b3', .006); [k.boite((0, 1.6 - i * .05, .236), (.2, .012, .006), 'uni', '#2a2633', .002) for i in range(4)]; k.boite((.13, 1., .245), (.03, .12, .02), 'metal', '#c9c5d3', .004); m.objet('casier', k)
g = np.random.default_rng(3)
for i in range(4):
    for j in range(4): x, z = -3.6 + i * 1.9, 3.7 + j * 1.25; m.pose('bureau', (x, 0, z), g.uniform(-6, 6)); m.pose('chaise', (x + g.uniform(-.1, .1), 0, z + .55), 180 + g.uniform(-25, 25))
m.pose('tableau', (-4.86, 1.75, 5), 90, solide=False)
for i in range(22): m.pose('casier', (-7.6 + i * .42, 0, -1.36), 0) if i not in (9, 10) else None
for x in (-5.5, -1.5, 2.5, 6.5): m.pose('neon', (x, H - .03, 0), 0); m.lampe((x, H - .08, 0), '#fff3e2', 2.2, 'normal', 'plaque', taille=(1.16, .12), halo=.5)
for x in (-3, 0.5): m.pose('neon', (x, H - .03, 4), 90); m.pose('neon', (x, H - .03, 6.8), 90); [m.lampe((x, H - .08, z), '#fff3e2', 2.2, 'normal', 'plaque', taille=(1.16, .12), rot=90, halo=.5) for z in (4, 6.8)]
m.lampe((0, 0, 0), '#8fa4ff', .5, 'nuit', 'soleil', r=.012, dir=(-.35, -.75, -.9)); m.lampe((-7.8, 2.6, 0), '#ff3020', 2.5, 'alarme', r=.08, halo=.5); m.lampe((3.8, 2.7, 0), '#ff3020', 2.5, 'alarme', r=.08, halo=.5)
m.repere('depart', (0, 0, 0), 180); m.repere('classe', (0, 0, 7.8), 180)
m.cuire(apercu='apercu' in sys.argv)
