# Combat continu du film 2 — `engine/combat2.py`

Répond au reproche du film 1 (« combo → arrêt → coupe → reprise ») : une **phrase de combat** = des briques enchaînées par
`yield from`, **sans gel, sans coupe**, filmée par une caméra-ressort qui suit tout. Le temps est continu : les ralentis sont de
vrais ralentis (les persos continuent de bouger, 0,11× à 0,5×), jamais des images figées.
Démo : `python3 -I scenes2/demo_combat.py` → `out/film2/demo_combat.mp4` (lire ce fichier : c'est le modèle d'une scène).

## Mise en place
```python
from engine import kit, film2, combat2
D, S = kit.scene(60, vue='cour', lumiere='crepuscule')        # ou le décor réaliste (engine/decor2.py)
E = kit.acteur(D, 'evan2', -130, face=1); M = kit.acteur(D, 'metallix2', 130, face=-1)
def main():
    C = combat2.Combat(D, S, E, M, bornes=(-900, 900))       # temps continu + caméra de combat + kit de chacun
    C.regle(E, coups_sol=['coup_de_poing', 'coup_de_pied'], coups_air=['coup_de_poing_2'], lanceur='uppercut_pied_montant',
            smash='coup_en_pique', garde=('garde_bloque', 2), touche=('touche_leger', 1), projete=('touche_lourd_assis', 1),
            a_terre=('projete_en_arriere_au_sol', 9), boule='boule_tourne', derape=('derape', 3))
    yield from C.ruee(E, M, pw=3)                              # … la phrase
```
`C.regle(A, …)` dit ce que le catalogue ne dit pas tout seul. Listes : `coups_sol`, `coups_air`, `lanceur`, `smash` (animations
d'attaque AVEC `impact`). Rôles (nom d'animation, de pose fixe, ou `(animation, n° d'image)` pour une image fixe) : `repos garde
touche projete a_terre se_releve course saut chute atterrit boule derape charge rayon essouffle vol`. Autres : `scheme` (couleur
des effets : blue, red, gold, purple, green, cyan, fire, white), `matiere='metal'|'chair'` (bruit des coups reçus), `vole`,
`vitesse`, `homing`. Sans réglage, le moteur cherche par nom dans le catalogue et **avertit** de ce qui manque (à lire au build).
**Regarde chaque image choisie** (`sprites.strip`) : certaines animations d'origine passent tête en bas (`projete_en_vrille`,
`se_releve_du_dos`, `coup_de_pied_tournoyant` d'evan2) → prendre une image fixe droite, ou regrouper les bonnes images :
`E.sh.add_anim('boule_tourne', ['r21_5', …, 'r21_9'], fps=24, loop='loop', ancre='centre')`.

