# Effets réalistes du film 2 — `engine/fx2.py` (kinds `r_*`)

Enregistrés dans `fx.FX` dès que `engine.fx` est importé (donc aussi dans les processus de rendu). Tout est calculé par le
code (aucune image). Appel : `D.fx(kind, durée_images, couche, **params)` — couches `'under'` (sur le décor, derrière les
persos), `'over'` (devant), `'screen'`, `'top'`. Positions et tailles en unités MONDE (1 = 1 pixel de planche, sol y = 0).

Règles communes
- **Âge flottant** accepté (ralenti) ; résultat déterministe (graine du Director).
- **Couleurs** : `blanc or jaune bleu cyan rouge vert violet rose feu orange chaos sombre cristal glace turquoise`,
  ou `'#rrggbb'`, ou un triplet BGR, ou un schéma du film 1 (`gold`, `blue`…).
- **Paramètres pilotables** (marqués ⏱) : un nombre, ou des clés `[(âge, valeur), …]` interpolées.
- Lumière fondue en mode « écran » (pas d'aplat blanc) ; les ondes, la chaleur et les téléportations **déforment l'image
  déjà dessinée** : en `'under'` seul le décor ondule, en `'over'` les persos aussi.
- `sol=` : y du sol (défaut 0) pour les rebonds et la lumière projetée ; `sol=None` en plein ciel.
- `attach=acteur` remplit `x, y` (pieds + `off`). Profondeur : `d=` comme les autres effets.

| Kind | Ce que c'est | Paramètres (défaut) | Durée |
|---|---|---|---|
| `r_choc` | impact d'un coup : éclair blanc, plan du choc, anneau qui déforme, étincelles | `x, y, force` 0..1 (0.6), `couleur` (blanc), `angle` ° sens où part le coup, `r` rayon de l'onde (12+26·force), `plat` (1 ; 0.3 contre le sol), `etincelles`, `ouverture` (170), `couleur_etincelles`, `sol` | 10–14 |
| `r_onde` | onde de choc (déformation + bande de lumière) | `x, y, r` (60), `r0`, `plat` (1 air, 0.26 sol), `force`, `epaisseur` (0.13), `couleur` (None = presque invisible), `alpha` | 12–20 |
| `r_poussiere` | volutes de poussière / fumée douces, éclairées par le haut | `x, y, n` (14), `taille` (9), `couleur` (`sable beton terre fumee noire blanche sombre feu` ou hex), `dir` (None = s'étale au ras du sol des deux côtés), `ouverture` (70), `vitesse` (2.2), `etale`, `montee` (0.22), `alpha` (0.8) | 25–45 |
| `r_debris` | éclats solides : gravité, rebonds, rotation, flou de mouvement | `x, y, n` (12), `force` (4.5), `dir` (90), `ouverture` (120), `g` (0.3), `sol` (0), `matiere` (`beton pierre terre metal bois cristal`), `taille` (3) | 35–60 |
| `r_etincelles` | étincelles incandescentes | `x, y, n` (18), `vitesse` (5), `dir` (90), `ouverture` (360), `g` (0.3), `couleur` (or), `sol`, `taille` | 14–30 |
| `r_fissure` | fissures au sol, **persistantes** (couche `'under'`, longue durée) | `x, y, r` (22), `n` branches (7), `plat` (0.26), `lueur` couleur (incandescentes puis refroidissent), `lueur_duree` (45), `pousse` (3), `fin` (12), `graine` | 300+ |
| `r_cratere` | cratère au sol, persistant (`'under'`) | `x, y, r` (22), `n` (9), `plat`, `lueur`, `lueur_duree`, `pousse`, `fin`, `graine` | 300+ |
| `r_explosion` | éclair, boule de feu → fumée, onde, débris, étincelles, lumière au sol | `x, y, r` (35), `force` (0.8), `sol`, `matiere`, `debris` (auto ; 0 = aucun), `fumee`, `couleur` (None = feu ; sinon explosion d'énergie colorée sans fumée) | 45–60 (énergie : 24–30) |
| `r_faisceau` | rayon d'énergie (kamehameha) : cœur blanc, halo, filaments, arcs, air qui ondule, éclat au bout, lumière au sol | `x0, y0, x1, y1` ⏱, `largeur` ⏱ (10), `couleur` (bleu), `sombre` (rayon noir à bords colorés), `pousse` (5 images pour atteindre la cible), `fin` (6 : s'amincit), `puissance` ⏱, `impact` (True), `bulbe` (1), `eclairs` (3), `chaleur` (1), `sol` | 30–90 |
| `r_duel` | deux rayons + boule de collision, arcs, ondes | `xa, ya, xb, yb` ⏱, `u` ⏱ position du choc de A (0) vers B (1), `couleur_a/b`, `sombre_a/b`, `largeur`, `pousse` (6), `fin`, `puissance` ⏱, `sol` | 60–150 |
| `r_boule` | sphère d'énergie (charge, projectile) | `x, y` ⏱, `r` ⏱ (8), `couleur`, `sombre`, `puissance` ⏱, `aspire` (nb de filets aspirés), `eclairs`, `sol`, `fadein` (2), `fadeout` (3) | libre |
| `r_aura` | flammes d'énergie autour d'un perso | `attach=acteur` (ou `x, y` pieds), `h` (56), `l` demi-largeur (22), `couleur` (or), `intensite` ⏱, `sombre`, `devant` (0..1 : creuse le centre, pour une copie `'over'`), `eclairs`, `couleur_eclairs`, `etincelles` (8), `sol`, `fadein`, `fadeout`, `vitesse` | libre |
| `r_eclair` | arcs autour d'un point (`r, n`) **ou** foudre d'un point à un autre (`x2, y2`, `branches`) | `x, y` ⏱, `couleur` (vert), `epaisseur` (0.45), `rythme` (2 images par tracé), `zigzag`, `alpha`, `lueur` | 6–40 |
| `r_teleport` | colonne de lumière + image aspirée + anneau au sol | `x, y` (pieds), `h` (34), `couleur` (cyan), `sens` (+1 départ, −1 arrivée), `force` | 10–14 |
| `r_trainee` | ruban de vitesse | `pts=[(x, y)…]` **ou** `x, y → x2, y2` **ou** `x, y, vx, vy, len` ; `l` largeur (9), `couleur`, `alpha`, `fadeout` | 8–16 |
| `r_vent` | traits de vent (espace écran) + flou de filé | `dir` ° (180 = file vers la gauche), `n` (26), `vitesse` (70 px/i), `longueur` (300), `epaisseur`, `alpha` (0.5), `couleur`, `flou` ⏱ px (floute ce qui est déjà dessiné), `fadein`, `fadeout` | libre |
| `r_lueur` | lumière projetée | `x, y, r` ⏱ (40), `couleur`, `intensite` ⏱ (0.8), `sol` (True = flaque aplatie ; False = halo rond), `coeur`, `pulsation`, `fadein`, `fadeout` | libre |
| `r_feu` | `mode='foyer'` (`l` 14, `h` 30, `fumee`) · `'jet'` (`dir`, `l` 80, `largeur` 22, `pousse`) · `'braises'` (`l`, `h`, `n`) | `x, y` ⏱, `couleur` (`feu` = vraie flamme ; sinon énergie colorée), `intensite` ⏱, `fadein`, `fadeout`, `sol` | libre |
| `r_cristal` | `mode='pousse'` : pics qui jaillissent du sol (`n` 7, `h` 34, `l` 22, `pousse` 5, `fin` 5, `incline` 38) · `'eclats'` : éclats projetés (`n, force, dir, ouverture, taille, sol`) | `x, y`, `lueur` (cristal) | 40–90 |
| `r_ombre` | `mode='tentacules'` : de `x, y` vers `x2, y2` ⏱ (ou `dir` + `l`), `n` (5), `largeur` (7), `pousse` (8), `fin` (6), `ondulation` · `'fumee'` : fumée noire à reflets violets (params de `r_poussiere`) | `couleur` (sombre), `alpha` | 30–90 |

## Exemples

```python
# coup de poing qui porte (au point de contact cx, cy ; le coup part vers la droite)
D.fx('r_choc', 12, 'over', x=cx, y=cy, force=0.7, angle=0)
# gros coup : + onde dans l'air, poussière au sol
D.fx('r_choc', 14, 'over', x=cx, y=cy, force=1.0, angle=20, couleur='or')
D.fx('r_onde', 16, 'under', x=cx, y=cy, r=70, force=0.9)
D.fx('r_poussiere', 34, 'over', x=cx, y=0, n=14, taille=10, couleur='beton')

# écrasement au sol : cratère qui reste, fissures rougeoyantes, débris, onde au ras du sol
D.fx('r_cratere', 9999, 'under', x=x, y=0, r=26, lueur='orange')
D.fx('r_onde', 18, 'under', x=x, y=0, r=90, plat=0.26, force=1.0)
D.fx('r_debris', 50, 'over', x=x, y=1, n=18, force=5.5, matiere='beton')
D.fx('r_poussiere', 40, 'over', x=x, y=0, n=18, taille=12, couleur='beton')

# aura de transformation (derrière + liseré devant), attachée au perso
D.fx('r_aura', 90, 'under', attach=E, h=58, l=22, couleur='or', eclairs=2)
D.fx('r_aura', 90, 'over', attach=E, h=58, l=22, couleur='or', devant=1.0, intensite=0.7, etincelles=0)
# aura sombre (Dark Evan / Chronox) : sombre=True, couleur='chaos' ou 'sombre'

# kamehameha : charge (la boule grossit) puis rayon qui avance en 6 images et pousse la cible
D.fx('r_boule', 40, 'over', x=mx, y=my, r=[(0, 2), (30, 9)], couleur='bleu', aspire=22, eclairs=3)
yield 40
D.fx('r_faisceau', 60, 'over', x0=mx, y0=my, x1=[(0, tx), (60, tx + 80)], y1=my, largeur=11, couleur='bleu', pousse=6)
# rayon noir de Chronox : couleur='sombre', sombre=True

# duel de rayons : le point de choc recule vers B
D.fx('r_duel', 120, 'over', xa=ax, ya=ay, xb=bx, yb=by, u=[(0, 0.5), (40, 0.35), (110, 0.85)],
     couleur_a='bleu', couleur_b='sombre', sombre_b=True, largeur=11)

# téléportation : départ ici, arrivée là
D.fx('r_teleport', 12, 'over', x=E.x, y=E.y, couleur='cyan', sens=1)
D.fx('r_teleport', 12, 'over', x=nx, y=ny, couleur='cyan', sens=-1)

# dash : ruban + décor filé + traits de vent
D.fx('r_trainee', 12, 'under', x=x0, y=y0 + 17, x2=x1, y2=y0 + 17, l=12, couleur='bleu')
D.fx('r_vent', 30, 'under', dir=180, n=0, flou=41)          # ne floute que le décor
D.fx('r_vent', 30, 'over', dir=180, n=30, alpha=0.5)

# Hanane : électricité verte qui crépite sur elle, puis décharge vers la cible
D.fx('r_eclair', 40, 'over', attach=HN, off=(0, 17), r=22, n=4, couleur='vert')
D.fx('r_eclair', 10, 'over', x=HN.x, y=HN.y + 20, x2=tx, y2=ty, couleur='vert')

# Luna : jet de flammes ; Chronox : pics de cristal et tentacules d'ombre
D.fx('r_feu', 50, 'over', mode='jet', x=LU.x + 8, y=LU.y + 20, dir=0, l=80, largeur=24)
D.fx('r_cristal', 70, 'over', mode='pousse', x=tx, y=0, n=8, h=40, l=22)
D.fx('r_ombre', 60, 'over', mode='tentacules', x=CH.x, y=CH.y + 22, x2=tx, y2=ty, n=5)
```

## À savoir
- `r_trainee` avec `attach=` : le Director ne remplit l'historique `pts` que pour le kind `trail` ; ajouter `'r_trainee'`
  au test `e['kind'] == 'trail'` dans `Director` (une ligne) pour un ruban qui suit un acteur, sinon donner `pts`/`x2,y2`.
- Marques persistantes (`r_fissure`, `r_cratere`) : ce sont des effets à longue durée (pas les `D.decal` de la cour) ;
  elles sont plates sur le plan d = 0, `plat` règle l'écrasement de perspective.
- Coût (1080p) : presque tout < 10 ms ; `r_explosion` ≈ 45 ms ; `r_faisceau` / `r_duel` ≈ 40–65 ms (≈ 100 en gros plan).
- Planches de contrôle : `python3 -I tools/fx2_planches.py [kinds…]` → `out/film2/fx/<kind>.png`, `_tous.png`.
