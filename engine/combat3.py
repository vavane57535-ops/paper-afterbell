# -*- coding: utf-8 -*-
"""COMBAT3 — combats du film 3 (guide : engine/COMBAT3.md). S'ajoute à combat2 (toutes ses briques restent valables).

Demandes de l'utilisateur : « angle rapproché, suivi de caméra, sprite reconstruit », « un effet de 3D, dans le genre du 2,5D »,
« beaucoup trop répétitif », « refais les sfx » (bruitages Dragon Ball Z fournis), plus jamais de perso à l'envers ni de tête
volante. Ici :
  * RÉAL (caméra) : des VALEURS DE PLAN (PE … TGP), des COUPES franches dans le mouvement, un suivi au ressort, la hauteur de
    caméra (plongée / contre-plongée), le cadre penché, et un découpage AUTOMATIQUE (armé, impact, retour) qui varie tout seul.
  * 2,5D : les persos se déplacent aussi en PROFONDEUR (a.d) ; la caméra cadre un sujet au loin comme un sujet proche.
  * PANTINS (engine/pantin.py) : les coups inventés sont des animations « p_… » du catalogue : C.frappe(A, V, 'p_crochet').
  * IMAGE D'IMPACT : fond blanc, silhouettes noires, 2 images.
  * SONS : groupes remplacés par les bruitages DBZ de l'utilisateur ; les longs souffles (« aspirateur ») sont retirés.
"""
import math
import numpy as np
import cv2
from .director import FPS, ease
from .gfx import W, H, hexc
from . import combat2, pantin, sprites
from .fx import fx as _fxdef
from .combat2 import _clamp, _ressort, _decor, FORCE, COUL
from .moves import sgn

DCAM = 300.0                                    # distance de la caméra (même valeur que le rendu / decor2)
# valeur de plan -> zoom (un perso de 33 px occupe : PE 11 % de la hauteur, PL 17 %, PD 24 %, PM 35 %, PR 49 %, PP 70 % (en pied),
# GP = tête et épaules, TGP = le visage)
VAL = dict(PE=3.6, PL=5.5, PD=8.0, PM=11.5, PR=16.0, PP=23.0, GP=36.0, TGP=54.0)
CADRE = dict(pieds=0.18, corps=0.50, buste=0.62, tete=0.70)


def _d(*noms):
    return ['dbz/' + n for n in noms]


# bruitages du film 3 : ceux de l'utilisateur (assets/sfx/dbz) ; [] = groupe supprimé (frottements et souffles longs)
SONS3 = {
    'coup1': _d('coups/coup_leger_02', 'coups/coup_moyen_10', 'coups/coup_leger_01', 'coups/coup_moyen_09', 'coups/coup_moyen_08'),
    'coup2': _d('coups/coup_moyen_03', 'coups/coup_moyen_04', 'coups/coup_moyen_05', 'coups/coup_moyen_06', 'coups/coup_moyen_07',
                'coups/coup_moyen_01', 'coups/coup_moyen_02'),
    'coup3': _d('coups/coup_lourd_03', 'coups/coup_lourd_04', 'coups/coup_lourd_05', 'coups/coup_lourd_06', 'coups/coup_lourd_01',
                'coups/coup_lourd_02'),
    'coup4': _d('coups/coup_tres_lourd_02', 'coups/coup_tres_lourd_01', 'explosion/explosion_petite_03'),
    'rafale': _d('rafale/rafale_coups_02', 'rafale/rafale_coups_01', 'rafale/rafale_coups_04', 'rafale/rafale_coups_03'),
    'dash': _d('whoosh/dash_02', 'whoosh/dash_01', 'envol/envol_01', 'whoosh/dash_04'),
    'whoosh1': _d('whoosh/dash_03', 'divers/souffle_bref_01', 'whoosh/whoosh_01') + combat2._serie('combat/whoosh/whoosh_tres_court', 7),
    'whoosh2': _d('whoosh/whoosh_moyen_01', 'whoosh/whoosh_01', 'whoosh/dash_03') + combat2._serie('combat/whoosh/whoosh_rapide', 6),
    'whoosh3': _d('whoosh/souffle_aigu_01', 'whoosh/whoosh_moyen_01', 'divers/souffle_bref_02'),
    'sol': _d('sol/impact_sourd_01', 'sol/atterrissage_01', 'explosion/explosion_petite_11', 'explosion/explosion_petite_06'),
    'chute': _d('sol/impact_sourd_01', 'sol/atterrissage_01'),
    'atterrit': _d('sol/impact_sourd_01'),
    'mur': _d('explosion/explosion_petite_03', 'explosion/explosion_petite_05', 'explosion/explosion_petite_07'),
    'debris': _d('sol/fracas_01', 'sol/fracas_02', 'divers/crepitement_01', 'divers/crepitement_02', 'divers/crepitement_03'),
    'craque': _d('sol/fracas_02', 'sol/fracas_01'),
    'glisse': [], 'souffle': [],
    'onde': _d('divers/souffle_bref_02', 'divers/souffle_bref_01'),
    'charge': _d('charge/charge_montee_05', 'charge/charge_montee_03', 'charge/charge_montee_02'),
    'aura': _d('aura/aura_pulsee_02'),
    'explosion1': _d('explosion/explosion_petite_01', 'explosion/explosion_petite_04', 'explosion/explosion_petite_05',
                     'explosion/explosion_petite_09', 'explosion/explosion_petite_10'),
    'explosion2': _d('explosion/explosion_moyenne_02', 'explosion/explosion_moyenne_03', 'explosion/explosion_moyenne_06',
                     'explosion/explosion_moyenne_09', 'explosion/explosion_moyenne_10'),
    'explosion3': _d('explosion/explosion_enorme_01', 'explosion/explosion_moyenne_05'),
    'grondement': _d('sol/grondement_02', 'sol/grondement_07', 'sol/grondement_06'),
    'eclair': _d('divers/crepitement_01', 'divers/crepitement_02'),
    'rayon': _d('rayon/rayon_tenue_05', 'rayon/rayon_tenue_01'), 'rayon_arc': _d('aura/aura_electrique_01'),
    'tir': _d('tir/tir_boule_03', 'tir/tir_boule_05', 'tir/tir_energie_01'),
    'garde': _d('divers/choc_tenu_01') + combat2._serie('combat/parades/parade_garde', 6),
}


