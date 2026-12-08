"""s41 « Scène post-générique » (film 2, acte VII) — battements #0 à #13 (#14–27 = notes de l'auteur, pas filmées).

#0–1  écran noir ; notifications Discord (Luna mentionne Evan, encore, puis appel).
#2    décor `chambre` (lumière « nuit ») : Evan au lit, le téléphone sonne sur la table de nuit (état « sonne ») ; il émerge,
      insert sur l'écran du téléphone (appel vocal de Luna, il décroche) ; état « en_main » : l'écran éclaire l'oreiller.
#3–6  dialogue en gros plan (Evan couché, voix de Luna au téléphone).
#7    insert : il regarde l'heure (00:00). #8 long silence (bulle « … », grillon). #9 « Joyeux anniversaire ? ». #10 le cri.
#11   plan large : le téléphone part par la fenêtre, la vitre éclate. #12 noir. #13 interface « déconnecté du vocal ».
Aucune musique (GUIDE_SCENES § 5) : silence, ambiance de nuit, notifications.

  python3 -I scenes2/s41_post_generique.py build | png [images…] | (rien) -> out/film2/s41.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import cv2
from engine import kit, film2, decor2, ui, gfx
from engine import fx as _fx
from engine.gfx import W, H, hexc

NOM = 's41'
FPS = 30
CH = decor2.info('chambre')['reperes']


# ================================================================================================ petits outils
def _ease(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def _io(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def _ell(cx, cy, rx, ry, ang=0.0, n=28):
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return [(cx + c * rx * math.cos(a) - s_ * ry * math.sin(a), cy + s_ * rx * math.cos(a) + c * ry * math.sin(a))
            for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def _gant(dst, pts, al, s, col='#f2f1ec'):
    P = np.array(pts, np.float32)
    gfx.line_mask_draw(dst, [np.vstack([P, P[:1]])], (16, 16, 20), width=max(2.0, 8 * s), alpha=al, additive=False)
    ui.fill_poly(dst, P, hexc(col), al)


def ui_noir(dst, f, p):
    """écran noir (dessiné SOUS les sous-titres et notifications)"""
    t = p['t']; dur = p.get('dur') or 10 ** 6
    a = min(1.0, (t + 1) / max(1, p.get('fi', 1))) * min(1.0, max(0.0, (dur - t) / max(1, p.get('fo', 1))))
    if a >= 0.999: dst[:] = 0
    elif a > 0: dst[:] = (dst.astype(np.float32) * (1 - a)).astype(np.uint8)


def ui_tel(dst, f, p):
    """le téléphone d'Evan en gros plan, la nuit, tenu dans sa main gantée. page : 'appel' (appel vocal entrant de Luna,
    le pouce décroche à `clic`) | 'heure' (appel en cours, il regarde l'heure : 00:00)"""
    t = p['t']; dur = p.get('dur') or 10 ** 6
    kin = _ease((t + 1) / 8.0); kout = min(1.0, max(0.0, (dur - t) / 5.0)); k = min(kin, kout)
    if k <= 0.01: return
    dst[:] = (dst.astype(np.float32) * (1 - 0.7 * k)).astype(np.uint8)
    s = 0.92
    PW, PH = 520.0, 960.0
    cx = W * 0.5; cy = H * 0.53 + (1 - kin) * 260 + (1 - kout) * 260 + 3 * math.sin(t * 0.05)
    def T(x, y): return (cx + (x - PW / 2) * s, cy + (y - PH / 2) * s)
    x0, y0 = T(0, 0); x1, y1 = T(PW, PH)
    # lueur de l'écran dans le noir
    ui.fill_poly(dst, ui.rrect(x0 - 60, y0 - 60, x1 + 60, y1 + 60, 120), hexc('#6d8cff'), 0.10 * k, blur=40, additive=True)
    _gant(dst, _ell(*T(-18, PH * 0.80), 64 * s, 170 * s, 8), k, s, '#d8d8e4')
    for yy in (0.55, 0.635, 0.72):
        _gant(dst, _ell(*T(PW - 6, PH * yy), 36 * s, 33 * s, 0), k, s, '#d8d8e4')
    ui.fill_poly(dst, ui.rrect(x0, y0, x1, y1, 64 * s), hexc('#22408f'), k)
    ui.fill_poly(dst, ui.rrect(x0 + 5 * s, y0 + 5 * s, x1 - 5 * s, y1 - 5 * s, 59 * s), hexc('#141418'), k)
    sx0, sy0 = T(22, 22); sx1, sy1 = T(PW - 22, PH - 22)
    ui.fill_poly(dst, ui.rrect(sx0, sy0, sx1, sy1, 44 * s), hexc('#1e1f22'), k)
    def Q(x, y): return T(22 + x, 22 + y)
    SW = PW - 44
    page = p.get('page', 'appel')
    if page == 'appel':
        tc = p.get('clic')
        ok = tc is not None and t >= tc
        X, Y = Q(SW / 2, 150)
        ui.put_text(dst, 'Appel vocal entrant…' if not ok else 'Connexion…', X, Y, 'monts', int(30 * s), ui.KIT['muted'], anchor='cm', alpha=k)
        ax, ay = Q(SW / 2, 390)
        if not ok:
            for r_k in range(3):
                ph = ((t / 34.0) + r_k / 3.0) % 1.0
                rr = (130 + 110 * ph) * s
                P = np.array([(ax + math.cos(a) * rr, ay + math.sin(a) * rr) for a in np.linspace(0, 2 * math.pi, 64)], np.float32)
                gfx.line_mask_draw(dst, [P], hexc('#23a55a'), width=5 * s, alpha=0.7 * (1 - ph) * k, additive=False)
        AV = int(230 * s)
        gfx.over_pm(dst, ui.avatar_pm('luna', AV, '#1e1f22'), int(ax - AV / 2), int(ay - AV / 2), k)
        X, Y = Q(SW / 2, 580)
        ui.put_text(dst, 'Luna', X, Y, 'mont', int(62 * s), '#ffffff', anchor='cm', alpha=k)
        for bx, col, lab in ((SW * 0.27, ui.KIT['red'], 'Refuser'), (SW * 0.73, ui.KIT['green'], 'Accepter')):
            presse = lab == 'Accepter' and tc is not None and tc - 1 <= t < tc + 4
            X, Y = Q(bx, 800)
            r_ = 62 * s * (0.9 if presse else 1.0)
            ui.cv2_disc(dst, X, Y, r_, hexc(col), k)
            X2, Y2 = Q(bx, 890)
            ui.put_text(dst, lab, X2, Y2, 'montbold', int(26 * s), '#ffffff', anchor='cm', alpha=k)
        if tc is not None:                               # le pouce qui décroche
            u = min(1.0, max(0.0, (t - (tc - 14)) / 13.0)) if t < tc + 6 else max(0.0, 1 - (t - tc - 6) / 10.0)
            u = _io(u)
            if u > 0.01:
                bx, by = Q(SW * 0.73, 812)
                _gant(dst, _ell(bx + 40 * s + (1 - u) * 380 * s, by + 70 * s + (1 - u) * 520 * s, 34 * s, 92 * s, -35),
                      k * min(1.0, u * 1.5), s, '#d8d8e4')
        X, Y = Q(34, 30)
        ui.put_text(dst, '23:59', X, Y, 'montbold', int(24 * s), '#ffffff', anchor='lm', alpha=k)
    else:                                                # appel en cours + l'heure
        X, Y = Q(SW / 2, 120)
        ui.fill_poly(dst, ui.rrect(X - 190 * s, Y - 30 * s, X + 190 * s, Y + 30 * s, 30 * s), hexc('#23a55a'), k)
        ui.put_text(dst, 'Luna  ·  00:0' + str(min(9, 4 + int(t / FPS))), X, Y, 'montbold', int(28 * s), '#ffffff', anchor='cm', alpha=k)
        X, Y = Q(SW / 2, 380)
        ui.put_text(dst, '00:00', X, Y, 'anton', int(190 * s), '#ffffff', anchor='cm', alpha=k)
        X, Y = Q(SW / 2, 520)
        ui.put_text(dst, 'mercredi 9 décembre', X, Y, 'monts', int(38 * s), '#c9cdfb', anchor='cm', alpha=k)
    # reflet
    ui.fill_poly(dst, np.array([T(22, 82), T(222, 22), T(322, 22), T(22, 442)], np.float32), (255, 255, 255), 0.04 * k)


ui.UI.update({'s41_noir': ui_noir, 's41_tel': ui_tel})


@_fx.fx('s41_tel_vol')
def fx_tel_vol(dst, cam, age, dur, seed, p):
    """le téléphone lancé : petit rectangle à l'écran allumé qui tournoie de (x0, y0, d0) à (x1, y1, d1) en `dur` images"""
    u = min(1.0, age / max(1.0, dur - 1))
    x = p['x0'] + (p['x1'] - p['x0']) * u
    y = p['y0'] + (p['y1'] - p['y0']) * u + p.get('arc', 14.0) * 4 * u * (1 - u)
    d = p['d0'] + (p['d1'] - p['d0']) * u
    X, Y, s = cam.depth(x, y, d)
    ang = 40 + 900 * u
    w, h = 3.2 * s, 6.0 * s
    c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    def R(a, b): return (X + c * a - sn * b, Y + sn * a + c * b)
    ui.fill_poly(dst, np.array([R(-w * 2.2, -h * 1.6), R(w * 2.2, -h * 1.6), R(w * 2.2, h * 1.6), R(-w * 2.2, h * 1.6)], np.float32),
                 hexc('#7d9cff'), 0.18, blur=max(3, int(s * 3)), additive=True)
    ui.fill_poly(dst, np.array([R(-w / 2, -h / 2), R(w / 2, -h / 2), R(w / 2, h / 2), R(-w / 2, h / 2)], np.float32), (24, 24, 30), 1.0)
    ui.fill_poly(dst, np.array([R(-w * 0.4, -h * 0.42), R(w * 0.4, -h * 0.42), R(w * 0.4, h * 0.42), R(-w * 0.4, h * 0.42)], np.float32),
                 hexc('#b9c8ff'), 1.0)


# ================================================================================================ la scène
def build(duree=60.0):
    D, S = kit.scene(duree, vue='r2:chambre:sonne', lumiere='nuit')
    F = film2.Film(D, 41)
    cc = CH['couche']
    E = F.acteur('Evan', x=cc['x'], face=-1, pose='allonge')
    E.warp(cc['x'], cc['y']); E.d = cc['d']; E.shadow = False
    st = dict(noir=None, amb=[])

    def ui_dessous(kind, dur, **p):
        e = D.ui(kind, dur, **p)
        D.uis.remove(e); D.uis.insert(0, e)
        return e

    def coupe(label, cx, cy, z, hc, plan='large'):
        D.cam.free(); D.cam.cut(cx=cx, cy=cy, z=z, roll=0.0, hc=hc, auto_hc=False)
        D.kit['plan'] = plan
        if plan not in ('gros', 'champ'): D.kit['cadre'] = None
        D.kit['tl']['coupes'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), plan=plan, label=label, z=round(z, 2)))

    def gros(taille=0.55, duree=None, pousse=1.03, label=None):
        kit._annule_triche(D)
        h = kit.hauteur_debout(E)
        bb = kit.bbox(E)
        top = bb[3]; hp = max(6.0, top - bb[2])
        z = taille * H / hp
        return kit.gros_plan(D, E, z=z, tete=0.30 - (E.y + h - top) * z / H, hc=E.y + 0.8 * hp, cote=0.55, duree=duree,
                             pousse=pousse, label=label)

    def lueur():
        """l'écran du téléphone éclaire le visage d'Evan"""
        decor2.lumiere(D, E.x - 8.0, E.y + 8.0, '#8fa8ff', 0.55, 40.0, 4000)

    def noir(n, fi=1, fo=1):
        e = ui_dessous('s41_noir', n, fi=fi, fo=fo)
        return e

    def sonnerie(k0, n):
        for k in range(n):
            kit.sfx(D, 'tech/notifications/jingle_metallophone_01', 0.5, f=D.f + k0 + k * 80, dur=2.7, fo=0.2)

    def main():
        # ---------------------------------------------------------------- #0 : écran noir (silence)
        c = CH['cameras']['lit_large']
        coupe('noir', c['cx'], c['cy'], c['z'], c['hc'])
        noir(10 ** 5)
        st['noir'] = D.uis[0]
        yield 50
        # ---------------------------------------------------------------- #1 : notifications Discord dans le noir
        for k, (txt, son) in enumerate((('@Evan', 'tech/notifications/pop_instrument_01'),
                                        ('@Evan ???', 'tech/notifications/pop_instrument_01'),
                                        ('@Evan ?!', 'tech/notifications/ding_metallophone_01'))):
            D.ui('notify', 150 - 34 * k, who='luna', text=txt, slot=k)
            kit.sfx(D, son, 0.55)
            yield 34
        yield 50
        # ---------------------------------------------------------------- #2 : la chambre, la nuit ; le téléphone sonne
        st['noir']['dur'] = max(0, D.f - st['noir']['t0'])
        D.mark('chambre')
        st['amb'].append(kit.sfx(D, 'ambiance/nuit/nuit_grillons_campagne_01', 0.16, dur=40.0, fi=0.6, fo=0.5))
        st['amb'].append(kit.sfx(D, 'ambiance/interieur/piece_calme_appartement_01', 0.22, dur=40.0, fi=0.6, fo=0.5))
        sonnerie(0, 3)
        coupe('chambre la nuit, le téléphone sonne', c['cx'] + 10, c['cy'] - 12, 6.0, c['hc'])
        D.cam.to(150, 'lin', zmul=1.05)
        yield 100
        # il émerge, péniblement (grognement), tend la main : le téléphone quitte la table de nuit
        kit.sfx(D, 'voix/generique/baillement_homme_01', 0.45)
        yield 50
        decor2.pose(D, 'chambre', lumiere='nuit', etat='en_main')
        kit.sfx(D, 'ambiance/papier/feuilles_qui_volent_01', 0.15, dur=0.7, fo=0.3)
        lueur()
        yield 14
        # insert : l'écran (appel vocal de Luna) ; il décroche
        n = 96
        ui_dessous('s41_tel', n, page='appel', clic=64)
        kit.sfx(D, 'tech/clavier/bouton_interface_03', 0.5, f=D.f + 64)
        yield n
        # ---------------------------------------------------------------- #3–6 : dialogue, gros plan, Evan couché
        gros(0.55, duree=500, pousse=1.04, label='Evan au lit, le téléphone à l\'oreille')
        yield 12
        yield from F.L(3, pause=18)
        yield from F.L(4, vol=0.75)
        yield from F.L(5)
        yield 10
        yield from F.L(6, vol=0.75, pause=14)
        # ---------------------------------------------------------------- #7 : il regarde l'heure
        n = 105
        ui_dessous('s41_tel', n, page='heure')
        kit.sfx(D, 'tech/clavier/bouton_interface_03', 0.3, f=D.f + 4)
        yield n
        # ---------------------------------------------------------------- #8 : long silence
        gros(0.62, duree=140, pousse=1.02, label='long silence')
        E.play('allonge_bulle_pense', fps=5, loop='once')
        kit.sfx(D, 'ambiance/nuit/grillon_seul_01', 0.5, f=D.f + 20, dur=3.4, fi=0.1, fo=0.4)
        yield 125
        # ---------------------------------------------------------------- #9 : « Joyeux anniversaire ? »
        E.pose('allonge')
        yield from F.L(9, pause=10)
        # ---------------------------------------------------------------- #10 : le cri de Luna
        gros(0.75, duree=60, pousse=1.06, label='le cri')
        D.cam.shake(9, 22)
        decor2.lumiere(D, E.x - 8.0, E.y + 8.0, '#c9d6ff', 1.2, 60.0, 20)
        yield from F.L(10, pos='cri', vol=1.0, pause=8)
        # ---------------------------------------------------------------- #11 : le téléphone part par la fenêtre
        coupe('le lancer', c['cx'] + 8, c['cy'] - 6, 5.0, c['hc'])
        fe = CH['fenetre_chambre']
        vx, vy = fe['vitre_basse']
        nv = 11
        D.fx('s41_tel_vol', nv, 'over', x0=E.x - 4.0, y0=E.y + 10.0, d0=E.d - 2.0, x1=vx, y1=vy, d1=fe['d'] - 1.0, arc=16.0)
        kit.sfx(D, 'combat/whoosh/whoosh_moyen_03', 0.55)
        yield nv
        decor2.degat(D, vx, 'vitre', taille=40.0, y=vy)
        kit.sfx(D, 'puissance/verre/vitre_brisee_01', 0.75)
        kit.sfx(D, 'puissance/verre/eclats_retombent_02', 0.4, f=D.f + 16)
        D.cam.shake(3, 6)
        yield 12
        # ---------------------------------------------------------------- #12 : écran noir
        noir(10 ** 5)
        D.mark('noir_fin')
        yield 50
        # ---------------------------------------------------------------- #13 : interface Discord
        D.ui('carte', 120, label='Vocal', text=F.texte(13), style='neutre', pos='centre')
        kit.sfx(D, 'tech/notifications/kalimba_deux_notes_01', 0.5)
        yield 120
        yield 20
        F.fin()
        D.mark('fin')
        yield D.N

    D.run(main())
    D.kit['s41'] = dict(D.marks)
    return D


def build_juste():
    D = build(60.0)
    fin = D.marks.get('fin')
    if fin is None:
        print('  ! s41 : la scène dépasse la durée prévue'); return D
    D = build((fin + 1) / 30.0)
    print('  [s41] repères (images) :', D.kit['s41'], '| durée', round(D.N / 30.0, 1), 's')
    return D


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2)
