"""Outils communs aux scènes de la bataille finale (s33, s34, s36) : kits des combattants, coupe d'effets, duel de rayons
qui dure pendant les répliques (C.duel_rayons lancé en tâche), petites briques d'effets."""
import math
from engine import kit, combat2, decor2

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
class Duel:
    """C.duel_rayons lancé EN TÂCHE pendant que la scène joue les répliques et ses cadrages : le point de choc suit `profil`
    ((image, position 0 = sur A … 1 = sur B), …). On l'arrête avant son explosion finale par .stop() (la scène décide de la
    fin : insert, relance, victoire). L'effet survit aux coupes du kit."""

    def __init__(self, C, A, B, dur, profil, schemes=None, largeur=10.0, sombre_b=True):
        D = C.D
        self.C, self.D, self.A, self.B = C, D, A, B
        tot = int(dur) + 60
        pr = tuple((min(1.0, f / float(tot)), v) for f, v in profil) + ((1.0, profil[-1][1]),)
        self.u_fin = profil[-1][1]
        n0 = len(D.fxs)
        self.t = kit.maintenant(D, C.duel_rayons(A, B, dur=tot, profil=pr, schemes=schemes, largeur=largeur))
        self.fx = next((e for e in D.fxs[n0:] if e['kind'] == 'r_duel'), None)
        if self.fx is not None:
            self.fx['keep'] = True
            if sombre_b: D.fx_set(self.fx, sombre_b=True)
        self.fin = D.f + int(dur)

    def reste(self):
        return max(0, self.fin - self.D.f)

    def stop(self, fondu=2):
        self.t.alive = False
        if self.fx is not None:
            self.fx['keep'] = False; self.D.stop_fx(self.fx, fondu)
        self.C.rig.trem = 0.0
