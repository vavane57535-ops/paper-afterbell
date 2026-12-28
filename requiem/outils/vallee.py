"""« vallee » : petit monde ouvert de nuit, 420 × 420 m. Lancer : python vallee.py [apercu]. Le plan est dans vallee_plan.py, les lieux dans vallee_routes / vallee_lieux / vallee_bourg."""
import sys, time; t0 = time.time()
from vallee_bourg import *; from vallee_mobilier import _g
APERCU = 'apercu' in sys.argv; q = _g(77)
# ── végétation ──
A = np.array(LIBRE); RE = np.array(RECTS)
def libre(x, z, marge=0.):
    """Vrai loin des repères, des bâtiments, des routes et des pistes."""
    X, Z = np.array([x]), np.array([z]); return not ((A[:, 0] - x) ** 2 + (A[:, 1] - z) ** 2 < (A[:, 2] + marge) ** 2).any() and not ((RE[:, 0] - 1.2 - marge < x) & (x < RE[:, 2] + 1.2 + marge) & (RE[:, 1] - 1.2 - marge < z) & (z < RE[:, 3] + 1.2 + marge)).any()
def semis(pas, dens, marge_r, marge_p, a=-DEMI + 2, b=DEMI - 2, marge=0.):
    """Grille tremblée : points (x, z) retenus avec la probabilité dens(x, z)."""
    n = int((b - a) / pas); X, Z = np.meshgrid(a + (np.arange(n) + .5) * pas, a + (np.arange(n) + .5) * pas, indexing='ij'); X = (X + q.uniform(-.42, .42, X.shape) * pas).ravel(); Z = (Z + q.uniform(-.42, .42, Z.shape) * pas).ravel(); ok = (q.random(len(X)) < dens(X, Z)) & (droute(X, Z) > marge_r) & (dpistes(X, Z) > marge_p) & (np.abs(RUIS.pres(X, Z)[0]) > 2.2); return [(x, z) for x, z in zip(X[ok], Z[ok]) if libre(x, z, marge)]
TUN = lambda x, z: -36 < x < 35 and -163 < z < -139                               # au-dessus du tunnel : hauteur du couvercle
YH2 = lambda x, z: float(haut(np.array([x]), np.array([z]), False)[0]) - .1 if TUN(x, z) else Y(x, z)
def plante(nom, x, z, e=1., **o): P(nom, (x, YH2(x, z), z), q.uniform(0, 360), e, **o)
B_ = lambda X, Z: bord(X, Z); na = 0
for x, z in semis(4.9, lambda X, Z: (B_(X, Z) > 186.5) * .95, 9, 1.6): plante('lointain', x, z, q.uniform(.85, 1.5), graine=int(q.integers(2)), **(dict(neige=1.) if neige(x, z) > .5 else {})); na += 1
nl = na
for x, z in semis(4.3, lambda X, Z: np.where(B_(X, Z) > 186.5, 0, np.where(B_(X, Z) > 176, .95, .92 * bois(X, Z) ** 1.3)), 7.6, 1.5, marge=.6):
    n = float(neige(x, z)); f = x < -90 and z < 0 or bord(x, z) > 176; k = q.random(); na += 1
    if n > .5: plante('pin', x, z, q.uniform(.7, 1.2), graine=int(q.integers(2)), neige=1.) if k < .8 else plante('nu', x, z, q.uniform(.8, 1.2), graine=int(q.integers(2)))
    elif f: plante('pin', x, z, q.uniform(.75, 1.4), graine=int(q.integers(3))) if k < .74 else plante('nu', x, z, q.uniform(.9, 1.4), graine=int(q.integers(3))) if k < .92 else plante('chene', x, z, q.uniform(.9, 1.3), graine=0)
    else: plante('chene', x, z, q.uniform(.8, 1.35), graine=int(q.integers(2))) if k < .42 else plante('nu', x, z, q.uniform(.8, 1.3), graine=int(q.integers(3))) if k < .74 else plante('pin', x, z, q.uniform(.6, 1.1), graine=int(q.integers(3)))
# arbres isolés et haies nues le long de la route et des champs
for u in np.arange(0, LB, 11.):
    for s in (-1, 1):
        x, y, z, a = B.en(u, s * q.uniform(8.2, 11.5))
        if q.random() < .5 and libre(x, z, .8) and dpistes(np.array([x]), np.array([z]))[0] > 1.6 and dlac(np.array([x]), np.array([z]))[0] > 1.1 and abs(RUIS.pres(np.array([x]), np.array([z]))[0][0]) > 2.4 and not TUN(x, z): plante('nu', x, z, q.uniform(.7, 1.3), graine=int(q.integers(3))); na += 1
