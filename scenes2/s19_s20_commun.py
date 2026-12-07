"""Briques communes aux scènes s19 et s20 (au-dessus de engine/combat2.py, sans y toucher) :
kits des combattants (Ink, Ashura, Chronox, Metallix), télékinésie d'Ink (tenir, lancer, plaquer, voler, blocs de terrain),
projectiles guidés (Chaos Spears d'Ashura, débris, vagues psychiques, sphères noires)."""
import math
from engine import kit
from engine.director import ease
from engine.moves import sgn

CYAN = '#40e8ff'


# ------------------------------------------------------------------------------------------------ kits
def kit_ink(C, I):
    S = C.S
    S.define_move(I, 'poing_psy', anim=['r4_6', 'r4_7', 'r4_8'], contact=1, fps=14)      # se ramasse et lance le poing en criant
    S.define_move(I, 'paume_psy', anim=['r4_0', 'r6_8', 'r6_9'], contact=1, fps=14)       # garde puis poussée de la paume
    C.regle(I, coups_sol=['paume_psy', 'poing_psy', 'poussee_psychique'], coups_air=['poing_psy', 'paume_psy'], lanceur='paume_psy',
            smash='poing_psy', garde='pret_au_combat', touche='pret_au_combat', projete='projete_en_arriere', a_terre='genou_a_terre',
            se_releve=False, course='court_aura_legere', saut='saute', chute='tombe', atterrit=False, boule=False,
            derape='pret_au_combat', charge=('accroupi_charge_aura', 3), rayon='main_tendue_aura', essouffle='genou_a_terre',
            vol=('vol_horizontal', 4), scheme='cyan', vole=True, vitesse=20.0)
    return I


def kit_ashura(C, A):
    A.sh.add_anim('releve_court', ['r41_0', 'r41_1', 'r41_7', 'r41_8'], fps=12)             # sans les images jambes en l'air
    C.regle(A, coups_sol=['coup_tranchant', 'coup_de_pied_haut', 'chaos_upper', 'coup_de_pied_retourne'],
            coups_air=['vrille_coup_de_pied_aerien', 'plongeon_eagle'], lanceur='chaos_upper', smash='plongeon_eagle',
            garde=('garde', 0), touche=('touche', 0), projete=('projete_en_arriere', 1), a_terre=('rebond_au_sol', 5),
            se_releve='releve_court', course='court', saut=('saute', 1), chute='tombe', atterrit='atterrit', boule=False,
            derape=('freine', 2), charge=('charge_poings_serres', 0), rayon=('chaos_magic_sol', 5),
            essouffle='garde_basse_apres_releve', vol='fonce_en_vol', scheme='gold', vole=True, vitesse=22.0)
    return A


def kit_chronox(C, X):
    C.regle(X, coups_sol=['coup_de_poing', 'griffe', 'coup_de_pied', 'paume_choc', 'coup_de_pied_lame', 'coup_de_poing_2', 'griffe_sombre',
                          'coup_de_pied_tournant', 'double_paume'],
            coups_air=['griffe', 'coup_de_pied_lame', 'coup_de_poing', 'paume_choc'], lanceur='coup_de_pied_haut', smash='coup_de_pied_aerien',
            garde=('bloque', 1), touche=('touche', 0), projete=('touche_lourd', 1), a_terre=('atterrit_lourd_se_releve', 0),
            se_releve='atterrit_lourd_se_releve', course='dash', saut='saute', chute='tombe', atterrit='atterrit', boule=False,
            derape=('idle_combat', 0), charge=('charge_tension', 0), rayon=('tir_paume', 3), essouffle=('accroupi_respire', 0),
            vol='vol_plane', scheme='purple', vole=True, vitesse=21.0)
    return X


def kit_metallix(C, M):
    C.regle(M, coups_sol=['coup_de_poing', 'coup_de_pied', 'coup_de_poing_ruee', 'coup_de_pied_haut', 'coup_de_poing_fort'],
            coups_air=['coup_de_pied_vole', 'coup_de_pied_retourne', 'uppercut_saute'], lanceur='uppercut', smash='coup_de_pied_plongeant',
            garde='garde', touche='touche', projete='projete', a_terre='ko_assis', se_releve='se_releve', course='court', saut='decolle',
            chute='tombe', atterrit='atterrit', derape=('atterrit', 0), charge='charge', rayon='tir_canon_bras', essouffle='a_genoux',
            vol='vol_avant')
    return M


# ------------------------------------------------------------------------------------------------ outils
def bez(p0, p1, p2, u):
    a = 1.0 - u
    return a * a * p0[0] + 2 * a * u * p1[0] + u * u * p2[0], a * a * p0[1] + 2 * a * u * p1[1] + u * u * p2[1]


