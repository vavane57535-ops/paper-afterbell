"""Cuisson d'un lieu : cartes de lumière, volume de lumière, visibilité entre zones, sol praticable, collisions, export."""
import numpy as np, math, json, os, time, sys
from multiprocessing import get_context
from embreex import rtcore_scene; from embreex.mesh_construction import TriangleMesh
from scipy import ndimage; from PIL import Image
import decor as D
G = {}; NP = int(os.environ.get('COEURS', '3'))
def scene(t): s = rtcore_scene.EmbreeScene(); TriangleMesh(s, np.ascontiguousarray(t, 'f4')); return s
def cache(o, d, L): return G['sc'].run(o.astype('f4'), d.astype('f4'), np.asarray(L, 'f4'), query='OCCLUDED') == 0
def base(n):
    s = np.where(n[:, 2] >= 0, 1., -1.); a = -1 / (s + n[:, 2]); b = n[:, 0] * n[:, 1] * a; return np.stack([1 + s * n[:, 0] ** 2 * a, s * b, -s * n[:, 0]], 1), np.stack([b, s + n[:, 1] ** 2 * a, -n[:, 1]], 1)
def eclaire(l, P, N, rg, S, sphere=False):
    """Éclairement direct d'une lampe : renvoie (indices, valeur, direction)."""
    if l['type'] == 'soleil':
        k = np.arange(len(P)) if sphere else np.nonzero(N @ -l['d'] > 0)[0]
        if not len(k): return None
        acc = np.zeros(len(k)); L0 = -l['d']; a, b = base(L0[None])
        for i in range(S): w = rg.random((len(k), 2)); r = np.sqrt((i + w[:, :1]) / S) * l['r']; t = w[:, 1:] * 6.2832; d = L0 + a * r * np.cos(t) + b * r * np.sin(t); acc += ~cache(P[k], d, np.full(len(k), 400.))
        f = 1. if sphere else np.maximum(N[k] @ L0, 0); return k, acc / S * f, np.tile(L0, (len(k), 1))
    v = l['p'] - P; d2 = (v * v).sum(1); m = d2 < l['portee'] ** 2
    if not sphere: m &= (v * N).sum(1) > -.15 * (l['type'] == 'plaque') * l['t'][0] * 4
    if l['type'] == 'spot': m &= (-v @ l['d']) > l['cone'] * np.sqrt(d2) * .98
    if l['type'] == 'plaque': m &= (v @ l['R'][:, 1]) > -.02
    k = np.nonzero(m)[0]
    if not len(k): return None
    acc = np.zeros(len(k)); Dm = np.zeros((len(k), 3)); n = len(k)
    for i in range(S):
        if l['type'] == 'plaque': a = ((i + rg.random(n)) / S - .5) * l['t'][0]; b = (rg.random(n) - .5) * l['t'][1]; q = l['p'] + a[:, None] * l['R'][:, 0] + b[:, None] * l['R'][:, 2]
        else: q = rg.normal(size=(n, 3)); q = l['p'] + q / np.linalg.norm(q, axis=1, keepdims=True) * l['r'] * np.cbrt(rg.random((n, 1)))
        w = q - P[k]; dist = np.maximum(np.linalg.norm(w, axis=1), .02); w /= dist[:, None]; f = np.ones(n) if sphere else np.maximum((w * N[k]).sum(1), 0); f = f / np.maximum(dist, .12) ** 2 * np.maximum(1 - (dist / l['portee']) ** 4, 0) ** 2
        if l['type'] == 'plaque': c = w @ l['R'][:, 1]; f *= np.clip(c, 0, 1) * .92 + .08
        if l['type'] == 'spot': c = -(w @ l['d']); f *= np.clip((c - l['cone']) / (1 - l['cone']) * 2.2, 0, 1) ** 1.2
        z = f > 1e-6; f[z] *= ~cache(P[k][z], w[z], dist[z] * .985 - .01); acc += f; Dm += w * f[:, None]
    return k, acc / S, Dm / np.maximum(np.linalg.norm(Dm, axis=1, keepdims=True), 1e-9)
def _direct(a):
    il, i0, i1, S, src, graine = a; l = G['lampes'][il]; P, N = G[src]; r = eclaire(l, P[i0:i1], N[i0:i1] if N is not None else None, np.random.default_rng(graine), S, N is None)
    return None if r is None else (il, r[0] + i0, r[1].astype('f4'), r[2].astype('f4') if N is None else None)
def _taches(src, S): n = len(G[src][0]); pas = 120000; return [(il, i, min(i + pas, n), S, src, il * 977 + i) for il in range(len(G['lampes'])) for i in range(0, n, pas)]
def radiance(h, d):
    """Lumière renvoyée par les surfaces touchées (nc, n, 3)."""
    pr = h['primID']; ok = pr >= 0; e = np.full(len(pr), -1); t = pr[ok]; K = G['tri_genre'][t]; el = np.zeros(len(t), int); a, b = h['u'][ok], h['v'][ok]; m = K == 0
    if m.any(): i = G['tri_id'][t[m]]; p = G['pans_at'][i]; s = G['tri_sous'][t[m]]; u = np.where(s == 0, a[m] + b[m], a[m]); v = np.where(s == 0, b[m], a[m] + b[m]); el[m] = p[:, 0] + np.clip(np.rint(v * (p[:, 2] - 1)), 0, p[:, 2] - 1).astype(int) * p[:, 1] + np.clip(np.rint(u * (p[:, 1] - 1)), 0, p[:, 1] - 1).astype(int)
    m = ~m; el[m] = G['tri_id'][t[m]]; e[ok] = el; dos = np.zeros(len(pr), bool); Ng = G['tri_n'][t]; dos[ok] = ((Ng * d[ok]).sum(1) > 0) & (K == 0); return e, dos
