# -*- coding: utf-8 -*-
"""COMBAT2 — combats CONTINUS du film 2 (guide : engine/COMBAT2.md).

Reproche de l'utilisateur sur le film 1 : « un combo, ça s'arrête, il y a une coupure et ça reprend ». Ici :
  * TEMPS CONTINU (Director.warp) : plus d'arrêt sur image ; à l'impact le temps RALENTIT vraiment (0,12–0,5 x) avec
    une rampe douce, puis repart. Les persos, les effets et les sons suivent ce temps.
  * CAMÉRA-RESSORT (Rig) : une tâche « temps réel » qui suit chaque mouvement avec de l'avance, resserre au contact,
    élargit et file quand un perso est projeté, penche et secoue (borné) à l'impact. Aucune coupe dans une phrase.
  * BRIQUES enchaînables sans pause (générateurs) : frappe, ruee, combo, lanceur, combo_aerien, smash, projection,
    esquive, contre, teleport, clash, rafale, homing, charge, rayon, duel_rayons, boules, transformation, epuise…
    Chaque brique part de l'état laissé par la précédente ; le défenseur réagit dans une tâche à lui (recul, envol…)
    pendant que l'attaquant enchaîne.
Règles tenues automatiquement : contact au pixel à l'image d'impact, coup joué une seule fois, jamais de rotation
au-delà de 14° (pas de perso à l'envers), effets dans le sens du coup, vrais bruitages du catalogue (kit.sfx).
"""
import math
from .director import FPS, ease
from .gfx import W, H
from . import fx as _fx
from . import moves as _moves
from .moves import sgn

# ------------------------------------------------------------------------------------------------ réglages
RALENTIS = {                                   # vitesse, pas avant / après l'impact à vitesse basse, rampes (en pas)
    'leger':  dict(scale=0.50, avant=0.5, apres=1.0, rin=1.5, rout=2.0),
    'moyen':  dict(scale=0.30, avant=0.7, apres=1.5, rin=2.0, rout=3.0),
    'fort':   dict(scale=0.18, avant=0.9, apres=2.0, rin=2.5, rout=4.0),
    'enorme': dict(scale=0.11, avant=1.0, apres=2.8, rin=3.0, rout=5.0),
}
FORCE = {0: 0.15, 1: 0.25, 2: 0.5, 3: 0.8, 4: 1.0, 5: 1.3}
COUL = {'blue': '#2a8cff', 'red': '#ff3020', 'pink': '#e63ad2', 'white': '#e8f4ff', 'gold': '#ffb81e', 'purple': '#8a3cf0',
        'green': '#3cd040', 'cyan': '#20d8f0', 'fire': '#ff8a1c', 'dark': '#3a1a5a'}
SCHEME2 = {'evan2': 'blue', 'chann': 'gold', 'chronox': 'purple', 'chronox2': 'purple', 'metallix2': 'red',
           'supermetallix': 'gold', 'sans': 'cyan', 'darkevan': 'purple', 'darkashura': 'red'}
METAL = ('metallix', 'metallix2', 'supermetallix', 'itsu')
HOMING = ('evan', 'evan2', 'evan_alt', 'darkevan', 'superevan')       # homing attack = Evan seulement
# rôle -> (débuts de noms cherchés dans le catalogue, image fixe ?)
VOCAB2 = dict(
    idle=(('idle', 'neutre', 'debout'), True), guard=(('garde', 'bloque', 'parade', 'en_garde'), True),
    hurt=(('touche', 'degat', 'recule', 'encaisse', 'douleur'), True), air=(('projete', 'ejecte'), False),
    down=(('a_terre', 'ko', 'au_sol', 'assis_etourdi', 'sonne'), True), getup=(('se_releve', 'releve'), False),
    run=(('sprint', 'court', 'course'), False), jump=(('saute', 'bondit'), False), fall=(('tombe',), False),
    land=(('atterrit',), False), ball=(('boule', 'spin_dash', 'vrille'), False), skid=(('derape', 'freine'), True),
    charge=(('charge', 'concentre', 'puissance'), True), rayon=(('kamehameha', 'rayon', 'tir', 'lance_energie', 'onde'), True),
    essouffle=(('essouffle', 'fatigue', 'epuise', 'halete'), True), fly=(('fonce_en_vol', 'vol', 'vole'), False),
)
REPLI = dict(guard='idle', hurt='guard', air='hurt', down='hurt', run='idle', jump='idle', fall='jump', land=None, ball='jump',
             skid='guard', charge='guard', rayon='guard', essouffle='guard', fly='jump', getup=None)
ROLE_FR = dict(repos='idle', garde='guard', touche='hurt', projete='air', a_terre='down', se_releve='getup', course='run', saut='jump',
               chute='fall', atterrit='land', boule='ball', derape='skid', charge='charge', rayon='rayon', essouffle='essouffle',
               vol='fly')
EXCLUS = ('gag', 'marteau', 'tir', 'canon', 'mitraill', 'rayon', 'kame', 'boule', 'lance', 'lame', 'sabre', 'tornade', 'homing',
          'glissade', 'tacle', 'onde', 'missile', 'projectile', 'chope')


def _serie(prefixe, n, debut=1):
    return [f'{prefixe}_{i:02d}' for i in range(debut, n + 1)]


# groupes de VRAIS bruitages (assets/sfx/**/catalog.json), joués à tour de rôle
SONS = {
    'coup1': _serie('combat/coups/coup_sec_leger', 8) + _serie('combat/coups/coup_leger_fouette', 12),
    'coup2': _serie('combat/coups/coup_poing_moyen', 9),
    'coup3': _serie('combat/coups/coup_poing_lourd', 11) + _serie('combat/coups/coup_lourd_cuir', 4),
    'coup4': _serie('combat/coups/coup_poing_tres_lourd', 5) + _serie('combat/coups/coup_tres_lourd_kungfu', 6),
    'metal1': _serie('combat/metal/metal_leger', 3) + _serie('combat/metal/metal_coup', 5),
    'metal2': _serie('combat/metal/metal_choc', 5) + _serie('combat/metal/metal_sourd', 8),
    'metal3': _serie('combat/metal/metal_masse', 4) + _serie('combat/metal/metal_clang_fonte', 10),
    'metal4': _serie('combat/metal/metal_tres_lourd', 3) + _serie('puissance/metal/metal_fracas', 10),
    'garde': _serie('combat/parades/parade_garde', 6) + _serie('combat/parades/parade_sourde', 5),
    'garde_l': _serie('combat/parades/parade_lourde', 3),
    'whoosh1': _serie('combat/whoosh/whoosh_tres_court', 7) + _serie('combat/whoosh/whoosh_rapide', 12),
    'whoosh2': _serie('combat/whoosh/whoosh_moyen', 15),
    'whoosh3': _serie('combat/whoosh/whoosh_lourd', 17),
    'dash': _serie('combat/whoosh/dash_rapide', 2) + _serie('combat/whoosh/dash_ultra_rapide', 6),
    'sol': _serie('combat/chutes/impact_sol_lourd', 8),
    'debris': _serie('combat/sol/debris_pierres', 10),
    'craque': _serie('combat/sol/sol_craque', 6),
    'chute': _serie('combat/chutes/chute_corps_sol', 5),
    'glisse': _serie('combat/chutes/glissade_pierre', 8),
    'mur': _serie('combat/chutes/impact_mur', 4),
    'atterrit': _serie('combat/pas/atterrissage_beton', 2),
    'tp_out': _serie('puissance/teleportation/disparition_pop', 6),
    'tp_in': _serie('puissance/teleportation/apparition_claque', 2),
    'charge': ['puissance/charge/montee_puissance_07', 'puissance/charge/montee_puissance_08', 'puissance/charge/montee_puissance_01',
               'puissance/charge/montee_puissance_10'],
    'aura': _serie('puissance/charge/aura', 6, 4),
    'explosion1': _serie('puissance/explosions/explosion_petite', 6),
    'explosion2': _serie('puissance/explosions/explosion_moyenne', 13),
    'explosion3': _serie('puissance/explosions/explosion_enorme', 6),
    'onde': _serie('puissance/vent/souffle_bref', 4),
    'souffle': _serie('puissance/vent/souffle_puissant', 6),
    'grondement': _serie('puissance/grondements/grondement_sol', 5),
    'eclair': _serie('puissance/electricite/arc_electrique', 4),
    'rayon': ['puissance/feu/jet_de_flammes_continu_01'],
    'rayon_arc': ['tech/lasers/soudure_arc_continu_01', 'puissance/electricite/arc_continu_01'],
    'tir': _serie('tech/lasers/blaster_ressort', 12),
}
_AVERTI = set()


def _avertir(msg):
    if msg not in _AVERTI:
        _AVERTI.add(msg); print('  [combat2] ' + msg)


def _clamp(v, a, b):
    return a if v < a else (b if v > b else v)


def _decor(D, quoi, *a, **k):
    """le DÉCOR réagit aux combats (engine/decor2.py : choc / degat / lumiere). Sans effet si le module, la fonction ou le
    décor film 2 n'existe pas. Déclenché à l'instant AFFICHÉ (temps continu)."""
    if D._defer(lambda: _decor(D, quoi, *a, **k)): return None
    try:
        from . import decor2
    except Exception:
        return None
    fn = getattr(decor2, quoi, None)
    if fn is None: return None
    try:
        return fn(D, *a, **k)
    except Exception as ex:
        _avertir(f'decor2.{quoi} : {type(ex).__name__} {ex}')
        return None


def _decor_r2(D):
    b = getattr(D, 'bg', None)
    return isinstance(b, dict) and str(b.get('variant', '')).startswith('r2.')


def _ressort(x, v, cible, w, dt):
    """ressort critique-amorti (solution exacte sur un pas) -> (x, v)"""
    e = math.exp(-w * dt); d = x - cible
    tmp = (v + w * d) * dt
    return cible + (d + tmp) * e, (v - w * tmp) * e