def garde_fx(*es):
    """ces effets traversent les coupes des répliques (kit.gros_plan arrête les autres)"""
    for e in es:
        for q in (e if isinstance(e, list) else [e]):
            if q is not None: q['keep'] = True
    return es[0] if len(es) == 1 else es


def halo(C, V, dur=40, couleur=CYAN):
    """contour lumineux sur ce que la télékinésie tient -> fonction qui l'éteint (sinon il s'éteint après `dur` pas)"""
    old = V.rim; etat = [True]
    C.S.rim(V, couleur, amt=0.95, light=None, width=1, halo=0.9)

    def fin():
        if etat[0]:
            etat[0] = False; V.rim = old

    def g():
        yield int(dur)
        fin()
    C.D.go(g(), 'fx')
    return fin


# ------------------------------------------------------------------------------------------------ projectiles guidés
def tir(C, A, V, genre='lance', depart=None, ctrl=None, dur=9, pw=2, res='hit', reaction=None, cible=None, taille=None, attente=0):
    """projectile sur une courbe (départ -> point de contrôle -> cible, suivie si elle bouge).
    genre : 'lance' (Chaos Spear dorée) | 'bloc' (débris porté par la télékinésie) | 'vague' (onde psychique cyan) |
    'sphere' (sphère noire de Chronox). res : 'hit' | 'block' | 'rate'. attente : pas d'attente avant le départ (salves)."""
    D = C.D
    if attente: yield int(attente)
    x0, y0 = depart if depart is not None else C._bouche(A)
    but = (lambda: (V.x, V.y + V.mid)) if cible is None else (lambda: cible)
    if genre == 'lance':
        e = D.fx('r_trainee', 900, 'over', x=x0, y=y0, x2=x0 + 0.5, y2=y0, l=taille or 7.0, couleur='or', alpha=1.0, fadeout=1.0)
        C.son('eclair', 0.45, at=x0); C.son('whoosh1', 0.5, at=x0); sc = 'gold'
    elif genre == 'bloc':
        e = D.fx('r_debris', 900, 'over', x=x0, y=y0, n=3, force=0.0, g=0.0, matiere=C.matiere, taille=taille or 5.0)
        C.son('whoosh2', 0.5, at=x0); sc = 'white'
    elif genre == 'sphere':
        e = D.fx('r_boule', 900, 'over', x=x0, y=y0, r=taille or 7.0, couleur='violet', sombre=True, eclairs=2, sol=C.sol)
        C.son('whoosh2', 0.5, at=x0); sc = 'purple'
    else:
        e = D.fx('r_boule', 900, 'over', x=x0, y=y0, r=taille or 6.0, couleur='cyan', eclairs=1, sol=C.sol)
        C.son('whoosh2', 0.5, at=x0); sc = 'cyan'
    c = None
    for i in range(1, int(dur) + 1):
        u = i / float(dur); tx, ty = but()
        c = ctrl if ctrl is not None else ((x0 + tx) / 2, (y0 + ty) / 2)
        x, y = bez((x0, y0), c, (tx, ty), u)
        if genre == 'lance':
            qx, qy = bez((x0, y0), c, (tx, ty), max(0.0, u - 0.25))
            D.fx_set(e, x=qx, y=qy, x2=x, y2=y)
        else:
            D.fx_set(e, x=x, y=y)
        yield 1
    C.stop([e], 0)
    tx, ty = but()
    d = sgn(tx - c[0]) or 1
    ang = 0.0 if d > 0 else 180.0
    if V is None or res == 'rate':
        C.effet('choc', tx, ty, 0.6, sc, ang)
        if ty < C.sol + 12: C.effet('poussiere', tx, C.sol, 0.6, sens=0); C.effet('debris', tx, C.sol + 2, 0.5)
        C.son('explosion1', 0.6, at=tx)
        return
    C._libere(V)
    if res == 'block':
        C._pose(V, 'guard')
        C.effet('etincelles', tx, ty, 0.5 + 0.1 * pw, sc, 180.0 - ang); C.effet('choc', tx, ty, 0.4, sc, ang)
        C.son('garde', 0.8, at=tx); V.jit = 1.2
        C.S.act(V, C._r_recul(V, d, 5 + 4 * pw, 6, poussiere=pw >= 3))
    else:
        C._pose_touche(V)
        C._impact(A, V, tx, ty, pw, sc, d)
        if genre == 'bloc': C.effet('debris', tx, ty, 0.6); C.son('debris', 0.5, at=tx)
        elif genre != 'lance': C.effet('explosion', tx, ty, 0.3, sc, 0.0, r=14.0, debris=0); C.son('explosion1', 0.7, at=tx)
        else: C.effet('etincelles', tx, ty, 0.7, 'gold', 180.0 - ang)
        C._reagit(V, d, pw, reaction)


