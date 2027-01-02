"""Fabrique assets/persos/<cle>.grv : morceaux d'image + filets + mouvements. Usage : exporte.py [cle…]"""
import sys, os, json, zlib, importlib, math, io, numpy as np, cv2
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, f'{ICI}/persos']
import cv2, skia
import encre, anim
from mannequin import *
NOMS = dict(evan=('Evan', '#4a6cff'), ink=('Ink', '#c9d3dc'), ashura=('Ashura', '#f03434'), luna=('Luna', '#d9a8f5'), erzo=('Erzo', '#ff4d5e'), hanane=('Hanane', '#7fe01a'), sasaki=('Sasaki', '#ffb020'), darky=('Darky', '#fcd800'), chauvesouris=('Chauve-souris', '#19c4dc'), rose=('Hérissonne rose', '#ff8fb8'))
SORTIE = f'{ICI}/../assets/persos'

def png(i):
    i = i.copy(); i[i[..., 3] == 0] = 0; return cv2.imencode('.png', cv2.cvtColor(i, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_PNG_COMPRESSION, 9])[1].tobytes()
def boite(a): ys, xs = np.nonzero(a); return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1

def nuage(u=100):
    """Bouffée d'air, que l'animation fait partir de la bouche."""
    p = encre.Page(int(u * 1.7), int(u * 1.5)); x, y = u * .85, u * .78; B = [(-.42, .10, .20), (-.20, -.16, .25), (.12, -.20, .30), (.40, -.04, .25), (.16, .18, .25), (-.14, .18, .22)]
    q = encre.unit(*[encre.rond(x + a * u, y + b * u, r * u) for a, b, r in B]); p.forme(q, '#fafdff', [(encre.rond(x, y + u * .5, u * .75, u * .3), '#c6dcf2')], e=5, ligne='#33476e'); return p.image()
def eclat(u=100):
    """Trait de cri, pointe vers la gauche."""
    p = encre.Page(int(u * 1.3), int(u * .5)); h = u * .25; p.forme([(u * .1, h, 1), (u * 1.1, h - u * .13, 1), (u * 1.14, h + u * .13, 1)], '#ffe05a', [([(u * .1, h, 1), (u * 1.2, h + u * .02, 1), (u * 1.2, h + u * .2, 1)], '#ffb92e')], e=5); return p.image()