# ================================================================================================= caméra
class Rig:
    """caméra-ressort du combat. Tourne à chaque image RÉELLE (même pendant un ralenti) sur les positions affichées."""

    def __init__(self, C, zmin=3.4, zmax=6.2, coupe=True):
        self.C = C; self.D = C.D
        self._repli = None
        self._tenu = None                # poursuite : le combattant que le cadre TIENT (toujours au moins un perso à l'image)
        self._sxp = {}                   # position écran de chaque sujet à l'image précédente
        cam = self.D.cam
        self.zmin, self.zmax = zmin, zmax
        self.padx, self.pady = 44.0, 30.0
        self.suj = []; self.meneur = None
        self.x, self.y, self.lz = cam.cx, cam.cy, math.log(max(0.5, cam.z))
        self.vx = self.vy = self.vlz = 0.0
        self.roll = 0.0; self.vroll = 0.0
        self.w_pos, self.w_z = 9.5, 5.0
        self.serre = 1.0                 # zoom demandé par les briques (1 = cadrage normal)
        self.avance = 1.0                # anticipation dans le sens du mouvement (0 = aucune)
        self.poi = None                  # [x, y, poids] : point d'intérêt (impact) qui attire le cadre
        self.trem = 0.0                  # tremblement continu (charge, rayon) 0..1
        self.calme = False
        self.actif = True
        self.t = 0
        self._last = {}; self._vel = {}
        self._coupe = coupe
        self.task = self.D.go(self._run(), 'real')

    # ---- réglages
    def sujets(self, *acteurs, meneur=None):
        self.suj = [a for a in acteurs if a is not None]
        if meneur is not None or self.meneur not in self.suj: self.meneur = meneur
        return self

    def coupe(self):
        """recadre d'un coup (coupe franche) : au début d'une phrase ou au retour d'un dialogue"""
        self._coupe = True

    def coup(self, dx, dy=0.0, force=0.5):
        """impulsion d'impact : le cadre part dans le sens du coup, penche et tremble (borné)"""
        D = self.D
        if D._defer(lambda: self.coup(dx, dy, force)): return
        if not self.actif: return
        k = 70.0 * force
        self.vx += dx * k; self.vy += dy * k * 0.7
        self.vroll += (-dx if dx else 1.0) * 16.0 * force
        D.cam.shake(min(13.0, 3.0 + 10.0 * force), 5 + int(4 * force))
        if force >= 0.5: D.cam.punch(min(0.07, 0.025 + 0.04 * force), 0.78)

    def interet(self, x, y, poids=1.0):
        D = self.D
        if D._defer(lambda: self.interet(x, y, poids)): return
        self.poi = [float(x), float(y), float(poids)]

    def _voit(self, a, kx=0.47):
        """le perso est-il dans le cadre actuel (marges comprises) ?"""
        z = math.exp(self.lz)
        return abs((a.x - self.x) * z) <= W * kx and abs((a.y + a.mid - self.y) * z) <= H * 0.47

    # ---- cible
    def _cible(self):
        D = self.D; cam = D.cam
        pts = [(a.x, a.y + a.mid) for a in self.suj]
        for a, p in zip(self.suj, pts):
            lp = self._last.get(a.name, p)
            v = (p[0] - lp[0], p[1] - lp[1])
            if abs(v[0]) > 90 or abs(v[1]) > 90: v = (0.0, 0.0)               # téléportation : pas d'élan
            sv = self._vel.get(a.name, (0.0, 0.0))
            self._vel[a.name] = (sv[0] + (v[0] - sv[0]) * 0.3, sv[1] + (v[1] - sv[1]) * 0.3)
            self._last[a.name] = p
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
        zfit = min(W * 0.70 / (maxx - minx + 2 * self.padx), H * 0.58 / (maxy - miny + 2 * self.pady))
        loin = zfit < self.zmin * 0.97
        zt = _clamp(zfit, self.zmin, self.zmax) * self.serre
        if loin: zt *= 1.0 + 0.25 * _clamp((self.zmin - zfit) / self.zmin * 2.0, 0.0, 1.0)   # poursuite : plus ils sont loin,
                                                                                            # plus on serre celui qu'on suit
        fx_, fy_ = (minx + maxx) / 2, (miny + maxy) / 2
        m = self.meneur if self.meneur in self.suj else None
        if m is not None: self._repli = m
        elif loin: m = self._repli if self._repli in self.suj else self.suj[0]   # trop loin l'un de l'autre : on en suit UN, lisible
        tenu = None
        if loin and m is not None:
            # RÈGLE : jamais de cadre vide. Si le meneur est hors champ (il vient de changer, il s'est téléporté…), le cadre RESTE
            # sur le combattant qu'on voit, décalé et un peu élargi du côté d'où l'autre arrive, jusqu'à ce qu'il entre dans le champ.
            tenu = m
            if not self._coupe and not self._voit(m, 0.75 if self._tenu is m else 0.47):
                vus = [a for a in self.suj if a is not m and self._voit(a, 0.75 if self._tenu is a else 0.47)]
                if vus: tenu = self._tenu if self._tenu in vus else vus[0]
            if tenu is m:                                                    # poursuite : le meneur reste dans le cadre
                mx, my = m.x, m.y + m.mid
                fx_ = mx + _clamp((fx_ - mx) * 0.3, -W * 0.2 / zt, W * 0.2 / zt)
                fy_ = my + _clamp((fy_ - my) * 0.3, -H * 0.15 / zt, H * 0.15 / zt)
            else:
                zt = self.zmin * 0.9 * self.serre
                fx_ = tenu.x + (1.0 if m.x > tenu.x else -1.0) * W * 0.30 / zt
                fy_ = tenu.y + tenu.mid
        self._tenu = tenu
        if m is not None and tenu in (None, m) and self.avance:
            mv = self._vel.get(m.name, (0.0, 0.0))
            fx_ += _clamp(mv[0] * 7.0 * self.avance, -W * 0.17 / zt, W * 0.17 / zt)
            fy_ += _clamp(mv[1] * 4.0 * self.avance, -H * 0.10 / zt, H * 0.10 / zt)
        lent = max(0.0, 1.0 - D.ts_eff)
        if self.poi is not None:
            px, py, pw = self.poi
            k = min(0.65, 0.25 * pw + 0.5 * lent * pw)
            fx_ += (px - fx_) * k; fy_ += (py - fy_) * k
            self.poi[2] *= 0.93 if lent < 0.2 else 0.985
            if self.poi[2] < 0.05: self.poi = None
        zt *= 1.0 + 0.16 * lent                                              # le ralenti resserre (travelling avant)
        if self.calme: zt *= 1.0 + 0.05 * math.sin(self.t * 0.011)
        base = min(a.mid for a in self.suj)
        return fx_, fy_, zt, base, loin, (tenu if loin else m)

    def _run(self):
        D = self.D; cam = D.cam
        dt = 1.0 / FPS
        while True:
            if self.actif and self.suj:
                cam.mode = 'free'
                for k in ('cx', 'cy', 'z', 'roll'): cam.tw.pop(k, None)
                fx_, fy_, zt, base, loin, men = self._cible()
                self.t += 1
                t = self.t
                # toujours en mouvement : dérive lente + respiration du zoom
                fx_ += (1.6 * math.sin(t * 0.031) + 0.9 * math.sin(t * 0.0137 + 1.3))
                fy_ += 0.8 * math.sin(t * 0.023 + 0.7)
                zt *= 1.0 + 0.012 * math.sin(t * 0.019)
                cy_t = cam.cyg(zt) + max(0.0, fy_ - base) * 0.92
                franc = self._coupe
                if self._coupe:
                    self.x, self.y, self.lz = fx_, cy_t, math.log(zt)
                    self.vx = self.vy = self.vlz = 0.0; self.roll = self.vroll = 0.0
                    cam.cut_now = True; cam.punch_v = 0.0; cam.kick_v = 0.0; cam.zmul = 1.0
                    self._coupe = False
                else:
                    wp = self.w_pos * (0.55 if self.calme else 1.0) * (1.5 if loin else 1.0)
                    self.x, self.vx = _ressort(self.x, self.vx, fx_, wp, dt)
                    self.y, self.vy = _ressort(self.y, self.vy, cy_t, wp * 0.9, dt)
                    self.lz, self.vlz = _ressort(self.lz, self.vlz, math.log(zt), self.w_z * (0.6 if self.calme else 1.0), dt)
                z = math.exp(self.lz)
                # garde-fou de lisibilité : les sujets (ou le meneur seul en poursuite) restent dans le cadre
                # (si le zoom est encore trop serré pour tenir tout le monde, c'est le meneur qui gagne : il passe en dernier)
                keep = [men] if (loin and men is not None) else [a for a in self.suj if a is not men] + [a for a in self.suj if a is men]
                limx = W * 0.5 - W * 0.10
                for a in keep:
                    sx = (a.x - self.x) * z
                    # la borne RETIENT un perso dans le cadre ; elle ne va jamais en CHERCHER un d'un coup (pas de saut de cadre) :
                    # celui qui est encore au bord ou dehors est ramené à vitesse bornée, le ressort fait le reste
                    lim = limx if franc else max(limx, abs(self._sxp.get(a.name, 0.0)) - 40.0)
                    if sx > lim: self.x += (sx - lim) / z; self.vx = max(self.vx, 0.0)
                    elif sx < -lim: self.x += (sx + lim) / z; self.vx = min(self.vx, 0.0)
                    top = (a.y + a.sh.stand_h - self.y) * z                                        # tête au-dessus du centre
                    if top > H * 0.5 - H * 0.07: self.y += (top - (H * 0.5 - H * 0.07)) / z; self.vy = max(self.vy, 0.0)
                    bot = (self.y - a.y) * z                                                       # pieds sous le centre
                    if bot > H * 0.5 - H * 0.05: self.y -= (bot - (H * 0.5 - H * 0.05)) / z; self.vy = min(self.vy, 0.0)
                # le cadre penche dans le panoramique + impulsions
                roll_t = _clamp(-self.vx * z * 0.0007, -2.0, 2.0)
                self.roll, self.vroll = _ressort(self.roll, self.vroll, roll_t, 8.0, dt)
                self.roll = _clamp(self.roll, -4.0, 4.0)
                if self.trem > 0.01:
                    a = 2.2 * self.trem
                    cam.jx = a * math.sin(t * 2.9) + a * 0.6 * math.sin(t * 7.1 + 1.0)
                    cam.jy = a * 0.8 * math.sin(t * 3.7 + 2.0)
                else:
                    cam.jx = cam.jy = 0.0
                cam.cx, cam.cy, cam.z, cam.roll = self.x, self.y, z, self.roll
                self._sxp = {a.name: (a.x - self.x) * z for a in self.suj}
            yield 1

    def resync(self, coupe=False):
        cam = self.D.cam
        self.x, self.y, self.lz = cam.cx, cam.cy, math.log(max(0.5, cam.z))
        self.vx = self.vy = self.vlz = 0.0; self.roll = cam.roll; self.vroll = 0.0
        self._last.clear(); self._vel.clear(); self._sxp = {}; self._tenu = None
        if coupe: self._coupe = True