E_LAC = lambda X, Z: dlac(X, Z) > 1.06
for x, z in semis(8.4, lambda X, Z: (.16 + .5 * bois(X, Z)) * E_LAC(X, Z) * (B_(X, Z) < 187), 5.8, 1.3, marge=.4):
    k = q.random(); plante('ronce', x, z, q.uniform(.7, 1.4), graine=int(q.integers(3))) if k < .5 else plante('bloc_roche', x, z, q.uniform(.5, 1.6), graine=int(q.integers(2)), **(dict(neige=1) if neige(x, z) > .5 else {})) if k < .78 else plante('bois_mort', x, z, q.uniform(.8, 1.4), graine=int(q.integers(2))) if k < .93 else plante('souche', x, z, q.uniform(.8, 1.4))
PRES = lambda X, Z: np.maximum(np.exp(-np.maximum(droute(X, Z) - 5, 0) / 9.), np.exp(-np.maximum(dpistes(X, Z), 0) / 7.))
for x, z in semis(3.3, lambda X, Z: (.12 + .62 * PRES(X, Z)) * E_LAC(X, Z) * (B_(X, Z) < 183) * (neige(X, Z) < .4) * (drect(X, Z, CHAMP) > .5), 4.3, .2, marge=-.6): k = int(q.integers(3)); plante('herbes', x, z, q.uniform(.7, 1.5), graine=k, col=('#6f7048', '#5d6644', '#7c6f4a')[k])
for x, z in semis(9, lambda X, Z: .5 * bois(X, Z) * (B_(X, Z) < 184), 4.5, -.6): plante('feuilles_sol', x, z, q.uniform(.9, 1.5), cols='#5a4632,#4a3a2c')
for x, z in semis(16, lambda X, Z: neige(X, Z) * (B_(X, Z) < 184), 4.4, .3, marge=.8): plante('congere', x, z, q.uniform(.7, 1.6))
# congères et neige sale au bord de la route du nord ; flaques des pistes
for T in PISTES.values():
    for u in np.arange(6, T.L - 4, 13.):
        x, y, z, a = T.en(u, q.uniform(-1.1, 1.1))
        if neige(x, z) < .3 and q.random() < .7: P('flaque_eau', (x, Y(x, z) + .035, z), a, q.uniform(.7, 1.3), graine=int(q.integers(2)))
# mur invisible derrière les premiers arbres du bord
AN = np.linspace(0, 2 * math.pi, 121); RA = []
for a in AN:
    r = np.arange(150, 290, .5); X, Z = r * math.cos(a), r * math.sin(a); k = np.nonzero(bord(X, Z) > 187.8)[0][0]; k = np.nonzero(bord(X, Z) > 197)[0][0] if dpistes(X[k:k + 1], Z[k:k + 1])[0] < 9 else k; RA.append((X[k], Z[k]))
for (xa, za), (xb, zb) in zip(RA, RA[1:]): m.bloc(((xa + xb) / 2, 12, (za + zb) / 2), (math.hypot(xb - xa, zb - za) + .3, 40, .5), math.degrees(math.atan2(-(zb - za), xb - xa)))
# ── lune, lune de sang ──
m.lampe((0, 0, 0), '#9fb8f0', .5, 'nuit', 'soleil', r=.014, dir=(.52, -.62, .46)); m.lampe((0, 0, 0), '#ff2420', .62, 'rouge', 'soleil', r=.02, dir=(.52, -.62, .46))
# bancs de brume conseillés au script : (x, y, z, rayon)
m.extra['brumes'] = [[x, round(Y(x, z) + .8, 2), z, r] for x, z, r in ((-70, 49, 34), (100, 130, 40), (-134, -50, 32), (137, 50, 20), (0, 118, 24), (-96, 4, 18), (-6, -20, 26), (155, 106, 18), (0, -140, 16), (56, 92, 24))]
m.terrains[0]['utile'] = lambda c: bord(c[:, 0], c[:, 2]) < 191.5
m.navsi = lambda X, Z, H: ((bord(X, Z) < 184.5) | (dpistes(X, Z) < 5)) & ((dlac(X, Z) > .97) | (H > EAU + .5))              # ni talus du bord ni fond du lac
if __name__ == '__main__':
    print(f'{len(m.poses)} objets, {na} arbres dont {nl} lointains, {len(MA)} modules de maïs, {len(m.pans)} pans ({time.time() - t0:.0f} s)', flush=True); m.cuire(apercu=APERCU, qualite=1. if not APERCU else .35)
    from vallee_carte import carte; carte()