## Briques (toutes : `yield from C.<brique>(…)`) — A attaque, V subit
| Brique | Ce qu'elle fait |
|---|---|
| `frappe(A, V, coup=None, pw=2, res='hit', ralenti=None, reaction=None, vite=1, recup=None)` | UN coup au contact du pixel. `res` : `'hit'`, `'block'` (V pare, étincelles), `'whiff'`. `recup=1` : enchaîne tout de suite |
| `ruee(A, V, coup, pw=3, ralenti='moyen')` | fonce de loin (ruban de vitesse, poussière, vent) et frappe au ralenti |
| `combo(A, V, coups=None, n=5, pw=1, pw_fin=3, fin=None, blocs=())` | suite de coups sans pause ; `fin` : `'recul' 'haut' 'bas' 'envol' 'sol'` ; `blocs` = index parés |
| `lanceur(A, V, pw=3, hauteur=96)` | envoie V en l'air et A le rejoint aussitôt (`suit=True`) |
| `rejoint(A, V)` · `combo_aerien(A, V, n=4)` | poursuite en l'air · combo en l'air (V reste suspendu tant qu'on le frappe) |
| `smash(A, V, pw=4, ralenti='fort', angle=58)` | écrase V au sol : cratère, débris, rebond ; A retombe |
| `change_lieu(A, V, decor, lumiere=, etat=, x=0, fin='sol'\|'pieds', mur=None, vx=40)` | V est projeté DANS UN AUTRE LIEU : il file hors champ, coupe dans le mouvement, arrive dans le nouveau décor à la même vitesse et s'y écrase ; `decor=None` = autre bout du même décor. 2 à 4 fois par grand combat |
| `projection(A, V, coup, pw=4, vx=30, fin='sol'\|'pieds', mur=None)` | V vole très loin (la caméra file avec lui), rebondit, glisse ; `mur=x` : il s'y écrase |
| `esquive(V, A, coup, sens='arriere'\|'dos')` · `contre(V, A, coup, pw=3)` | V évite le coup de A (recul, ou passe dans son dos) · puis riposte |
| `teleport(A, x=, y=, derriere=V, devant=V, au_dessus=V, ecart=)` | disparaît / reparaît (2 images de vide) |
| `clash(A, B, coupA, coupB, pw=3)` | les deux frappent en même temps : onde, ralenti fort, les deux reculent |
| `rafale(A, B, dur=44, fin=None\|'A'\|'B'\|'clash')` | échange de coups parés à haute vitesse |
| `homing(A, V, n=3, fin='haut')` | homing attack en série — **Evan seulement** (erreur sinon) |
| `charge(A, dur=36, niveau=1)` · `aura(A)` / `stop(effets)` | concentration : aura, sol qui gronde, cadre qui tremble |
| `rayon(A, V, dur=40, pousse=150, fin='envol', touche=True)` | rayon d'énergie : V encaisse en garde, repoussé, puis explosion (à faire après `charge`) |
| `duel_rayons(A, B, dur=90, profil=((t, pos)…), gagnant=None\|A\|B)` | deux rayons, point de choc qui avance / recule, explosion |
| `boules(A, V, n=4, esquives=(0, 2))` | salve de boules d'énergie ; `esquives` = celles que V évite d'un bond |
| `transformation(A, dur=50, scheme='gold', change='superevan')` | montée d'aura, flash, onde ; `change` = nouvelle planche (`C.devient`) |
| `explosion(x, y, force, scheme)` | explosion seule (non bloquant : pas de `yield from`) |
| `saut(A, x, y, h)` · `retombe(A)` · `recule(A, dist)` · `releve(V)` | déplacements utilitaires |
| `attendre(V)` | attend la fin de la réaction de V (vol, glissade, relevé) |
| `epuise(A, B, dur=60)` … `reprise()` | **la pause** (voir « Répliques ») |

`pw` = puissance 1..5 : règle l'effet, le bruit, le recul par défaut (1-2 petit recul, 3 glissade, 4-5 envol) et la secousse.
`reaction` peut être un nom ou un dict : `dict(kind='envol', vx=12, fin='sol', releve=False)`, `dict(kind='recul', dist=46, dur=12)`.

## Enchaîner sans pause — les règles
- La réaction de V (recul, envol, chute, relevé) tourne **dans sa propre tâche** : la brique rend la main dès la fin du geste de
  A. Enchaîne tout de suite la suivante ; si V vole encore, le coup suivant le **suit** et le cueille là où il est.
- Pour laisser une projection se voir : `yield from C.attendre(V)` puis `C.ruee(A, V)` (V bouge pendant l'attente : pas de trou).
- Jamais de `yield N` nu au milieu d'une phrase, jamais de `kit.coupe`/`D.cam.cut` : la caméra de combat s'occupe de tout.
- Une brique frappe toujours au contact réel ; si le build affiche « ne touche pas (0 px en commun) », change de coup.
- Chacun ses capacités : homing = Evan ; pas de vol ni de rayon pour Evan et Erzo de base (`vole`, rôle `rayon` : ne les règle
  que pour ceux qui y ont droit). Le sens des effets, le miroir des sprites et les bruits sont automatiques.

## Ralentis
`ralenti=` sur toute brique de frappe : `'leger'` 0,50× · `'moyen'` 0,30× · `'fort'` 0,18× · `'enorme'` 0,11× (ou `None`).
Rampe douce avant l'impact, tenue, retour à 1×. **RARES** (demande de l'utilisateur) : le moteur n'en accepte qu'un toutes les
12 s (`C.ralenti_ecart = 360` images) et ignore les autres ; `'fort!'` (avec « ! ») passe toujours. Par défaut : aucun, sauf
`projection` = moyen, `smash` et `clash` = fort. Vitesse générale : `D.ts = 1.15` (combat nerveux).
Pendant un ralenti la caméra pousse vers l'impact, les effets `r_…` et les sons restent calés sur l'image affichée.

## Caméra (automatique)
Ressort critique-amorti : anticipe dans le sens du meneur, serre au contact (jusqu'à `zmax` 6,2), élargit quand ils s'écartent
(pas en dessous de `zmin` 3,4), file avec celui qui est projeté, penche un peu dans les panoramiques (≤ 2°, 4° sur un choc),
tremble pendant les charges, dérive en permanence (jamais fixe) — et garde les sujets dans le cadre (marges 10 %).
Si les deux persos sont trop loin pour tenir à `zmin`, elle suit le **meneur** seul : ne laisse pas deux persos se tirer dessus à
plus de ~300 unités (téléporte / fais reculer à 150-250). **Il y a toujours au moins un combattant à l'image** : si le meneur est
hors champ (il vient de changer, il arrive de loin), le cadre reste sur celui qu'on voit, décalé et un peu élargi (0,9 × `zmin`)
du côté d'où l'autre arrive, et ne passe au meneur que lorsqu'il entre dans le champ — jamais de saut ni de cadre vide. Réglages : `Combat(…, zmin=, zmax=)`, `C.sujets(E, M, X, meneur=E)`
(3 combattants ou plus), `C.rig.serre = 1.1` (plus serré), `C.rig.avance = 0` (sans anticipation).
`C.camera(False)` rend la caméra à la scène (dialogue, insert) ; `C.camera(True, coupe=True)` la reprend. `C.fin()` en fin de combat.

## Une phrase de ~15 s
```python
yield from C.ruee(E, M, 'coup_de_pied_haut', pw=3)                    # ralenti moyen à l'impact
yield from C.combo(E, M, n=6, pw=1, pw_fin=2, fin='recul')            # 6 coups sans pause
yield from C.lanceur(E, M, pw=3)                                      # en l'air, Evan suit
yield from C.combo_aerien(E, M, n=4)
yield from C.smash(E, M, pw=4)                                        # ralenti fort, cratère
yield from C.attendre(M)
yield from C.teleport(M, derriere=E)                                  # Metallix répond dans son dos
yield from C.frappe(M, E, 'coup_de_poing', pw=3, ralenti='moyen')
yield from C.combo(M, E, n=5, pw=1, pw_fin=2, fin='recul')
yield from C.projection(M, E, 'coup_de_pied', pw=4, fin='pieds', vx=19)
yield from C.attendre(E)                                              # Evan vole loin, se rétablit en dérapant
yield from C.ruee(M, E, 'coup_de_poing_ruee', pw=3, ralenti='leger')
yield from C.clash(E, M, 'coup_de_poing_fort', 'coup_de_poing_fort', pw=4)
yield from C.rafale(E, M, dur=58)
yield from C.esquive(E, M, 'coup_de_pied', sens='dos'); yield from C.contre(E, M, 'coup_de_pied_haut', pw=3)
```

## Répliques (`engine/film2.py` : le texte vient du script, par numéro de battement)
Le combat ne s'arrête que quand ils sont **épuisés** ou qu'ils **parlent** :
```python
yield from C.epuise(E, M, dur=20)        # ils soufflent (rôle « essouffle », image fixe), la caméra se calme
C.camera(False)                          # la scène cadre : gros plan de celui qui parle
yield from F.L(12, cadre='gros')         # réplique #12, mot pour mot
yield from F.L(13, cadre='gros')
C.camera(True, coupe=True); C.reprise()  # retour à la caméra de combat (coupe franche), le combat reprend
```
Une réplique courte criée **pendant** l'action : `F.bg(14)` (sans `yield from`, la phrase continue ; sous-titre `pos='haut'`
si le bas est chargé). Pour relever un perso à terre avant sa réplique : `yield from C.releve(A)` ou l'animation du catalogue.

## Décor, effets, sons : rien à faire dans la scène
- **Le décor réagit tout seul** (`engine/decor2.py`, si le décor posé est un décor film 2) : chaque brique envoie `choc`
  (impacts pw ≥ 2, départs de ruée, atterrissages, écrasements, clash, charges, explosions), `degat` (cratère d'un smash, fissure
  d'une longue glissade ou d'un clash, trou dans un mur, brûlure d'un rayon) et `lumiere` (rayons, boules, auras, gros chocs).
  Sur un décor du film 1 ces appels ne font rien et le cratère est dessiné par l'effet `r_cratere`.
- **Effets** : les kinds réalistes `r_…` de `engine/fx2.py` (voir FX2.md) sont pris d'office ; `C.realiste = False` revient à
  ceux du film 1. Matière du sol : `C.poussiere = 'beton'|'sable'|'terre'…`, `C.matiere = 'beton'|'pierre'|'terre'|'bois'…`.
  Effet à la main dans le même langage : `C.effet('choc', x, y, force, scheme, angle)`, `C.son('coup3', at=x)`.
  Pour faire bouger un effet en cours (rayon, boule) : `D.fx_set(e, x=…, y=…)` — ne jamais modifier `e['p']` en place.
- **Sons** : uniquement de vrais enregistrements du catalogue `assets/sfx` (groupes `combat2.SONS`, joués à tour de rôle :
  coups, métal, parades, whoosh, sol, débris, téléportation, charge, rayon, explosions…), crédités par `kit.run`. Aucun son
  synthétisé. Musique et ambiance : `kit.sfx` / `kit.musique` dans la scène, comme d'habitude.

## Caler un temps fort sur la musique
Rien d'automatique (les ralentis décalent tout). Méthode : `python3 -I scenes2/<scène>.py build`, lire les images des impacts
dans `out/film2/<scène>_timeline.json` (`impacts` : image, attaquant, puissance), puis soit décaler le départ de la musique,
soit faire partir la phrase au bon moment : `yield from C.jusqua(int(12.4 * 30))` (attend l'image réelle voulue — à placer
dans une pause ou avant une ruée, jamais au milieu d'un combo).

## Limites connues
- Les répliques et tout `yield N` comptent en pas de simulation : hors ralenti 1 pas = 1 image (pas de ralenti pendant un dialogue).
- `D.f` = image réelle ; `D.now_s()` = temps simulé. Effets du film 1 : âge entier (saccadés au ralenti) ; `r_…` : fluides.
- Robots / persos sans animation « à terre » ou « se relève » : régler une image fixe (`a_terre=('projete', 1)`), sinon le
  moteur prend la garde et l'annonce. `combo` / `combo_aerien` prennent les coups du kit à tour de rôle : mets-en 3 à 5 variés.
- Mur : `projection(mur=x)` suppose un mur du décor à cet x (voir `decor2.info(decor)['murs']`) ; `bornes=` empêche de sortir.
- 3 combattants : les briques restent à deux ; lance la seconde paire dans une tâche (`kit.maintenant(D, C.combo(X, Y))`).
