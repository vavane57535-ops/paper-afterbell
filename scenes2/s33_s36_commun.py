"""Outils communs aux scènes de la bataille finale (s33, s34, s36) : kits des combattants, coupe d'effets, duel de rayons
qui dure pendant les répliques (C.duel_rayons lancé en tâche), petites briques d'effets."""
import math
from engine import kit, combat2, decor2
from engine.director import ease

FPS = 30
DEMISE = 'assets/music/libres/08_espoir_remontee/heroic_demise.mp3'
MINORITY = 'assets/music/libres/08_espoir_remontee/heroic_minority.mp3'


# ------------------------------------------------------------------------------------------------ kits (C.regle)
def kit_chronox(C, X):
    C.inscrit(X)
    return C.regle(X, coups_sol=['griffe', 'coup_de_poing', 'coup_de_pied', 'griffe_ronde', 'coup_de_pied_haut', 'griffe_lourde',
                                 'coup_court', 'coup_de_pied_tournant'],
                   coups_air=['griffe', 'coup_de_poing', 'coup_de_pied', 'griffe_ronde'], lanceur='uppercut_griffe',
                   smash='tranche_verticale', garde=('idle_combat', 0), touche=('touche', 1), projete='projete', a_terre='a_terre',
                   course='dash', saut='saute', chute='tombe', atterrit='atterrit', derape=('idle_combat', 0),
                   charge=('tir_sphere_sombre', 1), rayon=('tir_rayon_noir', 1), essouffle=('epuise', 0), vol='dash_vol',
                   vole=True, scheme='purple')


def kit_evan(C, E):
    C.inscrit(E)
    return C.regle(E, coups_sol=['coup_de_poing', 'coup_de_pied', 'combo_poings', 'coup_de_pied_haut'], garde=('garde', 0),
                   touche=('touche', 1), projete=('touche', 1), charge=('charge_tir_deux_mains', 4),
                   rayon=('charge_tir_deux_mains', 6), essouffle=('epuise', 0), vol='vol_horizontal', vole=True, scheme='gold')


def kit_ashura(C, A):
    C.inscrit(A)
    return C.regle(A, coups_sol=['coup_de_poing', 'combo_poings', 'coup_de_pied', 'coup_de_pied_haut', 'griffe', 'tranche_chaos',
                                 'tranche_tournoyante', 'croissant_tranchant'],
                   coups_air=['coup_de_poing', 'griffe', 'coup_de_pied_haut'], garde=('garde', 3), touche=('touche', 1),
                   projete='projete', a_terre=('a_terre', 2), se_releve='se_releve', course='patine_flammes', saut='saute',
                   derape=('derape', 0), essouffle=('se_releve_genou', 0), vol='dash_enflamme', vole=True, scheme='gold')


def kit_hanane(C, H):
    C.inscrit(H)
    return C.regle(H, coups_sol=['attaque_en_boule', 'eclair_du_doigt'], coups_air=['attaque_en_boule'], garde='genoux_flechis',
                   touche='touchee', course='court', saut='saut_ressort', boule='boule', derape='genoux_flechis',
                   scheme='green', vitesse=26.0)


def kit_erzo(C, R):
    C.inscrit(R)
    return C.regle(R, coups_sol=['grand_direct', 'direct_rapide_b', 'uppercut_tournoyant', 'coup_de_pied_avant'],
                   lanceur='bond_explosif_uppercut', garde='neutre_garde_profil', touche=('touche', 0), course='sprint',
                   saut='s_elance_vers_le_haut', chute='chute', atterrit='atterrit', derape=('derape', 1), scheme='fire')


# ------------------------------------------------------------------------------------------------ coupes, effets
def coupe_fx(D, sauf=()):
    """à une coupe faite à la main (changement de lieu) : les effets posés dans le monde s'arrêtent"""
    for e in D.fxs:
        if e.get('keep') or e in sauf: continue
        if e['t0'] <= D.f and D.f - e['t0'] < e['dur']: e['dur'] = max(0, D.f - e['t0'])
    for a in D.actors: a.trail_n = 0


def garde_fx(*es):
    """ces effets survivent aux coupes du kit (gros plans pendant un duel de rayons, auras)"""
    for e in es:
        for q in (e if isinstance(e, (list, tuple)) else [e]):
            if q is not None: q['keep'] = True


def lache_fx(D, *es, fondu=4):
    for e in es:
        for q in (e if isinstance(e, (list, tuple)) else [e]):
            if q is not None:
                q['keep'] = False; D.stop_fx(q, fondu)


def aura(D, a, couleur, dur=100000, h=None, intensite=1.0, sombre=False, eclairs=0, off=(0.0, 0.0), keep=True):
    """aura réaliste attachée (derrière + liseré devant) -> [effets]"""
    h = h or a.sh.stand_h * 1.7
    p = dict(attach=a, off=off, h=h, l=h * 0.4, couleur=couleur, sombre=sombre)
    es = [D.fx('r_aura', int(dur), 'under', intensite=intensite, eclairs=eclairs, **p),
          D.fx('r_aura', int(dur), 'over', intensite=intensite * 0.7 if not isinstance(intensite, list) else intensite,
               devant=1.0, etincelles=0, **p)]
    if keep: garde_fx(es)
    return es


def tremble(D, a, dur, amp=1.0):
    """le perso tremble (effort, immobilisé) pendant dur images"""
    def g():
        for _ in range(int(dur)):
            a.jit = amp
            yield 1
    return D.go(g(), 'fx')


