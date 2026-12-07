"""s18 « Une minute » (film 2, acte IV) — battements #0 à #54. LE combat d'Erzo : il doit tenir face à Chronox pendant
qu'Hanane charge sur le toit de l'école ; Luna le rejoint ; rayon géant d'Hanane ; silence ; Chronox intact.

Musique de l'utilisateur : assets/music/film2/one_minute_erzo.mp3, lancée quand Erzo doit tenir (fin de #16) : 1er temps
fort (1,97 s) = le chronomètre apparaît, 7,4 s = premier coup, 53 s = colonne de flammes, 92,6 s = les deux sont balayés,
111,55 s (reprise) = 00:00 / « DÉGAGEZ ! », coupée net sur l'explosion (119,9 s). Avant : vent seul.
Chronomètre (kind d'interface « s18_chrono », enregistré ici) : temps de cinéma, recalé sur les marques du script
(01:00, 00:48, 00:36, 00:20, 00:09, 00:00) et ralenti pendant les ralentis.
Lieux : cour (siège, crépuscule) -> couloir de l'école (à travers le mur) -> cour -> autre bout de la cour ; toit (Hanane).

  python3 -I scenes2/s18_une_minute.py build | png [images…] | (rien) -> out/film2/s18.mp4
"""
import os, sys, math, glob, subprocess, traceback
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from engine import kit, film2, combat2, decor2, ui, paths
from engine.moves import sgn

NOM = 's18'
MP3 = 'assets/music/film2/one_minute_erzo.mp3'
HX = 900.0                    # place d'Hanane sur le toit : hors de la zone de combat de la cour (x <= 450)
BC = (-2500.0, 450.0)         # limites du combat dans la cour
# temps forts de la musique (secondes de musique)
M_CHRONO, M_COUP, M_48, M_36, M_20, M_33, M_PIC, M_00, M_TIR, M_BOUM = 1.974, 7.40, 26.0, 53.0, 77.0, 86.0, 92.6, 111.55, 116.2, 119.9