def ciel_de(d):
    out = np.zeros((G['nc'], len(d), 3), 'f4')
    for i, c in enumerate(G['couches']):
        k = G['ciel'].get(c)
        if k: h, m, b = k; y = d[:, 1:2]; out[i] = np.where(y > 0, m + (h - m) * np.sqrt(np.maximum(y, 0)), b)
    return out
def _rebond(a):
    i0, i1, K, graine = a; rg = np.random.default_rng(graine); P, N = G['P'][i0:i1], G['N'][i0:i1]; n = len(P); acc = np.zeros((G['nc'], n, 3), 'f4'); t, b = base(N); ph = rg.random(n) * 6.2832; dec = rg.random(n)
    for k in range(K): u = (k + dec) % K / K; r = np.sqrt(u); f = ph + k * 2.399963; d = t * (r * np.cos(f))[:, None] + b * (r * np.sin(f))[:, None] + N * np.sqrt(1 - u)[:, None]; h = G['sc'].run(P.astype('f4'), d.astype('f4'), output=True); e, dos = radiance(h, d); m = (e >= 0) & ~dos; acc[:, m] += G['B'][:, e[m]]; m = e < 0; acc[:, m] += ciel_de(d[m]) if m.any() else 0
    return i0, i1, acc / K
def _volume(a):
    i0, i1, K, graine = a; rg = np.random.default_rng(graine); P = G['VP'][i0:i1]; n = len(P); A = np.zeros((G['nc'], n, 3), 'f4'); B = np.zeros((G['nc'], n, 3), 'f4'); dos_ = np.zeros(n); lib = np.zeros(n); ouv = np.zeros(n); i = np.arange(K) + .5; y = 1 - 2 * i / K; r = np.sqrt(1 - y * y); f = i * 2.399963; dirs = np.stack([r * np.cos(f), y, r * np.sin(f)], 1)
    for k in range(K):
        d = np.tile(dirs[k], (n, 1)); h = G['sc'].run(P.astype('f4'), d.astype('f4'), output=True); e, dos = radiance(h, d); m = (e >= 0) & ~dos; L = np.zeros((G['nc'], n, 3), 'f4'); L[:, m] = G['B'][:, e[m]]; m2 = e < 0; L[:, m2] = ciel_de(d[m2]) if m2.any() else 0; A += L; B += L.mean(-1, keepdims=True) * dirs[k]; dos_ += dos; lib += np.minimum(np.where(e >= 0, h['tfar'], 40), 40); ouv += e < 0
    return i0, i1, A / K, B / K, dos_ / K, lib / K, ouv / K
def _ao(v, n, f, sol):
    """Occlusion par sommet d'un objet seul."""
    t = v[f]; c = (v.max(0) + v.min(0)) / 2; r = np.linalg.norm(v.max(0) - v.min(0)); 
    if sol: y = v[:, 1].min() - .002; q = np.array([[c[0] - 9, y, c[2] - 9], [c[0] + 9, y, c[2] - 9], [c[0] + 9, y, c[2] + 9], [c[0] - 9, y, c[2] + 9]]); t = np.concatenate([t, q[[[0, 2, 1], [0, 3, 2]]]])
    s = scene(t); R = min(.7, max(.12, r * .4)); a, b = base(n); acc = np.zeros(len(v)); K = 48; o = (v + n * .004).astype('f4')
    for k in range(K): u = (k + .5) / K; rr = math.sqrt(u); ph = k * 2.399963; d = a * rr * math.cos(ph) + b * rr * math.sin(ph) + n * math.sqrt(1 - u); h = s.run(o, d.astype('f4'), np.full(len(o), R, 'f4'), query='DISTANCE'); acc += np.clip(h / R, 0, 1)
    return np.clip(.25 + .75 * (acc / K) ** .8, 0, 1)
def range_atlas(T, W):
    o = np.argsort(-T[:, 1] * 10000 - T[:, 0]); P = np.zeros((len(T), 2), int); etages = []; y = 0
    for i in o:
        w, h = T[i]
        for e in etages:
            if e[1] >= h and e[2] + w <= W and h > e[1] * .55: P[i] = e[2], e[0]; e[2] += w; break
        else: etages.append([y, h, w]); P[i] = 0, y; y += h
    return P, y