# ================================================================================================= combat
class Combat:
    """C = Combat(D, S, A, B, …) : met la scène en temps continu, lance la caméra de combat, prépare le kit de chacun.
    sol = hauteur du sol ; bornes = (xmin, xmax) que les persos ne dépassent pas ; coupe = la caméra recadre d'un coup."""

    def __init__(self, D, S, *combattants, sol=0.0, bornes=None, zmin=3.4, zmax=6.2, coupe=True):
        self.D, self.S = D, S
        self.sol = float(sol); self.bornes = bornes
        self._si = {}
        self.sons = self._sons_valides()
        self.realiste = True                 # effets « r_… » (engine/fx2.py) s'ils existent ; False = effets du film 1
        self.poussiere = 'beton'             # couleur de la poussière du sol : sable | beton | terre | fumee | '#hex'
        self.matiere = 'beton'               # matière des débris : beton | pierre | terre | metal | bois | cristal
        D.warp_on()
        self.gens = []
        for a in combattants: self.inscrit(a)
        self.rig = Rig(self, zmin, zmax, coupe)
        self.rig.sujets(*combattants)

    # ---------------------------------------------------------------------------------------- kit des combattants
    def inscrit(self, a, **regles):
        """prépare un combattant : coups classés d'après le catalogue (au sol / en l'air), couleur, matière…"""
        if not hasattr(a, 'kit_over'): a.kit_over = {}
        if not hasattr(a, 'moves'): a.moves = {}
        sol, air = [], []
        for nom, an in a.sh.anims.items():
            if an.get('categorie') != 'attaque' or an.get('contact') is None: continue
            if any(k in nom for k in EXCLUS): continue
            (air if an.get('ancre') == 'centre' else sol).append(nom)
        pick = lambda lst, mots: next((n for n in lst if any(m in n for m in mots)), None)
        a.c2 = dict(roles={}, coups_sol=sol, coups_air=air,
                    lanceur=pick(sol, ('uppercut', 'montant', 'haut')) or (sol[-1] if sol else None),
                    smash=pick(air, ('plonge', 'ecrase', 'bas', 'descend', 'poing')) or (air[0] if air else None),
                    scheme=_moves.SCHEME.get(a.char) or SCHEME2.get(a.char, 'white'),
                    matiere='metal' if a.char in METAL else 'chair', vole=a.char in METAL,
                    homing=a.char in HOMING, vitesse=17.0, i=0, aura=None)
        if a not in self.gens: self.gens.append(a)
        if regles: self.regle(a, **regles)
        return a

    def regle(self, a, **kw):
        """impose des choix : C.regle(A, coups_sol=[…], coups_air=[…], lanceur=…, smash=…, scheme='gold', matiere='metal',
        vole=True, vitesse=18, et les rôles : repos, garde, touche, projete, a_terre, se_releve, course, saut, chute, atterrit,
        boule, derape, charge, rayon, essouffle, vol = nom d'animation / de pose / id / (spec, index d'image))"""
        for k, v in kw.items():
            if k in ROLE_FR: a.c2['roles'][ROLE_FR[k]] = v
            elif k in a.c2: a.c2[k] = v
            else: raise KeyError(f'C.regle : réglage inconnu « {k} »')
        return a

    def _spec(self, a, role):
        v = a.c2['roles'].get(role)
        if v is None: v = a.kit_over.get(role)
        if v is not None: return v
        cat = a.sh.cat
        mots, fixe = VOCAB2.get(role, ((role,), True))
        v = cat.first(*mots)
        if v is None:
            for m in mots:
                v = next((n for n in list(cat.anims) + list(cat.poses) if n.startswith(m)), None)
                if v is not None: break
        if v is not None:
            a.c2['roles'][role] = v
            return v
        rp = REPLI.get(role)
        if role != 'idle':
            _avertir(f"{a.char} : rien dans le catalogue pour « {role} » -> " + (f'« {rp} »' if rp else 'ignoré')
                     + " (à régler : C.regle)")
        if rp is None and role in REPLI:
            a.c2['roles'][role] = False
            return None
        v = self._spec(a, rp) if rp else a.sh.cat.stand_id
        a.c2['roles'][role] = v if v is not None else False
        return v

    def a_role(self, a, role):
        return bool(self._spec(a, role))

    def _pose(self, a, role, air=None, k=None):
        spec = self._spec(a, role) or a.sh.cat.stand_id
        kk = 0
        if isinstance(spec, tuple): spec, kk = spec
        a.rot = 0.0; a.sx = a.sy = 1.0
        a.pose(spec, kk if k is None else k, air=air)

    def _joue(self, a, role, fps=None, loop=None, air=None, dur=None):
        spec = self._spec(a, role) or a.sh.cat.stand_id
        if isinstance(spec, tuple):
            a.rot = 0.0; a.pose(spec[0], spec[1], air=air); return
        an = a.sh.anim(spec)
        a.rot = 0.0; a.sx = a.sy = 1.0
        if len(an['frames']) <= 1 or (VOCAB2.get(role, ((), False))[1] and loop is None and dur is None and fps is None):
            a.pose(spec, 0, air=air); return
        if dur: fps = max(4.0, len(an['frames']) * FPS / max(1.0, dur))
        if loop is None: loop = an['loop'] if an.get('boucle') in ('propre', 'loop', 'pingpong') else 'once'
        a.play(spec, fps=fps, loop=loop, air=air)

    def _choix(self, A, V, pw=2):
        c = A.c2
        en_l_air = V.y > self.sol + 14 or A.y > self.sol + 14
        lst = (c['coups_air'] or c['coups_sol']) if en_l_air else (c['coups_sol'] or c['coups_air'])
        if not lst:
            raise KeyError(f"{A.char} : aucun coup avec « impact » dans le catalogue -> C.regle(A, coups_sol=[…]) ou S.define_move")
        c['i'] += 1
        n = len(lst); tour, k = divmod(c['i'] - 1, n)
        if n < 3: return lst[k]
        def ordre(t):                                            # permutation déterministe, différente à chaque tour
            import random
            o = list(range(n)); random.Random(sum(map(ord, A.char)) * 131 + t * 17 + (7 if en_l_air else 0)).shuffle(o)
            return o
        o = ordre(tour)
        if tour and o[0] == ordre(tour - 1)[-1]: o[0], o[-1] = o[-1], o[0]      # jamais deux fois le même coup de suite
        return lst[o[k]]

    def devient(self, A, cle, **regles):
        """change la planche d'un perso (transformation : forme Super, cristal…) en gardant sa place et son nom"""
        from .sprites import sheet
        A.char = cle; A.sh = sheet(cle); A.mid = A.sh.stand_h * 0.48
        A.kit_over = {}; A.moves = {}
        self.inscrit(A, **regles)
        self._pose(A, 'guard')
        return A

    # ---------------------------------------------------------------------------------------- son, effets, temps
    def _sons_valides(self):
        try:
            from . import kit
            cat = kit.catalogue_sons()
        except Exception:
            return dict(SONS)
        out = {}
        for g, lst in SONS.items():
            out[g] = [k for k in lst if k in cat and not cat[k].get('a_eviter')]
        return out

    def son(self, groupe, vol=1.0, at=None, coup=None, **kw):
        """vrai bruitage : groupe de SONS (à tour de rôle) ou clé du catalogue assets/sfx"""
        from . import kit
        lst = self.sons.get(groupe)
        if lst:
            i = self._si.get(groupe, 0); self._si[groupe] = i + 1
            nom = lst[(i * 5 + len(groupe)) % len(lst)]
        elif groupe in self.sons:
            return None
        else:
            nom = groupe
        try:
            return kit.sfx(self.D, nom, vol, at=at, coup=coup, **kw)
        except (KeyError, ValueError) as ex:
            _avertir(f'son refusé : {ex}')
            return None

    ralenti_ecart = 360                  # images réelles au minimum entre deux ralentis (12 s) : « les ralentis, t'en abuses »

    def ralenti(self, force='moyen', at=0.0):
        """ralenti réel autour de l'instant `at` (pas de simulation à partir de maintenant). force : nom de RALENTIS ou dict.
        RARE : au plus un ralenti toutes les `ralenti_ecart` images réelles, les autres demandes sont ignorées (-> False).
        Un nom suivi de « ! » ('fort!') passe toujours : à réserver au coup décisif d'une scène."""
        if not force: return False
        oblige = isinstance(force, str) and force.endswith('!')
        if oblige: force = force[:-1]
        f = int(self.D.f)
        if not oblige and f - getattr(self, '_ral_f', -10 ** 9) < self.ralenti_ecart: return False
        self._ral_f = f
        p = RALENTIS[force] if isinstance(force, str) else force
        self.D.slowmo(at=at, **p)
        return True

    def effet(self, nom, x=0.0, y=0.0, force=1.0, scheme='white', angle=0.0, **kw):
        """effet logique -> kind réaliste « r_<nom> » (engine/fx2.py) s'il existe, sinon les effets du film 1"""
        if self.realiste and 'r_' + nom in _fx.FX:
            return self._r2(nom, x, y, force, scheme, angle, **kw)
        return getattr(self, '_v1_' + nom)(x, y, force, scheme, angle, **kw)

    def _r2(self, nom, x, y, f, sc, ang, **kw):
        """traduit (force, scheme, angle…) vers les paramètres des kinds réalistes « r_<nom> » (voir engine/FX2.md).
        Les paramètres en trop (r=, n=, couleur=…) passent tels quels : ils écrasent ceux calculés ici."""
        D = self.D; s = self.sol
        col = COUL.get(sc, sc); blanc = sc == 'white'
        dur = kw.pop('dur', None); layer = kw.pop('layer', None); attach = kw.pop('attach', None)
        off = kw.pop('off', (0.0, 0.0)); delay = kw.pop('delay', 0)
        sens = kw.pop('sens', 0); au_sol = kw.pop('sol', False); spread = kw.pop('spread', None); rayon = kw.pop('rayon', None)
        kw.pop('pal', None)
        def fx(_dur, _couche, **p):
            return D.fx('r_' + nom, int(dur or _dur), layer or _couche, attach=attach, off=off, delay=delay, **dict(p, **kw))
        if nom == 'choc':
            return fx(10 + 5 * f, 'over', x=x, y=y, force=min(1.0, f), couleur=col, angle=ang, sol=s)
        if nom == 'onde':
            return fx(14 + 5 * f, 'under', x=x, y=y, r=(50 + 80 * f) if au_sol else (26 + 60 * f), plat=0.26 if au_sol else 1.0,
                      force=min(1.0, 0.35 + 0.5 * f), couleur=None if blanc else col)
        if nom == 'poussiere':
            return fx(24 + 14 * f, 'over', x=x, y=y, n=int(4 + 9 * f), taille=4.5 + 6.0 * f, couleur=self.poussiere,
                      dir=None if not sens else (20.0 if sens > 0 else 160.0), vitesse=1.5 + 1.3 * f, alpha=0.4 + 0.3 * min(1.0, f))
        if nom == 'debris':
            return fx(40 + 12 * f, 'over', x=x, y=y, n=int(5 + 11 * f), force=3.2 + 3.0 * f, matiere=self.matiere, sol=s,
                      taille=2.2 + 1.3 * f)
        if nom == 'etincelles':
            return fx(14 + 8 * f, 'over', x=x, y=y, n=int(6 + 14 * f), vitesse=3.5 + 4.0 * f, dir=ang, ouverture=spread or 150,
                      couleur='or' if blanc else col, sol=s)
        if nom in ('cratere', 'fissure'):
            return fx(99999, 'under', x=x, y=s, r=(12 + 14 * f) if nom == 'cratere' else (14 + 16 * f))
        if nom == 'explosion':
            return fx(36 + 14 * f, 'over', x=x, y=y, r=14 + 30 * f, force=min(1.0, 0.45 + 0.5 * f), sol=s, matiere=self.matiere,
                      couleur=None if sc in ('fire', 'white') else col)
        if nom == 'boule':
            return fx(30, 'over', x=x, y=y, r=rayon or 6.0, couleur='blanc' if blanc else col, sol=None)   # sol=y : éclaire le sol
        if nom == 'faisceau':
            return fx(30, 'over', x0=x, y0=y, x1=kw.pop('x2', x + 600.0), y1=kw.pop('y2', y), largeur=kw.pop('largeur', 9.0),
                      couleur=col, sol=s)
        if nom == 'aura':
            a = attach
            h = (a.sh.stand_h if a is not None else 34.0) * (1.45 + 0.25 * f); it = min(1.5, 0.65 + 0.4 * f)
            p = dict(h=h, l=h * 0.4, couleur=col, eclairs=2 if f >= 1.2 else 0)
            if a is None: p.update(x=x, y=y)
            e1 = fx(60, 'under', intensite=it, **p)
            layer = None
            return [e1, fx(60, 'over', intensite=it * 0.7, devant=1.0, etincelles=0, **dict(p, eclairs=0))]
        if nom == 'eclair':
            return fx(8, 'over', x=x, y=y, r=12 + 16 * f, n=3 + int(3 * f), couleur='blanc' if blanc else col)
        if nom == 'teleport':
            return fx(12, 'over', x=x, y=kw.pop('pieds', y - 17.0), h=kw.pop('h', 34.0), couleur='cyan' if blanc else col,
                      sens=kw.pop('sens', 1))
        if nom == 'vent':                                         # ang = sens du déplacement : le vent file à l'opposé
            dr = (ang + 180.0) % 360.0
            es = [fx(12, 'over', dir=dr, n=int(10 + 18 * f), alpha=0.2 + 0.25 * f)]
            if f >= 0.6 and layer is None: es.append(D.fx('r_vent', int(dur or 12), 'under', dir=dr, n=0, flou=int(10 + 26 * f)))
            return es
        if nom == 'lueur':
            return fx(6, 'over', x=x, y=y, r=5 + 10 * f, couleur=col, intensite=0.5 + 0.4 * f, sol=False)
        if nom == 'trainee':
            p = dict(len=kw.pop('len', 8), l=kw.pop('l', 9.0), couleur=col, alpha=kw.pop('alpha', 0.7))
            if attach is None: p.update(x=x, y=y)
            return fx(14, 'under', **p)
        return fx(DUR.get(nom, 16), COUCHE.get(nom, 'over'), x=x, y=y, couleur=col)

    def _v1_trainee(self, x, y, force, scheme, angle, **kw):
        return None

    # ---- effets du film 1 (repli tant que fx2 n'est pas là)
    def _v1_choc(self, x, y, force, scheme, angle, **kw):
        D = self.D
        D.fx('hit', 5 + int(3 * force), x=x, y=y, r=7 + 15 * force, scheme=scheme, ang=angle, streaks=int(5 + 11 * force))
        D.fx('sparks', 9 + int(7 * force), x=x, y=y, n=int(6 + 16 * force), speed=4 + 5 * force, scheme=scheme, ang=angle, spread=150)
        if force >= 0.95: D.zoomblur(x, y, 0.03 + 0.03 * force, 4)

    def _v1_onde(self, x, y, force, scheme, angle, sol=False, **kw):
        D = self.D
        if sol: return D.fx('ring', 11 + int(4 * force), 'under', x=x, y=y, r0=8, r1=50 + 80 * force, width=2.5 + 2 * force)
        return D.fx('ring', 9 + int(5 * force), x=x, y=y, r0=5, r1=26 + 60 * force, flat=1.0, width=1.5 + 2.5 * force)

    def _v1_poussiere(self, x, y, force, scheme, angle, sens=0, delay=0, **kw):
        D = self.D
        k = 'dust_s' if force < 0.35 else ('dust_m' if force < 0.7 else ('dust_l' if force < 1.1 else 'dust_xl'))
        return D.fx('puff', 10 + int(10 * force), x=x, y=y, kind=k, flip=sens < 0, vx=0.7 * sens, delay=delay)

    def _v1_debris(self, x, y, force, scheme, angle, pal='rock', **kw):
        return self.D.fx('debris', 26 + int(8 * force), x=x, y=y, n=int(6 + 12 * force), speed=4.5 + 3.5 * force, pal=pal, spread=150)

    def _v1_etincelles(self, x, y, force, scheme, angle, **kw):
        return self.D.fx('sparks', 9 + int(6 * force), x=x, y=y, n=int(6 + 14 * force), speed=4 + 4 * force, scheme=scheme, ang=angle,
                         spread=kw.get('spread', 170))

    def _v1_fissure(self, x, y, force, scheme, angle, **kw):
        self.D.decal('crack', x, 2, 14 + 16 * force)

    def _v1_cratere(self, x, y, force, scheme, angle, **kw):
        self.D.decal('crater', x, 2, 14 + 14 * force)

    def _v1_faisceau(self, x, y, force, scheme, angle, x2=None, y2=None, largeur=8.0, dur=30, **kw):
        ln = math.hypot((x2 if x2 is not None else x + 600) - x, (y2 if y2 is not None else y) - y)
        return self.D.fx('beam', dur, x=x, y=y, ang=angle, ln=ln, w=largeur, scheme=scheme, grow=3, fade=5)

    def _v1_boule(self, x, y, force, scheme, angle, rayon=6.0, dur=30, **kw):
        return self.D.fx('orb', dur, x=x, y=y, r=rayon, scheme=scheme)

    def _v1_aura(self, x, y, force, scheme, angle, attach=None, dur=60, **kw):
        a = attach
        sc = {'gold': 'gold_aura', 'fire': 'fire_aura'}.get(scheme, scheme)
        hh = a.sh.stand_h * (1.3 + 0.3 * force); ww = a.sh.stand_w * (0.8 + 0.2 * force)
        e1 = self.D.fx('aura', dur, 'under', attach=a, scheme=sc, h=hh, w=ww, power=force, fadein=5, fadeout=6)
        e2 = self.D.fx('aura', dur, 'over', attach=a, scheme=sc, h=hh * 0.8, w=ww * 0.8, power=force * 0.1, fadein=5, fadeout=6)
        return [e1, e2]

    def _v1_eclair(self, x, y, force, scheme, angle, dur=6, **kw):
        return self.D.fx('bolt', dur, x=x, y=y, r=16 + 20 * force, n=2 + int(2 * force), scheme=scheme)

    def _v1_lueur(self, x, y, force, scheme, angle, dur=8, **kw):
        return self.D.fx('flare', dur, x=x, y=y, scheme=scheme, size=40 + 60 * force)

    def _v1_teleport(self, x, y, force, scheme, angle, **kw):
        D = self.D
        D.fx('streak', 6, x=x, y=y - 22, x2=x, y2=y + 30, w=5, scheme=scheme)
        D.fx('ring', 7, x=x, y=y, r0=22, r1=4, flat=1.0, width=2.0)
        D.fx('sparks', 8, x=x, y=y, n=8, speed=4, scheme=scheme)

    def _v1_explosion(self, x, y, force, scheme, angle, **kw):
        D = self.D; s = 0.6 + 0.8 * force
        D.flash(4, alpha=min(0.55, 0.3 * s))
        D.fx('puff', 12, x=x, y=y - 12 * s, kind='fire_l' if s < 1.6 else 'fire_xl', scale=s if s < 1.6 else s * 0.7)
        for i, (ox, oy, dl) in enumerate([(-16, 4, 2), (15, -2, 3), (2, 16, 4)]):
            D.fx('puff', 11, x=x + ox * s, y=y + oy * s - 8 * s, kind='fire_m', scale=s, delay=dl, flip=i % 2 == 0)
        D.fx('puff', 30, x=x - 6 * s, y=y - 6 * s, kind='smoke_l', scale=s * 1.1, delay=5, vy=0.5)
        D.fx('sparks', 16, x=x, y=y, n=int(20 * s), speed=8 * s ** 0.5, scheme=scheme)
        D.fx('hit', 7, x=x, y=y, r=18 * s, scheme=scheme, streaks=14)
        D.fx('ring', 12, x=x, y=y, r0=8, r1=90 * s, flat=1.0, width=3.5)

    def _v1_vent(self, x, y, force, scheme, angle, dur=12, **kw):
        return self.D.fx('lines_d', dur, 'screen', ang=angle, n=int(14 + 20 * force), speed=220 + 160 * force, alpha=0.22 + 0.2 * force,
                         len=520, fadein=2, fadeout=4, add=True)

    def _v1_feu(self, x, y, force, scheme, angle, **kw):
        return self.D.fx('puff', 12, x=x, y=y, kind='fire_m' if force < 0.8 else 'fire_l', scale=0.6 + 0.6 * force)

    def _v1_cristal(self, x, y, force, scheme, angle, **kw):
        return self.D.fx('debris', 24, x=x, y=y, n=int(6 + 10 * force), speed=5.0, pal='dark', spread=160)

    def _v1_ombre(self, x, y, force, scheme, angle, **kw):
        return self.D.fx('puff', 22, x=x, y=y, kind='smoke_l', scale=0.6 + 0.6 * force, mul=(0.35, 0.2, 0.5))

    def _v1_trainee(self, x, y, force, scheme, angle, attach=None, dur=20, **kw):
        return self.D.fx('trail', dur, 'under', attach=attach, off=(0, attach.mid), len=9, w=4 + 5 * force, scheme=scheme, alpha=0.65)

    # ---------------------------------------------------------------------------------------- utilitaires
    def _borne(self, x):
        if self.bornes is None: return x
        return _clamp(x, self.bornes[0], self.bornes[1])

    def _libere(self, a):
        self.S.halt(a)

    def attendre(self, *acteurs, maxi=240):
        """attend la fin des réactions (envol, glissade, relevé…) de ces persos"""
        n = 0
        while n < maxi and any(getattr(a, 'task', None) is not None and a.task.alive for a in acteurs):
            n += 1
            yield 1

    def libre(self, a):
        t = getattr(a, 'task', None)
        return t is None or not t.alive

    def change_lieu(self, A, V, decor, lumiere=None, etat='normal', coup=None, pw=5, ralenti=None, x=0.0, haut=60.0, vx=40.0,
                    fin='sol', mur=None, sol=None, bornes=None, vol=8, **kw):
        """A frappe V si fort qu'il est PROJETÉ DANS UN AUTRE LIEU (ou à l'autre bout du même décor : decor=None, x=…) :
        V file hors champ (traînée, vent, la caméra le suit `vol` images), COUPE DANS LE MOUVEMENT, et il arrive dans le
        nouveau décor à la même vitesse et dans le même sens, vers le point x, où il s'écrase (fin='sol'), se rétablit
        (fin='pieds') ou percute un mur (mur=x). A reste hors champ derrière lui : enchaîne avec `teleport(A, devant=V)`,
        `ruee(A, V)` ou laisse V se relever. sol / bornes = nouveau sol et nouvelles limites (défaut : zone du décor).
        À utiliser 2 à 4 fois par grand combat, pas plus (comme les ralentis)."""
        yield from self.frappe(A, V, coup, pw=pw, ralenti=ralenti, reaction=dict(kind='envol', vx=vx, vy=7.0, g=0.3, fin=fin),
                               recup=4, **kw)
        d = 1 if V.x >= A.x else -1
        yield int(vol)
        D = self.D
        if decor is not None:
            from . import decor2
            inf = decor2.pose(D, decor, lumiere=lumiere, etat=etat) or {}
            if sol is not None: self.sol = float(sol)
            self.bornes = bornes if bornes is not None else (tuple(inf['x']) if inf.get('x') else None)
        elif bornes is not None: self.bornes = bornes
        V.x = x - d * 300.0; V.y = self.sol + haut; V.rot = 0.0
        A.x = V.x - d * 520.0; A.y = self.sol
        if self.bornes is not None: A.x = self._borne(A.x)
        self.S.act(V, self._r_envol(V, d, vx=vx * 0.8, vy=2.5, fin=fin, mur=mur))
        self.rig.meneur = V
        self.rig.resync(True)
        yield 2

    def camera(self, on=True, coupe=False):
        """rend la main à la scène (dialogue : kit.gros_plan, kit.champ…) puis la reprend"""
        self.rig.actif = bool(on)
        if on: self.rig.resync(coupe)
        else: self.D.cam.jx = self.D.cam.jy = 0.0

    def sujets(self, *acteurs, meneur=None):
        self.rig.sujets(*acteurs, meneur=meneur)

    def fin(self):
        """fin du combat : la caméra de combat s'arrête (la scène reprend D.cam), le temps reste continu à vitesse 1"""
        self.rig.actif = False; self.rig.task.alive = False
        self.D.cam.jx = self.D.cam.jy = 0.0
        self.D._slow = []

    def _portee(self, A, m):
        an = A.sh.anim(m['anim'])
        gk = an['frames'][m['contact']]
        air = A.air if an.get('ancre') is None else an.get('ancre') == 'centre'
        lr, lh = A.sh.lead_point(gk, an['faces'], air)
        return (lr if m['reach'] == 'auto' else m['reach']), (lh if m['hy'] == 'auto' else m['hy'])

    def _contact(self, A, V, m):
        """-> (x, y où placer A pour toucher V au pixel, point d'impact x, y, portée)"""
        S = self.S
        tx, hx, hy, reach = S.contact_point(A, V, m)
        ty = A.y
        an = A.sh.anim(m['anim'])
        if V.y > self.sol + 6 or A.y > self.sol + 6 or an.get('ancre') == 'centre':
            hrel = hy - A.y
            ty = max(self.sol, V.y + V.mid * 0.95 - hrel)
            if abs(ty - A.y) > 0.5:
                y0 = A.y; A.y = ty
                tx, hx, hy, reach = S.contact_point(A, V, m)
                A.y = y0
        return tx, ty, hx, hy, reach

    def _sillage(self, a, dur, chaque=2, force=0.3):
        D = self.D
        def g():
            for i in range(int(dur)):
                if i % chaque == 0 and a.y <= self.sol + 2:
                    self.effet('poussiere', a.x, self.sol, force, sens=-a.face)
                yield 1
        return D.go(g(), 'fx')

    def _ruban(self, a, dur):
        """ruban de vitesse lumineux accroché au perso (effet réaliste seulement) -> liste d'effets"""
        e = self.effet('trainee', 0, 0, 0.6, a.c2['scheme'], 0.0, attach=a, off=(0.0, a.mid), dur=int(dur), l=a.sh.stand_h * 0.3)
        return [e] if e else []

    def _trainee(self, a, dur, n=4, alpha=0.45):
        D = self.D
        a.trail_n = n; a.trail_alpha = alpha; a.trail_step = 1
        self._ruban(a, int(dur) + 4)
        def g():
            yield int(dur)
            a.trail_n = 0
        return D.go(g(), 'fx')

    # ---------------------------------------------------------------------------------------- réactions du défenseur
    def _pose_touche(self, V, A=None):
        if A is not None: V.look(A)
        if V.y > self.sol + 6: self._pose(V, 'air' if not self.a_role(V, 'hurt') else 'hurt')
        else: self._pose(V, 'hurt')

    def _reagit(self, V, d, pw, reaction=None):
        """lance la réaction de V dans SA tâche (l'attaquant peut enchaîner tout de suite)"""
        S = self.S
        r = reaction
        if r is None:
            if V.y > self.sol + 6: r = dict(kind='flotte')
            else: r = {0: dict(kind='recul', dist=4, dur=4), 1: dict(kind='recul', dist=7, dur=5), 2: dict(kind='recul', dist=16, dur=7),
                       3: dict(kind='recul', dist=40, dur=11, poussiere=True)}.get(pw, dict(kind='envol', vx=22.0 if pw == 4 else 30.0))
        if isinstance(r, str): r = dict(kind=r)
        k = r.get('kind')
        if k in (None, 'aucune'): return None
        p = {kk: vv for kk, vv in r.items() if kk != 'kind'}
        if k in ('envol', 'loin', 'bas'): self.rig.meneur = V
        gen = dict(recul=self._r_recul, flotte=self._r_flotte, haut=self._r_haut, bas=self._r_bas, envol=self._r_envol,
                   loin=self._r_envol, sol=self._r_sol)[k](V, d, **p)
        return S.act(V, gen)

    def _r_recul(self, V, d, dist=16, dur=7, poussiere=False, garde=True):
        if poussiere:
            self._sillage(V, dur, 2, 0.35); self.son('glisse', 0.35, at=V)
        x0 = V.x
        for i in range(1, int(dur) + 1):
            V.x = self._borne(x0 + d * dist * ease(i / dur, 'out3'))
            yield 1
        yield 3
        if garde: self._pose(V, 'guard')

    def _r_flotte(self, V, d, dx=9.0, dy=4.0, dur=6, tenue=5):
        """en l'air : petit sursaut sans gravité (jonglage), puis chute si personne ne frappe"""
        x0, y0 = V.x, V.y
        for i in range(1, int(dur) + 1):
            u = ease(i / dur, 'out')
            V.x = self._borne(x0 + d * dx * u); V.y = y0 + dy * u
            yield 1
        yield int(tenue)
        yield from self._r_chute(V, d)

    def _r_chute(self, V, d=0, g=0.75, a_terre=True):
        vy = 0.0
        if self.a_role(V, 'air'): self._joue(V, 'air', air=True, dur=14)
        while V.y > self.sol:
            vy -= g; V.y = max(self.sol, V.y + vy)
            yield 1
        yield from self._au_sol(V, d, 0.5, a_terre=a_terre)

    def _au_sol(self, V, d, force=0.5, a_terre=True, glisse=10.0, releve=True, attente=8):
        """V touche le sol : poussière, bruit, glisse un peu, reste à terre puis se relève"""
        V.y = self.sol; V.rot = 0.0
        self.effet('poussiere', V.x - 6, self.sol, force, sens=-1); self.effet('poussiere', V.x + 6, self.sol, force, sens=1)
        self.son('chute', 0.5 + 0.4 * force, at=V)
        self.rig.coup(0.0, -1.0, 0.3 * force)
        if not a_terre:
            self._pose(V, 'guard'); return
        self._pose(V, 'down', air=False)
        if glisse:
            self._sillage(V, 6, 2, 0.3)
            x0 = V.x
            for i in range(1, 7):
                V.x = self._borne(x0 + d * glisse * ease(i / 6, 'out3'))
                yield 1
        if releve:
            yield int(attente)
            yield from self._releve(V)

    def _releve(self, V):
        if self.a_role(V, 'getup'):
            spec = self._spec(V, 'getup')
            an = V.sh.anim(spec[0] if isinstance(spec, tuple) else spec)
            self._joue(V, 'getup', fps=14, loop='once', air=False)
            yield max(2, int(round(len(an['frames']) * FPS / 14.0)))
        self._pose(V, 'guard', air=False)

    def releve(self, V):
        """V se relève (brique) ; sans animation « se_releve » au catalogue : reprend sa garde"""
        self._libere(V)
        yield from self._releve(V)

    def _r_haut(self, V, d, hauteur=96.0, dx=14.0, montee=9, flotte=20):
        """envoyé en l'air : monte vite, reste suspendu (le temps que l'attaquant le rejoigne), puis retombe"""
        self._joue(V, 'air', air=True, dur=montee + 8)
        x0, y0 = V.x, V.y
        self._trainee(V, montee, 3, 0.35)
        for i in range(1, int(montee) + 1):
            u = ease(i / montee, 'out')
            V.x = self._borne(x0 + d * dx * u); V.y = y0 + hauteur * u
            yield 1
        for i in range(int(flotte)):
            V.y -= 0.12 + 0.02 * i
            yield 1
        yield from self._r_chute(V, d)

    def _crash(self, x, force=1.0, cratere=True):
        """gros impact au sol : cratère, débris, poussière, onde, secousse, bruits ; le décor réagit"""
        D = self.D; s = self.sol
        self.effet('poussiere', x - 12, s, force, sens=-1); self.effet('poussiere', x + 12, s, force, sens=1)
        self.effet('poussiere', x, s + 2, min(1.3, force * 1.2), sens=0, delay=1)
        self.effet('debris', x, s + 3, force)
        self.effet('onde', x, s, force, sol=True)
        if cratere:
            if not _decor_r2(D): self.effet('cratere', x, s, force)
            _decor(D, 'degat', x, 'cratere', 18.0 + 16.0 * force)
        self.rig.coup(0.0, -1.0, min(1.0, force))
        self.son('sol', 1.0, at=x, coup=4 if force >= 0.8 else 3); self.son('debris', 0.6, at=x)
        _decor(D, 'choc', x, s, min(1.0, force))

    def _r_bas(self, V, d, vitesse=21.0, angle=58.0, rebond=True, releve=True):
        """smash : part en diagonale vers le sol, s'écrase (cratère), rebondit, glisse"""
        a = math.radians(angle)
        vx, vy = d * vitesse * math.cos(a), -vitesse * math.sin(a)
        self._joue(V, 'air', air=True, dur=10)
        self._trainee(V, 12, 4, 0.4)
        while V.y + vy > self.sol:
            V.x = self._borne(V.x + vx); V.y += vy
            yield 1
        fr = (V.y - self.sol) / max(0.01, -vy)
        V.x = self._borne(V.x + vx * fr); V.y = self.sol
        self._crash(V.x, 1.0)
        yield 1
        if rebond:
            vx2, vy2 = d * 5.0, 6.5
            while True:
                V.x = self._borne(V.x + vx2); V.y += vy2; vy2 -= 0.9
                if V.y <= self.sol and vy2 < 0: break
                yield 1
        yield from self._au_sol(V, d, 0.6, glisse=16.0, releve=releve)

    def _r_sol(self, V, d, glisse=14.0, releve=True, attente=14):
        """mis à terre sur place"""
        yield from self._au_sol(V, d, 0.5, glisse=glisse, releve=releve, attente=attente)

    def _r_envol(self, V, d, vx=17.0, vy=4.5, g=0.42, frott=0.99, fin='sol', mur=None, releve=True):
        """PROJECTION : vol tendu sur une longue distance, rebond, longue glissade (poussière, sillon). fin = 'sol' (reste à
        terre puis se relève) | 'pieds' (se rétablit et dérape sur ses pieds, en garde). mur = x d'un mur où il s'écrase."""
        D = self.D
        vx = d * abs(vx)
        tvol = int(2 * vy / g) + 4
        self._joue(V, 'air', air=True, dur=max(8, tvol))
        V.rot = 0.0
        self._trainee(V, tvol + 6, 4, 0.4)
        self.effet('vent', 0, 0, 0.8, 'white', 0 if d > 0 else 180, dur=tvol)
        k = 0; cogne = False
        while True:
            V.x += vx; V.y += vy; vy -= g; vx *= frott; k += 1
            if mur is not None and (V.x - mur) * d >= 0:
                V.x = mur; cogne = True; break
            if self.bornes is not None and not (self.bornes[0] < V.x < self.bornes[1]):
                V.x = self._borne(V.x); vx = 0.0
            if V.y <= self.sol and vy < 0:
                V.y = self.sol; break
            yield 1
        if cogne:                                                # s'écrase dans le mur puis retombe
            yy = V.y + V.mid
            self.effet('choc', mur, yy, 1.0, 'white', 0 if d > 0 else 180); self.effet('debris', mur, yy, 0.9)
            self.effet('poussiere', mur - d * 6, max(self.sol, V.y), 0.9, sens=-d)
            self.son('mur', 1.0, at=mur, coup=4); self.son('debris', 0.7, at=mur)
            self.rig.coup(d, 0.0, 1.0)
            _decor(D, 'choc', mur, yy, 1.0); _decor(D, 'degat', mur, 'mur', 26.0)
            self._pose_touche(V)
            yield 5
            yield from self._r_chute(V, -d)
            return
        # premier contact : rebond si ça va encore vite
        self.effet('poussiere', V.x, self.sol, 0.8, sens=-d); self.effet('onde', V.x, self.sol, 0.4, sol=True)
        self.son('chute', 0.9, at=V); self.rig.coup(0.0, -1.0, 0.45)
        _decor(D, 'choc', V.x, self.sol, 0.5)
        if abs(vx) > 6.0 and fin != 'pieds':
            vy = 3.0 + 0.1 * abs(vx); vx *= 0.72
            while True:
                V.x = self._borne(V.x + vx); V.y += vy; vy -= 0.6
                if V.y <= self.sol and vy < 0:
                    V.y = self.sol; break
                yield 1
            self.effet('poussiere', V.x, self.sol, 0.6, sens=-d); self.son('chute', 0.6, at=V)
        # glissade
        x0 = V.x
        if fin == 'pieds':
            V.face = -d
            self._pose(V, 'skid', air=False)
        else:
            self._pose(V, 'down', air=False)
        self.son('glisse', 0.7, at=V)
        k = 0
        while abs(vx) > 0.7:
            V.x = self._borne(V.x + vx); vx *= 0.84
            if k % 2 == 0: self.effet('poussiere', V.x, self.sol, 0.45, sens=-d)
            k += 1
            yield 1
        if abs(V.x - x0) > 30: _decor(D, 'degat', (V.x + x0) / 2, 'fissure', abs(V.x - x0) / 2)
        if fin == 'pieds':
            self._pose(V, 'guard', air=False)
        elif releve:
            yield 12
            yield from self._releve(V)

    # ---------------------------------------------------------------------------------------- déplacements
    def _fonce(self, A, V, m=None, marge=46.0, vitesse=None, ecart=30.0, lignes=True):
        """A fonce vers V (course au sol ; vol / boule en l'air) en le SUIVANT, jusqu'à `marge` du point visé"""
        D = self.D
        vit = vitesse or max(A.c2['vitesse'], math.hypot(V.x - A.x, V.y - A.y) / 16.0)   # de loin : jamais plus de ~0,5 s
        haut = V.y > self.sol + 14 or A.y > self.sol + 14
        if haut:
            role = 'fly' if (A.c2['vole'] and self.a_role(A, 'fly')) else ('ball' if self.a_role(A, 'ball') else 'jump')
            self._joue(A, role, fps=24, air=True, loop='loop' if role == 'ball' else None)
        else:
            A.y = self.sol; A.air = False
            self._joue(A, 'run', fps=26, loop='loop', air=False)
        self.son('dash', 0.55, at=A)
        A.trail_n = 4; A.trail_alpha = 0.4; A.trail_step = 1
        ruban = self._ruban(A, 200)
        d0 = sgn(V.x - A.x)
        self.effet('poussiere', A.x, self.sol, 0.5, sens=-d0)
        _decor(D, 'choc', A.x, self.sol, 0.25)
        if lignes and abs(V.x - A.x) > 200: self.effet('vent', 0, 0, 0.6, 'white', 0 if d0 > 0 else 180, dur=int(abs(V.x - A.x) / vit) + 2)
        k = 0
        while k < 150:
            if m is not None: tx, ty = self._contact(A, V, m)[:2]
            else: tx, ty = V.x - sgn(V.x - A.x) * ecart, V.y
            if not haut: ty = self.sol
            dx, dy = tx - A.x, ty - A.y
            dist = math.hypot(dx, dy)
            if dist <= marge: break
            if abs(dx) > 2: A.face = sgn(dx)
            step = min(vit, dist - marge * 0.8)
            A.x += dx / dist * step; A.y += dy / dist * step
            if not haut and k % 3 == 1: self.effet('poussiere', A.x - A.face * 6, self.sol, 0.25, sens=-A.face)
            k += 1
            yield 1
        A.trail_n = 0
        self.stop(ruban, 5)

    def saut(self, A, x=None, y=None, h=36.0, dur=12, boule=False, atterrit=True):
        """A saute en arc jusqu'à (x, y) ; y = sol par défaut. boule = en boule (catalogue) pendant le saut."""
        D = self.D
        self._libere(A)
        y = self.sol if y is None else y
        x = A.x if x is None else self._borne(x)
        if abs(x - A.x) > 2 and not boule: A.face = sgn(x - A.x)
        if boule and self.a_role(A, 'ball'): self._joue(A, 'ball', fps=30, loop='loop', air=True)
        else: self._joue(A, 'jump', fps=16, loop='once', air=True)
        self.son('whoosh1', 0.45, at=A)
        x0, y0 = A.x, A.y
        for i in range(1, int(dur) + 1):
            u = i / dur
            A.x = x0 + (x - x0) * u; A.y = y0 + (y - y0) * u + h * 4 * u * (1 - u)
            yield 1
        if atterrit and y <= self.sol + 0.5:
            A.y = self.sol; A.air = False
            self.effet('poussiere', A.x, self.sol, 0.35, sens=0); self.son('atterrit', 0.5, at=A)
            if self.a_role(A, 'land'): self._joue(A, 'land', fps=20, loop='once', air=False)
            else: self._pose(A, 'guard', air=False)

    def retombe(self, A, garde=True):
        """A (en l'air après un combo aérien) retombe au sol et atterrit"""
        self._libere(A)
        if A.y > self.sol + 1:
            self._joue(A, 'fall', fps=12, air=True)
            vy = 0.0
            while A.y > self.sol:
                vy -= 0.9; A.y = max(self.sol, A.y + vy)
                yield 1
            self.effet('poussiere', A.x, self.sol, 0.4, sens=0); self.son('atterrit', 0.6, at=A)
            _decor(self.D, 'choc', A.x, self.sol, 0.2)
        A.y = self.sol; A.air = False
        if garde: self._pose(A, 'guard', air=False)

    def recule(self, A, dist=40.0, dur=8):
        """A se dégage en glissant en arrière (dérapage, poussière), toujours face à l'adversaire"""
        self._libere(A)
        self._pose(A, 'skid', air=False)
        self._sillage(A, dur, 2, 0.3); self.son('glisse', 0.4, at=A)
        x0 = A.x
        for i in range(1, int(dur) + 1):
            A.x = self._borne(x0 - A.face * dist * ease(i / dur, 'out3'))
            yield 1
        self._pose(A, 'guard', air=False)

    # ---------------------------------------------------------------------------------------- la frappe (cœur)
    def _impact(self, A, V, hx, hy, pw, scheme, d, lent=False):
        D = self.D
        f = FORCE.get(pw, 1.0)
        sc = scheme or A.c2['scheme']
        ang = 0.0 if d > 0 else 180.0
        self.effet('choc', hx, hy, f, sc, ang)
        if pw >= 3: self.effet('onde', hx, hy, f, sc, ang)
        mat = 'metal' if V.c2.get('matiere') == 'metal' else 'coup'
        self.son(mat + str(_clamp(pw, 1, 4)), 0.95, at=hx, coup=_clamp(pw, 2, 4) if pw >= 2 else None)
        if mat == 'metal' and pw >= 3: self.son('coup' + str(_clamp(pw, 1, 4)), 0.55, at=hx)
        if pw >= 4: self.son('onde', 0.7, at=hx)
        if not lent: V.flash(1, 0.8)
        V.jit = 0.5 + 0.45 * pw
        self.rig.coup(d, 0.12, f)
        if pw >= 3: self.rig.interet(hx, hy, 0.5 + 0.2 * (pw - 3))
        if pw >= 2: _decor(D, 'choc', hx, hy, 0.7 * f)             # un coup secoue le décor ; les vitres n'éclatent (>= 0.8) qu'à pw 5
        if pw >= 3: _decor(D, 'lumiere', hx, hy, COUL.get(sc, sc), 0.5 * f, 60.0 + 60.0 * f, 6)
        kt = getattr(D, 'kit', None)
        if kt and 'tl' in kt:
            kt['tl']['impacts'].append(dict(image=D.f, temps_s=round(D.f / FPS, 3), attaquant=A.char, cible=V.char, puissance=pw, note='combat2'))

    def frappe(self, A, V, coup=None, pw=2, res='hit', ralenti=None, reaction=None, vite=1.0, recup=None, glisse=85.0, pousse=None,
               scheme=None):
        """UN coup de A sur V, contact au pixel, sans gel. coup = nom du catalogue (None = suivant dans le kit).
        pw 1..5 ; res 'hit' | 'block' (V pare) | 'whiff' (dans le vide) ; ralenti = None | 'leger' | 'moyen' | 'fort' | 'enorme' ;
        reaction = None (selon pw) | 'recul' | 'haut' | 'bas' | 'envol' | 'sol' | 'flotte' | 'aucune' | dict(kind=…, …) ;
        vite = vitesse de l'animation ; recup = images de récupération gardées (None = toutes, 1 = enchaîne tout de suite) ;
        glisse = au-delà de cette distance A fonce d'abord vers V."""
        D, S = self.D, self.S
        mv = coup or self._choix(A, V, pw)
        m = S.move_def(A, mv)
        self._libere(A)
        A.look(V); A.rot = 0.0; A.sx = A.sy = 1.0
        an = A.sh.anim(m['anim'])
        fps = m['fps'] * vite
        pre = max(1, int(round(m['contact'] * FPS / fps)))
        self.rig.meneur = A
        tx, ty = self._contact(A, V, m)[:2]
        if abs(tx - A.x) > glisse or abs(ty - A.y) > glisse:
            yield from self._fonce(A, V, m, marge=glisse * 0.55)
            A.look(V)
        A.play(m['anim'], fps=fps, loop='once')
        self.son('whoosh1' if pw <= 1 else ('whoosh2' if pw <= 3 else 'whoosh3'), 0.5, at=A)
        ralenti = bool(ralenti and res != 'whiff' and self.ralenti(ralenti, at=pre))
        x0, y0 = A.x, A.y
        for i in range(1, pre + 1):
            tx, ty = self._contact(A, V, m)[:2]
            u = ease(i / pre, 'in')
            A.x = x0 + (tx - x0) * u; A.y = y0 + (ty - y0) * u
            yield 1
        # ---- image de contact
        A.t = float(m['contact']); A._set()
        d = A.face
        if res in ('hit', 'block') and V is not None:
            self._libere(V)
            if res == 'hit': self._pose_touche(V, A)
            else:
                V.look(A); self._pose(V, 'guard')
            tx, ty, hx, hy, reach = self._contact(A, V, m)
            A.x, A.y = tx, ty
            hx = A.x + d * (reach - m.get('overlap', 2.0) / 2); hy = A.y + (hy - ty)
            n = S.contact_px(A, an['frames'][m['contact']], an['faces'], A.air, V)
            if n == 0:                                           # portée mesurée trop courte pour CETTE pose de V : A avance
                for k in range(1, 19):                           # pixel par pixel jusqu'à toucher vraiment
                    A.x = tx + d * k
                    n = S.contact_px(A, an['frames'][m['contact']], an['faces'], A.air, V)
                    if n: break
                if n: hx += A.x - tx
                else: A.x = tx
            if n == 0: _avertir(f'image {D.f} : {A.char}.{mv} ne touche pas {V.char} (0 px en commun)')
            D.mark(f'contact_{A.char}_{mv}_{D.f}')
            if res == 'hit':
                self._impact(A, V, hx, hy, pw, scheme or m.get('scheme'), d, lent=bool(ralenti))
                self._reagit(V, d, pw, reaction if pousse is None else dict(kind='recul', dist=pousse, dur=5))
            else:
                self.effet('etincelles', hx, hy, 0.25 + 0.15 * pw, 'white', 0.0 if d > 0 else 180.0)
                self.son('garde' if pw < 4 else 'garde_l', 0.85, at=hx)
                V.jit = 0.6 + 0.3 * pw
                self.rig.coup(d, 0.0, 0.18 * pw)
                if pw >= 3: _decor(D, 'choc', hx, hy, 0.3)
                S.act(V, self._r_recul(V, d, (4 + 5 * pw) if pousse is None else pousse, 6, poussiere=pw >= 3))
        post = int(round((A.nframes() - 1 - m['contact']) * FPS / fps))
        if m.get('end') is not None: post = int(round((m['end'] - m['contact']) * FPS / fps))
        if recup is not None: post = min(post, int(recup))
        yield max(1, post)

    def ruee(self, A, V, coup=None, pw=3, ralenti=None, **kw):
        """A fonce sur V de loin (traînée, poussière, lignes de vitesse) et frappe ; le temps ralentit à l'impact"""
        yield from self.frappe(A, V, coup, pw=pw, ralenti=ralenti, glisse=kw.pop('glisse', 60.0), **kw)

    def combo(self, A, V, coups=None, n=5, pw=1, pw_fin=3, fin=None, ralenti_fin=None, pousse=8.0, vite=1.25, blocs=()):
        """SUITE de coups enchaînés sans pause : chaque coup coupe la récupération du précédent ; A avance, V recule à chaque
        touche. coups = noms du catalogue (None = n coups du kit). blocs = index des coups que V pare. Le dernier coup
        (pw_fin, ralenti_fin) finit par `fin` : None (selon pw_fin) | 'haut' | 'bas' | 'envol' | 'sol' | 'recul'."""
        liste = list(coups) if coups else [None] * int(n)
        for i, mv in enumerate(liste):
            der = i == len(liste) - 1
            if der:
                yield from self.frappe(A, V, mv, pw=pw_fin, ralenti=ralenti_fin, reaction=fin, vite=1.0, recup=3)
            else:
                yield from self.frappe(A, V, mv, pw=pw, res='block' if i in blocs else 'hit', vite=vite, recup=1, pousse=pousse)

    def lanceur(self, A, V, coup=None, pw=3, ralenti=None, hauteur=96.0, suit=True, **kw):
        """coup qui envoie V en l'air ; avec suit=True A bondit aussitôt à sa hauteur (prêt pour combo_aerien / smash)"""
        mv = coup or A.c2['lanceur']
        yield from self.frappe(A, V, mv, pw=pw, ralenti=ralenti, reaction=dict(kind='haut', hauteur=hauteur, **kw), recup=2)
        if suit: yield from self.rejoint(A, V)

    def rejoint(self, A, V, dur=8, ecart=26.0):
        """A rejoint V en l'air (saut / vol / boule selon le perso), à sa hauteur, à portée de coup"""
        self._libere(A)
        self.rig.meneur = V
        role = 'fly' if (A.c2['vole'] and self.a_role(A, 'fly')) else 'jump'
        self._joue(A, role, fps=16, air=True, loop='once')
        self.son('whoosh2', 0.5, at=A)
        self.effet('poussiere', A.x, self.sol, 0.45, sens=0); _decor(self.D, 'choc', A.x, self.sol, 0.3)
        self._trainee(A, dur, 3, 0.35)
        x0, y0 = A.x, A.y
        for i in range(1, int(dur) + 1):
            u = ease(i / dur, 'out')
            tx = V.x - sgn(V.x - x0 if abs(V.x - x0) > 1 else A.face) * ecart
            A.x = x0 + (tx - x0) * u; A.y = y0 + (V.y - y0) * u
            A.look(V)
            yield 1

    def combo_aerien(self, A, V, coups=None, n=4, pw=1, pousse=7.0, vite=1.25, **kw):
        """combo en l'air (V suspendu) : chaque touche le pousse un peu, A le suit ; à finir par C.smash ou C.projection"""
        liste = list(coups) if coups else [None] * int(n)
        for mv in liste:
            yield from self.frappe(A, V, mv, pw=pw, vite=vite, recup=1, reaction=dict(kind='flotte', dx=pousse, dy=3.0, tenue=8), **kw)

    def smash(self, A, V, coup=None, pw=4, ralenti='fort', angle=58.0, retombe=True, **kw):
        """A écrase V vers le sol (ralenti, cratère, débris, rebond) puis retombe"""
        mv = coup or (A.c2['smash'] if (V.y > self.sol + 14) else None)
        yield from self.frappe(A, V, mv, pw=pw, ralenti=ralenti, reaction=dict(kind='bas', angle=angle, **kw), recup=3)
        self.rig.meneur = V
        if retombe: yield from self.retombe(A)

    def projection(self, A, V, coup=None, pw=4, ralenti='moyen', vx=30.0, fin='sol', mur=None, **kw):
        """gros coup qui PROJETTE V très loin (la caméra file avec lui) ; rend la main dès la fin du geste : enchaîner par
        C.ruee / C.teleport pour le cueillir, ou `yield from C.attendre(V)`."""
        yield from self.frappe(A, V, coup, pw=pw, ralenti=ralenti, reaction=dict(kind='envol', vx=vx, fin=fin, mur=mur, **kw), recup=4)
        self.rig.meneur = V

    def esquive(self, V, A, coup=None, sens='arriere', dist=46.0, vite=1.0):
        """A frappe, V ESQUIVE au dernier moment (rémanence) : sens 'arriere' (bond en arrière) | 'dos' (passe dans le dos)"""
        D, S = self.D, self.S
        mv = coup or self._choix(A, V, 2)
        m = S.move_def(A, mv)
        fps = m['fps'] * vite
        pre = max(1, int(round(m['contact'] * FPS / fps)))
        def fuit():
            yield max(0, pre - 2)
            self._libere(V)
            V.trail_n = 5; V.trail_alpha = 0.55; V.trail_step = 1
            d = sgn(V.x - A.x)
            self.son('whoosh1', 0.6, at=V)
            x0 = V.x
            if sens == 'dos':
                x1 = A.x - d * (dist * 0.6)
                self._pose(V, 'skid')
            else:
                x1 = V.x + d * dist
                self._pose(V, 'skid')
            for i in range(1, 6):
                V.x = self._borne(x0 + (x1 - x0) * ease(i / 5, 'out3'))
                yield 1
            V.look(A); V.trail_n = 0
            self._pose(V, 'guard')
        t = D.go(fuit())
        yield from self.frappe(A, V, mv, pw=2, res='whiff', vite=vite, recup=2, glisse=9999.0)
        yield from D.join(t)

    def contre(self, V, A, coup=None, pw=3, ralenti=None, **kw):
        """V contre-attaque aussitôt (après une esquive ou une parade)"""
        yield from self.frappe(V, A, coup, pw=pw, ralenti=ralenti, **kw)

    def teleport(self, A, x=None, y=None, derriere=None, devant=None, au_dessus=None, ecart=None, vide=2, scheme=None):
        """A disparaît et réapparaît : en (x, y), dans le DOS de `derriere`, face à `devant`, ou au-dessus de `au_dessus`"""
        D = self.D
        self._libere(A)
        sc = scheme or A.c2['scheme']
        self.effet('teleport', A.x, A.y + A.mid, 0.6, sc, 0.0, pieds=A.y, h=A.sh.stand_h, sens=1)
        self.son('tp_out', 0.7, at=A)
        A.visible = False
        yield max(1, int(vide))
        cible = derriere or devant or au_dessus
        nx, ny = (A.x if x is None else x), (A.y if y is None else y)
        if derriere is not None:
            e = ecart if ecart is not None else derriere.sh.hw + A.sh.hw + 14
            nx = derriere.x + sgn(derriere.x - A.x) * e; ny = derriere.y if y is None else y
        elif devant is not None:
            e = ecart if ecart is not None else devant.sh.hw + A.sh.hw + 22
            nx = devant.x - sgn(devant.x - A.x) * e; ny = devant.y if y is None else y
        elif au_dessus is not None:
            nx = au_dessus.x; ny = au_dessus.y + (ecart if ecart is not None else 60.0)
        A.warp(self._borne(nx), max(self.sol, ny))
        A.visible = True
        if cible is not None: A.look(cible)
        if A.y > self.sol + 6: self._joue(A, 'fly' if A.c2['vole'] else 'jump', air=True)
        else: self._pose(A, 'guard', air=False)
        self.effet('teleport', A.x, A.y + A.mid, 0.6, sc, 0.0, pieds=A.y, h=A.sh.stand_h, sens=-1)
        self.son('tp_in', 0.7, at=A)

    def clash(self, A, B, coupA=None, coupB=None, pw=3, ralenti='fort', recul=64.0, vitesse=None):
        """les deux foncent l'un sur l'autre et leurs coups SE RENCONTRENT : onde de choc, ralenti, les deux reculent en dérapant"""
        D, S = self.D, self.S
        self._libere(A); self._libere(B)
        mA = S.move_def(A, coupA or self._choix(A, B, pw)); mB = S.move_def(B, coupB or self._choix(B, A, pw))
        A.look(B); B.look(A)
        rA, hA = self._portee(A, mA); rB, hB = self._portee(B, mB)
        preA = max(1, int(round(mA['contact'] * FPS / mA['fps']))); preB = max(1, int(round(mB['contact'] * FPS / mB['fps'])))
        pre = max(preA, preB)
        ecart = rA + rB - 2.0
        self.rig.meneur = None
        # 1) course l'un vers l'autre
        va = vitesse or A.c2['vitesse']; vb = vitesse or B.c2['vitesse']
        if abs(B.x - A.x) > ecart + (va + vb) * 0.5 * pre + 10:
            for a in (A, B):
                a.y = self.sol; self._joue(a, 'run', fps=26, loop='loop', air=False)
                a.trail_n = 4; a.trail_alpha = 0.4; a.trail_step = 1
                self.effet('poussiere', a.x, self.sol, 0.5, sens=-a.face)
            self.son('dash', 0.6, at=A); self.son('dash', 0.5, at=B)
            k = 0
            while abs(B.x - A.x) > ecart + (va + vb) * 0.5 * pre and k < 150:
                A.x += A.face * va; B.x += B.face * vb
                if k % 3 == 1:
                    for a in (A, B): self.effet('poussiere', a.x - a.face * 6, self.sol, 0.25, sens=-a.face)
                k += 1
                yield 1
        # 2) les deux coups partent pour toucher à la même image
        xm = (A.x + B.x) / 2
        fa = xm - A.face * (ecart / 2 + (rA - rB) / 2); fb = xm - B.face * (ecart / 2 + (rB - rA) / 2)
        xa0, xb0 = A.x, B.x
        self.ralenti(ralenti, at=pre)
        self.son('whoosh3', 0.6, at=xm)
        for i in range(1, pre + 1):
            if i == pre - preA + 1: A.play(mA['anim'], fps=mA['fps'], loop='once')
            if i == pre - preB + 1: B.play(mB['anim'], fps=mB['fps'], loop='once')
            u = ease(i / pre, 'in')
            A.x = xa0 + (fa - xa0) * u; B.x = xb0 + (fb - xb0) * u
            yield 1
        A.t = float(mA['contact']); A._set(); B.t = float(mB['contact']); B._set()
        A.trail_n = B.trail_n = 0
        hx = A.x + A.face * (rA - 1.0); hy = self.sol + (hA + hB) / 2
        f = FORCE.get(pw + 1, 1.3)
        self.effet('choc', hx, hy, f, 'white', 0.0); self.effet('onde', hx, hy, f, 'white', 0.0)
        self.effet('etincelles', hx, hy, f, A.c2['scheme'], 180.0); self.effet('etincelles', hx, hy, f, B.c2['scheme'], 0.0)
        self.effet('onde', hx, self.sol, 0.8, sol=True)
        self.son('coup4', 1.0, at=hx, coup=4); self.son('garde_l', 0.8, at=hx); self.son('onde', 0.8, at=hx)
        self.rig.coup(0.0, 0.4, 1.0); self.rig.interet(hx, hy, 0.9)
        A.jit = B.jit = 2.0
        _decor(D, 'choc', hx, hy, 1.0); _decor(D, 'lumiere', hx, hy, '#ffffff', 0.8, 140.0, 8)
        _decor(D, 'degat', hx, 'fissure', 20.0)
        D.mark(f'clash_{D.f}')
        yield 3
        # 3) les deux sont repoussés
        def repousse(a):
            self._pose(a, 'skid', air=False)
            self._sillage(a, 12, 2, 0.4)
            x0 = a.x
            for i in range(1, 13):
                a.x = self._borne(x0 - a.face * recul * ease(i / 12, 'out3'))
                yield 1
            self._pose(a, 'guard', air=False)
        self.son('glisse', 0.6, at=hx)
        t1 = S.act(A, repousse(A)); t2 = S.act(B, repousse(B))
        yield from D.join(t1, t2)

    def rafale(self, A, B, dur=44, pw=1, vite=1.9, fin=None, coupsA=None, coupsB=None):
        """ÉCHANGE à très haute vitesse : A et B frappent à tour de rôle, chacun pare le coup de l'autre (étincelles, flous).
        fin = None | 'A' / 'B' (celui-là place un vrai coup à la fin) | 'clash'."""
        D = self.D
        t0 = D.now_s(); i = 0
        for a in (A, B):
            a.trail_n = 3; a.trail_alpha = 0.35; a.trail_step = 1
        e = self.effet('vent', 0, 0, 0.5, 'white', 0.0, dur=int(dur))
        self.rig.serre = 1.12
        while D.now_s() - t0 < dur:
            X, Y = (A, B) if i % 2 == 0 else (B, A)
            lst = coupsA if X is A else coupsB
            mv = lst[(i // 2) % len(lst)] if lst else None
            yield from self.frappe(X, Y, mv, pw=pw, res='block', vite=vite, recup=1, pousse=3.0, glisse=70.0)
            i += 1
        for a in (A, B): a.trail_n = 0
        self.rig.serre = 1.0
        if fin == 'clash': yield from self.clash(A, B)
        elif fin in ('A', 'B'):
            X, Y = (A, B) if fin == 'A' else (B, A)
            yield from self.frappe(X, Y, None, pw=3, recup=3)

    def homing(self, A, V, n=3, pw=2, coup='homing_attack', ralenti_fin=None, fin=None):
        """HOMING ATTACK (Evan seulement) : n rebonds en boule sur V, sans pause ; le dernier finit par `fin`"""
        if not A.c2['homing']: raise ValueError(f'homing attack = Evan seulement (pas {A.char})')
        for i in range(int(n)):
            der = i == n - 1
            d = sgn(V.x - A.x)
            yield from self.saut(A, x=V.x - d * 46, y=V.y + 44, h=14.0, dur=int(_clamp(abs(V.x - A.x) / 22.0, 6, 16)), boule=True,
                                 atterrit=False)
            yield from self.frappe(A, V, coup, pw=(pw + 1 if der else pw), vite=1.35, recup=1, glisse=9999.0,
                                   ralenti=ralenti_fin if der else None,
                                   reaction=(fin if der else (dict(kind='flotte', dx=8, dy=2, tenue=10) if V.y > self.sol + 6 else None)))

    # ---------------------------------------------------------------------------------------- énergie
    def aura(self, A, scheme=None, dur=90, niveau=1.0):
        """aura attachée au perso -> effets (à arrêter par C.stop(effets))"""
        sc = scheme or A.c2['scheme']
        e = self.effet('aura', 0, 0, niveau, sc, 0.0, attach=A, dur=int(dur))
        return e if isinstance(e, list) else [e]

    def stop(self, es, fondu=6):
        for e in (es or []): self.D.stop_fx(e, fondu)

    def charge(self, A, dur=36, scheme=None, niveau=1.0, pose=True, garde_aura=False):
        """A concentre son énergie : aura, poussière soufflée, débris qui se soulèvent, sol qui gronde, cadre qui tremble"""
        D = self.D
        sc = scheme or A.c2['scheme']
        self._libere(A)
        if pose: self._pose(A, 'charge')
        es = self.aura(A, sc, dur + (100000 if garde_aura else 8), niveau)
        self.son('charge', 0.8, at=A, dur=dur / FPS + 0.4, fo=0.3)
        self.son('grondement', 0.5, at=A, dur=dur / FPS + 0.5, fi=0.2, fo=0.4)
        self.rig.meneur = A
        for i in range(int(dur)):
            u = i / max(1, dur - 1)
            self.rig.trem = 0.25 + 0.75 * u * niveau
            self.rig.serre = 1.0 + 0.10 * u
            if i % 6 == 0:
                self.effet('onde', A.x, self.sol, 0.3 + 0.4 * u, sol=True)
                self.effet('poussiere', A.x - 14, self.sol, 0.3 + 0.4 * u, sens=-1); self.effet('poussiere', A.x + 14, self.sol, 0.3 + 0.4 * u, sens=1)
                _decor(D, 'choc', A.x, self.sol, 0.2 + 0.3 * u)
                _decor(D, 'lumiere', A.x, A.y + A.mid, COUL.get(sc, sc), 0.4 + 0.5 * u, 120.0, 7)
            if i % 9 == 4: self.effet('debris', A.x, self.sol + 2, 0.25 + 0.3 * u)
            if i % 11 == 7: self.effet('eclair', A.x, A.y + A.mid, 0.4 + 0.5 * u, sc, 0.0)
            yield 1
        self.rig.trem = 0.0; self.rig.serre = 1.0
        if garde_aura: A.c2['aura'] = es
        return es

    def explosion(self, x, y, force=1.0, scheme='fire'):
        D = self.D
        self.effet('explosion', x, y, force, scheme, 0.0)
        self.son('explosion1' if force < 0.6 else ('explosion2' if force < 1.2 else 'explosion3'), 1.0, at=x)
        self.rig.coup(0.0, 0.3, min(1.0, force)); self.rig.interet(x, y, 0.6)
        if y < self.sol + 40 * force:
            self.effet('debris', x, self.sol + 3, force); self.effet('poussiere', x, self.sol, force, sens=0)
            _decor(D, 'degat', x, 'brulure', 24.0 * force)
        _decor(D, 'choc', x, y, min(1.0, force)); _decor(D, 'lumiere', x, y, COUL.get(scheme, scheme), 1.0, 220.0 * force, 10)

    def _bouche(self, A):
        """point d'où part l'énergie : le point le plus en avant de la pose actuelle (mains, canon)"""
        lr, lh = A.sh.lead_point(A.gk, A.faces, A.air)
        return A.x + A.face * (lr + 2.0), A.y + lh

    def _maj_faisceau(self, e, x, y, x2, y2):
        es = e if isinstance(e, list) else [e]
        ang = math.degrees(math.atan2(y2 - y, x2 - x)); ln = math.hypot(x2 - x, y2 - y)
        for q in es:                                              # clés des deux familles d'effets (film 1 : x, y, ang, ln ; r_ : x0…y1)
            self.D.fx_set(q, x=x, y=y, x2=x2, y2=y2, x0=x, y0=y, x1=x2, y1=y2, ang=ang, ln=ln)

    def rayon(self, A, V=None, dur=40, scheme=None, largeur=9.0, touche=True, pousse=150.0, fin='envol', portee=1500.0, pw=4,
              pose=True, explose=True):
        """RAYON d'énergie (type kamehameha) de A vers V pendant dur images. touche=True : V encaisse en garde, repoussé de
        `pousse` px (étincelles, poussière), puis explosion et `fin` ('envol' | 'sol' | 'recul' | 'aucune'). touche=False : le
        rayon passe (V a esquivé / n'est pas là). Enchaîner après C.charge."""
        D, S = self.D, self.S
        sc = scheme or A.c2['scheme']
        self._libere(A)
        if V is not None: A.look(V)
        if pose: self._pose(A, 'rayon')
        d = A.face
        ox, oy = self._bouche(A)
        def bout():
            if V is not None and touche:
                ext = V.sh.extent_toward(V.gk, V.faces, V.air, oy - V.y, -d * V.face) or V.sh.hw
                return V.x - d * ext * 0.6, oy + (V.y + V.mid - oy) * 0.5
            if V is not None: return ox + d * portee, oy + (V.y + V.mid - oy) * 0.2
            return ox + d * portee, oy
        x2, y2 = bout()
        e = self.effet('faisceau', ox, oy, 1.0, sc, math.degrees(math.atan2(y2 - oy, x2 - ox)), x2=x2, y2=y2, largeur=largeur, dur=int(dur))
        self.son('rayon', 0.9, at=A, dur=dur / FPS + 0.3, fo=0.25); self.son('souffle', 0.8, at=A); self.son('grondement', 0.5, dur=dur / FPS + 0.3, fo=0.3)
        self.rig.coup(-d, 0.0, 0.5)
        self.rig.meneur = V if (V is not None and touche) else A
        if V is not None and touche:
            self._libere(V); V.look(A); self._pose(V, 'guard')
        ax0 = A.x; vx0 = V.x if V is not None else 0.0
        for i in range(int(dur)):
            u = (i + 1) / dur
            self.rig.trem = 0.8
            A.x = ax0 - d * 7.0 * ease(min(1.0, u * 3), 'out')                  # recul du tireur
            ox, oy = self._bouche(A)
            if V is not None and touche:
                V.x = self._borne(vx0 + d * pousse * ease(u, 'out'))
                V.jit = 1.2
            x2, y2 = bout()
            self._maj_faisceau(e, ox, oy, x2, y2)
            if i % 2 == 0 and V is not None and touche:
                self.effet('etincelles', x2, y2, 0.6, sc, 180.0 if d > 0 else 0.0, spread=120)
                self.effet('poussiere', V.x, self.sol, 0.35, sens=d)
            if i % 5 == 0:
                _decor(D, 'lumiere', (ox + x2) / 2, oy, COUL.get(sc, sc), 0.9, abs(x2 - ox) / 2 + 80.0, 6)
                self.effet('poussiere', ox + d * 20, self.sol, 0.3, sens=d)
            yield 1
        self.rig.trem = 0.0
        self.stop(e if isinstance(e, list) else [e], 3)
        _decor(D, 'degat', (ox + x2) / 2, 'brulure', abs(x2 - ox) / 2)
        if V is not None and touche:
            if explose: self.explosion(x2, y2, 1.0, sc)
            self._pose_touche(V, A)
            self._reagit(V, d, pw, fin)
        self._pose(A, 'guard')

    def duel_rayons(self, A, B, dur=90, profil=((0.0, 0.5), (0.35, 0.38), (0.7, 0.62), (1.0, 0.5)), gagnant=None, schemes=None,
                    largeur=9.0, fin='envol', pw=5):
        """DUEL DE RAYONS : les deux rayons se rencontrent en un point qui avance / recule selon `profil` = ((temps 0..1,
        position 0 = sur A … 1 = sur B), …). gagnant = A | B (son rayon finit par tout emporter : explosion, `fin`) | None
        (explosion au milieu, les deux sont repoussés)."""
        D = self.D
        sa = (schemes or (A.c2['scheme'], B.c2['scheme']))[0]; sb = (schemes or (A.c2['scheme'], B.c2['scheme']))[1]
        for a, o in ((A, B), (B, A)):
            self._libere(a); a.look(o); self._pose(a, 'rayon')
        self.rig.meneur = None
        def frac(u):
            pts = list(profil)
            for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
                if u <= t1: return v0 + (v1 - v0) * ease((u - t0) / max(1e-6, t1 - t0), 'io')
            return pts[-1][1]
        ax, ay = self._bouche(A); bx, by = self._bouche(B)
        f0 = frac(0.0)
        px, py = ax + (bx - ax) * f0, ay + (by - ay) * f0
        ed = None
        if self.realiste and 'r_duel' in _fx.FX:                  # un seul effet : deux rayons + boule de collision
            ed = D.fx('r_duel', int(dur) + 12, 'over', xa=ax, ya=ay, xb=bx, yb=by, u=f0, couleur_a=COUL.get(sa, sa),
                      couleur_b=COUL.get(sb, sb), largeur=largeur, sol=self.sol)
            ea = eb = eo = []
        else:
            ea = self.effet('faisceau', ax, ay, 1.0, sa, 0.0, x2=px, y2=py, largeur=largeur, dur=int(dur) + 12)
            eb = self.effet('faisceau', bx, by, 1.0, sb, 180.0, x2=px, y2=py, largeur=largeur, dur=int(dur) + 12)
            eo = self.effet('boule', px, py, 1.0, 'white', 0.0, rayon=largeur * 1.6, dur=int(dur) + 12)
        self.son('rayon', 0.9, at=A, dur=dur / FPS + 0.6, fo=0.3); self.son('rayon_arc', 0.6, dur=dur / FPS + 0.5, fo=0.3)
        self.son('grondement', 0.7, dur=dur / FPS + 0.6, fo=0.4); self.son('souffle', 0.8, at=px)
        xa0, xb0 = A.x, B.x
        tot = int(dur) + (10 if gagnant is not None else 0)
        for i in range(tot):
            u = min(1.0, (i + 1) / dur)
            f = frac(u)
            if i >= dur and gagnant is not None:                                # le rayon du gagnant emporte tout
                w = ease((i - dur + 1) / 10.0, 'in')
                f = f + ((1.0 if gagnant is A else 0.0) - f) * w
            self.rig.trem = 0.7 + 0.3 * u
            A.x = xa0 - A.face * 5.0 * min(1.0, u * 3); B.x = xb0 - B.face * 5.0 * min(1.0, u * 3)
            A.jit = B.jit = 0.8
            ax, ay = self._bouche(A); bx, by = self._bouche(B)
            px, py = ax + (bx - ax) * f, ay + (by - ay) * f
            if ed is not None: D.fx_set(ed, xa=ax, ya=ay, xb=bx, yb=by, u=f)
            else:
                self._maj_faisceau(ea, ax, ay, px, py); self._maj_faisceau(eb, bx, by, px, py)
                for q in (eo if isinstance(eo, list) else [eo]): D.fx_set(q, x=px, y=py)
            self.rig.interet(px, py, 0.35)
            if i % 2 == 0: self.effet('etincelles', px, py, 0.8, sa if i % 4 == 0 else sb, 90.0, spread=360)
            if i % 7 == 0:
                self.effet('onde', px, py, 0.5, 'white', 0.0)
                self.effet('poussiere', px, self.sol, 0.5, sens=0)
                _decor(D, 'lumiere', px, py, '#ffffff', 1.0, 200.0, 8); _decor(D, 'choc', px, py, 0.4)
            if i % 9 == 3:
                self.effet('eclair', px, py, 0.8, 'white', 0.0); self.effet('debris', px, self.sol + 2, 0.4)
            yield 1
        self.rig.trem = 0.0
        for e in (ea, eb, eo, [ed] if ed is not None else []): self.stop(e if isinstance(e, list) else [e], 3)
        self.ralenti('moyen', at=0)
        if gagnant is not None:
            perd = B if gagnant is A else A
            d = sgn(perd.x - gagnant.x)
            self.explosion(perd.x, perd.y + perd.mid, 1.4, sa if gagnant is A else sb)
            self._pose_touche(perd, gagnant)
            self._reagit(perd, d, pw, fin)
            self._pose(gagnant, 'guard')
            self.rig.meneur = perd
        else:
            self.explosion(px, py, 1.4, 'white')
            for a in (A, B):
                self._pose(a, 'skid', air=False)
                self.S.act(a, self._r_recul(a, -a.face, 70.0, 14, poussiere=True))

    def boules(self, A, V, n=4, scheme=None, intervalle=5, vitesse=15.0, pw=2, esquives=(), rayon=5.0, pose=True):
        """salve de n BOULES d'énergie de A vers V ; esquives = index des boules que V évite (elles explosent plus loin)"""
        D = self.D
        sc = scheme or A.c2['scheme']
        self._libere(A); A.look(V)
        if pose: self._pose(A, 'rayon')
        ts = []
        for k in range(int(n)):
            ox, oy = self._bouche(A)
            self.son('tir' if A.c2.get('matiere') == 'metal' else 'whoosh1', 0.6, at=A)
            self.effet('lueur', ox, oy, 0.4, sc, 0.0, dur=4)
            ts.append(D.go(self._projectile(A, V, ox, oy, sc, vitesse, pw, k in esquives, rayon), 'fx'))
            yield int(intervalle)
        yield from D.join(*ts)
        self._pose(A, 'guard')

    def _projectile(self, A, V, x, y, sc, vit, pw, rate, r):
        D = self.D
        d = sgn(V.x - x)
        e = self.effet('boule', x, y, 0.6, sc, 0.0, rayon=r, dur=240)
        es = e if isinstance(e, list) else [e]
        k = 0
        tx, ty = V.x, V.y + V.mid
        if rate:
            self._libere(V)
            def evite():
                yield max(1, int(abs(V.x - x) / vit) - 4)
                V.trail_n = 4; V.trail_alpha = 0.5; V.trail_step = 1
                self._joue(V, 'jump', fps=16, air=True, loop='once')
                y0 = V.y
                for i in range(1, 11):
                    u = i / 10
                    V.y = y0 + 34.0 * 4 * u * (1 - u)
                    yield 1
                V.y = y0; V.trail_n = 0
                self._pose(V, 'guard', air=False)
            self.S.act(V, evite())
        while k < 200:
            if not rate: tx, ty = V.x, V.y + V.mid
            dx, dy = tx - x, ty - y
            dist = math.hypot(dx, dy)
            if dist <= vit:
                x, y = tx, ty; break
            x += dx / dist * vit; y += dy / dist * vit
            if rate: tx += d * vit                                # la boule manquée continue tout droit
            for q in es: D.fx_set(q, x=x, y=y)
            k += 1
            if rate and k > abs(V.x - A.x) / vit + 8: break
            yield 1
        self.stop(es, 0)
        if rate:
            self.explosion(x, max(self.sol + 4, y - 10), 0.35, sc)
        else:
            self.effet('choc', x, y, FORCE.get(pw, 0.5), sc, 0.0 if d > 0 else 180.0)
            self.effet('explosion', x, y, 0.3, sc, 0.0, r=2.2 * r, debris=0)   # petite : la cible reste lisible
            self.son('explosion1', 0.8, at=x)
            self.rig.coup(d, 0.0, 0.35)
            _decor(D, 'choc', x, y, 0.4); _decor(D, 'lumiere', x, y, COUL.get(sc, sc), 0.7, 90.0, 5)
            self._pose_touche(V, A)
            self._reagit(V, d, min(pw, 2))

    def transformation(self, A, dur=50, scheme='gold', change=None, niveau=1.4, ralenti=True):
        """TRANSFORMATION : longue charge, puis éclat (flash, onde, débris, souffle) ; `change()` est appelé à l'éclat (la
        scène y change la planche : C.devient(A, 'supermetallix')). L'aura reste (A.c2['aura'], à arrêter par C.stop)."""
        D = self.D
        yield from self.charge(A, dur, scheme, niveau, garde_aura=False)
        x, y = A.x, A.y + A.mid
        D.flash(7, alpha=0.9)
        if change: change()
        if ralenti: self.ralenti('moyen', at=0)
        self.effet('onde', x, y, 1.3, scheme, 0.0); self.effet('onde', x, self.sol, 1.3, sol=True)
        self.effet('debris', x, self.sol + 2, 1.0); self.effet('poussiere', x - 20, self.sol, 1.0, sens=-1); self.effet('poussiere', x + 20, self.sol, 1.0, sens=1)
        self.effet('eclair', x, y, 1.0, scheme, 0.0)
        self.son('explosion2', 0.9, at=x); self.son('onde', 0.9, at=x); self.son('aura', 0.5, at=x, dur=4.0, fo=1.0)
        self.rig.coup(0.0, 0.5, 1.0)
        _decor(D, 'choc', x, y, 1.0); _decor(D, 'lumiere', x, y, COUL.get(scheme, scheme), 1.0, 320.0, 14)
        _decor(D, 'degat', x, 'fissure', 40.0)
        A.c2['aura'] = self.aura(A, scheme, 100000, niveau)
        A.c2['scheme'] = scheme
        yield 6
        return A.c2['aura']

    # ---------------------------------------------------------------------------------------- pause
    def epuise(self, *acteurs, dur=0, pose=True):
        """PAUSE : les persos soufflent (image fixe), la caméra se calme et pousse lentement. Le seul moment où le combat
        s'arrête : c'est là qu'on place les répliques (voir COMBAT2.md). Reprendre par C.reprise()."""
        for a in acteurs:
            self._libere(a)
            if a.y > self.sol + 1: a.y = self.sol
            a.air = False
            if pose: self._pose(a, 'essouffle', air=False)
        if len(acteurs) >= 2: acteurs[0].look(acteurs[1]); acteurs[1].look(acteurs[0])
        self.rig.calme = True; self.rig.meneur = None; self.rig.serre = 1.08; self.rig.trem = 0.0
        if acteurs: self.rig._repli = acteurs[0]
        if dur: yield int(dur)

    def reprise(self):
        self.rig.calme = False; self.rig.serre = 1.0

    def jusqua(self, image):
        """attend l'image RÉELLE `image` du film (ex. un temps fort de la musique à 12,4 s : int(12.4 * 30)) avant d'enchaîner"""
        while self.D.f < int(image): yield 1


DUR = dict(choc=12, onde=16, poussiere=26, debris=34, etincelles=14, fissure=1, cratere=1, faisceau=30, boule=30, aura=60, eclair=8,
           trainee=20, lueur=10, teleport=12, explosion=36, vent=12, feu=18, cristal=26, ombre=26)
COUCHE = dict(onde='over', poussiere='over', aura='under', trainee='under', vent='screen', lueur='over')