# ------------------------------------------------------------------------------------------------ télékinésie d'Ink
def tk_onde(C, I, V, force=0.8):
    """rend la force visible : filet cyan de la paume d'Ink à la cible, anneau et arcs sur la cible"""
    D = C.D
    ox, oy = C._bouche(I); hx, hy = V.x, V.y + V.mid
    D.fx('r_trainee', 7, 'over', x=ox, y=oy, x2=hx, y2=hy, l=5.0, couleur='cyan', alpha=0.55)
    C.effet('onde', hx, hy, force, 'cyan', 0.0)
    D.fx('r_eclair', 8, 'over', x=hx, y=hy, r=16, n=3, couleur='cyan')


def tk_tient(C, I, V, dur=24, leve=0.0, geste='main_tendue_aura', tremble=0.7, pose='hurt', chute=True):
    """Ink IMMOBILISE V à distance (halo cyan) et le soulève de `leve`. Rend la main tout de suite : la prise dure `dur` pas
    ou jusqu'au prochain coup reçu. -> fonction qui éteint le halo."""
    C._libere(I); I.look(V)
    if geste: I.pose(geste)
    C._libere(V)
    if pose: C._pose(V, pose)
    fin = halo(C, V, dur)
    tk_onde(C, I, V, 0.6); C.son('puissance/teleportation/magie_resonance_01', 0.55, at=V)
    y0 = V.y

    def g():
        for i in range(int(dur)):
            V.y = y0 + leve * ease(min(1.0, (i + 1) / 10.0), 'out'); V.jit = tremble
            if i % 9 == 4: C.D.fx('r_eclair', 6, 'over', x=V.x, y=V.y + V.mid, r=15, n=2, couleur='cyan')
            yield 1
        fin()
        if chute and V.y > C.sol + 1: yield from C._r_chute(V, 0)
        elif V.y <= C.sol + 1: C._pose(V, 'guard')
    C.S.act(V, g())
    return fin


def tk_lance(C, I, V, vx=34.0, vy=5.0, fin='sol', mur=None, pw=4, geste='poussee_psychique', ralenti=None, sens=None, **kw):
    """Ink PROJETTE V à distance (sans le toucher) : onde cyan, V s'envole loin"""
    d = sens or sgn(V.x - I.x) or I.face
    C._libere(I); I.look(V)
    if geste: I.play(geste, loop='once')
    if ralenti: C.ralenti(ralenti, at=2)
    yield 2
    tk_onde(C, I, V, 1.0)
    C._libere(V); C._pose_touche(V)
    C._impact(I, V, V.x, V.y + V.mid, pw, 'cyan', d)
    C.son('whoosh3', 0.7, at=V)
    C._reagit(V, d, pw, dict(kind='envol', vx=vx, vy=vy, fin=fin, mur=mur, **kw))
    C.rig.meneur = V
    yield 5


def tk_plaque(C, I, V, n=3, h=56.0, dx=34.0, pw=4, temps=None):
    """Ink soulève V et le PLAQUE au sol, n fois de suite, sans pause (cratères). temps = images réelles des impacts (musique)."""
    D = C.D
    C._libere(I); d = 1
    for k in range(int(n)):
        C._libere(V); C._pose(V, 'hurt')
        fin = halo(C, V, 16)
        I.look(V); I.pose('pleine_puissance')
        C.son('whoosh2', 0.5, at=V)
        x0, y0 = V.x, V.y; d = sgn(V.x - I.x) or 1
        for i in range(1, 7):
            u = ease(i / 6.0, 'out'); V.x = C._borne(x0 + d * dx * 0.5 * u); V.y = y0 + (C.sol + h - y0) * u; V.jit = 0.6
            yield 1
        if temps is not None and k < len(temps):
            while D.f < int(temps[k]) - 3:
                V.jit = 0.8
                yield 1
        else:
            yield 1
        I.pose('main_tendue_aura'); C.son('whoosh3', 0.6, at=V)
        x1, y1 = V.x, V.y
        for i in range(1, 4):
            u = ease(i / 3.0, 'in'); V.x = C._borne(x1 + d * dx * 0.5 * u); V.y = y1 + (C.sol - y1) * u
            yield 1
        V.y = C.sol; fin()
        C._pose(V, 'down', air=False)
        C._crash(V.x, 0.75 + 0.1 * k)
        kit.impact(D, I, V, pw, 'plaqué au sol (télékinésie)')
        V.flash(1, 0.8); V.jit = 2.0
        yield 3
    C.S.act(V, C._au_sol(V, d, 0.5, glisse=0.0))


