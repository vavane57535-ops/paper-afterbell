# -*- coding: utf-8 -*-
"""COMBAT3 — combats du film 3 (guide : engine/COMBAT3.md). S'ajoute à combat2 (toutes ses briques restent valables).

Demandes de l'utilisateur : « angle rapproché, suivi de caméra, sprite reconstruit », « un effet de 3D, dans le genre du 2,5D »,
« beaucoup trop répétitif », « refais les sfx » (bruitages Dragon Ball Z fournis), plus jamais de perso à l'envers ni de tête
volante. Ici :
  * RÉAL (caméra) : des VALEURS DE PLAN (PE … TGP), des COUPES franches dans le mouvement, un suivi au ressort, la hauteur de
    caméra (plongée / contre-plongée), le cadre penché, et un découpage AUTOMATIQUE (armé, impact, retour) qui varie tout seul.
  * 2,5D : les persos se déplacent aussi en PROFONDEUR (a.d) ; la caméra cadre un sujet au loin comme un sujet proche.
  * COUPS DE PLANCHE (COUPS3) : les coups inventés sont des images ENTIÈRES de la planche remontées (plus de pantins :
    « les membres découpés, ça t'enlève »), avec un léger ÉTIREMENT du sprite à la frappe et le SUIVI DU POING.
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
C_SOL_AIR = 10.0                                # au-dessus de cette hauteur le suivi du poing cadre aussi en hauteur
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


# COUPS DE PLANCHE du film 3 : des images ENTIÈRES de la planche (jamais de membres découpés), remontées en coups.
# images = ids de boxes.json ; contact = index de l'image qui touche ; copie = reprend les images d'une animation du catalogue ;
# retourne=True : le perso tourne le dos à sa cible (ruade : il frappe derrière lui sans se retourner).
COUPS3 = {
    'tango': dict(
        t_direct=dict(images=['r10_8', 'r10_8', 'r13_2', 'r13_2', 'r13_1', 'r1_0'], contact=2, fps=16),   # poing armé -> direct
        t_paume=dict(images=['r6_7', 'r6_7', 'r6_8', 'r6_8', 'r6_7'], contact=2, fps=16),          # paume ouverte, fente
        t_revers=dict(images=['r6_2', 'r6_2', 'r6_3', 'r6_4', 'r6_4', 'r6_2'], contact=2, fps=16), # revers du bras (traînée blanche)
        t_pointe=dict(images=['r1_5', 'r1_6', 'r1_8', 'r1_8', 'r1_6'], contact=2, fps=18),         # pichenette, bras vers le bas
        t_pied=dict(images=['r7_0', 'r7_0', 'r7_1', 'r7_1', 'r7_0'], contact=2, fps=16),           # coup de pied bas, de face
        t_glissade=dict(images=['r10_2', 'r10_3', 'r10_4', 'r10_4', 'r10_2'], contact=2, fps=18),  # glissade jambe tendue
        t_charge=dict(images=['r10_2', 'r10_2', 'r10_5', 'r10_5', 'r10_2'], contact=2, fps=16),    # fente basse, épaule en avant
        t_marteau=dict(images=['r5_5', 'r5_5', 'r10_1', 'r10_2', 'r10_2'], contact=2, fps=16),     # deux mains levées -> abattues
        t_vol=dict(images=['r13_2']), t_dash=dict(images=['r10_5']), t_chute=dict(images=['r5_9']),
        t_saisit=dict(images=['r13_1']), t_leve=dict(images=['r5_5']), t_nargue=dict(images=['r13_0']),
    ),
    'erzo': dict(
        ruade=dict(copie='ruade_arriere', retourne=True, contact=2, fps=14),
        e_pique=dict(images=['r6_15', 'r6_16', 'r6_17'], contact=1, fps=14, ancre='centre'),       # poing vers le bas, en chute
        e_saisit=dict(images=['r14_4', 'r14_5']),
    ),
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
        self.fist = None; self.kf = 0.0; self.pw_f = 2   # SUIVI DU POING (voir poing())
        self.suivi_poing = True; self.z_poing = 17.5     # zoom du plan serré sur le coup (+ 1,2 par niveau de puissance)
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

    # ---- suivi du poing
    def poing(self, A, pre, pw=2, tenue=5):
        """SUIVI DU POING (« ça doit suivre les poings ») : du départ du coup à `tenue` images après le contact, le cadre
        automatique se RESSERRE sur le poing (ou le pied) de A et le SUIT ; entre deux coups rapprochés il reste serré
        (pas de pompage du zoom), puis il se relâche tout seul."""
        if not (self.suivi_poing and self.actif): return
        self.fist = dict(a=A, t1=self.t + int(pre) + int(tenue)); self.pw_f = int(pw)

    def lache(self, k=0.35):
        """relâche le plan serré (gros coup : on veut voir l'autre partir)"""
        self.kf *= k

    @staticmethod
    def _pt_poing(a):
        try:
            lr, lh = a.sh.lead_point(a.gk, a.faces, a.air)
        except Exception:
            lr, lh = a.sh.hw, a.mid
        return a.x + a.face * lr * a.sx, a.y + lh * a.sy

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
                    wp = self.w_pos * (0.55 if self.calme else 1.0) * (1.5 if loin else 1.0)
                    wz = self.w_z * (0.6 if self.calme else 1.0)
                    # suivi du poing : plan serré sur le coup, qui suit le poing ; reste serré entre deux coups rapprochés
                    fs = self.fist
                    if fs is not None and t > fs['t1']: self.fist = fs = None
                    self.kf += ((1.0 if fs is not None else 0.0) - self.kf) * (0.5 if fs is not None else 0.085)
                    haut_f = 0.0
                    if self.kf > 0.02:
                        zf = min(23.5, self.z_poing + 1.2 * self.pw_f)
                        zt += (max(zt, zf) - zt) * self.kf
                        wz += (13.0 - wz) * self.kf
                    if fs is not None:
                        px, py = self._pt_poing(fs['a'])
                        fx_ += (px - fx_) * 0.6
                        wp *= 1.7
                        if fs['a'].y > C_SOL_AIR: haut_f = py
                    cy_t = cam.cyg(zt) + max(0.0, fy_ - base) * 0.92
                    if haut_f: cy_t += (haut_f - cy_t) * 0.55
                    hc_t, roll_p = v['hc'], v['roll']
                    keep = [men] if (loin and men is not None) else [a for a in self.suj if a is not men] + [a for a in self.suj if a is men]
                    vert = True
                    dm = sum(a.d for a in keep) / len(keep) if keep else 0.0
                else:
                    fx_, cy_t, zt, dm = self._cible_plan(p, t)
                    hc_t, roll_p = p['hc'], p['roll']
                    wp = self.w_pos if p['w'] is None else p['w']
                    wz = self.w_z if p['w'] is None else max(self.w_z, 0.9 * float(p['w']))   # suivi raide : le zoom suit aussi (profondeur)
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
        if pw < 4 or pre < 6 or not self.libre() or self.D.f - self.f_coupe < 12: return
        self.k_imp += 1
        if self.k_imp % 2: return
        self.plan('PP', A, dur=max(4, pre - 2), hc=6.0, roll=-3.0 * A.face, dx=-0.12 * A.face, pousse=0.5, note='armé')

    def impact(self, A, V, hx, hy, pw, d):
        """à l'impact : insert qui change à chaque fois (serré sur le choc, contre-plongée, plongée), puis retour élargi"""
        if pw < 3 or not self.libre() or self.D.f - self.f_coupe < 8: return
        self.k_imp += 1
        k = self.k_imp
        dd = getattr(V, 'd', 0.0)
        # les inserts SUIVENT celui qui encaisse (il part vite : un cadre fixe sur le point d'impact le perdrait) ; seul l'éclair
        # du choc (3-4 images) est cadré sur le point d'impact
        if pw >= 4:
            ch = (('PP', (hx, hy, dd), dict(dur=4, roll=7.0 * d, cadre='corps')),
                  ('PM', V, dict(dur=11, hc=5.0, roll=-4.0 * d, dx=-0.15 * d, w=14.0)),
                  ('PM', V, dict(dur=11, hc=110.0, cadre='corps', w=16.0)),
                  ('PR', V, dict(dur=9, roll=5.0 * d, dx=-0.2 * d, w=14.0)))[k % 4]
        else:
            ch = (None, ('PR', (hx, hy, dd), dict(dur=3, roll=4.0 * d, cadre='corps')), None,
                  ('PM', V, dict(dur=9, hc=8.0, dx=-0.12 * d, w=14.0)), None, ('PP', V, dict(dur=6, roll=-5.0 * d, w=14.0)), None)[k % 7]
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
        self.etire = 1.0                                 # dosage de l'étirement des sprites à la frappe (0 = aucun)
        for a in combattants: self.pantin(a)

    def inscrit(self, a, **regles):
        """comme combat2, après avoir ajouté au catalogue du perso ses COUPS DE PLANCHE (COUPS3)"""
        for nom, c in COUPS3.get(a.char, {}).items():
            if nom in a.sh.anims: continue
            imgs = c.get('images') or list(a.sh.anims[c['copie']]['frames'])
            faces = a.sh.faces
            if c.get('retourne'): faces = 'R' if faces == 'L' else 'L'
            a.sh.add_anim(nom, imgs, fps=c.get('fps', 12), contact=c.get('contact'), faces=faces, ancre=c.get('ancre', 'pieds'))
        return super().inscrit(a, **regles)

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

    # ---- frappe (cœur) : comme combat2, plus le SUIVI DU POING, l'ÉTIREMENT et le coup dans le vide qui vise où l'autre ÉTAIT
    def ralenti(self, force='moyen', at=0.0):
        if not force: return False
        return super().ralenti(force, at=at)

    def _etire(self, A, pre, pw, k):
        """« étirer un peu les sprites juste avant qu'il frappe » : l'attaquant se tasse pendant l'élan (3 images) puis
        s'étire vers l'avant à l'image de contact, et reprend sa forme en 2 images. k = dosage (0 = rien)."""
        if not k: return
        k = float(k) * (0.55 + 0.13 * pw)
        tok = A._et = object()

        def g():
            n0 = min(3, pre - 1)
            w = pre - n0 - 1
            if w > 0: yield w
            for i in range(n0):
                if A._et is not tok: return
                u = (i + 1) / n0
                A.sx = 1.0 - 0.10 * k * u; A.sy = 1.0 + 0.07 * k * u
                yield 1
            for (ex, ey) in ((0.24, -0.10), (0.15, -0.06), (0.05, -0.02)):
                if A._et is not tok: return
                A.sx = 1.0 + ex * k; A.sy = 1.0 + ey * k
                yield 1
            if A._et is tok: A.sx = A.sy = 1.0
        self.D.go(g(), 'fx')

    def frappe(self, A, V, coup=None, pw=2, res='hit', ralenti=None, reaction=None, vite=1.0, recup=None, glisse=85.0, pousse=None,
               scheme=None, plan='auto', etire=None, suivi=True, garde_v=None):
        """UN coup de A sur V (voir combat2.Combat.frappe). En plus : plan='auto' (découpage automatique) ; etire = dosage de
        l'étirement (None = C.etire) ; suivi = la caméra suit le poing ; garde_v = pose de V s'il pare (res='block') : nom ou
        (nom, index). Un coup dans le vide (res='whiff') vise l'endroit où V se trouvait au départ du coup."""
        D, S = self.D, self.S
        mv = coup or self._choix(A, V, pw)
        m = S.move_def(A, mv)
        self._libere(A)
        A.look(V); A.rot = 0.0; A.sx = A.sy = 1.0
        an = A.sh.anim(m['anim'])
        fps = m['fps'] * vite
        pre = max(1, int(round(m['contact'] * FPS / fps)))
        self.rig.meneur = A
        self._plan_coup = plan
        if V is not None:
            self.prof = V.d; self._aligne(A, V)
        tx, ty = self._contact(A, V, m)[:2]
        if abs(tx - A.x) > glisse or abs(ty - A.y) > glisse:
            yield from self._fonce(A, V, m, marge=glisse * 0.55)
            A.look(V)
        if plan == 'auto' and res != 'whiff': self.real.arme(A, V, pw, pre)
        A.play(m['anim'], fps=fps, loop='once')
        if suivi: self.real.poing(A, pre, pw)
        self._etire(A, pre, pw, self.etire if etire is None else etire)
        self.son('whoosh1' if pw <= 1 else ('whoosh2' if pw <= 3 else 'whoosh3'), 0.5, at=A)
        ralenti = bool(ralenti and res != 'whiff' and self.ralenti(ralenti, at=pre))
        x0, y0 = A.x, A.y
        fixe = self._contact(A, V, m)[:2] if res == 'whiff' else None
        for i in range(1, pre + 1):
            tx, ty = fixe or self._contact(A, V, m)[:2]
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
                V.look(A)
                if garde_v is None: self._pose(V, 'guard')
                else:
                    V.rot = 0.0; V.sx = V.sy = 1.0
                    V.pose(*garde_v) if isinstance(garde_v, tuple) else V.pose(garde_v)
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
            if n == 0: combat2._avertir(f'image {D.f} : {A.char}.{mv} ne touche pas {V.char} (0 px en commun)')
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
                if garde_v is None or pousse:
                    S.act(V, self._r_recul(V, d, (4 + 5 * pw) if pousse is None else pousse, 6, poussiere=pw >= 3))
        post = int(round((A.nframes() - 1 - m['contact']) * FPS / fps))
        if m.get('end') is not None: post = int(round((m['end'] - m['contact']) * FPS / fps))
        if recup is not None: post = min(post, int(recup))
        yield max(1, post)

    def _impact(self, A, V, hx, hy, pw, scheme, d, lent=False):
        combat2.Combat._impact(self, A, V, hx, hy, pw, scheme, d, lent=lent)
        D = self.D
        plan = getattr(self, '_plan_coup', 'auto')
        if self.etire and pw >= 2:                               # celui qui encaisse s'écrase un peu sous le coup (2 images)
            tok = V._et = object()

            def sq():
                for (ex, ey) in ((-0.10, 0.07), (-0.05, 0.03)):
                    if V._et is not tok: return
                    V.sx = 1.0 + ex * self.etire; V.sy = 1.0 + ey * self.etire
                    yield 1
                if V._et is tok: V.sx = V.sy = 1.0
            D.go(sq(), 'fx')
        if pw >= 4:
            D.zoomblur(hx, hy, 0.05 + 0.02 * (pw - 4), 4); self.real.lache(0.3)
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

    def tient(self, A, V, dur=10, ecart=None, haut=0.0, tremble=0.5, pose=True):
        """V reste TENU au bout des bras de A pendant dur images (il suit le point le plus avancé de l'image de A)"""
        self._libere(V)
        if pose: self._pose_touche(V, A)
        V.d = A.d
        for i in range(int(dur)):
            lr, lh = A.sh.lead_point(A.gk, A.faces, A.air)
            V.x = A.x + A.face * (lr + (V.sh.hw * 0.5 if ecart is None else ecart)); V.y = max(self.sol, A.y + haut)
            V.jit = tremble
            yield 1
        V.jit = 0.0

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

    # ------------------------------------------------------------------------------------ briques rapides (film 3, v3)
    def renvoi(self, V, A, coup, riposte, pw=3, reaction=None, vite=1.0, pw_coup=2, garde_v=None, vite_r=1.3, **kw):
        """A frappe ; V ENCAISSE sur sa garde sans reculer (A reste figé, bras tendu) et RIPOSTE dans la même foulée"""
        yield from self.frappe(A, V, coup, pw=pw_coup, res='block', pousse=0.0, recup=0, vite=vite, garde_v=garde_v)
        m = self.S.move_def(A, coup)
        A.pose(m['anim'], m['contact'])
        yield 2
        yield from self.frappe(V, A, riposte, pw=pw, reaction=reaction, vite=vite_r, glisse=9999.0, **kw)

    def retablit(self, V, A=None, dist=30.0, dur=8, garde=True):
        """V (projeté, encore en l'air ou qui glisse) SE RÉTABLIT : il retombe sur ses pieds en dérapant, face à A, prêt à
        repartir tout de suite (pas de chute au sol, pas de relevé)"""
        self._libere(V)
        d = (sgn(V.x - A.x) or 1) if A is not None else -V.face
        x0, y0 = V.x, V.y
        V.rot = 0.0; V.sx = V.sy = 1.0; V.jit = 0.0
        if A is not None: V.look(A)
        haut = y0 > self.sol + 3
        n = int(dur) + (int(min(8, (y0 - self.sol) / 14.0)) if haut else 0)
        if haut: self._joue(V, 'fall', fps=12, air=True)
        else: self._pose(V, 'skid', air=False)
        pose = not haut
        for i in range(1, n + 1):
            u = i / n
            V.x = self._borne(x0 + d * dist * ease(u, 'out3'))
            V.y = self.sol + (y0 - self.sol) * (1.0 - ease(min(1.0, u * 1.6), 'in'))
            if not pose and V.y <= self.sol + 1.0:
                pose = True; V.y = self.sol; V.air = False; self._pose(V, 'skid', air=False)
                self.effet('poussiere', V.x, self.sol, 0.5, sens=-d); self.son('atterrit', 0.5, at=V)
            if pose and i % 2 == 0: self.effet('poussiere', V.x, self.sol, 0.3, sens=-d)
            yield 1
        V.y = self.sol; V.air = False
        if A is not None: V.look(A)
        if garde: self._pose(V, 'guard', air=False)

    def evite(self, V, A, coup=None, facon='arriere', dist=40.0, vite=1.0, pose=None, recup=1, tenue=5):
        """A frappe, V ÉVITE (jamais deux fois pareil) : facon = 'arriere' (bond en arrière) | 'dos' (passe dans son dos) |
        'cote' (s'efface en PROFONDEUR : la frappe suivante le remet sur la ligne) | 'baisse' (se baisse sous le coup :
        pose = nom ou (nom, index) de l'image accroupie) | 'saut' (saute par-dessus et retombe derrière lui)"""
        D, S = self.D, self.S
        mv = coup or self._choix(A, V, 2)
        m = S.move_def(A, mv)
        pre = max(1, int(round(m['contact'] * FPS / (m['fps'] * vite))))

        def fuit():
            yield max(0, pre - 2)
            self._libere(V)
            d = sgn(V.x - A.x) or 1
            self.son('whoosh1', 0.55, at=V)
            x0, y0, d0 = V.x, V.y, V.d
            V.rot = 0.0; V.sx = V.sy = 1.0
            if facon == 'baisse':
                V.pose(*pose) if isinstance(pose, tuple) else V.pose(pose)
                yield int(tenue)
            elif facon == 'cote':
                V.trail_n = 4; V.trail_alpha = 0.5; V.trail_step = 1
                for i in range(1, 5):
                    V.d = d0 + dist * 0.6 * ease(i / 4, 'out3'); yield 1
                yield 3
                for i in range(1, 5):                                    # … et revient sur la ligne
                    V.d = d0 + dist * 0.6 * (1.0 - ease(i / 4, 'io')); yield 1
                V.d = d0
            elif facon == 'saut':
                V.trail_n = 3; V.trail_alpha = 0.4; V.trail_step = 1
                self._joue(V, 'jump', fps=16, loop='once', air=True)
                x1 = A.x - d * (A.sh.hw + V.sh.hw + 12)
                n = 10
                for i in range(1, n + 1):
                    u = i / n
                    V.x = self._borne(x0 + (x1 - x0) * u); V.y = y0 + 4 * 34.0 * u * (1 - u)
                    yield 1
                V.y = self.sol; V.air = False
                self.effet('poussiere', V.x, self.sol, 0.3, sens=0)
            else:
                V.trail_n = 5; V.trail_alpha = 0.55; V.trail_step = 1
                x1 = (A.x - d * dist * 0.6) if facon == 'dos' else (V.x + d * dist)
                self._pose(V, 'skid')
                for i in range(1, 6):
                    V.x = self._borne(x0 + (x1 - x0) * ease(i / 5, 'out3')); yield 1
            V.look(A); V.trail_n = 0
            self._pose(V, 'guard')
        if abs(V.x - A.x) > 80.0 or abs(V.y - A.y) > 40.0:               # de loin : il fonce d'abord
            self._libere(A); A.look(V)
            yield from self._fonce(A, V, m, marge=40.0)
        t = D.go(fuit())
        yield from self.frappe(A, V, mv, pw=2, res='whiff', vite=vite, recup=recup, glisse=9999.0)
        yield from D.join(t)

    def traverse(self, A, V, anim, pw=3, reaction=None, vitesse=20.0, depasse=70.0, fps=24, res='hit', air=None, scheme=None,
                 loop='loop', garde_v=None):
        """A TRAVERSE V à toute vitesse (boule, charge, course…) : le coup porte au passage, A finit de l'autre côté.
        anim = rôle ('ball', 'run'…) ou nom d'animation ; res = 'hit' | 'block' | 'whiff'."""
        D = self.D
        self._libere(A); A.look(V); s = A.face
        A.rot = 0.0; A.sx = A.sy = 1.0
        if anim in combat2.VOCAB2 or anim in combat2.ROLE_FR.values(): self._joue(A, anim, fps=fps, loop=loop, air=air)
        else: A.play(anim, fps=fps, loop=loop, air=air)
        self.prof = V.d; self._aligne(A, V)
        self.son('dash', 0.6, at=A)
        A.trail_n = 5; A.trail_alpha = 0.45; A.trail_step = 1
        self.rig.meneur = A
        touche = False; x_fin = None; k = 0
        while k < 90:
            A.x = self._borne(A.x + s * vitesse)
            if not touche and (A.x - V.x) * s >= -(A.sh.hw + V.sh.hw) * 0.5:
                touche = True; x_fin = self._borne(V.x + s * depasse)
                hx, hy = V.x - s * V.sh.hw * 0.4, max(V.y, A.y) + V.mid * 0.9
                if res == 'hit':
                    self._libere(V); self._pose_touche(V, A)
                    self._plan_coup = 'auto'
                    self._impact(A, V, hx, hy, pw, scheme, s)
                    self._reagit(V, s, pw, reaction)
                elif res == 'block':
                    self._libere(V); V.look(A)
                    if garde_v is None: self._pose(V, 'guard')
                    else: V.pose(*garde_v) if isinstance(garde_v, tuple) else V.pose(garde_v)
                    self.effet('etincelles', hx, hy, 0.3 + 0.15 * pw, 'white', 0.0 if s > 0 else 180.0)
                    self.son('garde', 0.85, at=hx); V.jit = 0.6 + 0.3 * pw; self.rig.coup(s, 0.0, 0.18 * pw)
            if touche and ((A.x - x_fin) * s >= 0 or abs(A.x - x_fin) < 1.0): break
            if k % 2 == 0 and A.y <= self.sol + 2: self.effet('poussiere', A.x - s * 6, self.sol, 0.3, sens=-s)
            k += 1
            yield 1
        A.trail_n = 0

    def croise(self, A, B, coupA, coupB, gagne=None, pw=2, reaction=None, vitesse=None, depasse=46.0):
        """les deux FONCENT l'un sur l'autre, se CROISENT en frappant et finissent de l'autre côté (dos à dos, puis ils se
        retournent). gagne = None (les coups se neutralisent : étincelles) | A | B (son coup porte au passage)."""
        D, S = self.D, self.S
        self._libere(A); self._libere(B)
        mA, mB = S.move_def(A, coupA), S.move_def(B, coupB)
        A.look(B); B.look(A)
        self._aligne(A, B)
        rA = self._portee(A, mA)[0]; rB = self._portee(B, mB)[0]
        preA = max(1, int(round(mA['contact'] * FPS / mA['fps']))); preB = max(1, int(round(mB['contact'] * FPS / mB['fps'])))
        pre = max(preA, preB)
        va = vitesse or A.c2['vitesse']; vb = vitesse or B.c2['vitesse']
        self.rig.meneur = None
        seuil = (rA + rB) * 0.5 + (va + vb) * pre
        if abs(B.x - A.x) > seuil:
            for a in (A, B):
                a.y = self.sol; self._joue(a, 'run', fps=26, loop='loop', air=False)
                a.trail_n = 4; a.trail_alpha = 0.4; a.trail_step = 1
                self.effet('poussiere', a.x, self.sol, 0.5, sens=-a.face)
            self.son('dash', 0.6, at=A)
            k = 0
            while abs(B.x - A.x) > seuil and k < 120:
                A.x += A.face * va; B.x += B.face * vb
                if k % 3 == 1:
                    for a in (A, B): self.effet('poussiere', a.x - a.face * 6, self.sol, 0.25, sens=-a.face)
                k += 1
                yield 1
        sa, sb = A.face, B.face
        d0 = A.d
        self.real.poing(A if gagne is not B else B, pre, pw)
        self.son('whoosh2', 0.6, at=A)
        for i in range(1, pre + 1):
            if i == pre - preA + 1: A.play(mA['anim'], fps=mA['fps'], loop='once'); self._etire(A, preA, pw, self.etire)
            if i == pre - preB + 1: B.play(mB['anim'], fps=mB['fps'], loop='once'); self._etire(B, preB, pw, self.etire)
            A.x += sa * va * 0.8; B.x += sb * vb * 0.8
            A.d = d0 - 5.0 * i / pre; B.d = d0 + 5.0 * i / pre          # ils se croisent sur deux plans voisins
            yield 1
        xm = (A.x + B.x) / 2; hy = self.sol + A.mid
        if gagne is None:
            self.effet('etincelles', xm, hy, 0.6, A.c2['scheme'], 180.0); self.effet('etincelles', xm, hy, 0.6, B.c2['scheme'], 0.0)
            self.effet('choc', xm, hy, 0.6, 'white', 0.0)
            self.son('garde', 0.9, at=xm); self.son('coup2', 0.6, at=xm, coup=2)
            self.rig.coup(0.0, 0.3, 0.4)
        else:
            G, P = (A, B) if gagne is A else (B, A)
            self._libere(P); self._pose_touche(P, G)
            self._plan_coup = 'auto'
            self._impact(G, P, xm, hy, pw, None, G.face)
            self._reagit(P, G.face, pw, reaction)
        for i in range(1, 7):                                           # ceux qui tiennent debout finissent leur course
            u = 1.0 - i / 7.0
            if gagne is None or gagne is A: A.x = self._borne(A.x + sa * (depasse / 3.5) * u)
            if gagne is None or gagne is B: B.x = self._borne(B.x + sb * (depasse / 3.5) * u)
            yield 1
        for a in (A, B): a.trail_n = 0
        A.d = B.d = d0
        if gagne is None:
            A.look(B); B.look(A); self._pose(A, 'guard'); self._pose(B, 'guard')
        else:
            G = A if gagne is A else B
            G.look(B if G is A else A); self._pose(G, 'guard')

    def balance(self, A, V, tours=1.5, dur=22, rayon=24.0, lache=None, pose_profil=None, pose_face=None, haut=10.0):
        """A tient V et le fait TOURNER autour de lui (2,5D : V passe derrière lui, puis devant), de plus en plus vite, puis
        le LÂCHE (envol). pose_profil / pose_face = images de A (bras tendus de profil ; de face quand V passe devant/derrière)."""
        D, S = self.D, self.S
        self._libere(A); self._libere(V)
        s0 = sgn(V.x - A.x) or 1
        d0 = A.d
        V.rot = 0.0; V.sx = V.sy = 1.0
        self._pose(V, 'air' if self.a_role(V, 'air') else 'hurt', air=True)
        V.trail_n = 3; V.trail_alpha = 0.35; V.trail_step = 1
        self.rig.meneur = A
        n = int(dur); tot = 2 * math.pi * tours
        for i in range(1, n + 1):
            th = tot * ease(i / n, 'in')
            c, sn = math.cos(th), math.sin(th)
            V.x = self._borne(A.x + s0 * rayon * c); V.d = d0 + rayon * 0.55 * sn; V.y = A.y + haut + 3.0 * abs(sn)
            A.face = s0 if c >= 0 else -s0
            V.face = -A.face
            if pose_face and abs(c) < 0.35: A.pose(*pose_face) if isinstance(pose_face, tuple) else A.pose(pose_face)
            elif pose_profil: A.pose(*pose_profil) if isinstance(pose_profil, tuple) else A.pose(pose_profil)
            if i % 6 == 1: self.son('whoosh2', 0.5, at=A)
            if i % 3 == 0: self.effet('poussiere', A.x, self.sol, 0.25, sens=0)
            yield 1
        V.d = d0; V.trail_n = 0
        d = sgn(V.x - A.x) or s0
        self.son('whoosh3', 0.7, at=A); self.rig.coup(d, 0.2, 0.4)
        self.rig.meneur = V
        return_r = dict(vx=22.0, vy=5.5) if lache is None else lache
        S.act(V, self._r_envol(V, d, **return_r))

    def pousse_loin(self, A, V, dist=160.0, vitesse=9.0, anim='pousse', fps=22, tremble=0.4):
        """A, les mains sur V, le POUSSE devant lui en courant sur `dist` (V dérape en arrière, poussière)"""
        self._libere(A); self._libere(V)
        s = sgn(V.x - A.x) or 1
        A.face = s; A.rot = 0.0; A.sx = A.sy = 1.0
        A.play(anim, fps=fps, loop='loop')
        V.face = -s; self._pose(V, 'skid', air=False)
        self.rig.meneur = A
        self.son('dash', 0.5, at=A)
        n = max(1, int(dist / vitesse))
        for i in range(n):
            A.x = self._borne(A.x + s * vitesse)
            lr = A.sh.lead_point(A.gk, A.faces, A.air)[0]
            V.x = self._borne(A.x + s * (lr + V.sh.hw * 0.45)); V.y = self.sol; V.d = A.d
            V.jit = tremble
            if i % 2 == 0: self.effet('poussiere', V.x + s * 4, self.sol, 0.4, sens=s)
            yield 1
        V.jit = 0.0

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


# ================================================================================================= combat v4 : caméra LARGE
# Retour de l'utilisateur sur le brouillon v3 : « Recule la caméra… c'est proche, on comprend rien… le deuxième film était
# meilleur… tu prends même pas les bons sprites pour faire des combos ». Combat4 = Combat3 avec :
#   * la caméra du film 2 (plan à deux LARGE, continu, les deux combattants toujours à l'image, zoom 3,6 à 6,4 : un perso occupe
#     12 à 20 % de la hauteur), AUCUN insert automatique, AUCUN suivi du poing, aucun cadre penché imposé ;
#   * les plans imposés (C.plan) restent possibles pour les répliques et les passages en profondeur ;
#   * les attaques d'ÉNERGIE de Tango (sa planche n'a ni coup de poing ni coup de pied) : tir du doigt, onde de la paume.
class Large(Real):
    """plan à deux large et stable (caméra du film 2) ; C.plan(…) impose un plan, C.auto() y revient"""
    VAR = [dict(k=1.0, hc=None, roll=0.0)]

    def __init__(self, C, zmin=3.6, zmax=6.4, coupe=True):
        super().__init__(C, zmin, zmax, coupe)
        self.decoupe = False; self.suivi_poing = False
        self.padx, self.pady = 44.0, 30.0
        self._pulse = None

    def pulse(self, k=1.15, dur=9):
        """gros coup : la caméra se resserre un instant (en douceur) puis revient"""
        D = self.D
        if D._defer(lambda: self.pulse(k, dur)): return
        tok = self._pulse = object()

        def g():
            self.serre = float(k)
            yield int(dur)
            if self._pulse is tok: self.serre = 1.0
        D.go(g(), 'real')


class Combat4(Combat3):
    """C = Combat4(D, S, A, B, …) : combats du film 3 en caméra LARGE (voir ci-dessus et COMBAT3.md)"""

    def __init__(self, D, S, *combattants, sol=0.0, bornes=None, zmin=3.6, zmax=6.4, coupe=True):
        super().__init__(D, S, *combattants, sol=sol, bornes=bornes, zmin=zmin, zmax=zmax, coupe=coupe)
        self.rig.task.alive = False
        self.rig = self.real = Large(self, zmin, zmax, coupe)
        self.rig.sujets(*combattants)
        self.etire = 0.7

    def _impact(self, A, V, hx, hy, pw, scheme, d, lent=False):
        combat2.Combat._impact(self, A, V, hx, hy, pw, scheme, d, lent=lent)
        if pw >= 4 and self.real.p is None: self.real.pulse(1.10 + 0.05 * (pw - 4), 8)
        if pw >= 5:
            A.white = V.white = 0.0
            self.image_impact(hx, hy, getattr(V, 'd', 0.0), dur=2)

    # ---- énergie (Tango)
    def tir(self, A, V, pw=3, res='hit', reaction=None, scheme=None, largeur=2.6, pose=None, tenue=5, vers=None, explose=0.3):
        """TIR DU DOIGT : un trait d'énergie instantané, du point le plus avancé de la pose de A jusqu'à V (ou jusqu'au point
        `vers` = (x, y)). res = 'hit' (V encaisse : éclat, réaction) | 'block' (V pare : étincelles, petit recul) | 'whiff'
        (le trait passe : V a bougé, il éclate plus loin). pose = nom ou (nom, index) de l'image de A qui tire."""
        D = self.D
        sc = scheme or A.c2['scheme']
        self._libere(A)
        if V is not None: A.look(V)
        A.rot = 0.0; A.sx = A.sy = 1.0
        if pose is not None: A.pose(*pose) if isinstance(pose, tuple) else A.pose(pose)
        ox, oy = self._bouche(A)
        d = A.face
        if vers is not None: x2, y2 = vers
        elif res == 'whiff': x2, y2 = ox + d * 420.0, oy + (V.y + V.mid - oy) * 0.4
        else: x2, y2 = V.x - d * V.sh.hw * 0.4, V.y + V.mid
        self.son('tir', 0.8, at=A)
        self.effet('lueur', ox, oy, 0.5, sc, 0.0, dur=5)
        e = self.effet('faisceau', ox, oy, 1.0, sc, math.degrees(math.atan2(y2 - oy, x2 - ox)), x2=x2, y2=y2, largeur=largeur, dur=5)
        self.rig.coup(-d, 0.0, 0.2)
        _decor(D, 'lumiere', (ox + x2) / 2, oy, COUL.get(sc, sc), 0.6, abs(x2 - ox) / 2 + 60.0, 5)
        yield 2
        if res == 'hit' and V is not None:
            self._libere(V); self._pose_touche(V, A)
            self.effet('explosion', x2, y2, explose, sc, 0.0, r=7.0 + 3.0 * pw, debris=0)
            self.son('explosion1', 0.85, at=x2)
            combat2.Combat._impact(self, A, V, x2, y2, pw, sc, d)
            self._reagit(V, d, pw, reaction)
        elif res == 'block' and V is not None:
            self._libere(V); V.look(A); self._pose(V, 'guard')
            self.effet('etincelles', x2, y2, 0.5 + 0.1 * pw, sc, 180.0 if d > 0 else 0.0)
            self.son('garde', 0.85, at=x2); V.jit = 0.6 + 0.3 * pw
            if reaction != 'aucune': self.S.act(V, self._r_recul(V, d, 6.0 + 4.0 * pw, 6, poussiere=pw >= 3))
        else:
            self.explosion(x2, max(self.sol + 4.0, y2), 0.4, sc)
        yield max(1, int(tenue) - 2)
        self.stop(e if isinstance(e, list) else [e], 2)

    def onde(self, A, V, pw=4, reaction=None, scheme=None, pose=None, portee=90.0):
        """ONDE DE LA PAUME (kiai) : A tend la paume, une onde part et repousse V s'il est à moins de `portee`"""
        D = self.D
        sc = scheme or A.c2['scheme']
        self._libere(A); A.look(V); A.rot = 0.0; A.sx = A.sy = 1.0
        if pose is not None: A.pose(*pose) if isinstance(pose, tuple) else A.pose(pose)
        ox, oy = self._bouche(A)
        d = A.face
        self.son('onde', 0.9, at=A); self.son('whoosh3', 0.6, at=A)
        self.effet('onde', ox, oy, 0.9, sc, 0.0 if d > 0 else 180.0); self.effet('vent', 0, 0, 0.6, 'white', 0.0 if d > 0 else 180.0, dur=8)
        self.rig.coup(d, 0.0, 0.5)
        yield 2
        if V is not None and abs(V.x - A.x) <= portee and abs(V.y - A.y) <= portee:
            self._libere(V); self._pose_touche(V, A)
            hx, hy = V.x - d * V.sh.hw * 0.4, V.y + V.mid
            self._impact(A, V, hx, hy, pw, sc, d)
            self._reagit(V, d, pw, reaction)
        yield 3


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
# yeux ROUGES du faux Evan : les yeux verts de la planche ont une quinzaine de teintes voisines selon les images
_VERTS_YEUX = [(0, g, 0) for g in (123, 128, 130, 132, 133, 136, 137, 138, 139, 141, 142, 143, 149, 151, 152, 156, 158, 163)]
sprites.SKINS['faux_evan'] = {c: (255, 34, 24) for c in _VERTS_YEUX + [(0, 151, 38), (6, 151, 14)]}
