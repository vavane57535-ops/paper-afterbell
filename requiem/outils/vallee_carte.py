"""Carte papier de la vallée : res/carte.webp, 1024 × 1024, vue de dessus. Le nord (z = -210) est en haut ; x0 = z0 = -210, côté 420. Lancer seul : python vallee_carte.py"""
import io, math, os, numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops; from scipy import ndimage; from skimage import measure
from vallee_plan import *
RES_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'res'); T_ = 2048; K = T_ / (2 * DEMI)
def police(nom, t):
    from fontTools.ttLib import TTFont; f = TTFont(os.path.join(RES_, 'police', nom + '-latin-400-normal.woff2')); f.flavor = None; b = io.BytesIO(); f.save(b); b.seek(0); return ImageFont.truetype(b, t)
def bruit(q, n, s, g=1.): a = ndimage.gaussian_filter(q.normal(0, 1, (n, n)), s, mode='wrap'); return a / a.std() * g
BATS = [(-27, 131, 27, 146), (7.6, 121.2, 12.2, 125.2), (-109, 138, -87, 151), (-168, 37, -153.6, 49.4), (-137.4, -83, -130.6, -76.4), (-141, -20.6, -126, -11), (118, -152, 164, -134), (164, -146, 176, -134), (-14, -171, -3, -163), (46.4, -90.6, 50.8, -86.8), (69, -30, 81, -20.4), (163.6, 99.6, 169.6, 106.4), (145, 2.6, 173.4, 17.4), (162.4, -4.4, 169.4, 2.6), (119.5, 10.6, 129.6, 19), (119, 32.4, 129.6, 40), (120, 43, 129.6, 51.6), (120.4, 54.4, 129.6, 62.4), (144.4, -25.4, 154, -14.6), (144.4, 57.4, 154, 66), (158, 48, 167, 57), (108.6, -24, 115.6, -15), (108.5, 40, 115.4, 49), (119.6, -10.4, 129.6, -1.4), (119.6, 21.4, 129.6, 30.4), (144.4, -11.4, 154.4, -2.4), (144.4, 46.2, 154.4, 55.2), (118.6, -25, 129.6, -13.6), (-164, -110, -154, -105)]
NOMS = [('Paper School', 0, 161, 0, 1.25), ('l\'arrêt', -26, 103, -4, .95), ('Station', -98, 128, 3, 1.), ('la casse', -76, 158, -3, .95), ('La Ferme', -160, 71, 2, 1.1), ('le maïs', -69, 49, -5, 1.), ('Forêt profonde', -160, -44, -7, 1.15), ('garde-chasse', -112, -92, 3, .9), ('Scierie', -134, -29, 3, .95), ('blockhaus', -159, -120, -4, .95), ('Col fermé', 22, -197, 3, 1.), ('télésiège', -34, -176, -6, .95), ('Tunnel', 1, -139, 2, .9), ('Hôpital', 141, -161, -2, 1.2), ('LE BOURG', 176, -42, -4, 1.2), ('église', 186, 22, 4, .85), ('lac Noir', 105, 136, -5, 1.25), ('cimetière', 178, 90, 4, .95), ('vieux puits', 180, 134, -4, .95), ('le pont', 80, 100, 14, .95), ('camp militaire', -8, -88, -4, .9), ('émetteur', 60, -101, 3, .95), ('chantier', 76, -42, 3, .9), ('calvaire', 24, 28, -3, .88), ('jeux', 45, 78, 3, .88)]
def carte(sortie=None):
    q = np.random.default_rng(12); px = lambda x: (np.asarray(x, float) + DEMI) * K
    trem = [ndimage.gaussian_filter(q.normal(0, 1, (260, 260)), 5) * 32 for _ in range(2)]                  # la main tremble : déplacement lisse des traits
    def main(X, Z, e=1.): X, Z = np.atleast_1d(np.asarray(X, float)), np.atleast_1d(np.asarray(Z, float)); a, b = [np.clip((v + DEMI) / (2 * DEMI) * 259, 0, 259) for v in (X, Z)]; return px(X) + e * ndimage.map_coordinates(trem[0], [a, b], order=1), px(Z) + e * ndimage.map_coordinates(trem[1], [a, b], order=1)
    enc = Image.new('L', (T_, T_), 0); d = ImageDraw.Draw(enc); lav = Image.new('L', (T_, T_), 0); dl = ImageDraw.Draw(lav); eau = Image.new('L', (T_, T_), 0); de = ImageDraw.Draw(eau); rou = Image.new('L', (T_, T_), 0); dr = ImageDraw.Draw(rou)
    def trait(P, l, f, dd=d, tirets=None, e=1.):
        P = np.asarray(P, float); X, Z = main(P[:, 0], P[:, 1], e); s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(X), np.diff(Z)))]); n = max(2, int(s[-1] / 4)); t = np.linspace(0, s[-1], n); x, y = np.interp(t, s, X), np.interp(t, s, Z); w = l * (1 + .25 * np.sin(t * .021 + q.uniform(0, 6)) + .1 * q.normal(0, 1, n))
        for i in range(n - 1):
            if tirets and t[i] % (tirets[0] + tirets[1]) > tirets[0]: continue
            dd.line((x[i], y[i], x[i + 1], y[i + 1]), fill=int(np.clip(f * (.86 + .14 * math.sin(t[i] * .05)), 0, 255)), width=max(1, round(w[i])))
    # courbes de niveau
    n = 421; G = np.linspace(-DEMI, DEMI, n); X, Z = np.meshgrid(G, G, indexing='ij'); H_ = ndimage.gaussian_filter(surface(X, Z), 2.2)
    for k, h in enumerate(np.arange(2, 44, 2.)):
        for C in measure.find_contours(H_, h): len(C) > 26 and trait(np.stack([C[:, 0] - DEMI, C[:, 1] - DEMI], 1)[::2], 2.2 if k % 5 else 3.4, 70 if k % 5 else 105)
    # lac, ruisseau
    for C in measure.find_contours(dlac(X, Z), .98): x, y = main(C[:, 0] - DEMI, C[:, 1] - DEMI); de.polygon(list(zip(x, y)), fill=150); trait(C - DEMI, 5, 230)
    for z in np.arange(92, 160, 4.2):
        for x in np.arange(56, 154, 11): c = np.array([x + q.uniform(-3, 3), z + q.uniform(-1, 1)]); L = q.uniform(3, 7); float(dlac(c[:1], c[1:])[0]) < .86 and trait([(c[0] + t, c[1] + .5 * math.sin(t * 1.4)) for t in np.linspace(-L, L, 9)], 2.4, 130)
    trait(RUIS.p[:, :2] if RUIS.p.shape[1] == 2 else RUIS.p[:, [0, 2]], 5, 150)
    # bois : petits sapins à la plume
    for x in np.arange(-206, 208, 7.4):
        for z in np.arange(-206, 208, 7.4):
            a, b = x + q.uniform(-2.6, 2.6), z + q.uniform(-2.6, 2.6); A, B_ = np.array([a]), np.array([b])
            if q.random() > float(bois(A, B_)[0]) * 1.05 or droute(A, B_)[0] < 7 or dpistes(A, B_)[0] < 4: continue
            u, v = [float(t[0]) for t in main(a, b)]; t = q.uniform(9, 14); f = int(q.uniform(120, 185)); [d.line((u - t * k, v - t * (1.5 - 1.5 * k) + t * .5, u, v - t * (2.2 - 1.5 * k), u + t * k, v - t * (1.5 - 1.5 * k) + t * .5), fill=f, width=3) for k in (.45, .8)]; d.line((u, v - t * 1.4, u, v + t), fill=f, width=2)
    # maïs : rangs serrés
    x0, z0, x1, z1 = CHAMP; [trait([(x, z0 + 1), (x + q.uniform(-.6, .6), z1 - 1)], 2.2, 120, tirets=(16, 9)) for x in np.arange(x0 + 2, x1, 3.6)]; trait([(x0, z0), (x1, z0), (x1, z1), (x0, z1), (x0, z0)], 3, 170)
    # route : double trait sur fond clair ; pistes en tirets
    for T in PISTES.values(): P = np.array([T.en(u, 0.) for u in np.linspace(0, T.L, max(4, int(T.L / 3)))], float)[:, [0, 2]]; x, y = main(P[:, 0], P[:, 1]); d.line(list(zip(x, y)), fill=0, width=18); trait(P, 6, 205, tirets=(30, 16))
    U = np.linspace(0, BOUCLE.L, 320); P = {l: np.array([B_[:3] for B_ in (BOUCLE.en(u % BOUCLE.L, l) for u in U)], float)[:, [0, 2]] for l in (-4., 0., 4.)}; x, y = main(P[0.][:, 0], P[0.][:, 1]); d.line(list(zip(x, y)), fill=0, width=int(8 * K)); [trait(P[l], 7, 240) for l in (-4., 4.)]
    a, b = TUNNEL; [trait(np.array([BOUCLE.en(u, l)[:3] for u in np.linspace(a, b, 24)], float)[:, [0, 2]], 7, 0) for l in (-4., 4.)]; [trait(np.array([BOUCLE.en(u, l)[:3] for u in np.linspace(a, b, 24)], float)[:, [0, 2]], 6, 235, tirets=(14, 14)) for l in (-4.4, 4.4)]
    [trait(np.array([BOUCLE.en(u, l)[:3] for l in (-7, 7)], float)[:, [0, 2]], 5, 230) for u in (*PONT, *TUNNEL)]
    # bâtiments hachurés
    for x0, z0, x1, z1 in BATS:
        e = .35; R = [(x0, z0), (x1, z0), (x1, z1), (x0, z1), (x0, z0)]; x, y = main([a for a, _ in R], [b for _, b in R], e); d.polygon(list(zip(x, y)), fill=110); trait(R, 5, 250, e=e)
        for t in np.arange(1.4, (x1 - x0) + (z1 - z0), 1.7): p = (x0 + min(t, x1 - x0), z0 + max(0, t - (x1 - x0))); r = (x0 + max(0, t - (z1 - z0)), z0 + min(t, z1 - z0)); trait([p, r], 2.4, 215, e=e)
    for x, z in ((181, 8), (150, 98), (160.6, 112), (11.6, 18.6)): u, v = [float(t[0]) for t in main(x, z, .35)]; d.line((u, v - 26, u, v + 18), fill=245, width=6); d.line((u - 13, v - 12, u + 13, v - 12), fill=245, width=6)
    x, y = [float(t[0]) for t in main(163.4, 123)]; d.ellipse((x - 11, y - 11, x + 11, y + 11), outline=245, width=6); x, y = [float(t[0]) for t in main(40.4, -87)]; d.line((x - 12, y + 16, x, y - 26, x + 12, y + 16), fill=245, width=5)
    trait([(72, 140.2), (93, 140.2)], 8, 245)
    # noms à la main, fond du papier réservé autour des lettres
    rs = lambda t: police('rock-salt', t); reserve = Image.new('L', (T_, T_), 0); txt = Image.new('L', (T_, T_), 0)
    for t, x, z, a, e in NOMS:
        f = rs(int(33 * e)); w = f.getbbox(t); c = Image.new('L', (w[2] + 60, w[3] + 60), 0); ImageDraw.Draw(c).text((30, 24), t, font=f, fill=245); c = c.rotate(a, expand=True, resample=Image.BICUBIC); u = int(np.clip(px(x) - c.width / 2, 60, T_ - c.width - 60)); v = int(np.clip(px(z) - c.height / 2, 50, T_ - c.height - 50)); r = c.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(3)); reserve.paste(ImageChops.lighter(reserve.crop((u, v, u + c.width, v + c.height)), r), (u, v)); txt.paste(ImageChops.lighter(txt.crop((u, v, u + c.width, v + c.height)), c), (u, v))
    # crayon rouge d'une autre main
    f = police('covered-by-your-grace', 62)
    for t, x, z, a in (('ne pas y aller seul', -128, -140, 8), ('elle passe par là', 40, 50, -14), ('comptez-vous', 62, 186, 5)): w = f.getbbox(t); c = Image.new('L', (w[2] + 40, w[3] + 40), 0); ImageDraw.Draw(c).text((20, 14), t, font=f, fill=225); c = c.rotate(a, expand=True, resample=Image.BICUBIC); u, v = int(px(x) - c.width / 2), int(px(z) - c.height / 2); rou.paste(ImageChops.lighter(rou.crop((u, v, u + c.width, v + c.height)), c), (u, v))
    trait([(163.4 + 9 * math.cos(t), 123 + 7.6 * math.sin(t)) for t in np.linspace(.3, 7.1, 60)], 6, 220, dr); trait([(-196, -52), (-186, -66)], 7, 215, dr); trait([(-186, -52), (-196, -66)], 7, 215, dr)
    # rose, échelle, cadre
    cx, cy = px(-184), px(176); d.line((cx, cy + 62, cx, cy - 70), fill=235, width=6); d.line((cx - 46, cy, cx + 46, cy), fill=190, width=4); d.polygon([(cx - 15, cy - 48), (cx, cy - 92), (cx + 15, cy - 48)], fill=240); ImageDraw.Draw(txt).text((cx - 17, cy - 158), 'N', font=rs(36), fill=245)
    y = px(192); d.line((px(-150), y, px(-50), y), fill=235, width=6); [d.line((px(x), y - 12, px(x), y + 12), fill=235, width=5) for x in (-150, -100, -50)]; ImageDraw.Draw(txt).text((px(-46), y - 38), '100 m', font=rs(25), fill=235)
    trait([(-204, -204), (204, -204), (204, 204), (-204, 204), (-204, -204)], 5, 200, e=.4); trait([(-201.6, -201.6), (201.6, -201.6), (201.6, 201.6), (-201.6, 201.6), (-201.6, -201.6)], 2.4, 150, e=.4)
    # ── papier : fibres, plis, taches, bords brûlés ──
    N = T_ // 2; f0 = lambda im: np.asarray(im.resize((N, N), Image.LANCZOS), float) / 255; E, L, O, Rg, Q, Tx = [f0(i) for i in (enc, lav, eau, rou, reserve, txt)]; E = np.maximum(E * (1 - .92 * Q), Tx); g_ = np.arange(N); xx, yy = np.meshgrid(g_, g_)
    pap = np.array([188, 170, 134.])[None, None] * (1 + .05 * bruit(q, N, 60) + .035 * bruit(q, N, 14) + .025 * bruit(q, N, 1.))[..., None]; tache = np.zeros((N, N))
    for x, y, r, k in ((730, 250, 120, .3), (210, 800, 90, .34), (880, 860, 150, .22), (420, 420, 60, .16), (120, 160, 130, .2)): D_ = np.hypot(xx - x, yy - y) + 9 * bruit(q, N, 22); tache += k * (.45 * (D_ < r) + np.exp(-((D_ - r) / 5) ** 2))
    pli = np.zeros((N, N)); omb = np.zeros((N, N))
    for ax, p in ((0, 341), (0, 683), (1, 256), (1, 512), (1, 768)): u = (xx if ax == 0 else yy) - p - 2.2 * ndimage.gaussian_filter1d(q.normal(0, 1, N), 40)[(yy if ax == 0 else xx)] * 8; pli += np.exp(-(u / 1.5) ** 2); omb += np.exp(-np.abs(u) / 26) * np.sign(u) * .055 * (1 if (p // 100) % 2 else -1)
    b_ = np.minimum(np.minimum(xx, N - 1 - xx), np.minimum(yy, N - 1 - yy)) + 7 * bruit(q, N, 9) + 5 * bruit(q, N, 30); brule = np.exp(-np.maximum(b_, 0) / 20.)
    im = pap * (1 - np.clip(tache, 0, .6)[..., None] * np.array([.42, .55, .72])); im *= (1 + omb)[..., None]; im = im * (1 - O[..., None] * .5 * np.array([.62, .5, .36])); usure = np.clip(1 - .75 * pli - .35 * (bruit(q, N, 2.4) > 1.5) * (bruit(q, N, 30) > .2), .12, 1); E = E * usure; im = im * (1 - E[..., None]) + np.array([38, 30, 34.]) * E[..., None]; im = im * (1 - (Rg * usure * .85)[..., None]) + np.array([132, 26, 24.]) * (Rg * usure * .85)[..., None]; im = im * (1 - .22 * np.clip(pli, 0, 1))[..., None] + 26 * np.clip(pli, 0, 1)[..., None]; im *= (1 - .78 * brule[..., None] * np.array([.8, .92, 1.]))
    im = im * (1 - .3 * (np.hypot(xx / N - .5, yy / N - .5) / .7) ** 3)[..., None]; Image.fromarray(np.clip(im, 0, 255).astype('u1')).save(sortie or os.path.join(RES_, 'carte.webp'), quality=82, method=6)
if __name__ == '__main__': carte()