def cuire(M, qualite=1., apercu=False, echelle_max=None):
    t0 = time.time(); dit = lambda *a: print(f'[{time.time() - t0:5.1f}s]', *a, flush=True); nc = len(M.couches); rg = np.random.default_rng(1)
    if apercu: qualite = .35
    # ── 1. surfaces cartographiées ──
    k_d = 1.
    while True:
        T = []
        for p in M.pans: lu, lv = np.linalg.norm(p['u']), np.linalg.norm(p['v']); d = p['dens'] * k_d * (.6 if apercu else 1); T.append((max(2, min(1500, math.ceil(lu * d) + 1)), max(2, min(1500, math.ceil(lv * d) + 1))))
        nb = len(T)
        for t in M.terrains: d = t['dens'] * k_d * (.6 if apercu else 1); T.append((min(2000, math.ceil((t['x1'] - t['x0']) * d) + 1), min(2000, math.ceil((t['z1'] - t['z0']) * d) + 1)))
        nv = sum(len(g['v']) for g in M.decors.values()); T = np.array(T, int).reshape(-1, 2); surf = ((T + 2).prod(1)).sum() + nv * 1.02; W = 1024 if surf < 9e5 else 2048; tourne = T[:, 1] > T[:, 0]; tourne[nb:] = False; Tt = np.where(tourne[:, None], T[:, ::-1], T); lig = math.ceil(nv / W)
        P, H = range_atlas(Tt + 2, W) if len(T) else (np.zeros((0, 2), int), 0); y_dec = H; H = H + lig
        if H <= (W if W == 1024 else 3072): break
        k_d *= .85
    H = max(4, (H + 3) // 4 * 4); dit(f'{len(M.pans)} pans, {len(M.poses)} objets posés, carte {W}×{H} densité ×{k_d:.2f}')
    at = np.zeros((len(T), 3), int); pos, nor, alb, ou = [], [], [], []; k = 0; lin = lambda c: (np.asarray(c, float)[..., :3] / 255) ** 2.2 * .82
    for i, p in enumerate(M.pans):
        w, h = T[i]; at[i] = k, w, h; lu, lv = np.linalg.norm(p['u']), np.linalg.norm(p['v']); re = .14 if abs(p['n'][1]) > .9 else .012; ru, rv = min(re, lu / 4), min(re, lv / 4); a = np.clip(np.linspace(0, lu, w), ru, lu - ru) / lu; b = np.clip(np.linspace(0, lv, h), rv, lv - rv) / lv; X = p['o'] + a[None, :, None] * p['u'] + b[:, None, None] * p['v'] + p['n'] * .004; pos.append(X.reshape(-1, 3)); nor.append(np.tile(p['n'], (w * h, 1))); alb.append(np.tile(lin(p['col']), (w * h, 1))); k += w * h
    for i, t in enumerate(M.terrains):
        w, h = T[nb + i]; at[nb + i] = k, w, h; X, Z = np.meshgrid(np.linspace(t['x0'], t['x1'], w), np.linspace(t['z0'], t['z1'], h)); gi = (X - t['x0']) / (t['x1'] - t['x0']) * (t['X'].shape[0] - 1); gj = (Z - t['z0']) / (t['z1'] - t['z0']) * (t['X'].shape[1] - 1); f = lambda A: ndimage.map_coordinates(A, [gi, gj], order=1); Y = f(t['Y']); N = np.stack([f(t['N'][..., q]) for q in range(3)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); C = np.stack([f(t['col'][..., q]) for q in range(3)], -1); pos.append((np.stack([X, Y, Z], -1) + N * .03).reshape(-1, 3)); nor.append(N.reshape(-1, 3)); alb.append(lin(C).reshape(-1, 3)); k += w * h
    n_carte = k
    for g in M.decors.values(): g['k'] = k; pos.append(g['v'] + g['n'] * .02); nor.append(g['n']); alb.append(lin(g['c'])); k += len(g['v'])
    n_tex = k
    # ── 2. triangles pour les rayons ──
    tri, gen, tid, sous, nm = [], [], [], [], []
    if M.pans: o = np.array([p['o'] for p in M.pans]); u = np.array([p['u'] for p in M.pans]); v = np.array([p['v'] for p in M.pans]); n = np.array([p['n'] for p in M.pans]); I = np.arange(nb); tri += [np.stack([o, o + u, o + u + v], 1), np.stack([o, o + u + v, o + v], 1)]; gen += [np.zeros(2 * nb, int)]; tid += [I, I]; sous += [np.zeros(nb, int), np.ones(nb, int)]; nm += [n, n]
    ext_pos, ext_nor, ext_alb = [], [], []
    def ajoute(t, n, c):  # triangles dont l'éclairage est calculé au centre
        nonlocal k; ne = len(t); tri.append(t); gen.append(np.ones(ne, int)); tid.append(np.arange(k, k + ne)); sous.append(np.zeros(ne, int)); nm.append(n); ext_pos.append(t.mean(1) + n * .01); ext_nor.append(n); ext_alb.append(c); k += ne
    def nt(t): n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    for i, t in enumerate(M.terrains):
        nx, nz = t['X'].shape; V = np.stack([t['X'], t['Y'], t['Z']], -1).reshape(-1, 3); a = (np.arange(nx - 1)[:, None] * nz + np.arange(nz - 1)).ravel(); f = np.concatenate([np.stack([a, a + 1, a + nz + 1], 1), np.stack([a, a + nz + 1, a + nz], 1)]); t['f'] = f; t['V'] = V; q = V[f]; c = q.mean(1); w, h = T[nb + i]; e = at[nb + i][0] + np.clip(np.rint((c[:, 2] - t['z0']) / (t['z1'] - t['z0']) * (h - 1)), 0, h - 1).astype(int) * w + np.clip(np.rint((c[:, 0] - t['x0']) / (t['x1'] - t['x0']) * (w - 1)), 0, w - 1).astype(int); tri.append(q); gen.append(np.ones(len(f), int)); tid.append(e); sous.append(np.zeros(len(f), int)); nm.append(nt(q))
    for g in M.decors.values(): q = g['v'][g['f']]; tri.append(q); gen.append(np.ones(len(q), int)); tid.append(g['k'] + g['f'][:, 0]); sous.append(np.zeros(len(q), int)); nm.append(nt(q))
    n_sans_objet = sum(len(t) for t in tri)
    for z, F in M.fixes.items():
        g = F.fini()
        if g is None: continue
        g['z'] = z; F.g = g; m = g['x'][g['f'][:, 0], 0] != D.VERRE; q = g['v'][g['f'][m]]; ajoute(q, nt(q), lin(g['c'][g['f'][m][:, 0]]))
    util = {p['o'] for p in M.poses}
    for nom in util:
        ob = M.objets[nom]; g = ob['g']; g['ao'] = _ao(g['v'], g['n'], g['f'], True)
    for p in M.poses:
        ob = M.objets[p['o']]
        if not ob['ombre']: continue
        g = ob['g']; m = g['x'][g['f'][:, 0], 0] != D.VERRE; q = (g['v'] @ (p['r'] * p['e']).T + p['p'])[g['f'][m]]; ajoute(q, nt(q), lin(g['c'][g['f'][m][:, 0]]) * lin(p['t']) / .82)
    tri = np.concatenate(tri); G.update(tri_genre=np.concatenate(gen), tri_id=np.concatenate(tid), tri_sous=np.concatenate(sous), tri_n=np.concatenate(nm), pans_at=at, nc=nc, couches=M.couches, ciel={c: tuple((np.array(D.coul(x[0])) / 255) ** 2.2 * x[1] for x in v) for c, v in M.ciel.items()}, lampes=[l for l in M.lampes if l['cuite']]); G['sc'] = scene(tri)
    Pp = np.concatenate(pos + ext_pos) if k else np.zeros((0, 3)); Np = np.concatenate(nor + ext_nor); A = np.concatenate(alb + ext_alb).astype('f4'); G['P'], G['N'] = Pp, Np; G['tex'] = (Pp, Np); dit(f'{len(tri)} triangles, {n_tex} points de carte, {k - n_tex} faces d’objets, {len(G["lampes"])} lampes')
    lc = [M.couches.index(l['couche']) for l in G['lampes']]; ctx = get_context('fork')
    # ── 3. direct ──
    E = np.zeros((nc, k, 3), 'f4')
    with ctx.Pool(NP) as p:
        for r in p.imap_unordered(_direct, _taches('tex', max(4, int(14 * qualite)))):
            if r: E[lc[r[0]], r[1]] += r[2][:, None] * G['lampes'][r[0]]['c'].astype('f4')
    dit('lumière directe')
    def lisse(E, s, tc=0):
        for i in range(len(T)):
            o, w, h = at[i]
            if w * h > 8:
                q = E[:, o:o + w * h].reshape(nc, h, w, 3); g = ndimage.gaussian_filter(q, (0, s, s, 0), mode='nearest', truncate=2.5)
                if tc and min(w, h) > 5:  # la teinte est lissée bien plus que la lumière : pas de taches de couleur
                    l = g.mean(-1, keepdims=True); c = ndimage.gaussian_filter(q, (0, tc, tc, 0), mode='nearest', truncate=2.2); g = c * (l / np.maximum(c.mean(-1, keepdims=True), 1e-7)).clip(0, 6)
                q[:] = g
    lisse(E, .45); tot = E.copy()
    # ── 4. rebonds ──
    src = E
    for b in range(2 if apercu else 3):
        G['B'] = src * A; K = max(8, int((44, 28, 16)[b] * qualite)); pas = 40000
        with ctx.Pool(NP) as p:
            R = np.zeros_like(E)
            for i0, i1, a in p.imap_unordered(_rebond, [(i, min(i + pas, k), K, i + b) for i in range(0, k, pas)]): R[:, i0:i1] = a
        lisse(R, 1.8, 6.); tot += R; src = R; dit('rebond', b + 1, f'moyenne {R.mean():.4f}')
    # ── 5. volume de lumière ──
    G['B'] = tot * A; mn = np.min([z['a'] for z in M.zones], 0); mx = np.max([z['b'] for z in M.zones], 0); ph, pv = M.vol; dims = np.maximum(2, np.ceil((mx - mn) / [ph, pv, ph]).astype(int) + 1)
    while dims.prod() > 420000: ph *= 1.1; pv *= 1.05; dims = np.maximum(2, np.ceil((mx - mn) / [ph, pv, ph]).astype(int) + 1)
    gp = np.stack(np.meshgrid(*[mn[i] + np.arange(dims[i]) * [ph, pv, ph][i] for i in range(3)], indexing='ij'), -1).reshape(-1, 3); G['VP'] = gp; nvp = len(gp); VA = np.zeros((nc, nvp, 3), 'f4'); VB = np.zeros((nc, nvp, 3), 'f4'); dos = np.zeros(nvp); lib = np.zeros(nvp); ouv = np.zeros(nvp); G['vol'] = (gp, None)
    dans = np.zeros(nvp, bool)
    for z in M.zones: dans |= ((gp >= np.array(z['a']) - ph) & (gp <= np.array(z['b']) + ph)).all(1)
    ix = np.nonzero(dans)[0]; G['VP'] = gp[ix]; G['vol'] = (gp[ix], None); K = max(24, int(72 * qualite)); pas = 12000
    with ctx.Pool(NP) as p:
        a1 = p.imap_unordered(_volume, [(i, min(i + pas, len(ix)), K, i) for i in range(0, len(ix), pas)]); 
        for i0, i1, a, b, d_, l_, o_ in a1: q = ix[i0:i1]; VA[:, q] = a; VB[:, q] = b; dos[q] = d_; lib[q] = l_; ouv[q] = o_
        for r in p.imap_unordered(_direct, _taches('vol', max(3, int(6 * qualite)))):
            if r: c = G['lampes'][r[0]]['c'].astype('f4'); q = ix[r[1]]; VA[lc[r[0]], q] += r[2][:, None] * c / 4; VB[lc[r[0]], q] += r[3] * r[2][:, None] * c.mean() / 4
    bon = dans & (dos < .28); sh = tuple(dims); d_, idx = ndimage.distance_transform_edt(~bon.reshape(sh), return_indices=True); src_ = np.ravel_multi_index(idx, sh).ravel(); VA, VB = VA[:, src_], VB[:, src_]; dit(f'volume {dims.tolist()} ({bon.mean():.0%} utiles)')
    # ── 6. zones : écho et visibilité ──
    gz = np.full(nvp, -1)
    for i, z in enumerate(M.zones):
        m = bon & ((gp >= z['a']) & (gp <= z['b'])).all(1); z['libre'] = round(float(lib[m].mean()) if m.any() else 5, 2); z['ouvert'] = round(float(ouv[m].mean()) if m.any() else 0, 3); z['pts'] = gp[m]
    nz = len(M.zones); vis = np.eye(nz, dtype=bool); sc2 = scene(tri[:n_sans_objet]) if n_sans_objet else None; o, d, L, I, J = [], [], [], [], []
    for i in range(nz):
        for j in range(i + 1, nz):
            a, b = M.zones[i], M.zones[j]; e = np.maximum(0, np.maximum(np.array(a['a']) - b['b'], np.array(b['a']) - a['b']))
            if np.linalg.norm(e) > getattr(M, 'vismax', 90): continue
            if np.linalg.norm(e) < .4: vis[i, j] = vis[j, i] = True; continue
            if not len(a['pts']) or not len(b['pts']): continue
            n = 500; p, q = a['pts'][rg.integers(len(a['pts']), size=n)] + rg.uniform(-.3, .3, (n, 3)), b['pts'][rg.integers(len(b['pts']), size=n)] + rg.uniform(-.3, .3, (n, 3)); v = q - p; l = np.linalg.norm(v, axis=1); o.append(p); d.append(v / l[:, None]); L.append(l); I += [i] * n; J += [j] * n
    if o and sc2 is not None:
        r = sc2.run(np.concatenate(o).astype('f4'), np.concatenate(d).astype('f4'), np.concatenate(L).astype('f4'), query='OCCLUDED') != 0; I, J = np.array(I), np.array(J); c = np.zeros((nz, nz)); np.add.at(c, (I[r], J[r]), 1); vis |= (c + c.T) > 0
    # ── 7. collisions ──
    ct, cm = [], []
    def sol_boite(c, h, R, m): s = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * h @ np.asarray(R).T + c; ct.append(s[[[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]]]); cm.append(np.full(12, m))
    for p in M.pans:
        if p['solide']: o, u, v = p['o'], p['u'], p['v']; ct.append(np.array([[o, o + u, o + u + v], [o, o + u + v, o + v]])); cm.append(np.full(2, p['mat']))
    for t in M.terrains:
        if t['solide']: f = t['f'] if 'utile' not in t else t['f'][t['utile'](t['V'][t['f']].mean(1))]; ct.append(t['V'][f]); cm.append(t['mat'].ravel()[f[:, 0]])
    for g in M.decors.values():
        if g['solide']: ct.append(g['v'][g['f']]); cm.append(g['x'][g['f'][:, 0], 0])
    for F in M.fixes.values(): [sol_boite(c, h, R, 5) for c, h, R in F.boites]
    for c, h, R in M.solides: sol_boite(c, h, R, 8)
    for p in M.poses:
        ob = M.objets[p['o']]
        if not p['s'] or not ob['solide']: continue
        g = ob['g']; m = int(np.bincount(g['x'][:, 0].astype(int)).argmax())
        if ob['solide'] == 'maille': ct.append((g['v'] @ (p['r'] * p['e']).T + p['p'])[g['f']]); cm.append(np.full(len(g['f']), m))
        elif ob['solide'] == 'propre': [sol_boite(p['r'] @ (np.asarray(c) * p['e']) + p['p'], h * p['e'], p['r'] @ R, m) for c, h, R in ob['boites']]
        else: a, b = g['v'].min(0), g['v'].max(0); sol_boite(p['r'] @ ((a + b) / 2 * p['e']) + p['p'], (b - a) / 2 * p['e'], p['r'], m)
    ct = np.concatenate(ct); cm = np.concatenate(cm).astype('u1'); ar = np.linalg.norm(np.cross(ct[:, 1] - ct[:, 0], ct[:, 2] - ct[:, 0]), axis=1) > 1e-7; ct, cm = ct[ar], cm[ar]; dit(len(ct), 'triangles de collision'); nav = praticable(M, ct, mn, mx); dit(f'sol praticable : {len(nav["h"])} cases')
    ecrit(M, nav, ct, cm, vis, tot, n_tex, n_carte, T, at, nb, P, tourne, W, H, y_dec, VA, VB, dims, (ph, pv), mn, dit)
    return M
def praticable(M, ct, mn, mx):
    """Grille de cases praticables, plusieurs étages possibles, avec marge aux obstacles."""
    pas = M.pasnav; s = scene(ct); nx, nz = [int(math.ceil((mx[i] - mn[i]) / pas)) for i in (0, 2)]; X, Z = np.meshgrid(np.arange(nx), np.arange(nz), indexing='ij'); X, Z = X.ravel(), Z.ravel(); o = np.stack([mn[0] + (X + .5) * pas, np.full(X.size, mx[1] + 1.), mn[2] + (Z + .5) * pas], 1); act = np.arange(X.size); y = o[:, 1].copy(); C = []; n = nt3(ct)
    dn = np.array([0, -1, 0], 'f4'); up = np.array([0, 1, 0], 'f4')
    for _ in range(14):
        if not len(act): break
        q = o[act].copy(); q[:, 1] = y[act]; h = s.run(q.astype('f4'), np.tile(dn, (len(q), 1)), output=True); ok = h['primID'] >= 0; act = act[ok]; hy = q[ok, 1] - h['tfar'][ok]; ny = n[h['primID'][ok], 1]; y[act] = hy - .02; m = ny > .62
        if m.any():
            p = q[ok][m].copy(); p[:, 1] = hy[m] + .05; lib = s.run(p.astype('f4'), np.tile(up, (len(p), 1)), np.full(len(p), 1.45, 'f4'), query='OCCLUDED') != 0; a = act[m][lib]; C.append(np.stack([X[a], Z[a], hy[m][lib]], 1))
    C = np.concatenate(C); C = C[M.navsi(mn[0] + (C[:, 0] + .5) * pas, mn[2] + (C[:, 1] + .5) * pas, C[:, 2])] if hasattr(M, 'navsi') else C; o = np.lexsort((C[:, 2], C[:, 1], C[:, 0])); C = C[o]; gx, gz, gh = C[:, 0].astype(int), C[:, 1].astype(int), C[:, 2]; par = {}
    for i in range(len(C)): par.setdefault((gx[i], gz[i]), []).append(i)
    col = np.full((nx, nz, 8), -1); [col.__setitem__((a[0], a[1], slice(0, min(8, len(b)))), b[:8]) for a, b in par.items()]
    V = np.full((len(C), 8), -1); DI = [(1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, 1), (-1, -1), (1, -1)]; ctr = np.stack([mn[0] + (gx + .5) * pas, gh, mn[2] + (gz + .5) * pas], 1)
    for k, (dx, dz) in enumerate(DI):
        a, b = gx + dx, gz + dz; ok = (a >= 0) & (b >= 0) & (a < nx) & (b < nz); cand = np.full((len(C), 8), -1); cand[ok] = col[a[ok], b[ok]]; dh = np.where(cand >= 0, np.abs(gh[np.maximum(cand, 0)] - gh[:, None]), 9); j = dh.argmin(1); m = dh[np.arange(len(C)), j] < .42 * (1.35 if k > 3 else 1) * max(1, pas / .3); i = np.nonzero(m)[0]; t = cand[i, j[i]]; libre = np.ones(len(i), bool)
        for hh in (.45, .95, 1.4): p = ctr[i] + [0, hh, 0]; q = ctr[t] + [0, hh, 0]; v = q - p; l = np.linalg.norm(v, axis=1); libre &= s.run(p.astype('f4'), (v / l[:, None]).astype('f4'), l.astype('f4'), query='OCCLUDED') != 0
        V[i[libre], k] = t[libre]
    # accessibles depuis les repères
    vu = np.zeros(len(C), bool); pile = []; dep = [r['p'] for r in M.rep.values() if not r.get('hors')]
    for r in dep:
        e = np.abs(ctr - np.array(r)); k = np.nonzero((e[:, 0] < pas * 1.5) & (e[:, 2] < pas * 1.5) & (e[:, 1] < 1.2))[0]
        if len(k): k = k[np.argmin(e[k].sum(1))]; pile.append(k); vu[k] = True
    if not dep: vu[:] = True
    fr = np.array(pile, int)
    while len(fr): q = V[fr].ravel(); q = np.unique(q[q >= 0]); q = q[~vu[q]]; vu[q] = True; fr = q
    ren = np.cumsum(vu) - 1; V = V[vu]; V = np.where((V >= 0) & vu[np.maximum(V, 0)], ren[np.maximum(V, 0)], -1); gx, gz, gh, ctr = gx[vu], gz[vu], gh[vu], ctr[vu]
    marge = np.full(len(gh), 99.); fr = np.nonzero((V[:, :4] < 0).any(1))[0]; marge[fr] = 0  # distance au bord
    for _ in range(12):
        m = marge.copy()
        for k in range(8): ok = V[:, k] >= 0; m[ok] = np.minimum(m[ok], marge[V[ok, k]] + (1 if k < 4 else 1.414))
        if (m == marge).all(): break
        marge = m
    return dict(x=gx, z=gz, h=gh, v=V, m=np.minimum(marge * pas * 20, 255), nx=nx, nz=nz, pas=pas, o=mn)
def nt3(t): n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
def ecrit(M, nav, ct, cm, vis, tot, n_tex, n_carte, T, at, nb, P, tourne, W, H, y_dec, VA, VB, dims, pv, mn, dit):
    os.makedirs(D.RES, exist_ok=True); nc = len(M.couches); B = []; off = 0; J = dict(nom=M.nom, couches=M.couches, carte=[W, H], zones=[{k: v for k, v in z.items() if k != 'pts'} for z in M.zones], reperes=M.rep, brouillard=M.brouillard, portes=M.portes, max=[], **getattr(M, 'extra', {}))
    def met(a, t):
        nonlocal off; b = np.ascontiguousarray(a, t).tobytes(); r = [off, len(b)]; B.append(b); off += len(b)
        if off % 4: q = 4 - off % 4; B.append(b'\0' * q); off += q
        return r
    # carte de lumière : racine cubique, 8 bits
    for c in range(nc):
        L = tot[c][:n_tex]; mxl = max(.05, float(np.percentile(L, 99.9)) * 1.05); J['max'].append(round(mxl, 4)); im = np.zeros((H, W, 3), 'f4')
        for i in range(len(T)):
            o, w, h = at[i]; q = L[o:o + w * h].reshape(h, w, 3); q = np.pad(q, ((1, 1), (1, 1), (0, 0)), mode='edge'); q = q.transpose(1, 0, 2) if tourne[i] else q; x, y = P[i]; im[y:y + q.shape[0], x:x + q.shape[1]] = q
        nd = n_tex - n_carte
        if nd: im[y_dec:].reshape(-1, 3)[:nd] = L[n_carte:]
        im = np.clip(np.cbrt(im / mxl) * 255 + np.random.default_rng(c).uniform(-.5, .5, im.shape) * .9 + .5, 0, 255).astype('u1'); Image.fromarray(im).save(os.path.join(D.RES, f'{M.nom}_{c}.webp'), quality=96, method=6, use_sharp_yuv=True)
    # volume
    vt = []; Vm = []
    for c in range(nc): A = VA[c]; mxa = max(.01, float(np.percentile(A, 99.7)) * 1.05); Vm.append(round(mxa, 5)); a = np.clip(np.cbrt(A / mxa) * 255 + .5, 0, 255); b = np.clip(VB[c] / np.maximum(A.mean(-1, keepdims=True), 1e-6) * 127 + 128, 0, 255); sh = tuple(dims); f = lambda q: np.concatenate([q, np.full((len(q), 1), 255.)], 1).reshape(sh + (4,)).transpose(1, 2, 0, 3); vt.append([met(f(a), 'u1'), met(f(b), 'u1')])
    J['volume'] = dict(d=[int(x) for x in dims], o=[float(x) for x in mn], pas=[pv[0], pv[1], pv[0]], t=vt, max=Vm)
    # géométrie fixe, par zone
    par = {}; joint = bords(M.pans)
    def ajoute(z, v, n, u, c, x, l, f, e=None): p = par.setdefault(z, [[], [], [], [], [], [], [], [], 0]); [p[i].append(np.asarray(a, float)) for i, a in enumerate((v, n, u, c, x, l))]; p[6].append(np.full((len(v), 4), 90.) if e is None else np.asarray(e, float)); p[7].append(np.asarray(f, int) + p[8]); p[8] += len(v)
    for i, p in enumerate(M.pans):
        o, u, v = p['o'], p['u'], p['v']; lu, lv = np.linalg.norm(u), np.linalg.norm(v); w, h = T[i]; x, y = P[i]; q = np.array([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]], float) + .5 + 1; q = (q[:, ::-1] if tourne[i] else q) + [x, y]; b = np.floor(np.array(p['uv0'], float) / 8) * 8; uv = np.array([[0, 0], [lu, 0], [lu, lv], [0, lv]]) + p['uv0'] - b; uv = uv[:, ::-1] if p['tuv'] else uv; ajoute(p['zone'], [o, o + u, o + u + v, o + v], [p['n']] * 4, uv, [[*p['col'], 255]] * 4, [[p['mat'], p['lueur'] * 255, 0, 0]] * 4, q, [(0, 1, 2), (0, 2, 3)], np.array([[0, lu, 0, lv], [lu, 0, 0, lv], [lu, 0, lv, 0], [0, lu, lv, 0]]) + np.where(joint[i], 90., 0.))
    for i, t in enumerate(M.terrains):
        w, h = T[nb + i]; x, y = P[nb + i]; V = t['V']; q = np.stack([(V[:, 0] - t['x0']) / (t['x1'] - t['x0']) * (w - 1) + 1.5 + x, (V[:, 2] - t['z0']) / (t['z1'] - t['z0']) * (h - 1) + 1.5 + y], 1); nvx = len(V); c = np.concatenate([t['col'].reshape(-1, 3), np.full((nvx, 1), 255)], 1); X = np.zeros((nvx, 4)); X[:, 0] = t['mat'].ravel(); cz = V[t['f']].mean(1); fz = np.array([M._zone(p + [0, .5, 0]) for p in cz]) if len(M.zones) > 1 else np.zeros(len(cz), int)
        for z in np.unique(fz): f = t['f'][fz == z]; ids, f2 = np.unique(f, return_inverse=True); ajoute(int(z), V[ids], t['N'].reshape(-1, 3)[ids], V[ids][:, [0, 2]], c[ids], X[ids], q[ids], f2.reshape(-1, 3))
    for g in M.decors.values(): e = g['k'] - n_carte + np.arange(len(g['v'])); x = g['x'].copy(); x[:, 3] = 2; ajoute(g['z'], g['v'], g['n'], g['u'], g['c'], x, np.stack([e % W + .5, e // W + y_dec + .5], 1), g['f'])
    vz = {}
    for z, F in M.fixes.items():
        g = getattr(F, 'g', None)
        if g is None: continue
        x = g['x'].copy(); x[:, 3] = 1; v = x[g['f'][:, 0], 0] == D.VERRE; ajoute(z, g['v'], g['n'], g['u'], g['c'], x, np.zeros((len(x), 2)), g['f'][~v])
        if v.any(): f = g['f'][v]; ids, f2 = np.unique(f, return_inverse=True); vz[z] = dict(v=g['v'][ids], n=g['n'][ids], u=g['u'][ids], c=g['c'][ids], x=x[ids], f=f2.reshape(-1, 3))
    def geo(v, n, u, c, x, l, f, e=None): f = np.asarray(f).reshape(-1); return dict(n=len(v), v=met(v, 'f4'), nr=met(np.clip(np.concatenate([n, np.zeros((len(n), 1))], 1) * 127, -127, 127), 'i1'), uv=met(u, 'f4'), c=met(np.clip(c, 0, 255), 'u1'), x=met(np.clip(np.rint(x), 0, 255), 'u1'), **({'l': met(np.clip(np.asarray(l) / [W, H] * 65535, 0, 65535), 'u2')} if l is not None else {}), **({'e': met(e, 'f4')} if e is not None else {}), f=met(f, 'u4' if len(v) > 65535 else 'u2'), nf=len(f), g32=int(len(v) > 65535), b=[[round(float(q), 3) for q in v.min(0)], [round(float(q), 3) for q in v.max(0)]])
    J['geo'] = []
    for z, p in sorted(par.items()): J['geo'].append(dict(zone=z, **(lambda q: geo(*q[:6], q[7], q[6]))([np.concatenate(a) for a in p[:8]])))
    J['verre'] = [dict(zone=z, **geo(g['v'], g['n'], g['u'], g['c'], g['x'], None, g['f'])) for z, g in vz.items()]
    # objets répétés
    J['objets'] = {}; noms = sorted({p['o'] for p in M.poses} | {n for n, o in M.objets.items() if o.get('garde')}); 
    for n in noms:
        ob = M.objets[n]; g = ob['g']; c = g['c'].copy(); c[:, 3] = g.get('ao', np.ones(len(c))) * 255; x = g['x'].copy(); x[:, 3] = 1; v = x[g['f'][:, 0], 0] == D.VERRE; J['objets'][n] = dict(portee=ob['portee'], **geo(g['v'], g['n'], g['u'], c, x, None, g['f'][~v]))
        if v.any(): f = g['f'][v]; ids, f2 = np.unique(f, return_inverse=True); J['objets'][n]['verre'] = geo(g['v'][ids], g['n'][ids], g['u'][ids], c[ids], x[ids], None, f2)
    J['poses'] = {n: [[*[round(float(q), 3) for q in p['p']], *[round(float(q), 4) for q in quat(p['r'])], round(float(np.mean(p['e'])), 3), p['z'], int.from_bytes(bytes(p['t']), 'big')] for p in M.poses if p['o'] == n] for n in noms}
    J['lampes'] = [dict(p=[round(float(q), 3) for q in l['p']], c=[round(float(q), 4) for q in l['c']], couche=l['couche'], type=l['type'], d=[round(float(q), 3) for q in l['d']], cone=round(l['cone'], 4), portee=round(l['portee'], 2), halo=l['halo'], nom=l['nom'], z=M._zone(l['p'])) for l in M.lampes if l['halo'] or l['nom'] or not l['cuite'] or l['type'] == 'soleil']
    J['col'] = dict(n=len(ct), v=met(ct, 'f4'), m=met(cm, 'u1')); J['nav'] = dict(n=len(nav['h']), nx=nav['nx'], nz=nav['nz'], pas=nav['pas'], o=[float(x) for x in nav['o']], x=met(nav['x'], 'u2'), z=met(nav['z'], 'u2'), h=met(nav['h'], 'f4'), v=met(nav['v'], 'i4'), m=met(nav['m'], 'u1')); J['vis'] = [''.join('1' if q else '0' for q in l) for l in vis]
    open(os.path.join(D.RES, M.nom + '.bin'), 'wb').write(b''.join(B)); json.dump(J, open(os.path.join(D.RES, M.nom + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'), default=lambda o: o.item()); tv = sum(g['nf'] // 3 for g in J['geo']) + sum(J['objets'][n]['nf'] // 3 * len(J['poses'][n]) for n in noms); dit(f'{M.nom} : {tv} triangles au total, {off / 1e6:.1f} Mo, vis {vis.mean():.0%}')
def bords(pans):
    """Pour chaque côté (u-, u+, v-, v+) : vrai si une autre surface du même plan le prolonge (pas de trait à cet endroit)."""
    n = len(pans); J = np.zeros((n, 4), bool)
    if not n: return J
    O = np.array([p['o'] for p in pans]); U = np.array([p['u'] for p in pans]); V = np.array([p['v'] for p in pans]); N = np.array([p['n'] for p in pans]); K = [(p['mat'], p['col']) for p in pans]; k = np.array([hash(a) for a in K]); lu, lv = np.linalg.norm(U, axis=1), np.linalg.norm(V, axis=1)
    for i in range(n):
        m = (N @ N[i] > .99) & (np.abs((O - O[i]) @ N[i]) < .02) & (k == k[i]); m[i] = False; q = np.nonzero(m)[0]
        if not len(q): continue
        for c, (a, b) in enumerate(((-1, .5), (2, .5), (.5, -1), (.5, 2))):
            e = .02; f = lambda t, l: -e / l if t == -1 else (1 + e / l if t == 2 else t); P = O[i] + U[i] * f(a, lu[i]) + V[i] * f(b, lv[i]); w = P - O[q]; x, y = (w * U[q]).sum(1) / lu[q] ** 2, (w * V[q]).sum(1) / lv[q] ** 2; J[i, c] = ((x > -.001) & (x < 1.001) & (y > -.001) & (y < 1.001)).any()
    return J
def quat(m):
    t = np.trace(m)
    if t > 0: s = math.sqrt(t + 1) * 2; return (m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, s / 4
    i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(max(1e-12, 1 + m[i, i] - m[j, j] - m[k, k])) * 2; q = [0] * 4; q[i] = s / 4; q[j] = (m[j, i] + m[i, j]) / s; q[k] = (m[k, i] + m[i, k]) / s; q[3] = (m[k, j] - m[j, k]) / s; return tuple(q)
