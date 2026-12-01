"""SCÈNE D'ESSAI « Frappez-moi » (fin de la scène 6) — 25 plans de story/scene_essai.md, 56 s.

  python3 -I scenes/essai.py            construit out/essai/essai.pk, mixe le son, rend out/essai/essai.mp4
  python3 -I scenes/essai.py build      construction + timeline seulement (rapide)
  python3 -I scenes/essai.py mix        construction + mixage (out/essai/essai_mix.wav)
  python3 -I scenes/essai.py png 306 750 …   images de contrôle pleine taille (out/essai/controle/)

Une scène = du code : le Director simule le film image par image, chaque image est une fonction de sa liste
d'affichage. Musique : « Space Boss Battle Theme (Orbital Colossus) », Matthew Pablo (CC-BY 3.0), un seul passage
continu du morceau, décalé de MO secondes pour que :
  - la relance (début de la mesure 17 du morceau, 23,457 s) tombe sur la coupe du plan 11 (image 536) ;
  - les impacts des plans 6, 13, 15, 20 tombent sur des accents mesurés (carte : out/essai/orbital_colossus.beats.json) ;
  - la coupe au noir du plan 25 tombe sur l'accent de 60,604 s du morceau (image 1650 = 55,000 s).
Sons : uniquement des fichiers de assets/sfx/*/ listés dans un catalog.json + petites voix du pack.
"""
import os, sys, json, math, subprocess, pickle
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from engine.director import Director, FPS, ease
from engine.moves import Stage
from engine.camera import Cam
from engine.gfx import W, H, hexc
from engine import decor_ecole as de, paths, sprites, ui

OUT = os.path.join(paths.OUT, 'essai')
WORK = os.path.join(ROOT, 'work', 'essai')
MUSIC = os.path.join(ROOT, 'assets', 'music', 'libres', '05_bataille_epique', 'orbital_colossus_space_boss_battle.mp3')
N = 1680                      # 56 s : 55 s d'images + 1 s de carton
F_NOIR = 1650                 # coupe au noir (accent de la musique)
# --- carte des temps du morceau (mesurée : out/essai/orbital_colossus.beats.json) ---
BPM = 163.98
PER = 60.0 / BPM              # 0,3659 s
PH = 0.040                    # premier temps (s) ; temps forts (1er temps de la mesure) = temps k ≡ 0 (mod 4)
MO = 5.604                    # début du passage utilisé (s dans le morceau) : image f <-> morceau MO + f/30


def tf(track_s):
    """seconde du morceau -> image du film"""
    return (track_s - MO) * FPS


# ------------------------------------------------------------------------------------------- découpage
# (n°, image de début, image de fin, valeur, décor, résumé caméra)
PLANS = [
    (1, 0, 90, 'PL', 'cour', 'lente avancée (+4 %) et légère descente'),
    (2, 90, 150, 'TGP', 'cour', 'avancée lente (+3 %)'),
    (3, 150, 210, 'GP', 'cour', 'fixe, petit recul (-2 %)'),
    (4, 210, 252, 'Insert scanner', 'cour', 'zoom numérique en deux paliers'),
    (5, 252, 302, 'PM', 'cour', 'travelling latéral rapide gauche -> droite avec Erzo'),
    (6, 302, 339, 'PR de profil', 'cour', 'fixe, zoom brusque +12 % sur l\'impact (2 images) puis relâche'),
    (7, 339, 375, 'Insert scanner (torse)', 'cour', 'fixe, l\'image saute 3 fois'),
    (8, 375, 411, 'PM à deux', 'cour', 'fixe puis panoramique fouetté (6 images) qui suit Erzo'),
    (9, 411, 471, 'PL', 'cour', 'panoramique qui l\'accompagne puis se pose, tremblement léger'),
    (10, 471, 536, 'GP', 'cour', 'fixe, cadré au tiers'),
    (11, 536, 600, 'TGP', 'cour', 'avancée rapide (+6 %)'),
    (12, 600, 630, 'PL', 'cour', 'panoramique fouetté'),
    (13, 630, 708, 'PM', 'cour', 'orbite lente (roulis + glissement + parallaxe)'),
    (14, 708, 726, 'PM', 'cour', 'presque fixe, léger recul'),
    (15, 726, 810, 'PM -> PR', 'tour', 'suit l\'arc, zoom brusque sur le dernier impact puis recul'),
    (16, 810, 856, 'GP', 'cour', 'petit zoom avant'),
    (17, 856, 912, 'TGP', 'tour', 'avancée lente, léger tremblement'),
    (18, 912, 954, 'GP', 'tour', 'fixe'),
    (19, 954, 1080, 'Écran partagé', 'tour', 'chaque case suit son perso, les cases glissent, la diagonale se brise'),
    (20, 1080, 1188, 'PM', 'cour', 'caméra à l\'épaule'),
    (21, 1188, 1254, 'PE en plongée', 'plongee', 'descente lente'),
    (22, 1254, 1338, 'GP contre-plongée', 'cour', 'avancée lente (+3 %)'),
    (23, 1338, 1446, 'GP', 'facade', 'fixe, mise au point du premier plan vers Ink'),
    (24, 1446, 1530, 'TGP', 'cour', 'légère avancée'),
    (25, 1530, 1650, 'PL -> TGP', 'cour', 'fixe puis Metallix fonce vers la caméra, coupe au noir'),
    (26, 1650, 1680, 'Carton', 'noir', '« LE GRAND RAID — scène d\'essai »'),
]
P0 = {p[0]: p[1] for p in PLANS}

# positions dans la cour (x monde ; préau à gauche, piliers à -200, -345, -490…)
X_MET = 60.0          # Metallix (petit cratère)
X_LUNA = 190.0
X_ERZO = -180.0
X_EVAN = -250.0
X_ASH = -478.0        # affalé contre le pilier -490
X_PIL = -345.0        # pilier où Erzo s'écrase
X_DARKY = -760.0
TOUR_MX = 30.0        # Metallix devant le pied de la tour (vue « tour »)

TL = dict(plans=[], impacts=[], repliques=[], sons=[], musique={}, avertissements=[])
CAT_SFX = {}          # 'combat/coups/coup_poing_lourd_02' -> entrée de catalog.json


def load_sfx_catalogs():
    for dp, dn, fn in os.walk(paths.SFX):
        if '_raw' in dp: continue
        if 'catalog.json' in fn:
            try:
                items = json.load(open(os.path.join(dp, 'catalog.json'), encoding='utf-8'))
            except Exception:
                continue
            if not isinstance(items, list): continue
            for it in items:
                f = it.get('fichier')
                if f: CAT_SFX[os.path.splitext(f)[0]] = it