# ================================================================================================= caméra : le RÉAL
class Real(combat2.Rig):
    """Réalisateur. Sans plan imposé : plan à deux serré qui suit (zmin..zmax), dont l'angle change à chaque retour.
    C.plan('PR', A, …) impose un plan (coupe franche) ; dur=N : c'est un INSERT de N images, puis retour au plan précédent."""

    VAR = [dict(k=1.0, hc=None, roll=0.0), dict(k=1.18, hc=12.0, roll=-1.5), dict(k=0.90, hc=64.0, roll=0.0),
           dict(k=1.10, hc=None, roll=2.0), dict(k=0.96, hc=20.0, roll=0.0), dict(k=1.25, hc=None, roll=-2.0)]

    def __init__(self, C, zmin=10.5, zmax=15.0, coupe=True):
        cam = C.D.cam
        self.p = None; self.var = 0; self.f_coupe = -999; self.journal = []
        self.hc0 = (cam.hc_base, cam.auto_hc); self.hc = cam.hc_base; self.vhc = 0.0
        self.decoupe = True              # découpage automatique (armé / impact) quand aucun plan n'est imposé
        self.k_imp = 0; self.foc = 0.0
        super().__init__(C, zmin, zmax, coupe)
        self.padx, self.pady = 22.0, 20.0                # marges du plan à deux : serré

    # ---- plans
    def plan(self, val=None, *sur, coupe=True, cadre='auto', dx=0.0, dy=0.0, hc=None, roll=0.0, dur=None, pousse=0.0, w=None,
             suit=True, garde=None, libre=False, note=''):
        """val = 'PE' 'PL' 'PD' 'PM' 'PR' 'PP' 'GP' 'TGP', un zoom, ou None (retour au plan à deux automatique).
        sur = acteurs et / ou points (x, y[, d]) à cadrer (défaut : les combattants). cadre = 'sol' (sol au tiers bas) | 'pieds'
        | 'corps' | 'buste' | 'tete' | 'auto'. dx, dy = place du sujet dans l'image (-0.5..0.5 ; dx=-0.2 : à gauche du centre).
        hc = hauteur de la caméra (4 = au ras du sol, contre-plongée ; 38 = normale ; 120+ = plongée). roll = cadre penché (°).
        dur = insert de N images puis retour. pousse = travelling avant (part de zoom par seconde). w = raideur du suivi
        (défaut 9,5 ; 3 = lent). suit=False : cadre fixe, le sujet peut en sortir. libre=True : le découpage automatique
        peut poser ses inserts par-dessus."""
        D = self.D
        if D._defer(lambda: self.plan(val, *sur, coupe=coupe, cadre=cadre, dx=dx, dy=dy, hc=hc, roll=roll, dur=dur, pousse=pousse,
                                      w=w, suit=suit, garde=garde, libre=libre, note=note)): return
        if val is None:
            self.p = None; self.var += 1
            if coupe: self._coupe = True
            self._note('auto ' + note)
            return
        z = float(VAL[val]) if isinstance(val, str) else float(val)
        if cadre == 'auto': cadre = 'sol' if z <= 17.0 else ('buste' if z <= 30.0 else 'tete')
        prec = self.p if (self.p is not None and self.p['fin'] is None) else (self.p.get('retour') if self.p else None)
        self.p = dict(z=z, sur=list(sur) or list(self.suj), cadre=cadre, dx=dx, dy=dy, hc=hc, roll=float(roll), pousse=pousse, w=w,
                      suit=suit, garde=(z <= 17.0) if garde is None else garde, libre=libre, t0=self.t,
                      fin=(self.t + int(dur)) if dur else None, retour=prec if dur else None)
        if coupe: self._coupe = True
        self._note(f'{val} {note}')

    def auto(self, coupe=True):
        self.plan(None, coupe=coupe)

    def _note(self, txt):
        self.journal.append((int(self.D.f), txt.strip()))

    def coup(self, dx, dy=0.0, force=0.5):
        z = math.exp(self.lz)
        super().coup(dx, dy, force * min(1.0, 7.0 / z) ** 0.5)

    # ---- cible d'un plan imposé
    def _cible_plan(self, p, t):
        C = self.C; cam = self.D.cam
        if not p['suit'] and 'fixe' in p:
            fx_, cy, dm = p['fixe']
        else:
            xs, ys, ds, sols = [], [], [], []
            ky = CADRE.get(p['cadre'], 0.5)
            for s in p['sur']:
                if isinstance(s, (tuple, list)):
                    xs.append(s[0]); ys.append(s[1]); ds.append(s[2] if len(s) > 2 else 0.0); sols.append(s[1])
                else:
                    xs.append(s.x); ys.append(s.y + ky * s.sh.stand_h); ds.append(s.d); sols.append(s.y)
            fx_ = sum(xs) / len(xs); dm = sum(ds) / len(ds)
            if p['cadre'] == 'sol':
                cy = C.sol + cam.cyg(p['z']) + max(0.0, sum(sols) / len(sols) - C.sol) * 0.92
            else:
                cy = sum(ys) / len(ys)
            p['fixe'] = (fx_, cy, dm)
        z = p['z'] * (1.0 + p['pousse'] * (t - p['t0']) / FPS)
        fx_ -= p['dx'] * W / z; cy -= p['dy'] * H / z
        return fx_, cy, z, dm

    def _run(self):
        D = self.D; cam = D.cam
        dt = 1.0 / FPS
        while True:
            if self.actif and (self.suj or self.p is not None):
                cam.mode = 'free'
                for k in ('cx', 'cy', 'z', 'roll', 'hc_base'): cam.tw.pop(k, None)
                self.t += 1
                t = self.t
                p = self.p
                if p is not None and p['fin'] is not None and t >= p['fin']:
                    self.p = p = p.get('retour'); self._coupe = True
                    if p is None: self.var += 1
                    self._note('retour')
                if p is None:
                    fx_, fy_, zt, base, loin, men = self._cible()
                    v = self.VAR[self.var % len(self.VAR)]
                    zt = _clamp(zt * v['k'], self.zmin * 0.9, self.zmax * 1.3)
                    cy_t = cam.cyg(zt) + max(0.0, fy_ - base) * 0.92
                    hc_t, roll_p = v['hc'], v['roll']
                    wp = self.w_pos * (0.55 if self.calme else 1.0) * (1.5 if loin else 1.0)
                    wz = self.w_z * (0.6 if self.calme else 1.0)
                    keep = [men] if (loin and men is not None) else [a for a in self.suj if a is not men] + [a for a in self.suj if a is men]
                    vert = True
                    dm = sum(a.d for a in keep) / len(keep) if keep else 0.0
                else:
                    fx_, cy_t, zt, dm = self._cible_plan(p, t)
                    hc_t, roll_p = p['hc'], p['roll']
                    wp = self.w_pos if p['w'] is None else p['w']; wz = self.w_z
                    keep = [s for s in p['sur'] if not isinstance(s, (tuple, list))] if (p['garde'] and p['suit']) else []
                    vert = False
                kd = (DCAM + dm) / DCAM
                hc_c = (self.hc0[0] + 0.5 * max(0.0, cy_t - cam.cyg(zt)) / kd) if hc_t is None else hc_t
                # toujours en mouvement : dérive lente (constante à l'écran) + respiration du zoom
                k = 5.0 / max(5.0, zt)
                fx_ += (1.6 * math.sin(t * 0.031) + 0.9 * math.sin(t * 0.0137 + 1.3)) * k
                cy_t += 0.8 * math.sin(t * 0.023 + 0.7) * k
                zt *= 1.0 + 0.012 * math.sin(t * 0.019)
                # 2,5D : un sujet en profondeur est cadré comme s'il était au premier plan
                zc = zt * kd
                franc = self._coupe
                if franc:
                    self.hc = hc_c; self.vhc = 0.0
                    cyc = self.hc + (cy_t - self.hc) / kd
                    self.x, self.y, self.lz = fx_, cyc, math.log(zc)
                    self.vx = self.vy = self.vlz = 0.0; self.roll = roll_p; self.vroll = 0.0
                    cam.cut_now = True; cam.punch_v = 0.0; cam.kick_v = 0.0; cam.zmul = 1.0
                    self._coupe = False; self.f_coupe = int(D.f)
                else:
                    self.hc, self.vhc = _ressort(self.hc, self.vhc, hc_c, 4.0, dt)
                    cyc = self.hc + (cy_t - self.hc) / kd
                    self.x, self.vx = _ressort(self.x, self.vx, fx_, wp, dt)
                    self.y, self.vy = _ressort(self.y, self.vy, cyc, wp * 0.9, dt)
                    self.lz, self.vlz = _ressort(self.lz, self.vlz, math.log(zc), wz, dt)
                z = math.exp(self.lz)
                limx = W * 0.5 - W * 0.09
                for a in keep:
                    ka = DCAM / (DCAM + a.d)
                    sx = (a.x - self.x) * z * ka
                    lim = limx if franc else max(limx, abs(self._sxp.get(a.name, 0.0)) - 40.0)
                    if sx > lim: self.x += (sx - lim) / (z * ka); self.vx = max(self.vx, 0.0)
                    elif sx < -lim: self.x += (sx + lim) / (z * ka); self.vx = min(self.vx, 0.0)
                    if vert and abs(a.d) < 1.0:
                        top = (a.y + a.sh.stand_h - self.y) * z
                        if top > H * 0.5 - H * 0.07: self.y += (top - (H * 0.5 - H * 0.07)) / z; self.vy = max(self.vy, 0.0)
                        bot = (self.y - a.y) * z
                        if bot > H * 0.5 - H * 0.05: self.y -= (bot - (H * 0.5 - H * 0.05)) / z; self.vy = min(self.vy, 0.0)
                roll_t = _clamp(-self.vx * z * 0.0005, -2.0, 2.0) + roll_p
                self.roll, self.vroll = _ressort(self.roll, self.vroll, roll_t, 8.0, dt)
                self.roll = _clamp(self.roll, roll_p - 4.0, roll_p + 4.0)
                if self.trem > 0.01:
                    a_ = 2.2 * self.trem
                    cam.jx = a_ * math.sin(t * 2.9) + a_ * 0.6 * math.sin(t * 7.1 + 1.0)
                    cam.jy = a_ * 0.8 * math.sin(t * 3.7 + 2.0)
                else:
                    cam.jx = cam.jy = 0.0
                cam.cx, cam.cy, cam.z, cam.roll = self.x, self.y, z, self.roll
                cam.hc_base = self.hc; cam.auto_hc = False
                # mise au point : le plan que l'on cadre est net, le reste (premier plan compris) est flou
                self.foc = dm if franc else self.foc + (dm - self.foc) * 0.25
                if abs(self.foc) > 2.0: D.bg['focus'] = round(self.foc, 1)
                else: D.bg.pop('focus', None)
                self._sxp = {a.name: (a.x - self.x) * z * DCAM / (DCAM + a.d) for a in keep}
            yield 1

    def resync(self, coupe=False):
        super().resync(coupe)
        cam = self.D.cam
        kd = 1.0
        self.hc = cam.hc_base; self.vhc = 0.0

    # ---- découpage automatique
    def libre(self):
        """le découpage automatique a-t-il la main ?"""
        return self.decoupe and self.actif and (self.p is None or (self.p.get('libre') and self.p['fin'] is None))

    def arme(self, A, V, pw, pre):
        """avant un gros coup : plan serré sur celui qui arme (contre-plongée), le temps de l'élan"""
        if pw < 4 or pre < 6 or not self.libre() or self.D.f - self.f_coupe < 10: return
        self.k_imp += 1
        if self.k_imp % 2: return
        self.plan('PP', A, dur=max(4, pre - 2), hc=6.0, roll=-3.0 * A.face, dx=-0.12 * A.face, pousse=0.5, note='armé')

    def impact(self, A, V, hx, hy, pw, d):
        """à l'impact : insert qui change à chaque fois (serré sur le choc, contre-plongée, plongée), puis retour élargi"""
        if pw < 3 or not self.libre() or self.D.f - self.f_coupe < 4: return
        self.k_imp += 1
        k = self.k_imp
        dd = getattr(V, 'd', 0.0)
        if pw >= 4:
            ch = (('PP', (hx, hy, dd), dict(dur=6, roll=7.0 * d, cadre='corps')),
                  ('PM', V, dict(dur=11, hc=5.0, roll=-4.0 * d, dx=-0.15 * d)),
                  ('PD', (hx, hy, dd), dict(dur=12, hc=150.0, cadre='sol')),
                  ('PR', V, dict(dur=9, roll=5.0 * d, dx=-0.2 * d)))[k % 4]
        else:
            ch = (None, ('PR', (hx, hy, dd), dict(dur=7, roll=4.0 * d, cadre='corps')), None,
                  ('PM', V, dict(dur=9, hc=8.0, dx=-0.12 * d)), ('PP', V, dict(dur=6, roll=-5.0 * d)))[k % 5]
        if ch is None: return
        self.plan(ch[0], ch[1], note='impact', **ch[2])


