"""s21 « Quelque chose a changé » (film 2, acte V) — battements #0 à #24. Scène de DIALOGUE (adieux) + court montage.

  #0     carton « Quelques minutes plus tôt » sur le temple (décor `temple`, jour).
  #1     Evan termine son entraînement (enchaînement dans le vide, le Maître regarde, bras croisés) ; trois notifications.
  #2–4   les MESSAGES (Chann, Luna, Erzo) : bulles de message Discord à l'écran (interface « s21_msgs ») + voix + sous-titres ;
         gros plan d'Evan qui lit (yeux baissés).
  #5     son expression change (portrait crispé, la musique baisse).
  #6–9   il se retourne vers le Maître, s'approche ; champ / contrechamp.
  #10    le Maître tend la main : le DISPOSITIF ANTI-CHEAT (bleu, effet « s21_anticheat » dessiné ici) apparaît au-dessus de sa
         paume, flotte jusqu'à la poitrine d'Evan et se fond dans son rôle (anneau, lueur bleue) — réactivation / consécration
         (structure.md § 9.4 : il s'était déjà fixé au rôle d'Evan en s15).
  #11–13 « Rappelle-toi… » ; Evan s'incline légèrement (tête baissée + buste penché) ; « Merci… Pour tout. »
  #14–18 il se retourne et s'éloigne ; « Evan. » ; il s'arrête et regarde par-dessus l'épaule ; le Maître sourit (yeux clos).
  #19    Evan sourit à son tour et disparaît dans un éclair bleu ; le Maître reste seul dans le vent.
  #20–23 le trajet : l'`espace` des îles-serveurs, Evan file à super-vitesse sur la plateforme (traînée bleue) ; messages
         privés avec Chann (bulles + voix).
  #24    retour dans la cour du serveur FPE (décor `cour`, crépuscule, état des ruines de s20/s22) : il arrive en dérapant au
         bord de la cour, se redresse, et commence à marcher (raccord avec le début de s22).
Musique : 07_flashback_nostalgique/i_miss_you.ogg (GUIDE_SCENES § 5), basse sous les répliques, éteinte à l'arrivée dans la
cour ; ambiances réelles (vent et oiseaux au temple, souffle dans l'espace, vent et feu dans la cour).

  python3 -I scenes2/s21_quelque_chose_a_change.py build | png [images…] | (rien) -> out/film2/s21.mp4
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from engine import kit, film2, decor2, ui, gfx
from engine.fx import fx
from engine.gfx import W, H, hexc

NOM = 's21'
MP3 = 'assets/music/libres/07_flashback_nostalgique/i_miss_you.ogg'
ETAT_COUR = 'cratere' if 'cratere' in decor2.info('cour')['etats'] else 'ruine'     # même état que s22
NOMS = {'chann': ('Chann', '#ffe0b0'), 'luna': ('Luna', '#d7bce4'), 'erzo': ('Erzo', '#ff5a40'), 'evan': ('Evan', '#5b9bff')}
AVATAR = {'chann': 'chann', 'luna': 'luna', 'erzo': 'erzo', 'evan': 'evan2'}


# ================================================================================================ le dispositif (effet)
@fx('s21_anticheat')
def _anticheat(dst, cam, age, dur, seed, p):
    """DISPOSITIF ANTI-CHEAT : petit cristal hexagonal bleu lumineux (bouclier gravé), qui flotte et pulse. p : x, y (monde),
    r (rayon monde, 3.2), a (opacité), eclat (force du halo), anneau (âge de l'anneau d'activation, None = aucun)"""
    al = float(p.get('a', 1.0)) * min(1.0, (age + 1) / 6.0) * min(1.0, max(0.0, (dur - age) / 6.0))
    if al <= 0.01: return
    z = cam.z
    sx, sy = cam.w2s(float(p['x']), float(p['y']) + 0.8 * math.sin(age * 0.12) * float(p.get('flotte', 1.0)))
    sx, sy = float(sx), float(sy)
    r = float(p.get('r', 3.2)) * z
    puls = 0.85 + 0.15 * math.sin(age * 0.25)
    bleu, clair, fonce = hexc('#2a86ff'), hexc('#bfe4ff'), hexc('#07163a')
    gfx.glow(dst, sx, sy, r * 3.4, color=bleu, gain=0.55 * al * puls * float(p.get('eclat', 1.0)))
    gfx.glow(dst, sx, sy, r * 1.6, color=clair, gain=0.35 * al * puls)

    def hexa(rr, rot=0.0):
        return np.array([(sx + rr * math.cos(rot + k * math.pi / 3 + math.pi / 6), sy + rr * math.sin(rot + k * math.pi / 3 + math.pi / 6))
                         for k in range(6)], np.float32)
    gfx.fill_poly(dst, hexa(r * 1.14), fonce, 0.95 * al)                         # contour sombre
    gfx.fill_poly(dst, hexa(r), hexc('#1f5fd0'), al)                              # corps
    gfx.fill_poly(dst, hexa(r * 0.72), hexc('#4a9bff'), al)                       # facette
    gfx.fill_poly(dst, np.array([(sx - 0.62 * r, sy - 0.36 * r), (sx, sy - 0.72 * r), (sx + 0.62 * r, sy - 0.36 * r),
                                 (sx, sy - 0.1 * r)], np.float32), hexc('#9fd0ff'), 0.75 * al)    # reflet du haut
    # bouclier gravé + coche (« anti-cheat »)
    sh = np.array([(sx - 0.38 * r, sy - 0.40 * r), (sx + 0.38 * r, sy - 0.40 * r), (sx + 0.38 * r, sy + 0.05 * r),
                   (sx, sy + 0.48 * r), (sx - 0.38 * r, sy + 0.05 * r)], np.float32)
    gfx.fill_poly(dst, sh, hexc('#eaf6ff'), 0.92 * al)
    gfx.line_mask_draw(dst, [np.array([(sx - 0.2 * r, sy - 0.02 * r), (sx - 0.04 * r, sy + 0.16 * r), (sx + 0.22 * r, sy - 0.22 * r)],
                                      np.float32)], hexc('#1f5fd0'), width=max(1.5, 0.12 * r), alpha=al, additive=False)
    for k in range(5):                                                            # petites étincelles en orbite
        a = age * 0.09 + k * 2 * math.pi / 5
        gfx.glow(dst, sx + math.cos(a) * r * 1.7, sy + math.sin(a) * r * 0.9, max(2.0, 0.22 * r), color=clair,
                 gain=0.6 * al * (0.5 + 0.5 * math.sin(age * 0.3 + k)))
    an = p.get('anneau')
    if an is not None and 0 <= age - an < 18:                                     # anneau d'activation
        u = (age - an) / 18.0
        rr = r * (1.3 + 5.0 * u)
        pts = np.array([(sx + rr * math.cos(t), sy + rr * 0.62 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48)], np.float32)
        gfx.line_mask_draw(dst, [pts], clair, width=max(2.0, 0.35 * r * (1 - u) + 1), alpha=al * (1 - u), blur=2.0, additive=True)


# ================================================================================================ bulles de messages (UI)
def _fade(t, dur, a=6.0, b=6.0):
    k_in = min(1.0, (t + 1) / a)
    k_out = min(1.0, max(0.0, ((dur or 10 ** 6) - t) / b))
    return max(0.0, min(k_in, k_out))


def ui_msgs(dst, f, p):
    """panneau de MESSAGES façon Discord : en-tête (titre), puis une bulle par message (avatar rond, nom dans la couleur du
    perso, « maintenant », texte du script mot pour mot) ; chaque bulle glisse et s'éclaire à son arrivée.
    p : t, dur, titre, cote ('g' | 'd'), items=[dict(who, texte, t)] (t = image d'apparition relative au panneau)"""
    t = p['t']; dur = p.get('dur')
    k = _fade(t, dur, 8.0, 8.0)
    if k <= 0.01: return
    s = 1.0
    w = W * 0.38
    kin = 1 - (1 - min(1.0, (t + 1) / 9.0)) ** 3
    if p.get('cote', 'd') == 'g':
        x0 = W * 0.04 - (1 - kin) * 120
    else:
        x0 = W * 0.96 - w + (1 - kin) * 120
    x1 = x0 + w
    y0 = H * 0.08
    av = 76 * s; pad = 20 * s
    nsz, msz, hsz = int(34 * s), int(36 * s), int(30 * s)
    vis = [it for it in p['items'] if t >= it['t']]
    # hauteur des bulles visibles
    blocs = []
    for it in vis:
        lignes = ui.wrap(it['texte'], 'monts', msz, w - av - 3 * pad)[:3]
        h = max(av + 2 * pad, pad * 2 + nsz * 1.3 + len(lignes) * msz * 1.28)
        blocs.append((it, lignes, h))
    hh = 70 * s
    htot = hh + sum(b[2] for b in blocs) + 12 * s
    ui.fill_poly(dst, ui.rrect(x0 + 8, y0 + 10, x1 + 8, y0 + htot + 10, 20 * s), (0, 0, 0), 0.38 * k, blur=6)
    ui.fill_poly(dst, ui.rrect(x0, y0, x1, y0 + htot, 20 * s), hexc('#313338'), 0.95 * k)
    ui.fill_poly(dst, ui.rrect(x0, y0, x1, y0 + hh, 20 * s), hexc('#1e1f22'), 0.97 * k)
    ui.fill_poly(dst, np.array([(x0, y0 + hh - 20 * s), (x1, y0 + hh - 20 * s), (x1, y0 + hh), (x0, y0 + hh)], np.float32),
                 hexc('#1e1f22'), 0.97 * k)
    # icône bulle + titre
    ix, iy = x0 + 38 * s, y0 + hh / 2
    ui.fill_poly(dst, ui.rrect(ix - 16 * s, iy - 13 * s, ix + 16 * s, iy + 9 * s, 7 * s), hexc('#5865f2'), k)
    ui.fill_poly(dst, np.array([(ix - 8 * s, iy + 7 * s), (ix - 1 * s, iy + 7 * s), (ix - 10 * s, iy + 16 * s)], np.float32), hexc('#5865f2'), k)
    ui.put_text(dst, p.get('titre', ''), x0 + 70 * s, iy, 'montbold', hsz, '#f2f3f5', anchor='lm', alpha=k)
    yy = y0 + hh + 6 * s
    for it, lignes, h in blocs:
        age = t - it['t']
        u = 1 - (1 - min(1.0, (age + 1) / 7.0)) ** 3
        dx = (1 - u) * 50 * (-1 if p.get('cote', 'd') == 'g' else 1)
        al = k * u
        hot = max(0.0, 1 - age / 26.0)
        if hot > 0:
            ui.fill_poly(dst, ui.rrect(x0 + 8 * s, yy + 2, x1 - 8 * s, yy + h - 2, 12 * s), hexc('#404249'), 0.9 * al * hot)
        who = it['who']
        nom, col = NOMS[who]
        ax, ay = x0 + pad + dx, yy + pad
        ui.cv2_disc(dst, ax + av / 2, ay + av / 2, av / 2 + 3 * s, hexc(col), al)
        ui.over_pm(dst, ui.avatar_pm(AVATAR[who], int(av), '#1e1f22'), int(ax), int(ay), al)
        tx = ax + av + pad
        ui.put_text(dst, nom, tx, ay + 2 * s, 'mont', nsz, col, alpha=al)
        ui.put_text(dst, 'maintenant', tx + ui.text_w(nom, 'mont', nsz) + 14 * s, ay + 10 * s, 'montm', int(22 * s), '#949ba4', alpha=al)
        ly = ay + nsz * 1.3
        for ln in lignes:
            ui.put_text(dst, ln, tx, ly, 'monts', msz, '#dbdee1', alpha=al)
            ly += msz * 1.28
        yy += h


ui.UI['s21_msgs'] = ui_msgs


# ================================================================================================ la scène
def build(duree=110.0, final=False):
    D, S = kit.scene(duree, vue='r2:temple', lumiere='jour')
    F = film2.Film(D, 21)
    E = F.acteur('Evan', x=-70.0, face=-1, pose='neutre_profil')
    M = F.acteur('Le Maître', x=60.0, face=-1, pose='bras_croises')
    TOUS = [M, E]
    st = dict(caches=[], amb=[])

    # ---------------------------------------------------------------------------------------- outils
    def son(nom, vol=0.7, **kw): return kit.sfx(D, nom, vol, **kw)

    def tache(g): return kit.maintenant(D, g)

    def tous():
        for a in st['caches']: a.visible = True
        st['caches'] = []

    def seul(*garde):
        for a in TOUS:
            if a not in garde and a.visible: a.visible = False; st['caches'].append(a)

    def gp(a, taille=0.82, tete=0.11, **kw):
        """gros plan cadré sur l'image AFFICHÉE (grand portrait d'Evan compris) ; l'autre sort du cadre"""
        tous(); seul(a)
        h = kit.hauteur_debout(a); x0, x1, y0, y1 = kit.bbox(a)
        hb = y1 - y0
        z = (taille * 1.05 * H / hb) if hb > 1.45 * h else (taille * H / h)
        return kit.gros_plan(D, a, z=z, tete=tete - (a.y + h - y1) * z / H, **kw)

    def gpE(pose, taille=0.95, face=None, **kw):
        if face is not None: E.face = face
        E.pose(pose)
        return gp(E, taille=taille, **kw)

    def champM(**kw):
        """le Maître parle, par-dessus l'épaule d'Evan (amorce)"""
        tous(); E.pose('neutre_profil')
        return kit.champ(D, M, E, **kw)

    def deux(hc=None, **kw):
        tous()
        return kit.plan_a_deux(D, M, E, hc=hc, yeux=0.36, **kw)

    def marche(a, x1, vit=0.9, fps=8, anim='marche_2', fin=None, sol='pierre'):
        a.visible = True; a.face = 1 if x1 > a.x else -1
        a.play(anim, fps=fps, loop='loop')
        n = max(2, int(abs(x1 - a.x) / vit))
        per = max(6, int(round(30 * 4 / fps)))

        def pas():
            for k in range(n // per):
                son('combat/pas/pas_%s_0%d' % (sol, 1 + k % 4), 0.16, at=a)
                yield per
        tache(pas())
        yield from D.move(a, x=x1, dur=n, e='lin')
        if fin: a.pose(fin)

    def penche(a, deg, n):
        """buste penché (salut) : rotation autour des pieds, interpolée"""
        r0 = a.rot
        for k in range(1, n + 1):
            u = k / n; u = u * u * (3 - 2 * u)
            a.rot = r0 + (deg - r0) * u
            yield 1

    def amb_temple():
        while True:
            st['amb'].append(son('ambiance/vent/vent_foret_01', 0.28, dur=25.0, fi=2.0, fo=2.0))
            st['amb'].append(son('ambiance/matin/parc_oiseaux_01', 0.14, dur=24.0, fi=2.0, fo=2.0))
            yield 22 * 30

    # ---------------------------------------------------------------------------------------- la scène
    def main():
        t_amb = tache(amb_temple())
        # ======================================================== #0 : carton sur le temple
        kit._coupe(D, 'large', '#0 le temple', 0.0, 150.0, 2.0, 60.0, 130, True, 1.05)
        D.ui('big_text', 92, text='Quelques minutes plus tôt', mode='fade', y=H * 0.40, size=96, font='montb', stroke=7,
             fin=8, fout=10)
        yield 96
        # ======================================================== #1 : Evan termine son entraînement
        kit.plan_large(D, -10.0, z=6.0, pieds=0.84, hc=30.0, duree=150, pousse=1.04, label='#1 l\'entraînement')
        yield 12
        E.play('combo_poings', fps=14, loop='once')
        for k, i in enumerate((2, 4, 9)):
            son('combat/whoosh/whoosh_rapide_0%d' % (1 + k * 2), 0.35, f=D.f + int(i * 30 / 14), at=E)
        yield 22
        E.play('coup_de_pied_haut', fps=14, loop='once')
        son('combat/whoosh/whoosh_rapide_08', 0.4, f=D.f + 4, at=E)
        D.fx('r_poussiere', 30, 'over', x=E.x, y=0.0, n=6, taille=5.0, couleur='sable', alpha=0.35, delay=4)
        yield 14
        E.pose('pret_poings')
        yield 16
        E.pose('neutre_profil')
        son('combat/chutes/glissade_legere_01', 0.08, at=E)
        yield 18
        # les notifications : plusieurs messages en même temps
        D.mark('notif')
        for k in range(3):
            son('tech/notifications/ding_instrument_01', 0.42 - 0.06 * k, f=D.f + k * 6)
        E.play('surprise_exclamation', fps=8, loop='once')
        yield 16
        E.pose('surprise')
        yield 22
        # ======================================================== #2–4 : les messages (bulles + voix), gros plan d'Evan qui lit
        n2, n3, n4 = F.duree(2), F.duree(3), F.duree(4)
        T2 = 22; T3 = T2 + n2 + 6; T4 = T3 + n3 + 6
        N5 = 66
        n_pan = T4 + n4 + N5 + 4
        gpE('portrait_neutre_sourire', taille=0.9, face=-1, duree=n_pan, pousse=1.05, label='#2 Evan lit ses messages')
        pan = D.ui('s21_msgs', n_pan, titre='Messages privés', cote='g',
                   items=[dict(who='chann', texte=F.texte(2), t=T2), dict(who='luna', texte=F.texte(3), t=T3),
                          dict(who='erzo', texte=F.texte(4), t=T4)])
        yield 12
        E.pose('portrait_serieux')                                         # il baisse les yeux sur ses messages
        yield T2 - 12
        son('tech/notifications/ding_instrument_01', 0.35)
        yield from F.L(2)
        yield 6
        son('tech/notifications/ding_instrument_01', 0.3)
        yield from F.L(3)
        yield 6
        son('tech/notifications/ding_instrument_01', 0.3)
        yield from F.L(4)
        # ======================================================== #5 : son expression change
        D.mark('change')
        E.pose('portrait_face_colere')
        D.cam.to(N5, 'io', zmul=1.10)
        yield N5
        pan['dur'] = D.f - pan['t0'] + 8
        # ======================================================== #6 : « Maître. » — il se retourne et s'approche
        E.face = 1; E.pose('neutre_profil')
        tous()
        kit._coupe(D, 'deux', '#6 il se retourne', 0.0, 22.0, 9.0, 24.0, 150, True, 1.03)
        yield 10
        yield from marche(E, -26.0, vit=1.1, fps=9, fin='neutre_profil')
        M.pose('neutre')
        yield 8
        yield from F.L(6)
        # ======================================================== #7–9
        champM(duree=110, label='#7 le Maître')
        yield 4
        yield from F.L(7)
        gpE('portrait_explique', duree=110, label='#8 Evan')
        yield 4
        yield from F.L(8, apres='portrait_serieux')
        gp(M, taille=0.8, duree=150, pousse=1.05, label='#9 le Maître')
        yield 6
        yield from F.L(9, geste='parle_main_levee', fps=4, apres='neutre')
        yield 6
        # ======================================================== #10 : le dispositif anti-cheat
        E.pose('neutre_profil')
        deux(hc=24.0, duree=230, pousse=1.06, label='#10 le dispositif')
        D.mark('dispositif')
        yield 14
        M.play('psychokinese_tend_la_main', fps=6, loop='once')
        son('combat/whoosh/whoosh_vetement_01', 0.18, at=M)
        yield 14
        M.pose('tend_la_main')
        x0, x1, y0, y1 = kit.bbox(M)
        hx = (x0 + 2.0) if M.face < 0 else (x1 - 2.0)
        hy = y0 + (y1 - y0) * 0.58 + 5.0
        dev = D.fx('s21_anticheat', 200, 'over', x=hx, y=hy, r=3.0, eclat=0.6)
        D.fx('r_lueur', 120, 'over', x=hx, y=hy, r=14.0, couleur='bleu', intensite=0.5, sol=False, fadein=8, fadeout=10)
        son('puissance/teleportation/magie_scintille_01', 0.4, at=M)
        son('puissance/teleportation/magie_resonance_01', 0.25, at=M)
        yield 34
        # il flotte jusqu'à la poitrine d'Evan
        ex, ey = E.x + 3.0 * E.face, kit.hauteur_debout(E) * 0.52
        NV = 40
        son('puissance/charge/montee_puissance_02', 0.22, at=E)
        for k in range(1, NV + 1):
            u = k / NV; u = u * u * (3 - 2 * u)
            D.fx_set(dev, x=hx + (ex - hx) * u, y=hy + (ey - hy) * u + 5.0 * math.sin(math.pi * u), eclat=0.6 + 0.6 * u)
            yield 1
        # il se fond dans son rôle : anneau, éclat, lueur bleue sur Evan
        age = D.f - dev['t0']
        D.fx_set(dev, anneau=age, eclat=1.6)
        dev['dur'] = age + 10
        D.fx('r_choc', 14, 'over', x=ex, y=ey, force=0.4, couleur='bleu')
        decor2.lumiere(D, ex, ey, couleur='#5aa8ff', intensite=1.0, rayon=110, dur=36)
        E.flash(3, 0.6)
        D.fx('r_aura', 70, 'under', attach=E, h=48, l=16, couleur='bleu', intensite=[(0, 0.0), (8, 0.7), (70, 0.0)], etincelles=4)
        D.fx('r_aura', 70, 'over', attach=E, h=48, l=16, couleur='bleu', devant=1.0, intensite=[(0, 0.0), (8, 0.3), (70, 0.0)],
             etincelles=0)
        son('puissance/charge/aura_02', 0.35, at=E, dur=2.4, fo=0.8)
        son('puissance/teleportation/magie_resonance_02', 0.3, at=E)
        D.cam.punch(0.03)
        yield 22
        M.pose('neutre')
        yield 40
        # ======================================================== #11–13 : « Rappelle-toi… » ; il s'incline
        champM(duree=130, label='#11 le Maître')
        yield 4
        yield from F.L(11, pose='yeux_fermes_serein', apres='neutre')
        deux(hc=24.0, duree=120, pousse=1.03, label='#12 Evan s\'incline')
        yield 10
        E.pose('tete_baissee')
        son('combat/whoosh/whoosh_vetement_01', 0.14, at=E)
        yield from penche(E, -9.0 * E.face, 9)          # rot > 0 = sens trigonométrique : -9° x face = buste vers le Maître
        yield 26
        yield from penche(E, 0.0, 9)
        E.rot = 0.0
        E.pose('neutre_profil')
        yield 10
        gpE('portrait_main_poitrine', duree=110, label='#13 Merci')
        yield 4
        yield from F.L(13)
        # ======================================================== #14–15 : il se retourne, s'éloigne ; « Evan. »
        E.pose('neutre_profil'); tous()
        kit.plan_large(D, -60.0, z=6.4, pieds=0.84, hc=30.0, duree=200, pousse=1.02, label='#14 il s\'en va')
        yield 8
        E.play('regarde_derriere_soi', fps=6, loop='once')
        yield 15
        E.face = -1
        t_part = tache(marche(E, -150.0, vit=0.8, fps=8))
        yield 56
        gp(M, taille=0.8, duree=80, label='#14 le Maître')
        yield 4
        yield from F.L(14)
        # #15 : il s'arrête et regarde par-dessus l'épaule
        t_part.alive = False
        E.pose('neutre_profil')
        tous()
        kit.plan_large(D, (E.x + M.x) / 2.0, z=5.6, pieds=0.84, hc=30.0, duree=110, pousse=1.03, label='#15 il s\'arrête')
        yield 4
        st['x15'] = E.x
        E.face = 1; E.pose('regarde_par_dessus_epaule')
        son('combat/chutes/glissade_legere_02', 0.08, at=E)
        yield 40
        # ======================================================== #16–18
        gp(M, taille=0.82, duree=150, pousse=1.05, label='#16 le Maître')
        yield 6
        yield from F.L(16, geste='parle_explique', fps=4, apres='neutre')
        # #17 : le Maître sourit
        M.pose('yeux_fermes_serein')
        gp(M, taille=0.95, duree=130, pousse=1.04, label='#17 il sourit')
        D.mark('sourit')
        yield 40
        yield from F.L(18, pose='yeux_fermes_serein', apres='yeux_fermes_serein')
        # ======================================================== #19 : Evan sourit, puis disparaît dans un éclair bleu
        gpE('portrait_neutre_sourire', face=1, duree=80, pousse=1.03, label='#19 Evan sourit')
        yield 56
        E.face = 1; E.pose('neutre_profil'); M.pose('neutre')
        tous()
        kit.plan_large(D, (st['x15'] + M.x) / 2.0, z=5.4, pieds=0.84, hc=30.0, duree=150, pousse=1.02, label='#19 éclair bleu')
        yield 16
        D.mark('eclair')
        h = kit.hauteur_debout(E)
        D.fx('r_eclair', 12, 'over', x=E.x, y=h * 0.5, r=h * 0.8, n=4, couleur='bleu')
        yield 4
        D.fx('r_teleport', 13, 'over', x=E.x, y=0.0, h=h, couleur='bleu', sens=1, force=1.0)
        D.fx('r_eclair', 10, 'over', x=E.x, y=h * 1.6, x2=E.x + 4.0, y2=0.0, couleur='bleu', epaisseur=0.6)
        decor2.lumiere(D, E.x, h * 0.5, couleur='#6fb6ff', intensite=1.2, rayon=180, dur=24)
        decor2.choc(D, E.x, 0.0, force=0.45)
        D.fx('r_poussiere', 36, 'over', x=E.x, y=0.0, n=10, taille=7.0, couleur='sable', alpha=0.45)
        D.flash(4, hexc('#cfe6ff'), 0.45)
        D.cam.shake(5, 8)
        son('puissance/teleportation/teleport_envol_01', 0.6, at=E)
        son('puissance/electricite/arc_electrique_02', 0.35, at=E)
        yield 5
        E.visible = False
        yield 20
        # le Maître seul, dans le vent
        gp(M, taille=0.78, duree=80, pousse=1.03, label='#19 le Maître seul')
        son('ambiance/vent/vent_fort_arbres_01', 0.18, dur=3.5, fi=0.6, fo=1.6)
        M.pose('yeux_fermes_serein')
        yield 66
        # ======================================================== #20 : le trajet dans l'espace
        t_amb.alive = False
        decor2.pose(D, 'espace', lumiere='espace', etat='normal', garde=False)
        M.visible = False
        E.visible = True; E.face = 1; E.rot = 0.0
        E.play('sprint_jambes_en_8', fps=20, loop='loop')
        D.mark('espace')
        son('ambiance/vent/vent_sifflement_interieur_01', 0.16, dur=14.0, fi=1.0, fo=1.5)
        # plan large : la comète bleue traverse l'image
        E.warp(-520.0, 0.0)
        kit._coupe(D, 'large', '#20 la traînée bleue', 0.0, 120.0, 2.2, 40.0, 60, True, 1.03)
        D.fx('r_trainee', 60, 'under', attach=E, len=12, l=7.0, couleur='bleu', alpha=0.85)
        son('puissance/teleportation/teleport_whoosh_01', 0.55, at=0.0)
        for k in range(48):
            E.x += 24.0
            yield 1
        # plan suivi : Evan file sur la plateforme ; messages privés avec Chann
        n21, n22, n23 = F.duree(21), F.duree(22), F.duree(23)
        T21 = 30; T22 = T21 + n21 + 8; T23 = T22 + n22 + 8
        n_dm = T23 + n23 + 30
        E.x = 3000.0
        V = 9.0
        z_suivi = 0.40 * H / kit.hauteur_debout(E)
        kit._coupe(D, 'large', '#21 messages en route', E.x + 0.17 * W / z_suivi, 0.30 * H / z_suivi, z_suivi, 18.0, n_dm, True, 1.04)
        D.kit['plan'] = 'deux'
        E.noblur = True                                  # caméra collée à lui : pas de flou de bougé sur Evan
        tr2 = D.fx('r_trainee', n_dm + 10, 'under', attach=E, len=6, l=6.0, couleur='bleu', alpha=0.8)
        tr2['keep'] = True
        D.fx('r_vent', n_dm, 'over', dir=180.0, n=18, alpha=0.30, vitesse=90.0).update(keep=True)
        dm = D.ui('s21_msgs', n_dm, titre='@Chann', cote='d',
                  items=[dict(who='evan', texte=F.texte(21), t=T21), dict(who='chann', texte=F.texte(22), t=T22),
                         dict(who='evan', texte=F.texte(23), t=T23)])

        def suivi(n):
            for _ in range(n):
                E.x += V
                D.cam.cx = E.x + 0.17 * W / D.cam.z
                yield 1
        t_suivi = tache(suivi(n_dm + 2))
        son('tech/clavier/clavier_rapide_01', 0.22, dur=0.9, fo=0.2)
        yield T21 - 2
        son('tech/clavier/bouton_interface_01', 0.3)
        yield 2
        yield from F.L(21)
        yield 8
        son('tech/notifications/ding_instrument_01', 0.35)
        yield from F.L(22)
        yield 8
        son('tech/clavier/clavier_rapide_02', 0.2, dur=0.5, fo=0.15)
        son('tech/clavier/bouton_interface_01', 0.3, f=D.f + 2)
        yield from F.L(23)
        yield 30
        # ======================================================== #24 : retour dans la cour du serveur FPE
        t_suivi.alive = False
        E.noblur = False
        decor2.pose(D, 'cour', lumiere='crepuscule', etat=ETAT_COUR, garde=False)
        S.rim(E, **kit.RIM_CHAUD)
        D.mark('cour')
        son('ambiance/vent/vent_parc_01', 0.3, dur=8.0, fi=0.4, fo=1.5)
        son('puissance/feu/crepitement_02', 0.12, dur=7.0, fi=0.5, fo=1.5)
        E.warp(-1200.0, 0.0); E.face = 1
        E.play('sprint_jambes_en_8', fps=20, loop='loop')
        kit._coupe(D, 'large', '#24 la cour', -900.0, 0.30 * H / 4.4, 4.4, 30.0, 170, True, 1.03)
        D.fx('r_trainee', 30, 'under', attach=E, len=10, l=6.0, couleur='bleu', alpha=0.8)
        son('puissance/teleportation/teleport_whoosh_02', 0.5, at=-1000.0)
        for k in range(12):
            E.x += 24.0
            yield 1
        E.play('derape', fps=14, loop='once')
        son('combat/chutes/glissade_terre_01', 0.45, at=E)
        D.fx('r_poussiere', 44, 'over', x=E.x + 8.0, y=0.0, n=14, taille=9.0, couleur='beton', dir=20.0, alpha=0.6)
        decor2.choc(D, E.x, 0.0, force=0.25)
        for k in range(12):
            E.x += 24.0 * (1 - k / 12.0) ** 2
            yield 1
        yield 6
        E.pose('neutre_profil')
        yield 34
        tache(marche(E, E.x + 60.0, vit=0.62, fps=8, sol='pierre'))
        yield 70
        D.mark('fin')
        F.fin()
        yield D.N

    D.run(main())
    m = D.marks
    cles = [(0, -5.0)]
    if 'notif' in m: cles += [(m['notif'] - 10, -6.0), (m['notif'] + 20, -11.0)]
    if 'change' in m: cles += [(m['change'], -11.0), (m['change'] + 20, -15.0), (m['change'] + 70, -11.0)]
    if 'dispositif' in m: cles += [(m['dispositif'] + 40, -11.0), (m['dispositif'] + 70, -7.5), (m['dispositif'] + 150, -11.0)]
    if 'sourit' in m: cles += [(m['sourit'], -11.0), (m['sourit'] + 20, -9.0)]
    if 'eclair' in m: cles += [(m['eclair'] - 30, -11.0), (m['eclair'], -6.0)]
    if 'espace' in m: cles += [(m['espace'] + 50, -6.5), (m['espace'] + 80, -11.0)]
    if 'cour' in m: cles += [(m['cour'] - 10, -11.0), (m['cour'] + 40, -22.0), (m['cour'] + 110, -40.0)]
    kit.musique(D, MP3, debut_s=0.0, db=0.0, fondu_in=2.0, fondu_out=2.0, cles=sorted(cles))
    return D


def build_juste():
    """deux passes : la première mesure la durée réelle, la seconde construit à cette durée"""
    D = build(200.0)
    fin = D.marks.get('fin')
    if fin is None: return D
    return build((fin + 2) / 30.0, final=True)


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(18, 30))