def build():
    load_sfx_catalogs()
    D = Director(N)
    S = Stage(D)
    cam = D.cam
    E = S.add('evan', x=X_EVAN, face=1)
    EA = S.add('evan_alt', x=X_EVAN, face=1, visible=False)
    K = S.add('erzo', x=X_ERZO, face=1)
    M = S.add('metallix', x=X_MET, face=-1)
    L = S.add('luna', x=X_LUNA, face=1)
    A = S.add('ashura', x=X_ASH, face=1)
    DK = S.add('darky', x=X_DARKY, face=1, visible=False)
    I = S.add('ink', x=2.0, face=1, visible=False)
    ALL = [E, EA, K, M, L, A, DK, I]
    M.z = 1

    # ------------------------------------------------------------------ outils
    def show(*acts):
        for a in ALL: a.visible = a in acts

    def now(gen, cat='act'):
        """lance une tâche dont la 1re étape s'exécute À CETTE IMAGE (D.go démarre une image plus tard)"""
        t = D.go(gen, cat)
        try:
            v = next(gen); t.wait = max(0, int(v or 1) - 1)
        except StopIteration:
            t.alive = False
        return t

    def freeze(n):
        """arrêt sur image de n images (persos et tâches 'act' gelés ; caméra, effets et le fil principal continuent)"""
        D.freeze = max(D.freeze, int(n)); D.freeze_owner = D.cur

    dec = {'cour': [], 'tour': []}
    VIEW = ['cour']

    def set_view(vue, lum='crepuscule', **kw):
        D.bg = de.bg(vue, lum, **kw)
        VIEW[0] = vue
        D.decals = tuple(dec['tour' if vue == 'tour' else ('cour' if vue in ('cour', 'plongee') else 'x')] if vue != 'facade' else ())

    def decal(vue, kind, u, v=0.0, r=30.0):
        D.seed += 1
        dec[vue].append((kind, round(float(u), 1), round(float(v), 1), round(float(r), 1), D.seed))
        if VIEW[0] == vue or (vue == 'cour' and VIEW[0] == 'plongee'): D.decals = tuple(dec[vue])

    def sfx(name, vol=1.0, f=None, at=None, pan=None, align=True, **kw):
        """bruitage réel (fichier listé dans un catalog.json) ; align : son transitoire (impact_s du catalogue) calé sur l'image f"""
        if not os.path.splitext(name)[1] and name not in CAT_SFX and not name.startswith('voix/'):
            raise KeyError(f'son hors catalogue : {name}')
        f = D.f if f is None else f
        off = 0.0
        e = CAT_SFX.get(name)
        if align and e and e.get('impact_s'): off = float(e['impact_s']) * FPS
        return D.sfx(name, vol, at=at, pan=pan, delay=(f - D.f) - off, **kw)

    def sub(who, text, voice, pos='bas', dur=None, f_end=None, delay=0):
        d = dur or S.reading_time(text)
        if f_end is not None: d = min(d, f_end - (D.f + delay))
        u = S.sub(who, text, d, pos=pos, voice=voice, delay=delay)
        TL['repliques'].append(dict(image=D.f + delay, temps_s=round((D.f + delay) / FPS, 3), perso=who, texte=text, voix=voice, duree_images=d, position=pos))
        return u

    def contact_x(Att, Vic, mv, y=None):
        """x où placer Att pour que l'image d'impact de mv touche Vic au pixel (recouvrement 2 unités)"""
        if y is not None: Att.y = y
        Att.look(Vic)
        m = S.move_def(Att, mv)
        tx, hx, hy, reach = S.contact_point(Att, Vic, m)
        return tx

    def contact(Att, Vic, mv, power, scheme, ang=None, label=None, quiet=True, nb=False):
        """À CETTE IMAGE : l'image d'impact de mv est affichée, on vérifie le contact au pixel, on pose les effets."""
        m = S.move_def(Att, mv)
        an = Att.sh.anim(m['anim'])
        Att.t = float(m['contact']); Att._set()
        lr, lh = Att.sh.lead_point(Att.gk, Att.faces, Att.air)
        hx = Att.x + Att.face * (lr - 1.0); hy = Att.y + lh
        n = S.contact_px(Att, an['frames'][m['contact']], an['faces'], Att.air, Vic)
        if n == 0:
            fv = Vic.sh.frame(Vic.gk, Vic.faces, Vic.air)
            msg = (f'[garde-fou contact] image {D.f}: {Att.char}.{mv} ne touche pas {Vic.char} '
                   f'(att x={Att.x:.1f} y={Att.y:.1f} face={Att.face} lead=({lr:.1f},{lh:.1f}) ; vic x={Vic.x:.1f} y={Vic.y:.1f} gk={Vic.gk} '
                   f'w={fv.w * Vic.sh.scale:.1f} ax={fv.ax * Vic.sh.scale:.1f})')
            print('  ' + msg); TL['avertissements'].append(msg)
        if ang is None: ang = 0 if Att.face > 0 else 180
        S.impact(Att, Vic, hx, hy, power, scheme, ang=ang, quiet=quiet)
        TL['impacts'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), temps_morceau_s=round(MO + D.f / FPS, 3),
                                  attaquant=Att.char, cible=Vic.char, entree_catalogue=f'{Att.char}.{m["anim"]}',
                                  image_planche=Att.gk, contact_px=int(n), puissance=power, plan=cur_plan[0], note=label or ''))
        D.mark(f'contact_{Att.char}_{mv}_{D.f}')
        return hx, hy

    def nb_frames(x, y, ang=0.0, big=1.0):
        """2 images d'impact noir et blanc juste APRÈS l'image de contact (silhouettes blanches + éclat dentelé, puis l'inverse)"""
        def g():
            yield 1
            c = Cam(*cam.tup()); sx, sy = c.w2s(x, y)
            d = math.cos(math.radians(ang))
            D.impact(1, bg='#000000', fg='#ffffff',
                     under=[('jag', 2, dict(sx=sx + d * 90, sy=sy, r=430 * big, n=13, rin=0.22, color=(255, 255, 255), ax=1.35, ay=0.8, rot=0.3))])
            yield 1
            D.impact(1, bg='#ffffff', fg='#000000',
                     under=[('jag', 2, dict(sx=sx + d * 60, sy=sy, r=300 * big, n=17, rin=0.5, color=(0, 0, 0), ax=1.2, ay=0.85))],
                     over=[('lines_r', 2, dict(sx=sx, sy=sy, n=64, inner=0.2, alpha=1.0, color=(0, 0, 0), thick=1.3))])
            yield 1
        now(g(), 'fx')

    TINT = {'R': dict(sil=(34, 14, 212)), 'B': dict(sil=(247, 253, 253)), 'S': dict(mul=(0.62, 0.36, 0.52))}

    def tint(V, seq):
        """cycle de teinte de la victime (analysis/ref_combat.md §2.2) : R rouge plat, B blanc crème, S sombre/violet"""
        def g():
            for c in seq:
                V.sil = TINT[c].get('sil'); V.mul = TINT[c].get('mul')
                yield 1
            V.sil = None; V.mul = None
        now(g(), 'fx')

    def path(a, pts, e='lin'):
        """déplacement le long d'une liste [(image, x, y)] (interpolation, courbe e par segment)"""
        def g():
            for (f0, x0, y0), (f1, x1, y1) in zip(pts[:-1], pts[1:]):
                n = max(1, int(f1 - f0))
                for i in range(1, n + 1):
                    u = ease(i / n, e)
                    a.x = x0 + (x1 - x0) * u; a.y = y0 + (y1 - y0) * u
                    yield 1
        return now(g())

    def arc_path(a, f0, f1, p0, p1, h, e='lin'):
        def g():
            n = max(1, f1 - f0)
            for i in range(1, n + 1):
                u = ease(i / n, e)
                a.x = p0[0] + (p1[0] - p0[0]) * u
                a.y = p0[1] + (p1[1] - p0[1]) * u + h * 4 * u * (1 - u)
                yield 1
        return now(g())

    def frames_at(a, anim, keys, air=None):
        """joue les images d'une animation du catalogue UNE fois, à des images du film choisies : keys = [(image, index)]"""
        def g():
            a.play(anim, fps=0, loop='once', air=air)
            last = D.f
            for (f, k) in keys:
                if f > last: yield f - last
                last = f
                a.t = float(k); a._set()
            yield 1
        return now(g())

    def emitter(dur, every, fn):
        def g():
            for i in range(dur):
                if i % every == 0: fn(i)
                yield 1
        return now(g(), 'fx')

    def handheld(dur, amp=1.0, roll=0.7, seed=3):
        """caméra à l'épaule : petit décalage lent (bruit lissé), sans à-coups"""
        r = np.random.default_rng(seed)
        ph = r.random(6) * 6.28

        def g():
            for i in range(dur):
                t = i / FPS
                cam.offx = amp * (0.6 * math.sin(2.1 * t + ph[0]) + 0.4 * math.sin(3.7 * t + ph[1]))
                cam.offy = amp * 0.6 * (0.6 * math.sin(1.7 * t + ph[2]) + 0.4 * math.sin(4.3 * t + ph[3]))
                cam.roll = roll * math.sin(1.3 * t + ph[4])
                yield 1
            cam.offx = cam.offy = 0.0; cam.roll = 0.0
        return now(g(), 'fx')

    cur_plan = [0]

    def plan(n):
        """attend le début du plan n et le note dans la timeline"""
        p = next(q for q in PLANS if q[0] == n)
        yield from D.until(frame=p[1])
        cur_plan[0] = n
        TL['plans'].append(dict(plan=n, debut=p[1], fin=p[2], debut_s=round(p[1] / FPS, 3), fin_s=round(p[2] / FPS, 3),
                                duree_s=round((p[2] - p[1]) / FPS, 3), valeur=p[3], decor=p[4], camera=p[5]))
        cam.offx = cam.offy = 0.0; cam.roll = 0.0
        D.post.pop('hud', None)

    def smoke_column(x, y, dur, every=7, kind='smoke_m', scale=0.7, vy=0.35):
        return emitter(dur, every, lambda i: D.fx('puff', 34, x=x + (i % 3 - 1) * 3, y=y, kind=kind, scale=scale, vx=0.12, vy=vy, alpha=0.55, flip=(i // every) % 2 == 0))

    S.rim(M, '#cfe6ff', amt=0.85, light=(1.0, 0.7), width=1, halo=0.4)
    # coups utilisés (entrées du catalogue, image d'impact = « impact » du catalogue) ; recouvrement visé : 3 unités
    for a_, mv in ((M, 'revers_de_main_de_face'), (M, 'coup_de_genou'), (M, 'direct_en_fente'), (M, 'second_direct'),
                   (E, 'coup_de_pied_haut'), (E, 'glissade_tacle'), (E, 'homing_attack'), (K, 'grand_direct')):
        S.define_move(a_, mv, overlap=3.0)

    # ================================================================== LE FILM
    def main():
        # -------------------------------------------------------------- 1. PL : la cour au crépuscule
        yield from plan(1)
        set_view('cour')
        decal('cour', 'crater', X_MET, 0, 20)
        decal('cour', 'scorch', X_LUNA - 10, 2, 22)
        show(E, K, M, L, A)
        M.pose('tete_vers_camera'); M.face = -1
        L.pose('a_plat_ventre', k=2); L.face = 1
        A.pose('affale_contre_mur'); A.face = 1
        K.pose('neutre_garde_profil'); K.face = 1
        E.pose('neutre_profil'); E.face = 1
        cam.cut(cx=-140, cy=cam.cyg(2.6) + 6, z=2.6, hc=38)
        cam.to(90, 'io', z=2.7, cy=cam.cyg(2.7) + 3)
        de.premier_plan(D, 90, 'cour', 'crepuscule', cote='les_deux')
        S.members(8, dur=90)
        smoke_column(X_MET, 2, 600, every=8, scale=0.8)
        smoke_column(X_LUNA, 2, 600, every=11, kind='smoke_m', scale=0.5, vy=0.3)
        D.fx('motes', 230, 'over', kind='ember', n=26, wind=(1.5, -0.6), alpha=0.9, fadein=1, fadeout=30)
        sfx('ambiance/vent/vent_parc_01', 0.55, dur=25.0, fi=0.4, fo=1.5)
        sfx('ambiance/vent/vent_foret_01', 0.5, f=690, dur=25.0, fi=1.5, fo=1.5)
        sfx('ambiance/vent/vent_parc_01', 0.5, f=1420, start=3.0, dur=8.0, fi=1.5, fo=0.3)
        sfx('puissance/feu/crepitement_02', 0.35, dur=7.0, fi=0.3, fo=2.0)
        sfx('combat/metal/metal_cliquetis_01', 0.22, f=24, at=M)
        sfx('combat/metal/metal_cliquetis_03', 0.18, f=61, at=M)

        # -------------------------------------------------------------- 2. TGP Metallix « Suivant. »
        yield from plan(2)
        show(E, K, M, L, A)
        cx2, cy2 = M.sh.core_point(M.gk, M.faces, M.air)
        cam.cut(cx=M.x + M.face * cx2 * 0.6, cy=M.y + 26.5, z=38.0, hc=14, auto_hc=False)
        cam.to(60, 'lin', z=39.1)
        S.core_pulse(M, n=1, period=40, peak=0.75, base=0.22)
        S.eyes(M, amt=0.65, dur=10)
        sfx('puissance/electricite/ampoule_gresille_01', 0.45, f=P0[2] + 3, at=M)
        yield 6
        sub('metallix', 'Suivant.', 'assets/sfx/voix/metallix/metallix_grave_01.wav', f_end=P0[3])

        # -------------------------------------------------------------- 3. GP Erzo « Laisse, j'm'en occupe. »
        yield from plan(3)
        K.pose('neutre_garde_profil')
        cam.cut(cx=K.x + 6, cy=K.y + 21, z=19.0, hc=20, auto_hc=False)
        cam.to(60, 'lin', z=18.6)
        yield 6
        sub('erzo', "Laisse, j'm'en occupe.", 'voix/erzo_1', f_end=P0[4])
        K.play('poings_entrechoques', fps=10, loop='once')            # joué une seule fois ; contact des poings = image 2
        yield 6
        D.fx('sparks', 9, 'over', x=K.x + 13, y=K.y + 19, n=10, speed=3.2, scheme='white', spread=200, g=0.25)
        D.fx('hit', 4, 'over', x=K.x + 13, y=K.y + 19, r=4, scheme='white', streaks=6)
        sfx('combat/coups/claque_legere_02', 0.75, at=K)

        # -------------------------------------------------------------- 4. insert scanner : verrouillage sur Erzo
        yield from plan(4)
        S.core(M, 0.18, dur=4)
        K.pose('neutre_garde_profil')
        z0 = 4.2
        cam.cut(cx=K.x + 36, cy=cam.cyg(z0) + 8, z=z0, hc=36)
        roles = [('evan', ''), ('ink', ''), ('ashura', 'copie'), ('luna', 'copie'), ('erzo', 'cible'), ('hanane', ''), ('sasaki', ''), ('darky', '')]
        S.scan(42, target=K, lock_at=9, roles=roles, roles_label='COPIES 2/8',
               card=dict(threat='MENACE : NÉGLIGEABLE', t0=20), max_s=2.0)
        sfx('puissance/vent/souffle_bref_02', 0.30, f=P0[4] + 1)
        sfx('tech/bips/bip_touche_talkie_02', 0.55, f=P0[4] + 9)
        sfx('tech/bips/bip_touche_talkie_03', 0.55, f=P0[4] + 12)
        sfx('tech/bips/bip_montre_01', 0.6, f=P0[4] + 20)
        yield 8
        # Erzo démarre sa course (court_vite, petit dans le cadre) et ne s'arrête qu'au contact (plan 6)
        K.play('court_vite', fps=16, loop='loop')
        xc6 = contact_x(K, M, 'grand_direct')
        K.y = 0.0
        D.go(D.move(K, x=xc6 - 5, dur=P0[6] - D.f - 1, e='in'))
        yield 6
        cam.to(3, 'out', z=z0 * 1.33, cx=K.x + 30, cy=cam.cyg(z0 * 1.33) + 7)          # palier 1
        yield 14
        cam.to(3, 'out', z=z0 * 1.33 * 1.35, cx=K.x + 32, cy=cam.cyg(z0 * 1.8) + 6)   # palier 2

        # -------------------------------------------------------------- 5. PM : Erzo court, la fiche claque sur lui
        yield from plan(5)
        cam.cut(cx=K.x + 16, cy=cam.cyg(8.2) + 6, z=8.2, hc=30)
        cam.follow(K, z=8.2, sp=0.55, offx=16, offy=2)
        D.fx('lines_d', 48, 'screen', ang=180, n=30, speed=300, len=600, alpha=0.38, color=(250, 245, 235), fadein=3, fadeout=6)
        S.dusty(K, 48, every=4, k='dust_s', back=8)
        card_t = [0]

        def red_card():
            for i in range(20):
                c = Cam(*cam.tup()); sx, sy = c.w2s(K.x, K.y + K.sh.stand_h)
                cw, ch = ui.card_size(dict(who='erzo', threat='MENACE : NÉGLIGEABLE'))
                D.post['hud'] = dict(v=2, amt=1.0, tint=0.0, visor=False, wave=False, gauge=False, radar=False,
                                     card=dict(who='erzo', threat='MENACE : NÉGLIGEABLE', t=i + 6, x=sx - cw * 0.35, y=sy - ch - 40))
                yield 1
            D.post.pop('hud', None)
        now(red_card(), 'fx')
        sfx('tech/bips/acces_refuse_buzzer_02', 0.4)
        for k in range(0, 48, 5):
            sfx(f'combat/pas/pas_gravier_0{1 + (k // 5) % 4}', 0.5, f=P0[5] + k + 2, at=K)
        sfx('combat/whoosh/whoosh_moyen_04', 0.6, f=P0[5] + 30, at=K)
        yield 3
        sub('erzo', 'ARRÊTE DE DIRE ÇA !!!', 'voix/erzo_1', pos='cri', f_end=P0[6])

        # -------------------------------------------------------------- 6. PR de profil : grand direct d'Erzo
        yield from plan(6)
        cam.free()
        K.pose('arme_le_poing'); K.x = xc6 - 4; K.y = 0                 # anticipation : 4 images (302-305)
        F6 = int(round(tf(15.790)))                                     # 306 : accent du morceau
        cam.cut(cx=(K.x + M.x) / 2 + 4, cy=29, z=23.0, hc=24, auto_hc=False)
        cam.to(F6 - D.f, 'in', zmul=1.03)
        D.go(D.move(K, x=xc6, dur=F6 - D.f, e='in'))
        yield from D.until(frame=F6)
        K.play('grand_direct', fps=14, loop='once')
        K.x = xc6
        hx, hy = contact(K, M, 'grand_direct', 4, 'fire', label='poing sur le torse ; Metallix ne recule pas')
        nb_frames(hx, hy, 0)
        M.flash(1, 0.7); M.jit = 0.6
        cam.to(2, 'out', zmul=1.12)
        cam.shake(46, 14)
        D.fx('ring', 12, 'over', x=hx + 2, y=hy, r0=6, r1=40, flat=0.55, width=2.5)
        D.fx('debris', 26, 'over', x=M.x + 4, y=2, n=12, speed=4.2, ang=40, spread=60, pal='rock')
        D.fx('puff', 16, x=M.x + 10, y=0, kind='dust_m', vx=0.9)
        sfx('combat/coups/coup_poing_tres_lourd_02', 1.0, at=M)
        sfx('combat/metal/metal_masse_02', 0.85, at=M)
        sfx('puissance/grondements/tremblement_01', 0.7, start=3.0, dur=1.3, fi=0.02, fo=0.9, align=False)
        freeze(7)                                                       # 2 images N/B + arrêt sur image 5 images
        yield 3
        cam.to(12, 'io', zmul=1.0)
        yield 6
        K.fps = 7.0                                                     # le frappeur tient sa pose, retour lent

        # -------------------------------------------------------------- 7. insert scanner : torse, AUCUNE DONNÉE
        yield from plan(7)
        K.pose('grand_direct', k=2)
        S.core(M, 0.0, dur=2)                                            # le noyau reste ÉTEINT
        cxc, cyc = M.sh.core_point(M.gk, M.faces, M.air)
        cam.cut(cx=M.x + M.face * cxc - 2, cy=M.y + cyc + 2, z=27.0, hc=14, auto_hc=False)
        S.scan(36, msg=dict(text='ANALYSE', mode='analyse', then='AUCUNE DONNÉE', t_switch=14), glitch_at=(15, 23, 30))
        sfx('puissance/electricite/gresillement_01', 0.55, dur=1.2, fo=0.2)
        sfx('tech/bips/bip_onduleur_01', 0.6, f=P0[7] + 14)
        for g in (15, 23, 30):
            sfx(f'tech/glitch/ampoule_clignote_0{1 + g % 3}', 0.6, f=P0[7] + g)

        # -------------------------------------------------------------- 8. PM à deux : le revers de main
        yield from plan(8)
        K.pose('grand_direct', k=3)
        cam.cut(cx=(K.x + M.x) / 2 + 2, cy=cam.cyg(9.0) + 7, z=9.0, hc=30)
        yield 4
        K.pose('grand_direct', k=4)
        yield 2
        # il tourne la tête vers Erzo (une image : r2_12 -> r2_10, miroir car Erzo est à sa gauche)
        M.pose('tourne_la_tete', k=1); M.face = -1
        sfx('tech/servos/servo_gros_45deg_a', 0.5, at=M)
        F8 = int(round(tf(18.701)))                                     # 393 : temps 51 du morceau
        # Erzo réarme (arme_le_poing) en avançant : le revers le cueille
        yield from D.until(frame=F8 - 8)
        K.pose('arme_le_poing')
        xe8 = contact_x(M, K, 'revers_de_main_de_face')                  # où Metallix devrait être…
        need = K.x + (M.x - xe8)                                         # … donc où Erzo doit être (Metallix ne bouge pas)
        D.go(D.move(K, x=need, dur=6, e='out'))
        yield from D.until(frame=F8 - 3)
        M.play('revers_de_main_de_face', fps=10, loop='once')
        sfx('combat/whoosh/whoosh_lourd_03', 0.8, f=F8, at=M)
        yield from D.until(frame=F8)
        hx, hy = contact(M, K, 'revers_de_main_de_face', 3, 'red', ang=180, label='revers vers la gauche (vers le préau)')
        D.fx('smear', 6, 'over', x=M.x - 4, y=hy - 2, r=17, w=6, a0=-40, a1=60, scheme='red', face=-1, alpha=0.9)
        tint(K, 'RBRSS')
        sfx('combat/metal/metal_sourd_05', 0.85, at=K)
        sfx('combat/coups/coup_lourd_cuir_02', 0.8, at=K)
        cam.shake(22, 9)
        freeze(3)
        yield 3
        # Erzo projeté (projete_roule_sonne, une seule fois) : vole par-dessus Evan, roule, percute le pilier
        x0 = K.x
        F9c = int(round(tf(20.171)))                                     # 437 : temps 55 du morceau = choc contre le pilier
        K.face = 1
        frames_at(K, 'projete_roule_sonne', [(D.f, 0), (D.f + 4, 1), (F9c - 13, 2), (F9c - 10, 3), (F9c - 7, 4), (F9c - 4, 5), (F9c - 1, 6), (F9c + 8, 7)], air=True)
        f0 = D.f
        path(K, [(f0, x0, 4), (f0 + 12, -60, 40), (f0 + 24, -190, 52), (F9c - 11, -260, 40), (F9c - 7, -300, 14),
                 (F9c - 4, -318, 2), (F9c, X_PIL + 13, 3)], e='lin')
        sfx('combat/whoosh/whoosh_lourd_05', 0.6, f=D.f + 2, at=K)
        yield 2
        cam.to(6, 'in3', cx=K.x - 70)                                    # panoramique fouetté (6 images)

        # -------------------------------------------------------------- 9. PL : Erzo traverse la cour, le pilier plie
        yield from plan(9)
        cam.cut(cx=K.x - 30, cy=cam.cyg(3.3) + 10, z=3.3, hc=36)
        cam.to(F9c - D.f + 4, 'out', cx=X_PIL + 60)
        yield from D.until(frame=F9c - 14)
        sfx('combat/chutes/chute_corps_sol_01', 0.75, at=K)
        D.fx('puff', 14, x=K.x, y=0, kind='dust_m', vx=-0.6)
        yield from D.until(frame=F9c - 7)
        sfx('combat/chutes/glissade_terre_01', 0.55, at=K)
        yield from D.until(frame=F9c)
        decal('cour', 'pilier_plie', X_PIL, 58, -26)
        decal('cour', 'dirt', X_PIL + 6, -6, 16)
        K.x = X_PIL + 13; K.y = 0; K.air = False
        cam.shake(14, 10)
        D.fx('puff', 22, x=X_PIL + 8, y=0, kind='dust_l', vx=0.7)
        D.fx('puff', 22, x=X_PIL - 6, y=8, kind='dust_m', flip=True, vx=-0.6)
        D.fx('debris', 30, 'over', x=X_PIL, y=40, n=10, speed=4.0, ang=120, spread=120, pal='dark')
        de.feuilles(D, 80, X_PIL, 46, 0, n=16, souffle=2.2, vent=-0.4, chute=0.3, etendue=(30, 30, 60))
        sfx('combat/sol/craquement_sec_02', 0.9, at=K)
        sfx('combat/sol/fracas_bois_01', 0.8, at=K)
        sfx('combat/chutes/impact_mur_01', 0.7, at=K)
        sfx('puissance/debris/debris_bois_01', 0.6, f=F9c + 5, at=K, dur=1.6, fo=0.5)
        sfx('ambiance/papier/feuilles_qui_volent_01', 0.45, f=F9c + 3, start=0.5, dur=1.8, fi=0.05, fo=0.6)
        yield 4
        E.face = -1                                                     # Evan se tourne vers Erzo (image fixe en miroir)
        yield from D.until(frame=P0[9] + 50)
        K.pose('sonne_etoiles'); K.face = 1

        # -------------------------------------------------------------- 10. GP : Erzo sonné
        yield from plan(10)
        show(E, K, M, L, A)
        K.pose('sonne_etoiles'); K.face = 1; K.x = X_PIL + 13; K.y = 0
        cam.cut(cx=K.x + 14, cy=K.y + 15, z=17.0, hc=20, auto_hc=False)
        D.fx('motes', 65, 'over', kind='dust', n=18, wind=(0.3, -0.4), alpha=0.6)
        D.fx('puff', 30, x=K.x - 10, y=14, kind='dust_m', vy=-0.15, alpha=0.5, scale=0.8)
        de.feuilles(D, 62, K.x - 2, 52, 0, n=1, souffle=0.05, vent=0.04, chute=0.42, etendue=(2, 2, 2), taille=1.3)
        yield 3
        sub('erzo', "J'suis même pas assez dans le combat…", 'voix/erzo_1', f_end=P0[11])
        sfx('ambiance/papier/papier_froisse_01', 0.35, f=P0[10] + 30, start=0.2, dur=0.9, fo=0.3)

        # -------------------------------------------------------------- 11. TGP Evan « Ok. À moi, le grille-pain. »
        yield from plan(11)
        E.face = 1; E.pose('en_garde_de_face'); E.x = X_EVAN; E.y = 0
        cam.cut(cx=E.x + 1, cy=E.y + 22, z=34.0, hc=14, auto_hc=False)
        cam.to(64, 'out', z=36.0)
        S.members(8, dur=64)
        for (a0, n) in ((0, 7), (11, 6), (21, 9), (35, 5), (45, 8), (57, 7)):      # aura bleue faible qui clignote
            D.fx('aura', n, 'under', attach=E, delay=a0, scheme='blue', h=E.sh.stand_h * 1.4, w=E.sh.stand_w * 0.8, power=0.45, fadein=2, fadeout=2)
        sfx('puissance/vent/souffle_bref_03', 0.35, f=P0[11] + 1)
        yield 5
        sub('evan', 'Ok. À moi, le grille-pain.', 'voix/evan_1', f_end=P0[12])

        # -------------------------------------------------------------- 12. PL : Evan court -> sprint, traînée bleue
        yield from plan(12)
        E.face = 1; E.play('court', fps=16, loop='loop')
        K.pose('sonne_etoiles')
        M.pose('idle'); M.face = -1
        cam.cut(cx=E.x + 40, cy=cam.cyg(3.1) + 8, z=3.1, hc=36)
        xk1 = contact_x(E, M, 'coup_de_pied_haut', y=0.0)
        path(E, [(D.f, E.x, 0), (D.f + 6, E.x + 18, 0), (P0[13] + 4, xk1 - 8, 0)], e='in')
        yield 6
        E.play('sprint', fps=24, loop='loop')
        E.trail_n = 4; E.trail_sil = (255, 150, 40); E.trail_alpha = 0.55; E.trail_step = 1
        D.fx('trail', 26, 'under', attach=E, off=(0, E.mid), len=10, w=8, scheme='blue', alpha=0.8)
        D.fx('lines_d', 24, 'screen', ang=180, n=34, speed=380, len=700, alpha=0.4, fadein=2, fadeout=4)
        S.dusty(E, 24, every=2, k='dust_s', back=6)
        decal('cour', 'sillon', X_EVAN + 30, 0, 220)
        sfx('combat/whoosh/dash_ultra_rapide_02', 0.8, at=E)
        sfx('combat/chutes/glissade_terre_04', 0.45, f=D.f + 4, at=E)
        cam.to(22, 'in3', cx=X_MET - 30)

        # -------------------------------------------------------------- 13. PM : rafale de trois coups, un par accent
        yield from plan(13)
        E.trail_n = 0
        M.pose('idle'); M.face = -1
        mid = (xk1 + X_MET) / 2
        cam.cut(cx=mid - 8, cy=cam.cyg(9.6) + 7, z=9.6, hc=30, roll=1.5)
        cam.to(78, 'io', cx=mid + 10, z=10.6, roll=-1.8)
        D.fx('lines_d', 6, 'screen', ang=180, n=24, speed=380, len=600, alpha=0.3, fadeout=5)
        S.dusty(E, 5, every=2, k='skid', back=-2)
        F13 = [int(round(tf(t))) for t in (26.953, 27.684, 28.415)]     # 640, 662, 684 : accents « et » des temps 74, 76, 78
        # coup 1 : coup_de_pied_haut au torse (contact = image 2 du catalogue)
        yield from D.until(frame=F13[0] - 5)
        xk1 = contact_x(E, M, 'coup_de_pied_haut', y=0.0)
        E.play('coup_de_pied_haut', fps=12, loop='once')
        D.go(D.move(E, x=xk1, dur=5, e='out'))
        yield from D.until(frame=F13[0])
        E.x = xk1
        hx, hy = contact(E, M, 'coup_de_pied_haut', 2, 'blue', label='au torse')
        D.fx('smear', 5, 'over', x=E.x + 6, y=hy - 4, r=14, w=5, a0=-70, a1=20, scheme='blue', face=1)
        tint(M, 'B')
        S.core_blip(M, dur=5, peak=0.9)
        sfx('combat/coups/coup_leger_fouette_01', 0.9, at=M)
        sfx('combat/metal/metal_clank_01', 0.75, at=M)
        freeze(2)
        yield 7
        # recul après avoir frappé un robot de métal : il glisse en arrière (image de fin du coup)
        xt2 = contact_x(E, M, 'glissade_tacle')
        D.go(D.move(E, x=xt2 - 22, dur=6, e='out'))
        S.dusty(E, 6, every=2, k='skid', back=-6)
        # coup 2 : glissade_tacle aux jambes (contact = image 3, le nuage recouvre les jambes de Metallix)
        yield from D.until(frame=F13[1] - 8)
        E.play('glissade_tacle', fps=12, loop='once')
        D.go(D.move(E, x=xt2, dur=8, e='out'))
        S.dusty(E, 8, every=2, k='skid', back=10)
        sfx('combat/chutes/glissade_terre_06', 0.6, at=E)
        yield from D.until(frame=F13[1])
        E.x = xt2
        hx, hy = contact(E, M, 'glissade_tacle', 2, 'blue', ang=0, label='aux jambes ; Metallix vacille')
        tint(M, 'B')
        S.core_blip(M, dur=5, peak=0.9)
        sfx('combat/coups/coup_leger_fouette_02', 0.9, at=M)
        sfx('combat/metal/metal_clank_02', 0.75, at=M)

        def wobble():
            for i, r in enumerate((4, -3.5, 3, -2.2, 1.6, -1.0, 0.5, 0)):
                M.rot = r; yield 2
        now(wobble(), 'fx')
        freeze(2)
        yield 7                                                          # nuage du tacle (r9_18, r9_19)
        # il rebondit (saute_monte) pour le 3e coup, au visage
        xk3 = contact_x(E, M, 'coup_de_pied_haut', y=9.0)
        E.y = 0
        E.play('saute_monte', fps=10, loop='once', air=True)
        arc_path(E, D.f, F13[2] - 5, (E.x, 0), (xk3 - 4, 9), 10, e='out')
        sfx('combat/whoosh/whoosh_rapide_02', 0.55, at=E)
        yield from D.until(frame=F13[2] - 5)
        E.play('coup_de_pied_haut', fps=12, loop='once', air=False)
        E.y = 9.0
        D.go(D.move(E, x=xk3, dur=5, e='out'))
        yield from D.until(frame=F13[2])
        E.x = xk3; E.y = 9.0
        hx, hy = contact(E, M, 'coup_de_pied_haut', 3, 'blue', label='au visage (coup sauté)')
        D.fx('smear', 6, 'over', x=E.x + 6, y=hy - 4, r=15, w=6, a0=-70, a1=30, scheme='blue', face=1)
        tint(M, 'BR')
        S.core_blip(M, dur=6, peak=1.0)
        sfx('combat/coups/coup_poing_lourd_02', 0.95, at=M)
        sfx('combat/metal/metal_clank_03', 0.8, at=M)
        freeze(4)
        yield 4
        D.go(D.move(M, dx=8, dur=6, e='out3'))
        yield 4
        E.play('tombe', fps=8, loop='once', air=True)
        arc_path(E, D.f, P0[14], (E.x, E.y), (E.x - 16, 0), 12, e='lin')

        # -------------------------------------------------------------- 14. PM : respiration
        yield from plan(14)
        E.pose('accroupi_atterrissage_de_face'); E.y = 0; E.air = False
        M.rot = 0
        cam.cut(cx=(E.x + M.x) / 2, cy=cam.cyg(9.0) + 7, z=9.0, hc=30)
        cam.to(18, 'out', z=8.7)
        S.land_fx(E, snd=False)
        sfx('combat/pas/atterrissage_terre_01', 0.6, at=E)
        yield 2
        M.pose('recule_en_fente'); M.face = -1
        D.go(D.move(M, dx=9, dur=8, e='out'))
        sfx('tech/pas_robot/pas_robot_lourd_02', 0.6, f=D.f + 3, at=M)
        D.fx('puff', 16, x=M.x - 2, y=0, kind='dust_s', vx=0.3)

        # -------------------------------------------------------------- 15. PM -> PR : deux homing attacks, le pied de la tour
        yield from plan(15)
        set_view('tour')
        M.pose('idle'); M.face = -1; M.x = TOUR_MX; M.y = 0; M.rot = 0
        E.pose('accroupi_atterrissage_de_face'); E.face = 1; E.x = TOUR_MX - 92; E.y = 0
        show(E, M)
        cam.cut(cx=TOUR_MX - 40, cy=cam.cyg(6.6) + 12, z=6.6, hc=34)
        cam.to(22, 'io', cx=TOUR_MX - 30, cy=cam.cyg(6.6) + 18)
        F15 = [int(round(tf(30.610))), int(round(tf(31.341)))]           # 750, 772 : temps fort 84 puis accent du temps 86
        apex = (TOUR_MX - 44, 44)
        E.play('saute_monte', fps=10, loop='once', air=True)
        arc_path(E, D.f, F15[0] - 7, (E.x, 0), apex, 16, e='out')
        sfx('combat/pas/saut_complet_terre_01', 0.5, at=E)
        yield 7
        S.homing_lock(M, dur=20)                                         # SON viseur bleu (Evan seulement)
        sfx('tech/bips/bip_montre_02', 0.7, f=D.f + 3, at=M)
        # homing 1 : plonge, boule, éclair au contact (image 3), le traverse
        yield from D.until(frame=F15[0] - 6)
        xh1 = contact_x(E, M, 'homing_attack', y=0.0)
        E.y = apex[1]
        E.play('homing_attack', fps=16, loop='once', air=True)
        path(E, [(D.f, E.x, apex[1]), (F15[0], xh1, 1.0)], e='in')
        E.trail_n = 3; E.trail_sil = (255, 170, 60); E.trail_alpha = 0.5
        sfx('combat/whoosh/dash_rapide_01', 0.75, f=F15[0], at=E)
        yield from D.until(frame=F15[0])
        E.x = xh1; E.y = 1.0
        hx, hy = contact(E, M, 'homing_attack', 3, 'blue', ang=-20, label='homing 1 : Metallix glisse sur le gravier')
        tint(M, 'BRS')
        S.core_blip(M, dur=6, peak=1.0)
        M.pose('recule_en_fente'); M.face = -1
        sfx('combat/metal/metal_clank_05', 0.9, at=M)
        sfx('combat/coups/coup_poing_lourd_04', 0.8, at=M)
        freeze(3)
        yield 3
        D.go(D.move(M, dx=22, dur=12, e='out3'))
        S.dusty(M, 12, every=2, k='skid', back=-6)
        decal('tour', 'sillon', M.x, 0, 22)
        sfx('combat/chutes/glissade_pierre_05', 0.6, at=M, dur=0.7, fo=0.3)
        # il le traverse (comète, boule) puis rebondit en arrière-haut, se déroule, et replonge
        frames_at(E, 'homing_attack', [(D.f, 4), (D.f + 2, 5), (D.f + 5, 6), (D.f + 7, 7)], air=True)
        path(E, [(D.f, E.x, 1.0), (D.f + 3, TOUR_MX + 30, 6), (D.f + 8, TOUR_MX + 6, 34), (F15[1] - 6, TOUR_MX - 34, 40)], e='lin')
        yield from D.until(frame=F15[1] - 6)
        xh2 = contact_x(E, M, 'homing_attack', y=0.0)                    # Metallix a fini de glisser
        E.y = 40
        E.play('homing_attack', fps=16, loop='once', air=True)
        path(E, [(D.f, E.x, 40), (F15[1], xh2 + 3, 1.0)], e='in')
        sfx('combat/whoosh/dash_rapide_02', 0.85, f=F15[1], at=E)
        yield from D.until(frame=F15[1])
        xh2 = contact_x(E, M, 'homing_attack', y=1.0)
        E.x = xh2; E.y = 1.0
        hx, hy = contact(E, M, 'homing_attack', 4, 'blue', ang=-15, label='homing 2 : contre le pied de la tour')
        nb_frames(hx, hy, -15, big=1.1)
        tint(M, 'RRBRSSS')
        S.core_blip(M, dur=8, peak=1.0)
        M.y = 7.0; M.x += 3; M.shadow = False
        decal('tour', 'mur_cratere', M.x, 34, 30)
        decal('tour', 'dirt', M.x, -4, 16)
        D.fx('debris', 34, 'over', x=M.x + 6, y=30, n=16, speed=6.5, ang=25, spread=70, pal='rock')
        D.fx('sparks', 16, 'over', x=hx, y=hy, n=24, speed=8, ang=10, spread=90, scheme='blue')
        D.fx('puff', 24, x=M.x + 14, y=4, kind='dust_l', vx=1.1)
        cam.free()
        cam.to(3, 'out', zmul=1.28)
        cam.shake(60, 16)
        sfx('combat/metal/metal_tres_lourd_03', 1.0, at=M)
        sfx('combat/chutes/impact_mur_02', 0.9, at=M)
        sfx('puissance/debris/impact_mur_pierre_01', 0.8, f=F15[1] + 2, at=M)
        freeze(8)                                                        # 2 images N/B + arrêt sur image 6 images
        yield 8
        cam.to(16, 'io', zmul=1.0, cx=TOUR_MX - 20, z=6.4, cy=cam.cyg(6.4) + 12)
        decal('tour', 'mur_fissure', M.x - 8, 44, 40)
        # Evan rebondit et retombe à gauche (une seule fois : comète -> déroulé -> tombe)
        E.trail_n = 0
        frames_at(E, 'homing_attack', [(D.f, 5), (D.f + 3, 6), (D.f + 6, 7)], air=True)
        arc_path(E, D.f, D.f + 10, (E.x, 1.0), (E.x - 30, 18), 14, e='out')
        sfx('puissance/debris/retombee_pierres_02', 0.5, f=D.f + 10, at=M)
        yield 10
        E.play('tombe', fps=8, loop='once', air=True)
        arc_path(E, D.f, P0[16] - 12, (E.x, E.y), (TOUR_MX - 92, 0), 8, e='in')
        yield from D.until(frame=P0[16] - 12)
        E.play('atterrit', fps=12, loop='once', air=False); E.y = 0
        S.land_fx(E, snd=False)
        sfx('combat/pas/atterrissage_beton_01', 0.5, at=E)

        # -------------------------------------------------------------- 16. GP Darky « VAS-Y EVAN, DÉFONCE-LE !!! »
        yield from plan(16)
        set_view('cour')
        show(DK)
        DK.face = 1; DK.pose('neutre')
        cam.cut(cx=DK.x + 5, cy=DK.y + 27, z=16.0, hc=20, auto_hc=False)
        cam.to(46, 'out', z=17.3)
        yield 2
        sub('darky', 'VAS-Y EVAN, DÉFONCE-LE !!!', 'voix/darky_1', pos='cri', f_end=P0[17])
        DK.play('secoue_le_poing', fps=6, loop='once')                   # une seule fois, puis image fixe (bouche ouverte)

        # -------------------------------------------------------------- 17. TGP : le noyau s'allume, DONNÉE COPIÉE
        yield from plan(17)
        set_view('tour')
        show(E, M)
        M.pose('recule_en_fente'); M.face = -1
        cxc, cyc = M.sh.core_point(M.gk, M.faces, M.air)
        cam.cut(cx=M.x + M.face * cxc + 1, cy=M.y + cyc + 4, z=28.0, hc=14, auto_hc=False)
        cam.to(56, 'lin', z=29.6)
        emitter(56, 6, lambda i: cam.shake(4 + i * 0.12, 7))
        yield 4
        S.core(M, 1.0, dur=12)
        sfx('puissance/charge/montee_puissance_03', 0.75, dur=1.8, fo=0.35)
        sfx('puissance/electricite/arc_electrique_02', 0.55, f=D.f + 8, at=M)
        S.scan(52, tint=0.0, copy=dict(label='VITESSE DU PROPRIÉTAIRE', who='evan', t0=8, fill=16), wave=False, gauge=False, radar=True, max_s=2.0)
        sfx('tech/bips/bip_appareil_01', 0.55, f=D.f + 8)
        sfx('tech/bips/bip_appareil_02', 0.55, f=D.f + 26)
        yield 20
        S.eyes(M, 1.0, dur=8, streak=0.6)
        D.fx('flare', 10, 'over', x=M.x - 1, y=M.y + 30.5, size=90, scheme='red')

        # -------------------------------------------------------------- 18. GP Evan « …Hein ? »
        yield from plan(18)
        show(E, M)
        E.pose('choque'); E.face = 1; E.x = TOUR_MX - 92; E.y = 0
        cam.cut(cx=E.x + 3, cy=E.y + 21, z=18.5, hc=20, auto_hc=False)
        yield 2
        sub('evan', '…Hein ?', 'voix/evan_2', f_end=P0[19])

        # -------------------------------------------------------------- 19. écran partagé en diagonale qui se brise
        yield from plan(19)
        show(E, M)
        E.warp(200, 0); E.face = 1; E.play('sprint', fps=24, loop='loop'); E.air = False   # zones du monde disjointes
        E.trail_n = 3; E.trail_sil = (255, 150, 40); E.trail_alpha = 0.5
        M.face = -1; M.play('fonce_en_vol', fps=10, loop='once', air=True); M.x = M.x - 4; M.y = 12; M.shadow = True
        Lc = D.panel(cx=E.x, z=7.0); Rc = D.panel(cx=M.x, z=7.0)
        Lc.follow(E, z=7.0, sp=0.5, offx=14); Rc.follow(M, z=7.0, sp=0.5, offx=-14)
        Lc.cut_now = Rc.cut_now = True
        D.split_diag(Lc, Rc, ang=7.0, white={0: 1}, show=[[E], [M]])
        D.go(D.split_set(118, push=0.62, e='in'))
        D.go(D.move(E, dx=1250, dur=124, e='in'))
        D.go(D.move(M, dx=-1250, dur=124, e='in'))
        D.fx('trail', 124, 'under', attach=E, off=(0, E.mid), len=10, w=8, scheme='blue', alpha=0.8)
        D.fx('trail', 124, 'under', attach=M, off=(0, M.mid * 0.4), len=10, w=8, scheme='red', alpha=0.8)
        S.thrusters(M, 124, power=1.5)
        S.dusty(E, 120, every=3, k='dust_s', back=6)
        D.fx('debris', 30, 'over', x=M.x + 6, y=34, n=18, speed=5.5, ang=170, spread=80, pal='rock')
        D.fx('puff', 22, x=M.x + 4, y=20, kind='dust_l', vx=-1.2, scale=1.1)
        sfx('puissance/debris/eboulis_gravats_01', 0.6, pan=0.55, dur=1.6, fo=0.6)
        sfx('tech/propulseurs/chalumeau_oxy_allumage_01', 0.7, pan=0.6, start=0.25, dur=3.6, fo=0.8, align=False)
        sfx('combat/whoosh/dash_ultra_rapide_05', 0.85, f=P0[19] + 8, pan=-0.6)
        sfx('combat/whoosh/whoosh_lourd_04', 0.7, f=P0[19] + 14, pan=0.6)
        sfx('combat/whoosh/dash_ultra_rapide_06', 0.6, f=P0[19] + 70, pan=-0.45)
        sfx('combat/whoosh/whoosh_lourd_06', 0.7, f=1072, pan=0.2)
        yield from D.until(frame=1078)
        D.split_break(dur=22, crack=2, power=1.2)
        sfx('puissance/verre/vitre_brisee_01', 1.0, f=1078)
        sfx('puissance/verre/eclats_retombent_02', 0.5, f=1092)

        # -------------------------------------------------------------- 20. PM caméra à l'épaule : le combo de Metallix
        yield from plan(20)
        set_view('cour')
        D.panels.clear()
        show(E, M)
        E.trail_n = 0
        F20 = [int(round(tf(t))) for t in (42.133, 42.864, 43.595)]      # 1096, 1118, 1140 : accents (temps 115, 117, 119)
        E.warp(-150, 0); E.face = 1; E.play('sprint', fps=24, loop='loop')
        M.warp(150, 4); M.face = -1; M.play('fonce_en_vol', fps=10, loop='once', air=True); M.t = 1.0; M._set(); M.shadow = True
        xe20 = -46.0
        path(E, [(D.f, -150, 0), (F20[0] - 3, xe20, 0)], e='out')
        EA.x = xe20; EA.y = 0; EA.face = 1; EA.pose('touche_au_ventre', k=1)       # (invisible) pour calculer le contact du genou
        M.pose('coup_de_genou'); M.air = True
        xm = contact_x(M, EA, 'coup_de_genou', y=2.0)
        M.play('fonce_en_vol', fps=10, loop='once', air=True); M.t = 1.0; M._set(); M.y = 4.0
        path(M, [(D.f, 150, 4.0), (F20[0], xm, 2.0)], e='in')
        cam.cut(cx=-10, cy=cam.cyg(8.6) + 8, z=8.6, hc=30)
        cam.follow(E, M, zmin=7.6, zmax=9.4, sp=0.3, padx=36)
        handheld(P0[21] - D.f, amp=1.3, roll=0.8)
        S.thrusters(M, 16, power=1.3)
        sfx('tech/propulseurs/jet_air_comprime_03', 0.6, at=M, dur=0.6, fo=0.2)
        # coup 1 : coup de genou (image unique = contact), en arrivant
        yield from D.until(frame=F20[0] - 4)
        M.pose('coup_de_genou'); M.air = True
        sfx('combat/whoosh/whoosh_lourd_02', 0.6, f=F20[0], at=M)
        yield from D.until(frame=F20[0])
        M.x = xm; M.y = 2.0
        show(EA, M); EA.x = E.x; EA.y = 0; EA.face = 1; EA.pose('touche_au_ventre', k=1)
        hx, hy = contact(M, EA, 'coup_de_genou', 3, 'red', ang=180, label='genou au ventre')
        tint(EA, 'RBRS')
        D.fx('smear', 5, 'over', x=M.x - 3, y=hy, r=12, w=5, a0=-30, a1=40, scheme='red', face=-1)
        sfx('combat/coups/coup_poing_lourd_06', 0.95, at=EA)
        sfx('combat/coups/coup_ventre_02', 0.8, at=EA)
        freeze(3)
        yield 3
        D.go(D.move(EA, dx=-9, dur=6, e='out3'))
        yield 4
        # il se pose en fente : direct_en_fente (contact = image 2)
        M.pose('direct_en_fente', k=0); M.air = False
        D.go(D.move(M, y=0.0, dur=3, e='in'))
        yield from D.until(frame=F20[1] - 5)
        xm = contact_x(M, EA, 'direct_en_fente', y=0.0)
        M.play('direct_en_fente', fps=12, loop='once', air=False)
        D.go(D.move(M, x=xm, dur=5, e='in'))
        yield from D.until(frame=F20[1])
        M.x = xm
        hx, hy = contact(M, EA, 'direct_en_fente', 3, 'red', ang=180, label='direct')
        tint(EA, 'RBRS')
        sfx('combat/coups/coup_poing_lourd_07', 0.95, at=EA)
        sfx('combat/metal/metal_coup_02', 0.5, at=EA)
        freeze(3)
        yield 3
        D.go(D.move(EA, dx=-8, dur=6, e='out3'))
        # coup 3 : second_direct (l'autre bras ; contact = image 1), le plus lourd
        yield from D.until(frame=F20[2] - 3)
        xm = contact_x(M, EA, 'second_direct', y=0.0)
        M.play('second_direct', fps=12, loop='once', air=False)
        D.go(D.move(M, x=xm, dur=3, e='in'))
        yield from D.until(frame=F20[2])
        M.x = xm
        hx, hy = contact(M, EA, 'second_direct', 4, 'red', ang=180, label='direct final : Evan s\'envole')
        nb_frames(hx, hy, 180)
        tint(EA, 'RRBRSSS')
        D.fx('smear', 6, 'over', x=M.x - 4, y=hy, r=14, w=6, a0=-25, a1=35, scheme='red', face=-1)
        D.fx('debris', 30, 'over', x=EA.x, y=4, n=14, speed=5.5, ang=160, spread=50, pal='rock')
        cam.shake(48, 15)
        sfx('combat/coups/coup_tres_lourd_kungfu_01', 1.0, at=EA)
        sfx('combat/coups/coup_poing_tres_lourd_04', 0.85, at=EA)
        sfx('puissance/grondements/tremblement_01', 0.55, start=3.0, dur=1.0, fi=0.02, fo=0.7, align=False)
        freeze(7)
        yield 7
        # Evan projeté (projete_culbute, en entier), roule sur le gravier, s'arrête assis sonné
        x0 = EA.x
        show(E, M); E.x = x0; E.y = 6; E.face = 1
        E.play('projete_culbute', fps=14, loop='once', air=True)
        arc_path(E, D.f, D.f + 13, (x0, 6), (x0 - 62, 0), 22, e='lin')
        D.fx('trail', 14, 'under', attach=E, off=(0, E.mid), len=8, w=7, scheme='red', alpha=0.5)
        sfx('combat/whoosh/whoosh_lourd_01', 0.6, at=E)
        yield 13
        frames_at(E, 'assis_etourdi', [(D.f, 0), (D.f + 6, 1)], air=False); E.y = 0      # r15_18 puis r15_19 tenue
        D.go(D.move(E, dx=-22, dur=10, e='out3'))
        S.dusty(E, 10, every=2, k='skid', back=-2)
        decal('cour', 'sillon', E.x, 0, -26)
        sfx('combat/chutes/chute_corps_sol_04', 0.9, at=E)
        sfx('combat/chutes/glissade_terre_03', 0.7, f=D.f + 2, at=E)
        yield 6
        cam.free()
        yield 6
        E.pose('etourdi_etoiles')                                        # image fixe (assis, sonné)
        M.pose('second_direct', k=1)
        X_EV_SOL = E.x

        # -------------------------------------------------------------- 21. PE en plongée : Metallix se pose au milieu d'eux
        yield from plan(21)
        set_view('plongee')
        show(E, K, M, L, A)
        E.pose('etourdi_etoiles'); E.face = 1
        K.pose('sonne_etoiles'); K.face = 1; K.x = X_PIL + 13; K.y = 0
        A.pose('affale_contre_mur'); L.pose('a_plat_ventre', k=2)
        M.pose('vol'); M.face = -1; M.x = X_MET; M.y = 74; M.air = True; M.shadow = True
        de.cam_plongee(cam, cx=-150, z=2.35, hauteur=560, pieds=0.58)
        cam.to(66, 'io', hc_base=470, cy=de.cy_plongee(2.5, 0.64), z=2.5)
        D.go(D.move(M, y=0.0, dur=52, e='out'))
        S.thrusters(M, 54, power=1.0)
        de.feuilles(D, 66, X_MET, 4, 0, n=18, souffle=2.6, vent=0.15, chute=0.18, etendue=(70, 8, 110), vue='plongee')
        sfx('puissance/vent/souffle_propulseur_01', 0.7, dur=2.4, fi=0.3, fo=0.6, at=M)
        sfx('puissance/grondements/grondement_fond_01', 0.45, dur=2.2, fi=0.4, fo=0.8, align=False)
        sfx('ambiance/papier/feuilles_qui_volent_02', 0.45, start=1.0, dur=2.0, fi=0.2, fo=0.6)
        yield 52
        M.play('se_pose', fps=6, loop='once', air=False); M.y = 0
        D.fx('puff', 16, x=M.x + 6, y=0, kind='dust_m', vx=0.6); D.fx('puff', 16, x=M.x - 6, y=0, kind='dust_m', flip=True, vx=-0.6)
        sfx('tech/pas_robot/robot_ecrase_sol_01', 0.6, at=M)

        # -------------------------------------------------------------- 22. GP contre-plongée « Merci pour la vitesse. »
        yield from plan(22)
        set_view('cour')
        show(M)
        M.pose('face_tete_haute'); M.face = -1; M.x = X_MET; M.y = 0; M.air = False
        S.rim(M, '#cfe6ff', amt=0.9, light=(0.0, 1.0), width=1, halo=0.45)
        S.core(M, 0.95, dur=2)
        S.eyes(M, 0.8, dur=2)
        cam.cut(cx=M.x, cy=M.y + 25, z=20.0, hc=6, auto_hc=False)
        cam.to(84, 'lin', z=20.6)
        sfx('tech/propulseurs/reacteur_vaisseau_grave_02', 0.45, dur=2.6, fi=0.2, fo=0.8, at=M)
        yield 10
        sub('metallix', 'Merci pour la vitesse.', 'assets/sfx/voix/metallix/metallix_voix_08.wav', f_end=P0[23])

        # -------------------------------------------------------------- 23. GP Ink dans la fenêtre brisée de #général
        yield from plan(23)
        set_view('facade')
        show(I)
        I.x = 2.0; I.y = 0.0; I.face = 1; I.shadow = False
        I.play('concentration_de_face_ouvre_les_yeux', fps=0, loop='once')      # image 0 = yeux fermés (image fixe)
        cam.cut(cx=2, cy=30, z=14.0, hc=28, auto_hc=False)
        de.premier_plan(D, 108, 'facade', 'crepuscule', mise_au_point=('avant', 0, 10, 40))
        yield 32
        sub('ink', 'Il copie ce qui le touche. Un par un.', 'voix/raven_1', f_end=P0[24])
        yield 30
        I.t = 1.0; I._set()                                               # il ouvre les yeux (image 1, tenue) : reflet cyan
        D.fx('flare', 14, 'over', x=I.x - 1.2, y=I.y + 17.6, size=46, scheme='cyan')
        D.fx('flare', 14, 'over', x=I.x + 2.8, y=I.y + 17.6, size=46, scheme='cyan')
        sfx('ambiance/papier/page_tournee_02', 0.25)

        # -------------------------------------------------------------- 24. TGP Evan un genou à terre
        yield from plan(24)
        set_view('cour')
        show(EA)
        EA.x = X_EV_SOL; EA.y = 0; EA.face = 1; EA.pose('un_genou_a_terre')
        cam.cut(cx=EA.x + 2, cy=EA.y + 19, z=30.0, hc=14, auto_hc=False)
        cam.to(84, 'lin', z=31.6)
        yield 3
        sub('evan', 'Putain… elle est solide, la boîte de conserve.', 'voix/evan_1', f_end=P0[25])

        # -------------------------------------------------------------- 25. PL -> TGP : la lance, puis il fonce vers la caméra
        yield from plan(25)
        show(EA, K, M, L, A)
        S.rim(M, '#cfe6ff', amt=0.85, light=(1.0, 0.7), width=1, halo=0.4)
        M.pose('idle'); M.face = -1; M.x = X_MET; M.y = 0
        S.core(M, 0.8, dur=1); S.eyes(M, 0.7, dur=1)
        cam.cut(cx=-110, cy=cam.cyg(2.75) + 5, z=2.75, hc=38)
        cam.to(96, 'lin', z=2.82)
        de.premier_plan(D, 98, 'cour', 'crepuscule', cote='gauche')
        yield 6
        M.play('leve_la_main', fps=6, loop='once')
        sfx('tech/servos/servo_gros_90deg_a', 0.45, at=M)
        yield 7
        S.spear(M, dur=1632 - D.f, palm='lead', up=7.0, ang=90.0, ang_to=196.0, turn=(32, 46), length=44, form=16)
        sfx('puissance/charge/montee_puissance_07', 0.7, dur=2.6, fi=0.1, fo=0.4)
        sfx('puissance/electricite/arc_continu_01', 0.35, f=D.f + 10, dur=2.4, fi=0.3, fo=0.5)
        yield 32
        M.pose('main_tendue_tete_basse')                                 # il pointe la lance vers la bande à terre
        sfx('tech/servos/servo_moyen_45deg', 0.4, at=M)
        F25 = int(round(tf(59.878)))                                     # 1628 : accent (temps fort 164)
        yield from D.until(frame=F25)
        # il fonce vers la caméra : vu de face en vol, tête basse, propulseurs ; ses yeux remplissent l'écran
        M.pose('face_vol_tete_basse'); M.air = True; M.y = 2
        S.eyes(M, 1.0, dur=4, streak=1.0)
        S.thrusters(M, F_NOIR - D.f + 2, power=1.6)
        eh = sum(p[1] for p in M.sh.eye_points(M.gk, M.faces, M.air)) / 2.0
        D.fx('lines_r', F_NOIR - D.f, 'screen', sx=W / 2, sy=H * 0.42, n=60, inner=0.35, alpha=0.6, fadein=6)
        sfx('tech/propulseurs/reacteur_decollage_01', 0.9, start=0.6, dur=0.9, fi=0.05, fo=0.1, align=False)
        sfx('combat/whoosh/whoosh_lourd_05', 0.8, f=F_NOIR - 2)
        cam.free(); cam.tw.clear()
        c0 = (cam.cx, cam.cy, cam.z); f0 = D.f

        def dash():
            # il fonce vers la caméra : la caméra se resserre sur ses yeux pendant que le sprite grandit (perspective) ;
            # Luna (même famille de planche) sort du cadre avant que l'échelle de Metallix ne change
            n = F_NOIR - f0
            for i in range(1, n + 1):
                u = i / n
                M.y = 2 + 8 * ease(u, 'in')
                if i == 8: L.visible = False; A.visible = False
                s = 1.0 + 3.4 * ease(max(0.0, (i - 8) / (n - 8)), 'in3') if i >= 8 else 1.0
                M.sx = M.sy = s
                k = ease(u, 'in3')
                cam.cx = c0[0] + (M.x - c0[0]) * k
                cam.z = c0[2] + (11.0 - c0[2]) * k
                cam.cy = c0[1] + (M.y + eh * s - 1.5 - c0[1]) * k
                yield 1
        now(dash(), 'fx')

        # -------------------------------------------------------------- 26. carton (coupe au noir sur l'accent)
        yield from plan(26)
        D.bg = dict(kind='void', top='#000000', bottom='#000000')
        D.decals = ()
        for a in ALL: a.visible = False
        M.sx = M.sy = 1.0
        D.post.pop('hud', None)
        cam.cut(cx=0, cy=0, z=4)
        D.ui('big_text', N - F_NOIR, text='LE GRAND RAID', y=H * 0.45, size=132, font='montm', fill='#fdfbfe', stroke=13,
             stroke_fill='#010003', mode='plain', fin=1, fout=1)
        D.ui('big_text', N - F_NOIR, text="scène d'essai", y=H * 0.58, size=78, font='montm', fill='#fdfbfe', stroke=8,
             stroke_fill='#010003', mode='plain', fin=1, fout=1)
        yield N

    D.run(main())
    TL['avertissements'] += [w.strip() for w in D.warnings]
    return D


# ------------------------------------------------------------------------------------------- son
def decode_music():
    os.makedirs(WORK, exist_ok=True)
    wav = os.path.join(WORK, 'orbital_colossus_48k.wav')
    if not os.path.exists(wav):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', MUSIC, '-ar', '48000', '-ac', '2', '-c:a', 'pcm_f32le', wav], check=True)
    return wav


def env_db(keys, n, sr):
    """enveloppe de gain (linéaire) à partir de points (image, dB) interpolés en dB"""
    t = np.arange(n) / sr * FPS
    fs = [k[0] for k in keys]; dbs = [k[1] for k in keys]
    return (10 ** (np.interp(t, fs, dbs) / 20.0)).astype(np.float32)


def mix_audio(pk, out_wav, ceil_db=-2.0):
    import soundfile as sf
    from scipy.signal import butter, sosfiltfilt
    from engine import audio
    SR = audio.SR
    d = pickle.load(open(pk, 'rb'))
    n = int(round(N / FPS * SR))
    ev = d['audio']
    voices = [e for e in ev if e['name'].startswith('voix/') or '/voix/' in e['name']]
    others = [e for e in ev if e not in voices]
    _, bus_v = audio.mix(voices, n)
    _, bus_s = audio.mix(others, n)
    # coupe nette des effets à la coupe au noir (fondu de 30 ms), silence pendant le carton
    cut = int(F_NOIR / FPS * SR)
    fade = np.ones(n, np.float32); k = int(0.03 * SR)
    fade[cut:cut + k] = np.linspace(1, 0, k); fade[cut + k:] = 0
    bus_s *= fade[:, None]
    # --- musique : un seul passage continu du morceau (MO -> MO + 55 s), automatisée
    x, sr = sf.read(decode_music(), dtype='float32', always_2d=True)
    s0 = int(round(MO * SR))
    mus = x[s0:s0 + n]
    if len(mus) < n: mus = np.vstack([mus, np.zeros((n - len(mus), 2), np.float32)])
    sos = butter(4, 380, 'low', fs=SR, output='sos')
    low = sosfiltfilt(sos, mus, axis=0).astype(np.float32)
    # intro grave : filtre qui s'ouvre (plans 1-4), la musique retient son souffle (plan 10), quasi-silence (plan 15)
    lp_keys = [(0, 1.0), (150, 0.85), (210, 0.55), (252, 0.0), (471, 0.0), (480, 0.8), (535, 0.8), (536, 0.0),
               (781, 0.0), (783, 0.9), (792, 0.9), (800, 0.0), (1188, 0.0), (1230, 0.6), (1338, 0.6), (1420, 0.0)]
    t = np.arange(n) / SR * FPS
    w = np.interp(t, [k[0] for k in lp_keys], [k[1] for k in lp_keys]).astype(np.float32)[:, None]
    bed = mus * (1 - w) + low * w * 1.6
    g = env_db([(0, -40), (8, -16), (75, -7), (150, -5), (252, -2), (300, 0), (470, 0), (478, -9), (534, -9), (536, 0),
                (780, 0), (782, -26), (790, -26), (800, -1), (810, 0), (1188, 0), (1240, -12), (1254, -13), (1338, -12),
                (1420, -4), (1446, -4), (1530, -2), (1560, 0), (F_NOIR, 0), (F_NOIR + 11, -8), (F_NOIR + 14, -60), (N, -80)], n, SR)
    # sous les répliques : -7 dB (attaque 60 ms avant la réplique, relâchement 250 ms)
    duck = np.zeros(n, np.float32)
    for u in TL['repliques']:
        a = int((u['image'] - 2) / FPS * SR); b = int((u['image'] + u['duree_images']) / FPS * SR)
        duck[max(0, a):min(n, b)] = 1.0
    kk = int(0.12 * SR)
    duck = np.convolve(duck, np.ones(kk) / kk, mode='same')
    gd = 10 ** (-7.0 * np.clip(duck, 0, 1) / 20.0)
    # side-chain léger sous les impacts
    env = np.abs(bus_s).max(1)
    win = int(0.012 * SR); pad = (-len(env)) % win
    e2 = np.maximum.reduceat(np.pad(env, (0, pad)), np.arange(0, len(env) + pad, win))
    o = np.zeros_like(e2); a = 0.0; rel = math.exp(-win / (0.25 * SR))
    for i, v in enumerate(e2):
        a = v if v > a else a * rel + v * (1 - rel); o[i] = a
    sc = 1.0 - 0.3 * np.clip(o / 0.6, 0, 1)
    sc = np.repeat(sc, win)[:n]
    music = bed * (0.62 * g * gd * sc)[:, None]
    y = music + bus_s * 0.95 + bus_v * 1.55
    y = audio.loudness_normalize(y, -15.0)
    y = audio.limit(y, ceil=10 ** (ceil_db / 20.0))
    sf.write(out_wav, y, SR, subtype='PCM_24')
    print('mixage :', audio.report(y), f'| plafond {ceil_db} dBFS')
    TL['musique'] = dict(fichier=os.path.relpath(MUSIC, ROOT), titre='Space Boss Battle Theme (Orbital Colossus)', auteur='Matthew Pablo',
                         licence='CC-BY 3.0', debut_dans_le_morceau_s=MO, fin_dans_le_morceau_s=round(MO + F_NOIR / FPS + 0.5, 3),
                         bpm=BPM, relance_plan11=dict(image=536, morceau_s=23.457, note='1er temps de la mesure 17'),
                         coupe_au_noir=dict(image=F_NOIR, morceau_s=60.604, note='accent le plus fort de la fenêtre 57-62 s'))
    return out_wav


def measure(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-map', '0:a:0', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True)
    txt = r.stderr
    I = TP = None
    for line in txt.splitlines()[::-1]:
        s = line.strip()
        if s.startswith('I:') and I is None: I = float(s.split()[1])
        if s.startswith('Peak:') and TP is None: TP = float(s.split()[1])
    return I, TP


def mux(video, wav, out):
    tmp = out + '.part.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, out)


# ------------------------------------------------------------------------------------------- timeline, crédits
def export_timeline(D, path):
    TL['sons'] = []
    from engine import audio
    for e in sorted(D.audio, key=lambda e: e['f']):
        p = audio.resolve(e['name'])
        rel = os.path.relpath(p, ROOT) if p else None
        TL['sons'].append(dict(image=round(e['f'], 2), temps_s=round(e['f'] / FPS, 3), fichier=rel, volume=e['vol'], pan=round(e['pan'], 2),
                               debut_dans_le_fichier_s=round(e.get('start', 0.0), 3), duree_s=e.get('dur')))
    TL['film'] = dict(images=N, fps=FPS, duree_s=N / FPS, resolution='1920x1080', coupe_au_noir=F_NOIR)
    json.dump(TL, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('timeline ->', os.path.relpath(path, ROOT))


def write_credits(D, path):
    from engine import audio
    used = sorted({os.path.relpath(audio.resolve(e['name']), ROOT) for e in D.audio if audio.resolve(e['name'])})
    L = ["LE GRAND RAID — scène d'essai « Frappez-moi » — crédits", '',
         'MUSIQUE', "  « Space Boss Battle Theme (Orbital Colossus) » — Matthew Pablo (www.matthewpablo.com)",
         '    Licence : CC-BY 3.0 — https://creativecommons.org/licenses/by/3.0/',
         '    Page : https://opengameart.org/content/space-boss-battle-theme',
         f'    Passage utilisé : {MO:.3f} s -> {MO + F_NOIR / FPS:.3f} s du morceau (fichier original non modifié dans le dépôt ;',
         '    dans le film : filtre grave en ouverture, volume automatisé, baissé sous les répliques).', '',
         'PETITES VOIX (enregistrements des vidéos du serveur, pack de l\'utilisateur)']
    for u in used:
        if u.startswith('pack/references/son/petites_voix'): L.append('  ' + u)
    L += ['', 'BRUITAGES ET VOIX DE METALLIX (vrais enregistrements libres de droits, d\'après les catalog.json de assets/sfx)']
    for u in used:
        if not u.startswith('assets/sfx/'): continue
        key = os.path.splitext(os.path.relpath(u, paths.SFX))[0]
        e = CAT_SFX.get(key, {})
        L.append(f'  {os.path.relpath(u, paths.SFX)}')
        L.append(f'    auteur : {e.get("auteur", "?")} — pack : {e.get("pack", "?")}')
        L.append(f'    licence : {e.get("licence", "?")} — source : {e.get("source", "?")}')
    L += ['', 'POLICE : Montserrat (Julieta Ulanovsky et al.), SIL Open Font License 1.1 — assets/fonts/CREDITS-POLICES.txt',
          'SPRITES : planches du pack de l\'utilisateur (voir catalogue/*.json, champ « planche »).',
          'DÉCOR : « la cour de l\'école en papier », peint par le moteur (engine/decor_ecole.py).', '']
    open(path, 'w', encoding='utf-8').write('\n'.join(L))
    print('crédits ->', os.path.relpath(path, ROOT), f'({len(used)} fichiers son)')


def main():
    os.makedirs(OUT, exist_ok=True)
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    D = build()
    pk = os.path.join(OUT, 'essai.pk')
    D.save(pk)
    print(f'construction : {len(D.frames)} images, {len(D.audio)} évènements audio, {len(TL["impacts"])} impacts, '
          f'{len(TL["repliques"])} répliques, {len(TL["avertissements"])} avertissements')
    for w in TL['avertissements']: print('  !', w)
    if what == 'png':
        import cv2
        from engine import render
        od = os.path.join(OUT, 'controle'); os.makedirs(od, exist_ok=True)
        for f in [int(v) for v in sys.argv[2:]]:
            cv2.imwrite(os.path.join(od, f'f{f:04d}.png'), render.render_frame(D.frames[f]))
            print('  ->', os.path.join(od, f'f{f:04d}.png'))
        return
    wav = os.path.join(OUT, 'essai_mix.wav')
    if what in ('all', 'mix'):
        mix_audio(pk, wav)
    export_timeline(D, os.path.join(OUT, 'timeline.json'))
    write_credits(D, os.path.join(OUT, 'CREDITS-ESSAI.txt'))
    if what != 'all': return
    from engine import render_all
    video = os.path.join(OUT, 'essai_video.mp4')
    render_all.render_film(pk, video, workers=2, chunk=120, crf=19)
    final = os.path.join(OUT, 'essai.mp4')
    ceil = -2.0
    for it in range(4):
        mux(video, wav, final)
        I, TP = measure(final)
        print(f'  après AAC : {I} LUFS, crête réelle {TP} dBTP (plafond {ceil} dBFS)')
        if TP is not None and TP < -1.05: break
        ceil -= (TP + 1.2) if TP is not None else 0.5
        mix_audio(pk, wav, ceil_db=ceil)
    TL['mesure_son'] = dict(lufs_integre=I, crete_reelle_dbtp=TP, mesure='ffmpeg ebur128 sur essai.mp4 (après encodage AAC)')
    export_timeline(D, os.path.join(OUT, 'timeline.json'))
    print('->', final)


if __name__ == '__main__':
    main()