# ================================================================================================= combat
class Combat3(combat2.Combat):
    """C = Combat3(D, S, A, B, …) : comme combat2.Combat, avec le Réal, la 2,5D, les pantins et les sons du film 3."""

    def __init__(self, D, S, *combattants, sol=0.0, bornes=None, zmin=10.5, zmax=15.0, coupe=True):
        super().__init__(D, S, *combattants, sol=sol, bornes=bornes, zmin=zmin, zmax=zmax, coupe=coupe)
        self.rig.task.alive = False
        self.rig = self.real = Real(self, zmin, zmax, coupe)
        self.rig.sujets(*combattants)
        self.ralenti_ecart = 600                         # ralentis encore plus rares (20 s)
        self.prof = 0.0                                  # profondeur du plan où l'on se bat (effets posés là par défaut)
        for a in combattants: self.pantin(a)

    def pantin(self, a):
        """charge le pantin de la planche du perso s'il existe (ses animations « p_… » deviennent des coups du catalogue)"""
        if pantin.existe(a.char):
            a.rigp = pantin.rig(a.char)
        return getattr(a, 'rigp', None)

    def _sons_valides(self):
        try:
            from . import kit
            cat = kit.catalogue_sons()
        except Exception:
            cat = None
        tous = dict(combat2.SONS); tous.update(SONS3)
        if cat is None: return tous
        return {g: [k for k in lst if k in cat and not cat[k].get('a_eviter')] for g, lst in tous.items()}

    def effet(self, nom, x=0.0, y=0.0, force=1.0, scheme='white', angle=0.0, **kw):
        if self.prof and 'd' not in kw and kw.get('attach') is None: kw['d'] = self.prof
        return super().effet(nom, x, y, force, scheme, angle, **kw)

    def _aligne(self, A, V, dur=4):
        """A rejoint la profondeur de V (on ne se touche que sur le même plan)"""
        d0, d1 = A.d, V.d
        if abs(d1 - d0) < 0.5:
            A.d = d1; return
        def g():
            for i in range(1, int(dur) + 1):
                A.d = d0 + (d1 - d0) * ease(i / dur, 'out3'); yield 1
        self.D.go(g(), 'fx')

    # ---- caméra
    def plan(self, val=None, *sur, **kw):
        self.real.plan(val, *sur, **kw)

    def auto(self, coupe=True):
        self.real.plan(None, coupe=coupe)

    # ---- image d'impact : fond blanc, silhouettes noires (« une image d'impact blanche montre la silhouette … »)
    def image_impact(self, x=None, y=None, d=0.0, dur=2, inverse=1, lignes=True):
        """dur images : fond blanc, persos en silhouettes noires, traits noirs vers le point d'impact ; puis `inverse` images
        en négatif (fond noir, silhouettes blanches). Rien d'autre à l'image (ni décor ni effets)."""
        D = self.D
        if D._defer(lambda: self.image_impact(x, y, d, dur=dur, inverse=inverse, lignes=lignes)): return

        def lg(col):
            if not lignes or x is None: return []
            return [('lines_r', 3, dict(x=x, y=y, d=d, n=30, inner=0.20, alpha=1.0, color=col, thick=1.5, hold=1))]

        def g():
            D.impact(dur, bg='#ffffff', fg='#000000', under=lg((0, 0, 0)))
            yield dur
            if inverse:
                D.impact(inverse, bg='#000000', fg='#ffffff', under=lg((255, 255, 255)))
                yield inverse
        return D.go(g(), 'real')

    # ---- frappe : découpage automatique autour du coup
    def frappe(self, A, V, coup=None, pw=2, res='hit', plan='auto', **kw):
        if plan == 'auto' and res != 'whiff':
            try:
                mv = coup or None
                if mv is not None:
                    m = self.S.move_def(A, mv)
                    self.real.arme(A, V, pw, int(round(m['contact'] * FPS / (m['fps'] * kw.get('vite', 1.0)))))
            except KeyError:
                pass
        self._plan_coup = plan
        if V is not None:
            self.prof = V.d; self._aligne(A, V)
        yield from super().frappe(A, V, coup, pw=pw, res=res, **kw)

    def _impact(self, A, V, hx, hy, pw, scheme, d, lent=False):
        super()._impact(A, V, hx, hy, pw, scheme, d, lent=lent)
        D = self.D
        plan = getattr(self, '_plan_coup', 'auto')
        if pw >= 5:
            A.white = V.white = 0.0
            self.image_impact(hx, hy, getattr(V, 'd', 0.0), dur=2)
            if plan == 'auto' and self.real.libre():
                self.real.plan('PR', (hx, hy, getattr(V, 'd', 0.0)), dur=3, cadre='corps', roll=6.0 * d, note='image d\'impact')
                return
        if plan == 'auto':
            if D._defer(lambda: self.real.impact(A, V, hx, hy, pw, d)): return
            self.real.impact(A, V, hx, hy, pw, d)

    # ------------------------------------------------------------------------------------ gestes libres (pantins et catalogue)
    def geste(self, A, nom, vite=1.0, attend=True, tenir=0):
        """joue UNE fois une animation (catalogue ou pantin « p_… ») ; tenir = images de pose finale en plus"""
        self._libere(A)
        an = A.sh.anim(nom)
        n = len(an['frames'])
        A.rot = 0.0; A.sx = A.sy = 1.0
        if n <= 1:
            A.pose(nom, 0)
            if attend: yield max(1, int(tenir))
            return
        fps = (an.get('fps') or 12.0) * vite
        A.play(nom, fps=fps, loop='once')
        if attend: yield max(1, int(round((n - 1) * FPS / fps)) + int(tenir))

    def glisse(self, a, dx=0.0, dy=0.0, dd=0.0, dur=8, courbe='out3', arc=0.0, poussiere=False):
        """déplace un perso (x, y, profondeur) sur dur images ; arc = hauteur d'une cloche ajoutée"""
        x0, y0, d0 = a.x, a.y, a.d
        if poussiere: self._sillage(a, dur, 2, 0.3)
        for i in range(1, int(dur) + 1):
            u = ease(i / dur, courbe)
            a.x = self._borne(x0 + dx * u); a.y = y0 + dy * u + arc * 4 * (i / dur) * (1 - i / dur); a.d = d0 + dd * u
            yield 1

    def tourne(self, A, V, dur=10, rayon=None, devant=False, pose='run', fin_garde=True):
        """2,5D : A CONTOURNE V en passant derrière lui (ou devant, côté caméra) et se retrouve de l'autre côté, face à lui"""
        self._libere(A)
        c = sgn(A.x - V.x) or -1
        r = rayon or max(26.0, abs(A.x - V.x))
        self._joue(A, pose, fps=26, loop='loop', air=False) if self.a_role(A, pose) else self._pose(A, 'guard')
        self.son('dash', 0.45, at=A)
        A.trail_n = 4; A.trail_alpha = 0.4; A.trail_step = 1
        prof = (-1.0 if devant else 1.0) * r * 0.55
        for i in range(1, int(dur) + 1):
            u = ease(i / dur, 'io'); th = math.pi * u
            A.x = self._borne(V.x + c * r * math.cos(th)); A.d = V.d + prof * math.sin(th)
            A.face = -c if u < 0.5 else c
            if i % 3 == 1: self.effet('poussiere', A.x, self.sol, 0.25, sens=A.face, d=A.d)
            yield 1
        A.d = V.d; A.trail_n = 0; A.look(V)
        if fin_garde: self._pose(A, 'guard')

    def cercle(self, A, B, dur=40, angle=40.0, marche=None, fps=9):
        """2,5D : FACE-À-FACE. A et B se tournent autour (l'un s'éloigne en profondeur pendant que l'autre glisse de côté)
        sans se quitter des yeux. marche = {acteur: animation de déplacement en garde} (sinon image de garde).
        Le sens alterne à chaque appel ; la frappe suivante remet les deux sur le même plan."""
        self._libere(A); self._libere(B)
        self._cs = -getattr(self, '_cs', -1)
        cx = (A.x + B.x) / 2.0; r = max(20.0, abs(B.x - A.x) / 2.0); sA = sgn(A.x - B.x) or -1
        dA0, dB0 = A.d, B.d
        marche = marche or {}
        for a, o in ((A, B), (B, A)):
            a.look(o); a.rot = 0.0; a.air = False
            if marche.get(a): a.play(marche[a], fps=fps, loop='loop')
            else: self._pose(a, 'guard')
        n = max(2, int(dur)); th1 = math.radians(angle) * self._cs
        for i in range(1, n + 1):
            th = th1 * ease(i / n, 'io')
            A.x = self._borne(cx + sA * r * math.cos(th)); B.x = self._borne(cx - sA * r * math.cos(th))
            A.d = max(0.0, dA0 + sA * r * 0.7 * math.sin(th)); B.d = max(0.0, dB0 - sA * r * 0.7 * math.sin(th))
            A.look(B); B.look(A)
            yield 1
        for a in (A, B): self._pose(a, 'guard')

    def pas_de_cote(self, A, dd=22.0, dur=4, retour=6, attente=3):
        """2,5D : A s'efface en PROFONDEUR (le coup passe à côté), puis revient sur la ligne"""
        self._libere(A)
        A.trail_n = 3; A.trail_alpha = 0.45; A.trail_step = 1
        self.son('whoosh1', 0.5, at=A)
        yield from self.glisse(A, dd=dd, dur=dur, courbe='out3')
        A.trail_n = 0
        yield int(attente)
        yield from self.glisse(A, dd=-dd, dur=retour, courbe='io')

    def tient(self, A, V, point='main_av', dur=10, off=(0.0, 0.0), tremble=0.6):
        """V reste accroché à la main de A (saisie) pendant dur images : sa position suit le point du pantin de A"""
        R = getattr(A, 'rigp', None)
        x0, y0 = V.x - A.x, V.y - A.y
        for i in range(int(dur)):
            if R is not None and A.gk in R.points:
                px, py = R.points[A.gk].get(point, (0.0, 0.0))
                V.x = A.x + A.face * (px + off[0]); V.y = max(self.sol, A.y + py + off[1])
            else:
                V.x, V.y = A.x + x0, A.y + y0
            V.jit = tremble
            yield 1

    def vol(self, V, x, y=None, d=None, dur=14, arc=0.0, pose='air', rot=0.0, trainee=True, courbe='lin'):
        """V vole jusqu'à (x, y, d) en dur images (trajectoire imposée : projection chorégraphiée, y compris en profondeur)"""
        self._libere(V)
        y = self.sol if y is None else y; d = V.d if d is None else d
        if pose: self._joue(V, pose, air=True, dur=dur) if self.a_role(V, pose) else self._pose(V, 'hurt')
        if trainee: V.trail_n = 3; V.trail_alpha = 0.28; V.trail_step = 2
        nb0 = V.noblur; V.noblur = True
        x0, y0, d0 = V.x, V.y, V.d
        for i in range(1, int(dur) + 1):
            u = ease(i / dur, courbe)
            V.x = x0 + (x - x0) * u; V.y = y0 + (y - y0) * u + arc * 4 * u * (1 - u); V.d = d0 + (d - d0) * u
            V.rot = _clamp(rot * u, -14.0, 14.0)
            yield 1
        V.trail_n = 0; V.rot = 0.0; V.noblur = nb0

    # ------------------------------------------------------------------------------------ le coup DÉVIÉ et RENVOYÉ (Erzo)
    def redirige(self, V, A, coup=None, pw=3, geste='p_devie', reaction=None, vite=1.0, plan='auto'):
        """A frappe ; V DÉVIE le coup au dernier moment (geste de parade joué une fois) et c'est A qui encaisse son propre élan
        (impact sur A, réaction de A). Le contact du geste de V tombe sur l'image de contact du coup de A."""
        D, S = self.D, self.S
        mv = coup or self._choix(A, V, 2)
        m = S.move_def(A, mv)
        pre = max(1, int(round(m['contact'] * FPS / (m['fps'] * vite))))
        ag = V.sh.anim(geste)
        fg = ag.get('fps') or 30.0
        pg = int(round((ag.get('contact') or 0) * FPS / fg))

        def pare():
            yield max(0, pre - pg)
            self._libere(V); V.look(A); V.rot = 0.0
            V.play(geste, fps=fg, loop='once')
        t = D.go(pare())
        self._plan_coup = None
        self.prof = V.d; self._aligne(A, V)
        yield from combat2.Combat.frappe(self, A, V, mv, pw=1, res='whiff', vite=vite, recup=0, glisse=70.0)
        d = -A.face
        hx = A.x + A.face * A.sh.stand_w * 0.25; hy = A.y + A.sh.stand_h * 0.72
        cx = (A.x + V.x) / 2; cy = V.y + V.sh.stand_h * 0.62
        self.effet('etincelles', cx, cy, 0.7, 'white', 90.0)
        self.son('garde', 0.8, at=cx)
        self._libere(A); self._pose_touche(A, V)
        self._plan_coup = plan
        self._impact(V, A, hx, hy, pw, None, d)
        self._reagit(A, d, pw, reaction)
        yield from D.join(t)
        yield 3

    def choc_decor(self, x, y, d=0.0, force=0.8, mur=False, debris='beton', son='mur'):
        """V percute le décor en (x, y, d) : poussière, débris, bruit, secousse ; mur=True : trou dans le mur"""
        D = self.D
        self.effet('choc', x, y, force, 'white', 0.0, d=d)
        self.effet('debris', x, y, force, 'white', 0.0, pal=debris, d=d)
        self.effet('poussiere', x, max(self.sol, y - 8), force, sens=0, d=d)
        self.son(son, 0.95, at=x); self.son('debris', 0.7, at=x)
        self.rig.coup(0.0, -0.4, force)
        _decor(D, 'choc', x, y, force)
        if mur: _decor(D, 'degat', x, 'mur', 30.0 + 30.0 * force, y=y)


    # ------------------------------------------------------------------------------------ accessoires cassables (2,5D)
    def banc(self, x, d=0.0):
        """pose un BANC en bois (x, profondeur d) -> accessoire ; C.casse(b) le fait voler en éclats"""
        e = self.D.fx('f3_banc', 99999, 'under', x=float(x), y=self.sol, d=float(d))
        return dict(e=e, x=float(x), y=self.sol + 12.0, d=float(d), genre='banc')

    def bloc(self, x, y, d=0.0, taille=14.0):
        """pose un BLOC de béton (débris) -> accessoire ; le déplacer : C.bouge(b, x, y) ; C.casse(b) le pulvérise"""
        e = self.D.fx('f3_bloc', 99999, 'over', x=float(x), y=float(y), d=float(d), taille=float(taille), rot=0.0)
        return dict(e=e, x=float(x), y=float(y), d=float(d), genre='bloc', taille=float(taille))

    def bouge(self, b, x=None, y=None, rot=None, d=None):
        if x is not None: b['x'] = float(x)
        if y is not None: b['y'] = float(y)
        if d is not None: b['d'] = float(d)
        k = dict(x=b['x'], y=b['y'], d=b['d'])
        if rot is not None: k['rot'] = float(rot)
        self.D.fx_set(b['e'], **k)

    def casse(self, b, force=0.8, sens=1, son=True):
        """l'accessoire éclate (planches ou gravats, poussière, bruit)"""
        if b.get('casse'): return
        b['casse'] = True
        D = self.D
        if D._defer(lambda: self._casse(b, force, sens, son)): return
        self._casse(b, force, sens, son)

    def _casse(self, b, force, sens, son):
        D = self.D
        D.stop_fx(b['e'])
        bois = b['genre'] == 'banc'
        D.fx('r_debris', 46, 'over', x=b['x'], y=b['y'], d=b['d'], n=int(9 + 8 * force), force=3.5 + 3.0 * force,
             dir=(60.0 if sens > 0 else 120.0), ouverture=110.0, sol=self.sol, matiere='bois' if bois else 'beton',
             taille=(2.6 if bois else 0.22 * b.get('taille', 14.0)) + 1.0 * force)
        self.effet('poussiere', b['x'], max(self.sol, b['y'] - 8.0), 0.5 + 0.4 * force, sens=sens, d=b['d'])
        if son:
            self.son('craque' if bois else 'mur', 0.8, at=b['x']); self.son('debris', 0.55, at=b['x'])