def vol(C, I, x, y, dur=8, face=None, pose='levitation_calme'):
    """Ink file en volant (télékinésie sur lui-même) jusqu'à (x, y) : ruban cyan ; change de trajectoire quand on enchaîne"""
    C._libere(I)
    d = sgn(x - I.x) or I.face
    I.face = d
    C._joue(I, 'fly', air=True); C.son('dash', 0.5, at=I)
    C._ruban(I, int(dur) + 4); I.trail_n = 3; I.trail_alpha = 0.35; I.trail_step = 1
    x0, y0 = I.x, I.y
    for i in range(1, int(dur) + 1):
        u = ease(i / float(dur), 'io'); I.x = x0 + (x - x0) * u; I.y = y0 + (y - y0) * u
        yield 1
    I.trail_n = 0
    if face is not None: I.look(face)
    if I.y > C.sol + 2: I.pose(pose)
    else:
        I.y = C.sol; C._pose(I, 'guard', air=False)


class Blocs:
    """portions de terrain SOULEVÉES par la télékinésie d'Ink (elles servent d'appuis à Ashura) : gros éclats immobiles
    (r_debris sans vitesse ni gravité) + lueur cyan dessous, déplacés à la main."""

    def __init__(self, C, taille=7.0):
        self.C = C; self.l = []; self.taille = taille; self.t = None

    def souleve(self, pts, dur=14):
        """pts = [(x, hauteur)…] : arrache un bloc du sol à chaque x et le fait monter"""
        C = self.C; D = C.D
        nouveaux = []
        for (x, h) in pts:
            e = garde_fx(D.fx('r_debris', 100000, 'over', x=x, y=C.sol + 2, n=4, force=0.0, g=0.0, matiere=C.matiere, taille=self.taille))
            gl = garde_fx(D.fx('r_lueur', 100000, 'under', x=x, y=C.sol, r=20, couleur='cyan', intensite=0.55, sol=False, pulsation=0.5))
            b = dict(e=e, gl=gl, x=float(x), y=C.sol + 2.0, h=float(h), ph=len(self.l) * 1.7)
            self.l.append(b); nouveaux.append(b)
            C.effet('poussiere', x, C.sol, 0.7, sens=0); C.effet('debris', x, C.sol + 2, 0.5)
            C._decor_degat = None
            combat2_decor(D, 'degat', x, 'cratere', 16.0); combat2_decor(D, 'choc', x, C.sol, 0.35)
        C.son('craque', 0.8, at=pts[0][0]); C.son('debris', 0.6, at=pts[-1][0]); C.son('grondement', 0.5, dur=1.2, fo=0.4)
        for i in range(1, int(dur) + 1):
            u = ease(i / float(dur), 'out')
            for b in nouveaux: self._pose(b, C.sol + 2 + (b['h'] - 2) * u)
            yield 1
        if self.t is None: self.t = D.go(self._vit(), 'fx')

    def _pose(self, b, y):
        b['y'] = y
        self.C.D.fx_set(b['e'], y=y); self.C.D.fx_set(b['gl'], y=y - 4.0)

    def _vit(self):
        k = 0
        while self.l:
            k += 1
            for b in self.l:
                if not b.get('tombe'): self._pose(b, b['h'] + 2.0 * math.sin(k * 0.13 + b['ph']))
            yield 1
        self.t = None

    def lache(self):
        """la télékinésie lâche : les blocs retombent et se brisent"""
        C = self.C; D = C.D
        l, self.l = self.l, []
        for b in l: b['tombe'] = True
        vy = 0.0
        while l:
            vy += 1.1
            for b in list(l):
                y = b['y'] - vy
                if y <= C.sol + 2:
                    l.remove(b); C.stop([b['e'], b['gl']], 0)
                    C.effet('debris', b['x'], C.sol + 3, 0.7); C.effet('poussiere', b['x'], C.sol, 0.7, sens=0)
                    C.son('debris', 0.6, at=b['x']); C.rig.coup(0.0, -1.0, 0.3)
                else:
                    b['y'] = y; D.fx_set(b['e'], y=y); D.fx_set(b['gl'], y=y - 4.0)
            yield 1


def combat2_decor(D, quoi, *a, **k):
    from engine import combat2
    return combat2._decor(D, quoi, *a, **k)