def un(cle):
    mod = importlib.import_module(cle); mor = mod.morceaux(); D = mod.D; V = mor['tete']; union = lambda d: np.dstack([next(iter(d.values()))[..., :3], np.max([i[..., 3] for i in d.values()], 0)])
    M = Mannequin(cle, D, {n: union(i) if isinstance(i, dict) else i for n, i in mor.items()}); repos = {n: next(iter(i.values())) if isinstance(i, dict) else i for n, i in mor.items()}
    tex, blobs, pos = [], [], [0]
    def blob(b): blobs.append(b); o = pos[0]; pos[0] += len(b); return o, len(b)
    def texture(i, b=None, brut=False):
        x0, y0, x1, y1 = b or boite(i[..., 3] > 0); o, n = blob(png(i[y0:y1, x0:x1]) if not brut else cv2.imencode('.png', cv2.cvtColor(i[y0:y1, x0:x1], cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_PNG_COMPRESSION, 9])[1].tobytes())
        tex.append(dict(x=int(x0), y=int(y0), l=int(x1 - x0), h=int(y1 - y0), o=o, n=n)); return len(tex) - 1
    T = {n: texture(repos[n]) for n in M.ordre if n != 'tete'}; T |= {f'{n}={v}': texture(i) for n in M.ordre if n != 'tete' and isinstance(mor[n], dict) for v, i in mor[n].items()}; TB = M.c['tete'].boite; rep = V['repos'].copy(); rep[rep[..., 3] == 0] = 0; T['tete'] = texture(rep, TB)
    def retouche(n):
        i = V[n].copy(); i[i[..., 3] == 0] = 0; d = np.abs(i.astype(int) - rep.astype(int)).max(2) > 3; b = boite(d); i[~d] = (255, 0, 255, 0); return texture(i, tuple(b), True)
    yeux, bouches = [retouche('mi'), retouche('clin')], [retouche(n) for n in ('petite', 'grande', 'rond')]
    for n in ('cri1', 'cri2', 'souffle1', 'souffle2'): T[n] = texture(V[n], TB)
    nu, ec = nuage(), eclat(); C = {n: M.c[n] for n in M.ordre}
    NN = 5; eff = {f'nuage{i}': Couche('nuage', nu, 400) for i in range(NN)} | {f'eclat{i}': Couche('eclat', ec, 400) for i in range(3)}; tn, te = texture(nu), texture(ec); C.update(eff); ordre = M.ordre + list(eff); S = anim.scenes(M); sc = {}
    def bouche_xy(p, q): P = np.array([q], float); return M.accroche(M.tete(P, relief(P, D['crane'], D.get('bosses', ())), p), D['cou'], p, .8)[0]
    U = D['taille_effets']
    for nom, (R, boucle) in S.items():
        pos_, tx, op = [], [], []
        for i, p in enumerate(R):
            Q = M.pose(p); tt, oo = {n: T[f'{n}={p["=" + n]}'] if '=' + n in p else T[n] for n in M.ordre}, {}
            v = {'crie': ('cri1', 'cri2')[(i // 2) % 2], 'crie_debut': None if i < 3 else 'cri1' if i < 5 else 'cri2', 'souffle': ('souffle1', 'souffle2')[(i // 3) % 2], 'souffle_debut': None if i < 7 else 'souffle1'}.get(nom); tt['tete'] = T[v] if v else -2
            for j in range(NN):
                n = f'nuage{j}'; c = np.array([nu.shape[1] / 2, nu.shape[0] / 2]); a = ((i / len(R)) * 2 + j / NN) % 1 if nom == 'souffle' else -1
                if a < 0: tt[n] = -1; Q[n] = eff[n].V; continue
                e = U / 100 * (.18 + .62 * a ** .6) * float(lisse(np.array((1 - a) / .3)) * .97 + .03); b = bouche_xy(p, D['air']); dv = math.radians(D.get('pente', 6) + 9 * math.sin(j * 2.6 + .4)); g = U * (.20 + 1.9 * a ** .8); Q[n] = rot(eff[n].V - c, (0, 0), (j * 1.3 + a * .8) * .35) * (e * (D['sens'] if j % 2 else -D['sens']), e) + b + np.array([D['sens'] * math.cos(dv), math.sin(dv)]) * g; tt[n] = tn; oo[n] = 255
            for j in range(3):
                n = f'eclat{j}'; c = np.array([0, ec.shape[0] / 2])
                if nom != 'crie' and not (nom == 'crie_debut' and i >= 4): tt[n] = -1; Q[n] = eff[n].V; continue
                a = (.5 + .5 * math.sin(2 * math.pi * i / 6 + j * 2)) if nom == 'crie' else .3; an = math.radians(D.get('pente_cri', -4) + (j - 1) * 31); an = an if D['sens'] > 0 else math.pi - an; e = U / 100 * (.62 + .2 * a) * (1.15 if j == 1 else .9); Q[n] = rot((eff[n].V - c) * e + (U * (.10 + .16 * a), 0), (0, 0), an) + bouche_xy(p, D['cri_air']); tt[n] = te
            pos_.append(np.concatenate([Q[n].ravel() for n in ordre])); tx.append([int(tt[n]) for n in ordre]); op.append([oo.get(n, 255) for n in ordre])
        q = np.round(np.array(pos_) * 8).astype(np.int16); d = q.copy(); d[1:] = q[1:] - q[:-1]; x = dict(images=len(R), boucle=boucle, pos=list(blob(zlib.compress(d.tobytes(), 9))), tex=tx)
        if nom == 'souffle': x['opa'] = op
        sc[nom] = x
    co = [dict(nom=n, sommets=len(C[n].V), uv=list(blob(zlib.compress(np.round(C[n].V * 8).astype(np.int16).tobytes(), 9))), tri=list(blob(zlib.compress(C[n].T.astype(np.int16).tobytes(), 9)))) for n in ordre]
    P0 = M.pose(dict(anim.BASE)); P0 = np.vstack([P0[n] for n in M.ordre]); b = [*P0.min(0), *P0.max(0)]; b[3] = min(b[3], D.get('coupe', 1e9)); nom, c = NOMS[cle]; fiche = dict(cle=cle, nom=nom, couleur=c, ips=anim.IPS, corps=[int(v) for v in b], buste=list(D['buste']), tete=list(D['portrait']), textures=tex, couches=co, visage=T['tete'], yeux=yeux, bouches=bouches, scenes=sc, gestes=list(D['gestes']))
    j = json.dumps(fiche, ensure_ascii=False, separators=(',', ':')).encode(); os.makedirs(SORTIE, exist_ok=True)
    with open(f'{SORTIE}/{cle}.grv', 'wb') as f: f.write(b'GRV1' + len(j).to_bytes(4, 'little') + j + b''.join(blobs))
    return cle, {n: s['images'] for n, s in sc.items()}, [len(C[n].V) for n in ordre], os.path.getsize(f'{SORTIE}/{cle}.grv') // 1024
if __name__ == '__main__':
    for c in sys.argv[1:]: print(*un(c), 'Kio')