# ------------------------------------------------------------------------------------------------- effets : accessoires
def _poly(dst, cam, pts, col, aa=True):
    q = np.array([cam.w2s(x, y) for (x, y) in pts], np.float32)
    cv2.fillPoly(dst, [np.round(q * 8).astype(np.int32)], col, cv2.LINE_AA if aa else cv2.LINE_8, 3)


def _c(h, k=1.0):
    b, g, r = hexc(h)
    return (min(255, int(b * k)), min(255, int(g * k)), min(255, int(r * k)))


@_fxdef('f3_banc')
def _fx_banc(dst, cam, age, dur, seed, p):
    """banc de la cour (mêmes cotes que ceux du décor) : 3 lames de bois, 2 pieds en métal"""
    x, y = p['x'], p['y']
    for xa in (-21.0, 18.0):
        _poly(dst, cam, [(x + xa, y), (x + xa + 3, y), (x + xa + 3, y + 25), (x + xa, y + 25)], _c('#2e3036'))
    for (ya, yb, k) in ((11, 14, 1.0), (17, 20, 0.92), (22, 25, 1.05)):
        _poly(dst, cam, [(x - 24, y + ya), (x + 24, y + ya), (x + 24, y + yb), (x - 24, y + yb)], _c('#8a5a34', k))
        _poly(dst, cam, [(x - 24, y + ya), (x + 24, y + ya), (x + 24, y + ya + 0.8), (x - 24, y + ya + 0.8)], _c('#4a2e18'))
    _poly(dst, cam, [(x - 24, y + 9.5), (x + 24, y + 9.5), (x + 24, y + 11), (x - 24, y + 11)], _c('#5a3a20'))