def flotte(D, a, amp=1.6, per=70):
    """perso en lévitation : image FIXE qui monte et descend doucement (tâche à tuer : t.alive = False)"""
    def g():
        k = 0; prev = 0.0
        while True:
            v = amp * math.sin(k * 2 * math.pi / per)
            a.y += v - prev; prev = v; k += 1
            yield 1
    return D.go(g(), 'fx')


def blanc(D, dur=24, tenue=8, alpha=1.0):
    """éclair blanc plein écran : monte en 3 images, tient `tenue`, redescend (jamais plus d'une seconde de blanc)"""
    es = [D.fx('flash', 3, 'screen', color=(255, 255, 255), alpha=alpha, curve='in'),
          D.fx('flash', int(tenue), 'screen', color=(255, 255, 255), alpha=alpha, curve='hold', delay=3),
          D.fx('flash', int(dur - tenue), 'screen', color=(255, 255, 255), alpha=alpha, curve='out', delay=3 + int(tenue))]
    garde_fx(es)                                  # l'éclair passe par-dessus les coupes
    return es


# ------------------------------------------------------------------------------------------------ duel de rayons « tenu »
def nom(a, *noms):
    """premier nom d'animation / de pose qui existe sur la planche de a (sinon le dernier : l'erreur dira lequel manque)"""
    for n in noms:
        if a.sh.cat.has(n): return n
    return noms[-1]


class Duel:
    """C.duel_rayons lancé EN TÂCHE, sans fin, pendant que la scène joue ses répliques et ses cadrages. Le point de choc
    (0 = sur A … 1 = sur B) se pilote en direct : .vers(valeur, en_images). .stop() l'arrête (insert long, victoire).
    L'effet survit aux coupes du kit ; le son du rayon est entretenu par tranches de 5 s et coupé net au .stop()."""

    def __init__(self, C, A, B, u=0.5, schemes=None, largeur=10.0, sombre_b=True, vol=0.5, maxi=9000):
        D = C.D
        self.C, self.D, self.A, self.B = C, D, A, B
        self.tot = int(maxi); self.i = 0; self.vol = vol; self.trem = 0.35; self.ja = self.jb = 1.0
        self.pr = [(0.0, float(u)), (1.0, float(u))]
        self.fx = None; self.evs = []
        n0 = len(D.fxs)

        def run():
            g = C.duel_rayons(A, B, dur=self.tot, profil=self.pr, schemes=schemes, largeur=largeur)
            C.son = lambda *a, **k: None                      # ses sons de départ (prévus pour un duel court) : remplacés
            try: v = next(g)
            finally: del C.son
            self._sons()
            self.fx = next((e for e in D.fxs[n0:] if e['kind'] == 'r_duel'), None)
            if self.fx is not None:
                self.fx['keep'] = True
                if sombre_b: D.fx_set(self.fx, sombre_b=True)
            while True:
                self.i += 1
                if self.i % 150 == 0: self._sons()
                j = min(0.8, 3.0 / max(1.0, D.cam.z))         # tremblement des tireurs : discret en gros plan
                A.jit = j * self.ja; B.jit = j * self.jb
                C.rig.trem = self.trem
                yield v
                try: v = next(g)
                except StopIteration: return
        self.t = kit.maintenant(D, run())
        if self.t is None: self.t = D.tasks[-1] if getattr(D, 'tasks', None) else None

    def _sons(self):
        D, C = self.D, self.C
        evs = []; orig = D.sfx
        def spy(*a, **k):
            e = orig(*a, **k); evs.append(e); return e
        D.sfx = spy
        try:
            C.son('rayon', self.vol, dur=5.9, fi=0.4, fo=0.8); C.son('rayon_arc', self.vol * 0.6, dur=5.9, fi=0.4, fo=0.8)
            C.son('grondement', self.vol * 0.8, dur=5.9, fi=0.4, fo=0.8)
        finally: del D.sfx
        self.evs = [e for e in evs if isinstance(e, dict)]

    def val(self):
        u = self.i / float(self.tot); pts = self.pr
        for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
            if u <= t1: return v0 + (v1 - v0) * ease((u - t0) / max(1e-6, t1 - t0), 'io')
        return pts[-1][1]

    def vers(self, v, en=30):
        """le point de choc glisse vers v (0 = sur A … 1 = sur B) en `en` images"""
        u0 = self.i / float(self.tot); v0 = self.val()
        u1 = min(0.9999, u0 + max(1, int(en)) / float(self.tot))
        self.pr[:] = [(0.0, v0), (u0, v0), (u1, float(v)), (1.0, float(v))]

    def choc(self):
        (ax, ay), (bx, by) = self.C._bouche(self.A), self.C._bouche(self.B)
        u = self.val()
        return ax + (bx - ax) * u, ay + (by - ay) * u

    def puissance(self, p):
        if self.fx is not None: self.D.fx_set(self.fx, puissance=float(p))

    def stop(self, fondu=2):
        D = self.D
        if self.t is not None: self.t.alive = False
        if self.fx is not None:
            self.fx['keep'] = False; D.stop_fx(self.fx, fondu)
        self.C.rig.trem = 0.0
        for e in self.evs:                                    # le son du rayon s'arrête avec lui
            if D.f < e['f'] + e.get('dur', 0.0) * FPS:
                e['dur'] = max(0.06, (D.f - e['f']) / float(FPS) + 0.3); e['fo'] = min(0.3, e['dur'] / 2); e['fi'] = min(e.get('fi', 0.0), e['dur'] / 2)