# ------------------------------------------------------------------------------------------- chronomètre (interface)
def chrono_ui(dst, f, p):
    t = p.get('t', 0); v = max(0, int(p.get('val', 60)))
    k = min(1.0, (t + 1) / 7.0)
    dur = p.get('dur')
    if dur: k = min(k, max(0.0, (dur - t) / 8.0))
    if k <= 0.01: return
    size = 96
    w = ui.text_w('00:00', 'montbold', size)
    x1 = ui.W - 64; x0 = x1 - w - 64; y0 = 50; h = 152
    ui.fill_poly(dst, ui.rrect(x0, y0, x1, y0 + h, 22), (22, 18, 16), 0.78 * k)
    col = '#ff5a4a' if v <= 10 else '#ffffff'
    if v == 0 and (t // 5) % 2 == 0: col = '#ffffff'
    ui.put_text(dst, '%02d:%02d' % (v // 60, v % 60), x0 + 32, y0 + 18, 'montbold', size, col, stroke=5, stroke_fill='#0c0c0c', alpha=k)
    ui.fill_poly(dst, ui.rrect(x0 + 32, y0 + h - 30, x1 - 32, y0 + h - 18, 6), (70, 64, 60), 0.9 * k)
    bw = (x1 - x0 - 64) * v / 60.0
    if bw > 12: ui.fill_poly(dst, ui.rrect(x0 + 32, y0 + h - 30, x0 + 32 + bw, y0 + h - 18, 6), ui.hexc(col), k)


ui.UI['s18_chrono'] = chrono_ui


def regle_chrono(D, poids):
    """valeur affichée à chaque image : interpolée entre les marques du script, au prorata du temps de simulation"""
    m = D.marks
    anc = [(m.get('depart'), 60), (m.get('c48'), 48), (m.get('c36'), 36), (m.get('c20'), 20), (m.get('c09'), 9), (m.get('c00'), 0)]
    if any(a[0] is None for a in anc) or any(b[0] <= a[0] for a, b in zip(anc, anc[1:])):
        kit.avertir(D, f'chronomètre : marques manquantes ou dans le désordre {anc}'); return
    w = np.array(list(poids) + [1.0] * max(0, D.N + 1 - len(poids)), float)
    cw = np.concatenate([[0.0], np.cumsum(w)])

    def val(f):
        if f <= anc[0][0]: return 60.0
        if f >= anc[-1][0]: return 0.0
        for (fa, va), (fb, vb) in zip(anc, anc[1:]):
            if fa <= f < fb: return va + (vb - va) * (cw[f] - cw[fa]) / max(1e-6, cw[fb] - cw[fa])
        return 0.0
    for fr in D.frames:
        for kind, p in fr['ui']:
            if kind == 's18_chrono': p['val'] = int(math.ceil(val(fr['f']) - 1e-6))


def musique_decalee(F0, n_images):
    """kit.musique ne sait pas démarrer un morceau en cours de scène : copie du morceau précédée de F0 images de silence"""
    d = os.path.join(paths.ROOT, 'work', 's18'); os.makedirs(d, exist_ok=True)
    p = os.path.join(d, 'one_minute_erzo_s18_f%d_n%d.wav' % (F0, n_images))
    if not os.path.exists(p):
        for old in glob.glob(os.path.join(d, 'one_minute_erzo_s18_f*.wav')) + glob.glob(os.path.join(kit.WORK, 'musique', 'one_minute_erzo_s18_f*_48k.wav')):
            os.remove(old)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(paths.ROOT, MP3), '-af', 'adelay=%d:all=1,apad' % round(F0 / 30.0 * 1000),
                        '-t', '%.2f' % (n_images / 30.0 + 2.0), '-ar', '48000', '-ac', '2', p], check=True)
    return p


# ------------------------------------------------------------------------------------------- la scène
def build(duree=232.0, final=False):
    D, S = kit.scene(duree, vue='r2:cour:siege', lumiere='crepuscule')
    F = film2.Film(D, 18)
    E = F.acteur('Erzo', x=-440, face=1, pose='neutre_garde_profil')
    X = F.acteur('Chronox', x=-170, face=1, pose='dos')
    H = F.acteur('Hanane', x=-700, face=1)
    L = F.acteur('Luna', x=-2300, face=1, pose='en_garde'); L.visible = False
    E.sh.add_anim('releve_erzo', ['r14_6', 'r11_23', 'r11_24', 'r11_25', 'r11_26', 'r11_27'], fps=12)
    L.sh.add_anim('releve_luna', ['r21_13', 'r25_7'], fps=8)
    C = combat2.Combat(D, S, E, X, bornes=BC)
    C.camera(False)
    C.inscrit(L)
    C.regle(E, coups_sol=['direct_gauche', 'grand_direct', 'direct_rapide_b', 'grand_direct_b', 'coup_de_pied_avant', 'uppercut_enflamme'],
            coups_air=['uppercut_tournoyant', 'grand_direct_b', 'direct_rapide_b'], lanceur='uppercut_enflamme', smash='grand_direct_b',
            scheme='fire', vitesse=18.0, garde=('idle', 0), touche=('touche', 0), projete='touche', a_terre=('tombe_assis_sonne', 4),
            se_releve='releve_erzo', course='sprint', saut='bond_poing_leve', chute='chute', atterrit='atterrit', boule=('bond_poing_leve', 1),
            derape=('derape', 2), charge=('poings_entrechoques', 2), essouffle='assis_epuise')
    C.regle(X, coups_sol=['coup_de_poing', 'coup_court', 'griffe', 'coup_de_pied', 'coup_de_poing_2', 'paume_choc', 'coup_de_pied_haut',
                          'double_paume', 'coup_de_pied_tournant'],
            coups_air=['coup_de_pied', 'coup_de_poing', 'griffe'], lanceur='coup_de_pied_haut', smash='coup_de_pied', scheme='purple', vitesse=21.0,
            garde=('bloque', 0), touche=('touche', 0), projete=('touche_lourd', 1), a_terre=('touche_lourd', 1), course='dash', saut='saute',
            chute='tombe', atterrit='atterrit', boule=('saute', 1), derape=('dash', 0), charge=('charge_tension', 0), rayon=('tir_paume', 3),
            essouffle=('idle_calme', 0))
    C.regle(L, coups_sol=['coup_de_pied_croissant_enflamme', 'balayage_et_pied_tournoyant_enflamme'], coups_air=['coup_de_pied_croissant_enflamme'],
            lanceur='coup_de_pied_croissant_enflamme', smash='coup_de_pied_croissant_enflamme', scheme='fire', vitesse=19.0, garde='en_garde',
            touche=('touche', 0), projete='projetee_en_arriere', a_terre=('a_plat_ventre', 2), se_releve='releve_luna', course='sprint',
            saut=('projetee_en_arriere', 0), chute=('projetee_en_arriere', 1), atterrit=('idle', 0), boule=('projetee_en_arriere', 0),
            derape=('derape', 1), charge=('flammes_dans_les_mains_3_4', 3), rayon=('lance_boule_de_feu', 5), essouffle='en_garde')

    st = dict(mus=[(0, 0.0)], ts=[], ins=None, hfx=[], lieux={}, cour=None, F0=0, chrono=None, c20=False)

    def enreg():                                     # vitesse du temps à chaque image réelle (pour le chronomètre)
        while True:
            st['ts'].append(min(1.0, D.ts_eff / max(0.05, D.ts)))
            yield 1
    D.go(enreg(), 'real')

    # ---------------------------------------------------------------------------------------- petits outils
    def T(m): return st['F0'] + int(round(m * 30))

    def son(nom, vol=1.0, **kw): return C.son(nom, vol, **kw)

    def vif(): D.ts = 1.1

    def calme(): D.ts = 1.0

    def mus(db, rampe=10):                           # automatisation de la musique (dB relatifs)
        f0 = max(D.f, st['mus'][-1][0] + 1)
        st['mus'] += [(f0, st['mus'][-1][1]), (f0 + rampe, db)]

    def bloc(nom, gen):                              # une erreur dans une partie n'arrête pas la construction : elle est signalée
        try:
            yield from gen
        except Exception as ex:
            kit.avertir(D, f'ERREUR {nom} (image {D.f}) : {type(ex).__name__} {ex} | ' + ' | '.join(traceback.format_exc().strip().split('\n')[-5:-1]))

    def go(gen, nom='tâche'): return D.go(bloc(nom, gen))

    def plus_tard(n, fn):
        def g():
            yield n
            fn()
        return go(g())

    def cam_on():
        kit._annule_triche(D)
        try: D.cam.tw.pop('zmul', None); D.cam.zmul = 1.0
        except Exception: pass
        C.camera(True, coupe=True)

    def gros(a, taille=1.15, label=None, **kw):
        """gros plan cadré sur l'image AFFICHÉE (perso assis ou à terre compris)"""
        h = kit.hauteur_debout(a); z = taille * ui.H / h
        return kit.gros_plan(D, a, tete=0.11 - (a.y + h - kit.bbox(a)[3]) * z / ui.H, taille=taille, label=label, **kw)

    def garde_fx():                                  # les effets de la cour survivent à une coupe vers le toit
        m = [e for e in D.fxs if not e.get('keep')]
        for e in m: e['keep'] = True
        return m

    def rend_fx(m):
        for e in m: e.pop('keep', None)

    def toit():
        if D.bg.get('variant') != decor2.variante('cour', 'crepuscule', 'toit'):
            st['cour'] = D.bg
            decor2.pose(D, 'cour', lumiere='crepuscule', etat='toit', garde=False)

    def cour():
        if st['cour'] is not None and D.bg is not st['cour']: D.bg = st['cour']

    def aura_h(niv, dur):
        hh = 46 + 60 * niv; ll = 18 + 24 * niv
        es = [D.fx('r_aura', dur, 'under', attach=H, h=hh, l=ll, couleur='vert', intensite=0.55 + 0.25 * min(2.0, niv), eclairs=int(1 + 2 * niv)),
              D.fx('r_aura', dur, 'over', attach=H, h=hh, l=ll, couleur='vert', devant=1.0, intensite=0.45, etincelles=0),
              D.fx('r_eclair', dur, 'over', attach=H, off=(0, 17), r=14 + 16 * niv, n=int(2 + 2 * niv), couleur='vert')]
        for e in es: e['keep'] = True
        decor2.lumiere(D, H.x, 20, '#3cd040', min(1.2, 0.5 + 0.3 * niv), 110 + 70 * niv, dur)
        st['hfx'] += es
        return es

    def stop_h(fondu=0):
        for e in st['hfx']: D.stop_fx(e, fondu)
        st['hfx'] = []

    def plan_toit(niv, pose, taille=0.8, label='Hanane sur le toit', dur=120):
        m = garde_fx(); toit()
        H.visible = True; H.warp(HX, 0.0); H.face = 1; H.pose(pose)
        kit.gros_plan(D, H, taille=taille, label=label, duree=dur)
        rend_fx(m); stop_h()
        if niv: aura_h(niv, dur)

    def plan_cour():
        stop_h(); H.visible = False; cour()

    def insert(niv, dur=32, pose='recroquevillee'):
        """coupe d'une seconde sur Hanane qui charge ; le combat (simulation, bruits, musique) continue dessous"""
        if st['ins'] is not None and st['ins'].alive: return st['ins']

        def g():
            C.camera(False)
            plan_toit(niv, pose, taille=0.62, label='insert : Hanane charge', dur=dur)
            son('puissance/electricite/arc_continu_01', 0.5, dur=dur / 30.0, fi=0.1, fo=0.25)
            yield dur
            plan_cour()
            cam_on()
        st['ins'] = D.go(bloc('insert', g()), 'real')
        return st['ins']

    def fin_insert():
        while st['ins'] is not None and st['ins'].alive: yield 1

    def change(gen):
        """autour de C.change_lieu : les dégâts de chaque lieu sont gardés de côté et retrouvés au retour"""
        old = D.bg
        for v in gen:
            if D.bg is not old:
                st['lieux'][old.get('variant')] = old.get('r2dg', ())
                D.bg['r2dg'] = tuple(st['lieux'].get(D.bg.get('variant'), ())) + tuple(D.bg.get('r2dg', ()))
                old = D.bg
            yield v

    def jette_lieu(V, A, d, decor, lum, etat, x, bornes, fin='sol', vx=42.0, vol=7):
        """V est LANCÉ (pas frappé) dans un autre lieu : même logique que C.change_lieu, sans le coup"""
        C._libere(V); C._pose_touche(V)
        S.act(V, C._r_envol(V, d, vx=vx, vy=7.0, g=0.3, fin=fin))
        C.rig.meneur = V
        son('whoosh3', 0.8, at=V)
        yield vol
        old = D.bg; st['lieux'][old.get('variant')] = old.get('r2dg', ())
        decor2.pose(D, decor, lumiere=lum, etat=etat)
        D.bg['r2dg'] = tuple(st['lieux'].get(D.bg.get('variant'), ()))
        C.bornes = bornes
        V.x = x - d * 300.0; V.y = C.sol + 60.0; V.rot = 0.0
        A.x = V.x - d * 520.0; A.y = C.sol
        S.act(V, C._r_envol(V, d, vx=vx * 0.8, vy=2.5, fin=fin))
        C.rig.meneur = V; C.rig.resync(True)
        yield 2

    # ---------------------------------------------------------------------------------------- gestes propres à la scène
    def poing_au_sol():
        """Erzo bondit et abat ses deux poings : les pavés se soulèvent, Chronox perd ses appuis"""
        d = sgn(X.x - E.x) or 1
        yield from C.saut(E, x=X.x - d * 58, h=52, dur=14, atterrit=False)
        E.y = C.sol; E.air = False; E.face = d
        E.play('reception_lourde_poings_au_sol', fps=14, loop='once')
        x = E.x + d * 16
        C._crash(x, 1.3)
        C.effet('debris', x, 3, 1.3, n=24, taille=5.0, matiere='pierre', ouverture=80)
        D.fx('r_debris', 64, 'over', x=x + d * 14, y=2, n=7, force=8.5, dir=90, ouverture=46, taille=9, matiere='pierre', g=0.32)
        for k in (-2, -1, 1, 2): decor2.degat(D, x + k * 34, 'fissure', 30)
        son('puissance/debris/effondrement_beton_01', 0.8, at=x); son('combat/sol/debris_rocher_01', 0.9, at=x)

        def saute():
            yield from C.saut(X, x=X.x + d * 110, h=34, dur=16)
            yield 4
            C._pose(X, 'guard')
        go(saute(), 'Chronox décolle')
        yield 22

    def paves():
        """Erzo envoie les pavés soulevés sur Chronox : il pulvérise le premier, évite le second — Erzo arrive derrière"""
        for k in range(2):
            E.look(X); d = sgn(X.x - E.x) or 1
            E.play('coup_de_pied_avant' if k == 0 else 'grand_direct', fps=18, loop='once')
            yield 3
            x0, y0 = E.x + d * 20, 20.0
            dist = max(60.0, abs(X.x - x0) - 12)
            th = math.radians(12.0)
            v = min(30.0, math.sqrt(dist * 0.3 / math.sin(2 * th)))
            tvol = max(4, int(dist / (v * math.cos(th))))
            e = D.fx('r_debris', tvol + 26, 'over', x=x0, y=y0, n=2, force=v, dir=(12 if d > 0 else 168), ouverture=3, g=0.3, taille=9, matiere='pierre')
            son('whoosh3', 0.6, at=E); son('combat/sol/impact_pierre_01', 0.8, at=E)
            C.effet('poussiere', x0, 0, 0.5, sens=d)
            if k == 0:
                yield max(1, tvol - 3)
                C._libere(X); X.look(E); X.play('coup_de_poing', fps=24, loop='once')
                yield 3
                D.stop_fx(e, 0)
                hx, hy = X.x - d * 16, 22.0
                C.effet('choc', hx, hy, 0.9, 'white', 180.0 if d > 0 else 0.0)
                C.effet('debris', hx, hy, 1.0, n=18, taille=3.5, matiere='pierre', dir=(150 if d > 0 else 30), ouverture=100)
                C.effet('poussiere', hx, 6, 0.7, sens=-d)
                son('combat/sol/debris_rocher_01', 0.9, at=hx); son('coup3', 0.8, at=hx, coup=3)
                C.rig.coup(-d, 0.0, 0.5)
                yield 6
                C._pose(X, 'guard')
            else:
                yield max(1, tvol - 4)
                yield from C.teleport(X, x=X.x + d * 120)
        yield from C.ruee(E, X, 'uppercut_enflamme', pw=3, ralenti='moyen', reaction=dict(kind='recul', dist=80, dur=14, poussiere=True))

    def jet(A, V, dur):
        """jet de flammes de Luna : V encaisse en garde"""
        A.look(V); C._libere(A); C._pose(A, 'rayon')
        ox, oy = C._bouche(A); d = A.face
        ln = max(50.0, abs(V.x - ox) + 8)
        e = D.fx('r_feu', dur + 4, 'over', mode='jet', x=ox, y=oy, dir=(0 if d > 0 else 180), l=ln, largeur=26, intensite=1.1)
        son('rayon', 0.8, at=A, dur=dur / 30.0 + 0.3, fo=0.25); son('puissance/feu/souffle_flamme_01', 0.9, at=A)
        decor2.lumiere(D, (ox + V.x) / 2, oy, '#ff8a1c', 1.0, ln / 2 + 80, dur)
        C._libere(V); V.look(A); C._pose(V, 'guard')
        for i in range(int(dur)):
            V.jit = 0.8
            if i % 4 == 0: C.effet('etincelles', V.x - d * 8, 22, 0.5, 'fire', 180.0 if d > 0 else 0.0)
            yield 1
        D.stop_fx(e, 3)
        C._pose(A, 'guard')

    def colonne(xc, dur=150):
        for dx, hh, ll in ((0, 210, 30), (-16, 150, 22), (15, 170, 24)):
            e = D.fx('r_feu', dur, 'over', mode='foyer', x=xc + dx, y=0, l=ll, h=hh, intensite=[(0, 0.3), (5, 1.4), (dur - 40, 1.0), (dur, 0.2)])
            e['keep'] = True
        C.explosion(xc, 8, 0.8, 'fire')
        decor2.lumiere(D, xc, 60, '#ff8a1c', 1.3, 340, dur); decor2.degat(D, xc, 'brulure', 54)
        son('puissance/feu/tornade_feu_01', 1.0, at=xc, dur=5.0, fo=1.2); son('puissance/feu/souffle_flamme_01', 1.0, at=xc)
        son('puissance/feu/brasier_01', 0.6, at=xc, dur=5.0, fi=0.3, fo=1.2)
        C.rig.interet(xc, 60, 0.8)

    def fumee(x, n):                                 # épaisse poussière entretenue n images (traverse les coupes du dialogue final)
        def g():
            for k in range(0, n, 18):
                for j, dx in enumerate((-170, -75, 20, 115, 215)):
                    e = D.fx('r_poussiere', 64, 'over', x=x + dx, y=5 + ((k // 18 + j) % 3) * 9, n=14, taille=26, couleur='beton', montee=0.35, vitesse=1.0, alpha=0.95)
                    e['keep'] = True
                yield 18
        return go(g(), 'fumée')

    # ---------------------------------------------------------------------------------------- phrases de combat
    def a_rafale():
        yield from C.rafale(E, X, dur=34)
        yield from C.frappe(X, E, 'paume_choc', pw=3, reaction=dict(kind='recul', dist=70, dur=12, poussiere=True))

    def a_esquives():
        yield from C.esquive(X, E, 'grand_direct', sens='arriere')
        yield from C.esquive(X, E, 'direct_rapide_b', sens='arriere')
        yield from C.frappe(E, X, 'coup_de_pied_avant', pw=3, res='block')
        yield from C.frappe(X, E, 'coup_de_pied', pw=3)

    def a_proj():
        d = sgn(E.x - X.x) or -1
        yield from C.frappe(E, X, 'coup_de_pied_avant', pw=3, res='block')
        if BC[0] + 150 < E.x + d * 850 < BC[1] - 60:
            yield from C.projection(X, E, 'coup_de_pied', pw=4, vx=32, fin='pieds', ralenti=None)     # très loin : il dérape… et revient
            yield from C.attendre(E, maxi=120)
        else:
            yield from C.frappe(X, E, 'coup_de_pied_tournant', pw=3, reaction=dict(kind='recul', dist=110, dur=14, poussiere=True))
        yield from C.ruee(E, X, 'grand_direct_b', pw=3, res='block')

    def a_dos():
        yield from C.teleport(X, derriere=E)
        yield from C.frappe(X, E, 'griffe', pw=2)
        for mv in ('direct_rapide_b', 'grand_direct', 'uppercut_enflamme'):
            yield from C.frappe(E, X, mv, pw=2, res='block', vite=1.3, recup=1, pousse=6)
        yield from C.frappe(E, X, 'grand_direct_b', pw=3, reaction=dict(kind='recul', dist=36, dur=9, poussiere=True))

    def a_sol():
        yield from poing_au_sol()
        yield from C.ruee(E, X, 'grand_direct_b', pw=3, res='block')

    def l_boules():                                  # Luna le fait bouger, Erzo le cueille
        L.look(X); son('puissance/feu/boule_de_feu_01', 0.6, at=L)
        yield from C.boules(L, X, n=3, scheme='fire', esquives=(0, 2), vitesse=15.0, intervalle=12)
        yield from C.ruee(E, X, 'grand_direct', pw=3)

    def l_deux_cotes():                              # les deux en même temps, chacun d'un côté
        t = kit.maintenant(D, bloc('Luna', C.frappe(L, X, 'coup_de_pied_croissant_enflamme', pw=2, res='block', glisse=60.0)))
        yield from C.combo(E, X, coups=['direct_gauche', 'coup_de_pied_avant', 'uppercut_enflamme'], pw=2, pw_fin=3, fin='recul', blocs=(0, 1))
        yield from D.join(t)
        yield from C.frappe(X, E, 'double_paume', pw=3, reaction=dict(kind='recul', dist=60, dur=12, poussiere=True))

    def l_jet():                                     # il sort des flammes dans le dos de Luna : Erzo l'attend, uppercut, combo en l'air
        yield from jet(L, X, 28)
        yield from C.teleport(X, derriere=L)
        yield from C.lanceur(E, X, pw=3)
        yield from C.combo_aerien(E, X, n=3)
        yield from C.teleport(X, derriere=E)
        yield from C.smash(X, E, 'coup_de_pied', pw=4, ralenti=None)

    def l_balayage():                                # balayage de feu : il recule… dans le pied d'Erzo
        D.fx('r_feu', 34, 'over', mode='foyer', x=L.x, y=0, l=44, h=20, intensite=[(0, 0.3), (8, 1.2), (34, 0.2)])
        son('puissance/feu/souffle_flamme_01', 0.9, at=L)
        yield from C.esquive(X, L, 'balayage_de_feu_circulaire', sens='arriere', dist=70)
        yield from C.frappe(E, X, 'coup_de_pied_avant', pw=3)
        d = sgn(E.x - X.x) or 1
        if BC[0] + 150 < E.x + d * 700 < BC[1] - 60:
            yield from C.projection(X, E, 'coup_de_pied_tournant', pw=4, vx=24, fin='pieds', ralenti=None)
            yield from C.attendre(E, maxi=110)
        else:
            yield from C.frappe(X, E, 'coup_de_pied_tournant', pw=3, reaction=dict(kind='recul', dist=110, dur=14, poussiere=True))
        yield from C.ruee(E, X, 'grand_direct_b', pw=3, res='block')

    def l_clash():                                   # Chronox s'en prend à Luna : Erzo s'interpose
        yield from C.teleport(X, derriere=L)
        yield from C.frappe(X, L, 'coup_court', pw=2)
        yield from C.clash(E, X, 'grand_direct', 'coup_de_poing', pw=3, ralenti=None)
        yield from C.boules(L, X, n=2, scheme='fire', esquives=(1,), vitesse=15.0, intervalle=12)

    def l_sol():                                     # poing au sol, puis jet de flammes pendant qu'il retombe
        yield from poing_au_sol()
        yield from jet(L, X, 20)
        yield from C.ruee(E, X, 'coup_de_pied_avant', pw=3)

    def l_rafale():
        yield from C.rafale(E, X, dur=28)
        yield from C.frappe(L, X, 'balayage_et_pied_tournoyant_enflamme', pw=3, glisse=60.0)
        yield from C.frappe(X, L, 'coup_de_pied_haut', pw=3, reaction=dict(kind='recul', dist=50, dur=10, poussiere=True))

    # ---------------------------------------------------------------------------------------- les parties de la scène
    def intro():                                     # #0–#16 : sans musique, le vent
        kit.sfx(D, 'ambiance/vent/vent_parc_01', 0.5, dur=25.0, fi=0.8, fo=2.5)
        kit.sfx(D, 'ambiance/vent/vent_fort_arbres_01', 0.3, f=21 * 30, dur=25.0, fi=2.5, fo=4.0)
        kit.plan_large(D, -350, z=3.7, label='la cour : Chronox observe les bâtiments', duree=90)
        H.play('marche', loop='loop')
        yield from D.move(H, x=-490, dur=66, e='lin')
        H.pose('regard_en_coin')
        yield 10
        kit.plan_a_deux(D, H, E, label='Hanane rejoint Erzo')
        yield from F.L(1)
        E.face = -1; E.pose('serieux_3_4')
        yield from F.L(2)
        yield from F.L(3, cadre='gros', pose='main_levee_pres_du_visage')
        yield from F.L(4, cadre='gros', pose='parle_bouche_ouverte')
        kit.champ(D, H, E, label='champ : Hanane'); yield from F.L(5)
        kit.champ(D, E, H, label='contrechamp : Erzo'); yield from F.L(6, pose='colere_garde_face')
        kit.plan_a_deux(D, H, E, label='Hanane et Erzo'); yield from F.L(7)
        kit.plan_large(D, -310, z=4.4, label='Erzo regarde Chronox, puis Hanane', duree=60)      # #8
        E.face = 1; E.pose('neutre_garde_profil'); yield 30
        E.face = -1; E.pose('blase_yeux_mi_clos'); yield 14
        yield from F.L(9, cadre='gros', pose='blase_yeux_mi_clos')
        yield from F.L(10, cadre='gros', pose='idle')
        kit.plan_large(D, -460, z=4.2, label='Hanane s\'éclipse derrière les bâtiments', duree=40)   # #11
        H.face = -1; H.play('court', loop='loop')
        yield from D.move(H, x=-770, dur=26, e='in')
        plan_toit(0.25, 'recroquevillee', taille=0.7, label='sur le toit : Hanane commence à charger', dur=50)
        son('puissance/charge/charge_longue_01', 0.45, dur=1.7, fo=0.5); son('puissance/electricite/arc_continu_01', 0.4, dur=1.6, fi=0.2, fo=0.4)
        yield 48
        plan_cour()
        kit.plan_large(D, -285, z=4.3, label='Erzo s\'avance vers Chronox', duree=70)                # #12
        E.face = 1; E.play('marche', loop='loop')
        yield from D.move(E, x=-295, dur=40, e='lin')
        E.play('poings_entrechoques', fps=10, loop='once'); son('coup2', 0.5, at=E)
        yield 18
        X.face = -1
        yield from F.L(13, cadre='gros', pose='regarde_de_haut')
        yield from F.L(14, cadre='gros', pose='blase_yeux_mi_clos')
        kit.champ(D, X, E, label='champ : Chronox'); yield from F.L(15, pose='main_hanche')
        kit.champ(D, E, X, label='contrechamp : Erzo'); yield from F.L(16, pose='serieux_3_4', apres='arme_le_poing')

    def debut():                                     # #17–#18 : la musique part, le chronomètre apparaît, Erzo se charge
        st['F0'] = D.f - 14; D.marks['musique'] = st['F0']
        X.pose('bras_croises'); E.pose('arme_le_poing')
        kit.plan_a_deux(D, E, X, remplir=0.6, label='face à face', duree=110)
        yield from C.jusqua(T(M_CHRONO))
        st['chrono'] = D.ui('s18_chrono', None, val=60); D.mark('chrono')
        son('tech/bips/bip_montre_01', 0.9)
        yield 22
        cam_on()
        plus_tard(62, lambda: insert(0.5, 34))
        yield from C.charge(E, dur=78, niveau=0.9)
        yield from fin_insert()
        E.look(X); E.pose('arme_le_poing'); X.look(E); X.pose('bras_croises'); C.rig.serre = 1.1
        yield from C.jusqua(T(M_COUP) - 9)
        C.rig.serre = 1.0

    def phase_a():                                   # #19 : Erzo fonce, Chronox pare sans effort ; le sol éclate
        vif(); D.mark('depart')
        yield from C.ruee(E, X, 'grand_direct', pw=3, res='block', pousse=3)
        for mv in ('direct_gauche', 'direct_rapide_b', 'coup_de_pied_avant', 'grand_direct_b'):
            yield from C.frappe(E, X, mv, pw=2, res='block', vite=1.3, recup=1, pousse=5)
        yield from C.esquive(X, E, 'uppercut_enflamme', sens='dos')
        yield from C.contre(X, E, 'coup_court', pw=2)
        yield from poing_au_sol()
        yield from paves()
        fa = [a_rafale, a_esquives, a_proj, a_dos, a_sol]
        i = 0
        while D.f < T(M_48) - 85:
            yield from C.attendre(E, X, maxi=100)
            if i == 1: insert(0.9, 30)
            yield from fa[i % len(fa)](); i += 1
        yield from fin_insert()

    def mur():                                       # #20–#24 : 00:48, le bras attrapé, à travers le mur, le couloir, retour
        yield from C.attendre(E, X, maxi=100)
        yield from C.jusqua(T(M_48) - 12)
        yield from C.frappe(E, X, 'grand_direct_b', pw=3, res='block', pousse=0, recup=1)
        D.mark('c48')
        C._libere(X); C._libere(E); X.look(E); X.pose('tend_la_main', 3)
        son('garde_l', 0.9, at=X); C.rig.serre = 1.15
        for i in range(14):
            E.jit = 1.2
            yield 1
        C.rig.serre = 1.0
        d = sgn(E.x - X.x) or -1
        dj = -d                                       # il pivote et le jette par-dessus l'épaule, droit dans l'école
        X.face = dj; X.pose('halte_paume'); E.x = X.x + dj * 12; E.y = 12.0
        son('mur', 1.0, f=D.f + 7, coup=4)
        yield from jette_lieu(E, X, dj, 'ecole_int', 'int_soir', 'couloir', x=0.0, bornes=(-2400.0, 2400.0), fin='sol', vx=40.0)
        xs = E.x                                      # il crève le mur du couloir
        decor2.degat(D, xs - dj * 14, 'mur', 42, y=34)
        C.effet('debris', xs, 30, 1.2, n=24, taille=4.5, matiere='beton', dir=(0 if dj > 0 else 180), ouverture=90)
        C.effet('poussiere', xs, 0, 1.0, sens=dj); C.effet('poussiere', xs - dj * 20, 20, 0.9, sens=dj)
        son('puissance/debris/effondrement_beton_01', 0.9, at=xs); son('puissance/verre/verre_brise_01', 0.7, at=xs)
        D.mark('couloir')
        yield from C.attendre(E, maxi=170)
        yield from C.teleport(X, devant=E, ecart=64)
        yield from C.combo(E, X, coups=['direct_gauche', 'grand_direct', 'coup_de_pied_avant', 'uppercut_enflamme'], pw=2, pw_fin=3, fin='recul', blocs=(0, 1, 2))
        yield from C.frappe(X, E, 'coup_de_poing_2', pw=2)
        yield from C.frappe(X, E, 'griffe', pw=2, recup=2)
        dd = sgn(E.x - X.x) or 1
        xa = -600.0 if dd > 0 else 420.0              # point d'entrée dans la cour (devant l'école)
        son('mur', 1.0, f=D.f + 12, coup=4)
        yield from change(C.change_lieu(X, E, 'cour', lumiere='crepuscule', etat='siege', coup='coup_de_pied_tournant', pw=5, x=xa + dd * 300,
                                        fin='pieds', vx=44, bornes=BC))
        decor2.degat(D, max(-640.0, min(640.0, xa)), 'mur', 46, y=46)
        son('puissance/debris/impact_mur_pierre_01', 0.9, at=E); son('puissance/debris/retombee_pierres_01', 0.7, at=E)
        D.mark('retour')
        yield from C.attendre(E, maxi=150)            # il se rétablit en dérapant… et y retourne aussitôt
        yield from C.teleport(X, devant=E, ecart=170)
        yield from C.ruee(E, X, 'grand_direct', pw=3, res='block')
        for mv in ('direct_rapide_b', 'coup_de_pied_avant', 'grand_direct_b'):
            yield from C.frappe(E, X, mv, pw=2, res='block', vite=1.3, recup=1, pousse=5)
        yield from C.frappe(X, E, 'paume_choc', pw=3, reaction=dict(kind='recul', dist=95, dur=14, poussiere=True))
        yield from C.attendre(E, maxi=40)
        calme()
        yield from C.epuise(E, X, dur=8, pose=False)
        C.camera(False); mus(-5)
        E.face = -1
        yield from F.L(22, cadre='gros', pose='regarde_en_haut_fixe', pos='cri')
        plan_toit(0.7, 'crie_bras_tendu', taille=0.75, label='Hanane, au loin sur le toit', dur=80)
        son('puissance/electricite/arc_continu_01', 0.4, dur=2.2, fi=0.2, fo=0.4)
        yield from F.L(23, pos='cri', vol=0.75)
        plan_cour()
        yield from F.L(24, cadre='gros', pose='colere_garde_face', pos='cri')
        mus(0)

    def phase_b():                                   # #25–#26 : dans le dos, d'un bout à l'autre de la cour ; il se relève encore
        cam_on(); C.reprise(); vif()
        E.face = -1
        yield from C.teleport(X, x=E.x + 28)
        fin_x = max(-1750.0, E.x - 2000.0)
        yield from change(C.change_lieu(X, E, None, coup='coup_de_pied', pw=5, ralenti='moyen', x=fin_x + 1457.0 - 300.0, fin='sol', vx=50, bornes=BC))
        D.mark('traverse')
        yield from C.attendre(E, maxi=220)
        while D.f < T(M_36) - 250:
            yield from C.teleport(X, x=E.x - 130)
            yield from C.ruee(E, X, 'direct_gauche', pw=2, res='block')
            yield from C.rafale(E, X, dur=26)
            yield from C.frappe(X, E, 'griffe', pw=3)
            yield from C.attendre(E, maxi=60)
        if X.x > E.x: yield from C.teleport(X, x=E.x - 120)
        yield from C.frappe(E, X, 'grand_direct', pw=3, res='block')
        yield from C.frappe(X, E, 'coup_de_pied_tournant', pw=4, reaction=dict(kind='envol', vx=9.0, vy=5.5, fin='sol', releve=False))
        yield from C.attendre(E, maxi=200)            # Erzo tombe au sol ; Chronox vient l'achever
        calme()
        dx = sgn(X.x - E.x) or -1
        n = max(24, min(110, T(M_36) - 28 - D.f))
        x1 = E.x + dx * 96
        X.look(E); X.play('marche_lente' if abs(X.x - x1) / n < 1.8 else 'marche', loop='loop')
        yield from D.move(X, x=x1, dur=n, e='lin')
        X.pose('tir_paume', 3)
        bx, by = C._bouche(X)
        eb = D.fx('r_boule', 70, 'over', x=bx, y=by, r=[(0, 2), (26, 10)], couleur='sombre', sombre=True, aspire=16, eclairs=2)
        son('charge', 0.7, at=X, dur=1.2, fo=0.3)
        yield from C.jusqua(T(M_36))
        D.stop_fx(eb, 2)

    def luna():                                      # #27–#31 : colonne de flammes, Luna, à deux contre lui
        D.mark('c36')
        d1 = sgn(X.x - E.x) or 1
        xc = E.x + d1 * 88                            # Luna s'arrête hors du gros plan d'Erzo (sous-titre lisible)
        colonne(xc)
        kit.maintenant(D, bloc('recul', C.recule(X, 70, 10)))
        L.visible = True; L.warp(xc, 0.0); L.face = -d1; L.alpha = 0.0
        L.play('marche', loop='loop')
        for i in range(1, 15):                        # elle sort des flammes, côté Erzo
            L.alpha = i / 14.0; L.x = xc - d1 * 2.4 * i
            yield 1
        L.alpha = 1.0; L.pose('neutre_bras_croises')
        C.sujets(E, X, L)
        yield from C.epuise(dur=10, pose=False)
        C.camera(False); mus(-5)
        yield from F.L(28, cadre='gros', pose='parle_bras_croises')
        E.look(L); E.pose('assis_epuise'); gros(E, taille=1.0, label='Erzo, par terre')
        yield from F.L(29, pose='assis_epuise', apres='assis_epuise')
        yield from F.L(30, cadre='gros', pose='blasee_yeux_mi_clos')
        mus(0)
        L.look(X); L.pose('en_garde')
        cam_on(); C.reprise()
        yield from C.releve(E)
        vif(); C.sujets(E, X, L, meneur=X)
        fl = [l_boules, l_deux_cotes, l_jet, l_balayage, l_clash, l_sol, l_rafale]
        i = 0
        while D.f < T(M_33) - 70:
            yield from C.attendre(E, X, L, maxi=110)
            if not st['c20'] and D.f >= T(M_20) - 30: D.mark('c20'); st['c20'] = True
            if i == 2: insert(1.3, 30)
            yield from fl[i % len(fl)](); i += 1
        yield from fin_insert()

    def saisie():                                    # #32–#35 : il traverse les flammes, saisit Luna ; Erzo percute son bras ; balayés
        yield from C.attendre(E, X, L, maxi=120)
        if not st['c20']: D.mark('c20'); st['c20'] = True
        calme()
        xm = min(L.x, E.x)
        yield from C.teleport(X, x=max(BC[0] + 60, xm - 185))
        X.look(L); L.look(X)
        if E.x < L.x + 60: yield from C.saut(E, x=L.x + 120, h=44, dur=14)      # Erzo retombe derrière Luna, à bout de souffle
        C._libere(E); E.look(X); C._pose(E, 'essouffle')
        C._libere(L); C._pose(L, 'rayon')
        ox, oy = C._bouche(L)
        X.face = 1; X.pose('tend_la_main', 3); portee = C._bouche(X)[0] - X.x      # où s'arrêter pour que sa main arrive au poignet
        xg = ox + 5 - portee
        n = max(40, min(170, T(M_PIC) - 60 - D.f))
        ej = D.fx('r_feu', n + 30, 'over', mode='jet', x=ox, y=oy, dir=180, l=abs(X.x - ox) + 6, largeur=28, intensite=1.15)
        son('rayon', 0.85, at=L, dur=n / 30.0 + 0.2, fo=0.3); son('puissance/feu/souffle_flamme_01', 0.9, at=L)
        ea = C.aura(X, 'purple', n + 60, 0.8)
        X.play('marche_lente', loop='loop')
        x0 = X.x
        for i in range(1, n + 1):
            X.x = x0 + (xg - x0) * i / n
            D.fx_set(ej, l=max(14.0, abs(X.x - ox) + 6))
            if i % 5 == 0:
                C.effet('etincelles', X.x + 9, 24, 0.5, 'fire', 0.0)
                decor2.lumiere(D, (ox + X.x) / 2, oy, '#ff8a1c', 0.9, 170, 6)
            if i == n - 26: E.play('releve_erzo', fps=10, loop='once')
            yield 1
        D.stop_fx(ej, 2)
        X.pose('tend_la_main', 3); L.jit = 1.5; son('garde_l', 0.9, at=X)          # le poignet de Luna est pris
        for i in range(14):
            L.jit = 1.0
            yield 1
        # Erzo percute son bras
        m = S.move_def(E, 'grand_direct'); reach = C._portee(E, m)[0]
        E.face = -1; E.d = -2.0; E.play('sprint', fps=26, loop='loop'); son('dash', 0.6, at=E)
        yield from D.move(E, x=ox + reach + 2, dur=7, e='in')
        E.play('grand_direct', fps=20, loop='once')
        yield 2
        hx, hy = ox + 2, oy
        C.effet('choc', hx, hy, 1.0, 'fire', 180.0); C.effet('onde', hx, hy, 1.0, 'fire', 180.0)
        son('coup4', 1.0, at=hx, coup=4); C.rig.coup(-1.0, 0.1, 0.9); kit.impact(D, E, X, 4, 'Erzo percute le bras de Chronox')
        C.stop(ea, 4)
        X.pose('touche'); S.act(X, C._r_recul(X, -1, 34, 8, poussiere=True))
        S.act(L, C._r_recul(L, 1, 22, 8))
        yield 10
        E.d = 0.0
        yield from C.jusqua(T(M_PIC) - 5)
        C._libere(X); X.face = 1; X.play('double_paume', fps=18, loop='once'); son('whoosh3', 0.7, at=X)
        yield 3
        C.ralenti('fort!', at=1.0)
        yield 1
        D.mark('c09')
        hx = X.x + 22
        C.effet('choc', hx, 22, 1.3, 'purple', 0.0); C.effet('onde', hx, 22, 1.3, 'purple', 0.0); C.effet('onde', hx, 0, 1.2, sol=True)
        C.explosion(hx + 10, 20, 0.7, 'purple')
        son('coup4', 1.0, at=hx, coup=4); son('onde', 0.9, at=hx)
        C.rig.coup(1.0, 0.1, 1.0); kit.impact(D, X, E, 5, 'Chronox balaie Erzo et Luna')
        for V, vx, vy in ((E, 34.0, 6.0), (L, 30.0, 7.5)):
            C._libere(V); C._pose_touche(V, X); V.flash(1, 0.8)
            S.act(V, C._r_envol(V, 1, vx=vx, vy=vy, fin='sol'))
        C.rig.meneur = E
        yield 6
        C._pose(X, 'guard')

    def fin_combat():                                # #36–#40 : il marche vers eux, comprend, vise le toit
        yield from C.attendre(E, L, maxi=240)
        calme()
        xa = min(E.x, L.x)
        yield from C.teleport(X, x=xa - 250)
        X.face = 1; X.play('marche_lente', loop='loop')
        E.look(X); L.look(X); E.pose('serieux_3_4'); L.pose('en_garde')
        yield from D.move(X, x=xa - 140, dur=66, e='lin')
        X.pose('neutre')
        yield from C.epuise(dur=6, pose=False)
        C.camera(False); mus(-5)
        yield from F.L(37, cadre='gros', pose='neutre')
        X.face = -1; kit.gros_plan(D, X, label='il tourne la tête vers le toit', duree=20)         # #38
        yield 16
        plan_toit(1.8, 'recroquevillee', taille=0.5, label='Hanane : l\'aura a grossi', dur=44)
        son('puissance/electricite/arc_continu_01', 0.6, dur=1.5, fi=0.1, fo=0.3)
        yield 42
        plan_cour()
        yield from F.L(39, cadre='gros', pose='main_hanche')
        mus(0)
        cam_on(); C.reprise(); vif()
        X.face = -1; X.pose('tir_paume', 3)             # il lève la main vers le toit : Erzo et Luna se jettent sur lui
        bx, by = C._bouche(X)
        eb = D.fx('r_boule', 60, 'over', x=bx, y=by + 4, r=[(0, 2), (24, 11)], couleur='sombre', sombre=True, aspire=16, eclairs=2)
        son('charge', 0.7, at=X, dur=1.0, fo=0.3)
        yield 14
        yield from C.ruee(E, X, 'grand_direct', pw=3, reaction=dict(kind='recul', dist=24, dur=8))
        D.stop_fx(eb, 2)
        t = kit.maintenant(D, bloc('Luna', C.frappe(L, X, 'coup_de_pied_croissant_enflamme', pw=2, res='block', glisse=60.0)))
        yield from C.combo(E, X, coups=['direct_rapide_b', 'coup_de_pied_avant', 'grand_direct_b'], pw=2, pw_fin=2, fin='recul', blocs=(0, 1))
        yield from D.join(t)
        yield from C.frappe(X, L, 'coup_de_pied', pw=3, reaction=dict(kind='recul', dist=70, dur=12, poussiere=True))
        d40 = F.duree(40)
        while D.f < T(M_00) - d40 - 75:
            yield from C.rafale(E, X, dur=22)
        yield from C.frappe(X, E, 'paume_choc', pw=3, reaction=dict(kind='recul', dist=90, dur=14, poussiere=True))
        yield from C.attendre(E, L, maxi=40)
        calme()
        yield from C.jusqua(T(M_00) - d40 - 3)
        C.camera(False); mus(-4)
        E.face = -1
        yield from F.L(40, cadre='gros', pose='regarde_en_haut_fixe', pos='cri')

    def rayon():                                     # #41–#44 : 00:00, « DÉGAGEZ ! », le rayon géant
        yield from C.jusqua(T(M_00))
        D.mark('c00'); son('tech/bips/bip_montre_02', 0.9)
        if st['chrono'] is not None: st['chrono']['dur'] = D.f - st['chrono']['t0'] + 75
        mus(0, 2)
        C.fin(); calme()
        plan_toit(2.0, 'cri_de_puissance', taille=0.55, label='Hanane : 00:00', dur=70)
        son('puissance/foudre/tonnerre_court_01', 0.9); son('puissance/electricite/arc_continu_01', 0.7, dur=5.0, fi=0.1, fo=0.4)
        son('puissance/charge/charge_longue_01', 0.8, dur=5.2, fo=0.3)
        yield from F.L(42, pos='cri', vol=1.0, pause=2)
        # #43 : elle surgit au-dessus de l'école, toute l'énergie dans ses mains
        stop_h()
        kit.plan_large(D, HX + 30, z=4.6, pieds=0.86, label='Hanane surgit au-dessus de l\'école', duree=100, pousse=0.93)
        aura_h(3.2, 260)
        H.pose('saut_ressort'); son('whoosh3', 0.8, at=H)
        eo = D.fx('r_boule', 200, 'over', x=H.x + 15, y=H.y + 24, r=[(0, 3), (60, 22), (200, 26)], couleur='vert', aspire=26, eclairs=4); eo['keep'] = True
        D.cam.shake(5.0, 60)
        for i in range(1, 15):
            H.y = 82.0 * (1 - (1 - i / 14.0) ** 2)
            D.fx_set(eo, x=H.x + 15, y=H.y + 24)
            yield 1
        H.pose('bras_ecartes_paumes_ouvertes')
        n1 = max(4, T(M_TIR) - 48 - D.f)
        for i in range(n1):
            if i % 9 == 0:
                e = D.fx('r_eclair', 8, 'over', x=H.x + 15, y=H.y + 24, x2=H.x + (-150 + 37 * (i % 8)), y2=2.0, couleur='vert'); e['keep'] = True
                son('eclair', 0.6, at=H)
            yield 1
        # dans la cour : Erzo et Luna dégagent, Chronox lève les yeux
        m = garde_fx(); cour()
        X.face = -1; X.pose('regarde_de_haut'); E.face = 1; L.face = 1
        kit.plan_large(D, X.x + 150, z=3.5, label='Erzo et Luna dégagent', duree=26)
        rend_fx(m)
        E.play('sprint', fps=24, loop='loop'); L.play('sprint', fps=24, loop='loop'); son('dash', 0.6, at=E)
        t1 = go(D.move(E, x=min(BC[1] + 150, E.x + 250), dur=22, e='lin')); t2 = go(D.move(L, x=min(BC[1] + 190, L.x + 250), dur=22, e='lin'))
        yield 23
        E.face = -1; L.face = -1; C._pose(E, 'guard'); L.pose('en_garde')
        m = garde_fx(); toit()
        kit.plan_large(D, HX + 50, z=4.0, pieds=0.88, label='elle relâche tout', duree=40, pousse=1.06)
        rend_fx(m)
        yield from C.jusqua(T(M_TIR))
        # #44 : le rayon
        D.mark('tir')
        H.pose('pointe_du_doigt'); D.stop_fx(eo, 2)
        bx, by = H.x + 16, H.y + 20
        ef = D.fx('r_faisceau', 60, 'over', x0=bx, y0=by, x1=bx + 560, y1=by - 330, largeur=[(0, 14), (6, 36)], couleur='vert', pousse=4, eclairs=5); ef['keep'] = True
        D.flash(6, alpha=0.85); D.cam.shake(12.0, 22)
        son('rayon_arc', 0.9, dur=4.0, fo=0.3); son('rayon_arc', 0.8, dur=4.0, fo=0.3); son('puissance/foudre/tonnerre_proche_01', 1.0, dur=5.0, fo=1.0)
        son('souffle', 0.9); son('grondement', 0.8, dur=4.0, fo=0.4)
        yield 20
        m = garde_fx(); cour(); stop_h(); H.visible = False
        X.pose('bloque', 0)
        kit.plan_large(D, X.x + 30, z=3.3, label='le rayon engloutit Chronox', duree=120, pousse=1.0)
        rend_fx(m); D.stop_fx(ef, 0)
        nb = max(30, T(M_BOUM) - D.f)
        xr = X.x
        D.fx('r_faisceau', nb + 4, 'over', x0=xr - 620, y0=440, x1=xr + 8, y1=14, largeur=[(0, 30), (10, 50), (nb, 58)], couleur='vert', pousse=5, fin=5, eclairs=6)
        D.cam.shake(9.0, nb)
        for i in range(nb):
            if i == 12:                               # l'attaque traverse la cour au ras du sol
                D.fx('r_faisceau', nb - 8, 'over', x0=xr + 10, y0=16, x1=[(0, xr + 60), (16, xr + 900)], y1=16, largeur=[(0, 18), (12, 34)], couleur='vert', pousse=3, fin=5)
            if i % 4 == 0:
                C.effet('poussiere', xr - 30 + (i % 3) * 40, 0, 1.0, sens=1); C.effet('etincelles', xr, 20, 0.9, 'green', 0.0, spread=300)
                decor2.lumiere(D, xr, 30, '#3cd040', 1.3, 420, 6)
            if i % 10 == 3:
                C.effet('debris', xr + 30, 2, 1.0, n=12, taille=4.0, matiere='pierre'); decor2.choc(D, xr, 0, 0.7)
            yield 1
        D.mark('boum'); mus(-90, 1)                    # explosion : la musique est coupée net
        D.flash(12, alpha=1.0); D.cam.shake(16.0, 26)
        D.fx('r_explosion', 34, 'over', x=xr, y=24, r=150, force=1.3, couleur='vert')
        D.fx('r_explosion', 60, 'over', x=xr + 70, y=10, r=120, force=1.2)
        son('puissance/explosions/explosion_enorme_03', 1.0, at=xr); son('puissance/explosions/explosion_enorme_01', 0.9, at=xr)
        son('puissance/debris/effondrement_beton_01', 0.8, at=xr)
        decor2.degat(D, xr, 'cratere', 90); decor2.degat(D, xr + 260, 'brulure', 200); decor2.choc(D, xr, 0, 1.0)
        X.alpha = 0.0
        fumee(xr, 216)

    def final():                                     # #45–#54 : silence, « c'est pas fini », Chronox intact
        xr = X.x
        kit.sfx(D, 'ambiance/vent/vent_fort_arbres_01', 0.5, dur=24.0, fi=1.5, fo=1.0)
        yield 26
        kit.plan_large(D, xr + 60, z=3.4, label='silence : la poussière', duree=90, pousse=1.04)
        yield 70
        E.face = -1; C._pose(E, 'guard'); gros(E, label='Erzo')
        yield from F.L(46, pose='blase_yeux_mi_clos')
        H.y = 0.0
        plan_toit(0.2, 'idle', taille=0.9, label='Hanane reste sur ses gardes', dur=90)                # #47
        yield from F.L(48, pose='main_levee_pres_du_visage')
        plan_cour()
        X.face = 1; X.pose('neutre')
        kit.plan_large(D, xr + 30, z=3.6, label='la fumée se dissipe : Chronox, intact', duree=100, pousse=1.07)   # #49
        for i in range(44):
            X.alpha = min(1.0, i / 34.0)
            yield 1
        X.alpha = 1.0
        yield 28
        yield from F.L(50, cadre='gros', pose='haussement_epaules')
        gros(E, label='Erzo'); yield from F.L(51, pose='blase_yeux_mi_clos')
        plan_toit(0.0, 'regard_en_coin', taille=0.9, label='Hanane', dur=90)
        yield from F.L(52, pose='regard_en_coin')
        plan_cour()
        yield from F.L(53, cadre='gros', pose='ricane_main_visage')
        # #54 : il apparaît soudainement devant Hanane — coupe sèche
        C.effet('teleport', X.x, X.y + X.mid, 0.6, 'purple', 0.0, pieds=X.y, h=X.sh.stand_h, sens=1); son('tp_out', 0.8, at=X)
        X.visible = False
        yield 5
        toit(); H.visible = True; H.warp(HX, 0.0); H.face = 1; H.pose('idle')
        kit.plan_large(D, HX + 22, z=6.0, pieds=0.84, label='Chronox devant Hanane', duree=40, pousse=1.05)
        yield 12
        X.warp(HX + 42, 0.0); X.face = -1; X.pose('regarde_de_haut'); X.visible = True
        C.effet('teleport', X.x, X.mid, 0.6, 'purple', 0.0, pieds=0.0, h=X.sh.stand_h, sens=-1); son('tp_in', 0.9, at=X)
        H.pose('leve_la_tete'); D.cam.shake(5.0, 6)
        yield 16

    def main():
        for nom, g in (('intro', intro), ('début', debut), ('phase A', phase_a), ('mur', mur), ('phase B', phase_b), ('Luna', luna),
                       ('saisie', saisie), ('fin du combat', fin_combat), ('rayon', rayon), ('final', final)):
            yield from bloc(nom, g())
        D.mark('fin'); F.fin()
        yield D.N

    D.run(main())
    if final:
        regle_chrono(D, st['ts'])
        F0 = st['F0']
        kit.musique(D, musique_decalee(F0, D.N), debut_s=0.0, db=-3.0, fondu_in=0.0, fondu_out=0.0, cles=st['mus'] + [(D.N + 1, st['mus'][-1][1])],
                    credit="musique fournie par l'utilisateur : one_minute_erzo.mp3 (lancée à l'image %d, coupée sur l'explosion)" % F0)
        print('  [s18] musique à l\'image %d (%.1f s) ; temps musique : ' % (F0, F0 / 30.0)
              + ' '.join('%s=%.1f' % (k, (D.marks[k] - F0) / 30.0) for k in ('chrono', 'depart', 'c48', 'couloir', 'retour', 'traverse', 'c36', 'c20',
                                                                             'c09', 'c00', 'tir', 'boum', 'fin') if k in D.marks))
    return D


def build_juste():
    """deux passes : la première mesure la durée réelle, la seconde construit à cette durée (chronomètre et musique calés)"""
    D = build(232.0)
    fin = D.marks.get('fin')
    if fin is None: return D
    return build((fin + 1) / 30.0, final=True)


if __name__ == '__main__':
    film2.run(build_juste, NOM, workers=2, fondu=(8, 0))
