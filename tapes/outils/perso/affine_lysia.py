"""Affine Lysia : même modèle, proportions ramenées à celles des autres. python3 -I outils/perso/affine_lysia.py <entrée.glb> <sortie.glb>  (à passer une seule fois)"""
import json, struct, sys, numpy as np
TOUT, TETE, NATTE, CABLE, JUPE, PIED = .95, .86, .76, .72, (.70, .90, .70), (.64, .80, .66)
b = open(sys.argv[1], 'rb').read(); k = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + k]); B = bytearray(b[28 + k:]); N = j['nodes']
if j['extras'].get('affine'): sys.exit('déjà affinée')
def vue(i, t, c): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; return np.frombuffer(B, t, a['count'] * c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c)
par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}; J = j['skins'][0]['joints']; nom = [N[i]['name'] for i in J]; O = {}
def monde(i): return O.setdefault(i, np.array(N[i].get('translation', [0, 0, 0]), float) + (monde(par[i]) if i in par else 0))
P0 = {N[i]['name']: monde(i).copy() for i in J}; ech = lambda p, c, s: c + (p - c) * np.array(s)
def deplace(n, p):
    if n in ('tete',) or n.startswith('ch_'): p = ech(p, P0['tete'], TETE)
    elif n.startswith('natte'): r = P0[n[:6] + '0']; p = ech(p, r, NATTE) + (ech(r, P0['tete'], TETE) - r)
    elif n.startswith('cable'): p = ech(p, P0['cable0'], CABLE)
    elif n == 'bassin': c = P0['bassin'] + [0, .11, 0]; q = ech(p, c, JUPE); r = np.hypot(p[..., 0], p[..., 2])[..., None]; w = np.clip((r - .11) / .06, 0, 1); p = p + (q - p) * w   # la taille ne bouge pas, la jupe se resserre
    elif n[:4] == 'pied' or n[:6] == 'orteil': c = P0['pied' + n[-2:]] * [1, 0, 1]; p = ech(p, c, PIED)
    return p * TOUT
at = j['meshes'][0]['primitives'][0]['attributes']; V = vue(at['POSITION'], '<f4', 3); G = vue(at['JOINTS_0'], 'u1', 4); W = vue(at['WEIGHTS_0'], 'u1', 4) / 255.; W = W / W.sum(1, keepdims=True)
v = V.astype(float); R = np.zeros_like(v)
for i, n in enumerate(nom):
    w = np.where(G == i, W, 0).sum(1); s = w > 0
    if s.any(): R[s] += w[s, None] * deplace(n, v[s])
V[:] = R; a = j['accessors'][at['POSITION']]; a['min'], a['max'] = V.min(0).tolist(), V.max(0).tolist()
P1 = {n: (p * TOUT if n == 'bassin' or n[:4] == 'pied' else deplace(n, p)) for n, p in P0.items()}
for i in J:
    n = N[i]['name']; p = N[par[i]]['name'] if i in par and N[par[i]]['name'] in P1 else None; N[i]['translation'] = (P1[n] - (P1[p] if p else 0)).tolist()
M = vue(j['skins'][0]['inverseBindMatrices'], '<f4', 16)
for i, n in enumerate(nom): M[i, 12:15] = -P1[n]
x = j['extras']; x['H'] = round(x['H'] * TOUT, 3); x['hh'] = round(x['hh'] * TOUT * TETE, 4); x['ny'] = round((P0['tete'][1] + (x['ny'] - P0['tete'][1]) * TETE) * TOUT, 4); x['affine'] = 1
for q in x['poses'].values(): q['bassin'] = [c * TOUT for c in q['bassin']]
t = json.dumps(j, ensure_ascii=False, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
open(sys.argv[2], 'wb').write(struct.pack('<4sIIII', b'glTF', 2, 28 + len(t) + len(B), len(t), 0x4E4F534A) + t + struct.pack('<II', len(B), 0x4E4942) + bytes(B)); print('H', V[:, 1].max(), 'larg', np.ptp(V[:, 0]))