@_fxdef('f3_bloc')
def _fx_bloc(dst, cam, age, dur, seed, p):
    """bloc de béton anguleux (débris qui tombe) : face claire, face à l'ombre, arête"""
    x, y, t = p['x'], p['y'], p.get('taille', 14.0)
    a = math.radians(p.get('rot', 0.0)); ca, sa = math.cos(a), math.sin(a)
    def R(pts): return [(x + (u * ca - v * sa) * t, y + (u * sa + v * ca) * t) for (u, v) in pts]
    _poly(dst, cam, R([(-1.0, -0.6), (0.7, -0.75), (1.05, 0.1), (0.55, 0.8), (-0.6, 0.7), (-1.1, 0.05)]), _c('#7c7872'))
    _poly(dst, cam, R([(-1.0, -0.6), (0.7, -0.75), (0.45, -0.1), (-0.7, 0.0)]), _c('#55524e'))
    _poly(dst, cam, R([(-0.7, 0.0), (0.45, -0.1), (1.05, 0.1), (0.55, 0.8), (-0.6, 0.7), (-1.1, 0.05)]), _c('#a39e96'))
    _poly(dst, cam, R([(0.45, -0.1), (1.05, 0.1), (0.55, 0.8), (0.3, 0.3)]), _c('#8e8a83'))


# le faux Evan (Tango déguisé) : mêmes couleurs qu'Evan, mais les yeux ROUGES (« Regarde ses yeux ! »)
sprites.SKINS.setdefault('faux_evan', {(0, 152, 0): (255, 34, 24), (0, 156, 0): (255, 34, 24)})
