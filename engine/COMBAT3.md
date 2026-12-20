# COMBAT3 — les combats du film 3 (`engine/combat3.py`)

> **À LIRE D'ABORD — système actuel : `Combat4` (caméra LARGE).** L'utilisateur a rejeté la caméra rapprochée de `Combat3`
> (« On comprend rien… Recule la caméra… Le deuxième film était meilleur… Tu prends même pas les bons sprites pour faire
> des combos »). Les combats du film 3 se font donc avec `Combat4` ; la suite de ce fichier décrit les briques, qui
> restent valables, mais PAS la caméra serrée ni les faux coups de Tango.

## Combat4 : ce qui a changé (scène de référence : `scenes3/s29_go_erzo.py`)

```python
C = combat3.Combat4(D, S, A, B, bornes=(-540, 540), zmin=2.8)     # zmin 2.8 : les deux restent à l'image jusqu'à ~400 d'écart
```
- **Caméra `Large`** : le plan à deux large et continu du film 2 (zoom 2,8 à 6,4 ; un perso fait 9 à 20 % de la hauteur).
  Pas d'insert automatique, pas de suivi du poing, pas de cadre penché. Coup pw ≥ 4 : petite poussée (`R.pulse`) ;
  pw ≥ 5 : image d'impact blanche de 2 images. `C.plan(zoom, A, B, cadre='corps')` reste possible pour une réplique
  (gros plan) ou un passage en profondeur ; pour un plan qui suit deux persos loin du sol, prendre un zoom de 4 à 6.
- **Vrais coups seulement** : chaque coup est une animation d'attaque COMPLÈTE de la planche (nom du catalogue, `impact`
  renseigné), jouée une fois. Pas de coup fabriqué à partir d'une pose.
- **Tango (après transfert) n'a ni coup de poing ni coup de pied sur sa planche.** Il se bat avec ce qu'elle montre :
  `t_paume` (la vraie « repousse »), `t_glissade`, `C.tir` (tir du doigt), `C.onde` (onde de la paume), le corps lancé
  (pose `t_vol`), la grosse boule (`power_up_bras_leves`), la lévitation, les téléportations, ses vraies parades
  (`('bloque', i)`, `('bloque_croise', i)`). **Ne plus utiliser** `t_direct`, `t_revers`, `t_pointe`, `t_pied`,
  `t_charge`, `t_marteau` de `COUPS3`.
- **Animations à éviter (images tête en bas)** : evan2 `coup_de_pied_tournoyant`, `salto_coup_de_pied`,
  `projete_en_vrille`, `combo_pied_retourne`, `rafale_de_poings` ; Erzo `plongeon_poing_vers_le_bas`.
- `C.tir(A, V, pw, res='hit'|'block'|'whiff', pose=…, vers=(x, y))` et `C.onde(A, V, pw, pose=…, portee=…)`.

### Rythme : personne n'attend planté (dans la scène, à recopier)
- Le combat est une suite de PHRASES courtes (une idée chacune, 1 à 5 s), toutes différentes.
- `ancre(nom)` ouvre chaque phrase : `poursuit()` d'abord (pendant que l'un vole ou se relève, l'autre lui COURT APRÈS ;
  s'ils sont loin ou collés à un bord, ils se foncent dessus et se retrouvent vers le milieu ; celui qui ne vole pas et
  qui est resté en l'air après un coup retombe), puis un bref face-à-face qui bouge si la musique laisse du temps.
- `envol(vx, …)` = projection COURTE (vx × 0,75) : les deux restent dans le cadre.
- Calage sur la musique : `SECTIONS` (liste des phrases jusqu'à un rendez-vous) + `DN` (durées mesurées). Mesurer avec
  `S29_LIBRE=1 python3 -I scenes3/s29_go_erzo.py build`, recopier la ligne « durées naturelles » dans `DN`, reconstruire,
  vérifier dans le journal que chaque « visé » tombe à ±1 image et que les attentes restent petites.
- Temps à remplir avant un rendez-vous : une boucle `while reste(m) > …` qui enchaîne des échanges variés (voir le
  pré-refrain et « Tango hors de portée »), jamais deux persos en garde immobiles.

---

S'ajoute à `combat2` (guide : `engine/COMBAT2.md`) : toutes ses briques restent valables (`frappe`, `combo`, `lanceur`,
`combo_aerien`, `smash`, `teleport`, `clash`, `rafale`, `homing`, `saut`, `retombe`…). Le film 2 n'est pas touché :
tout ce qui change est dans `combat3.py`. Scène de référence : `scenes3/s29_go_erzo.py`.

Ce que l'utilisateur a demandé (ses mots) et où c'est fait :

| demande | réponse |
|---|---|
| « angle rapproché, suivi de caméra » ; « ça doit à la limite suivre les poings » | `Real` : plan à deux serré, et SUIVI DU POING à chaque frappe (`real.poing`) |
| « les membres découpés, ça t'enlève. Tu mets les sprites normales » | plus aucun pantin : COUPS DE PLANCHE (`COUPS3`), des images entières de la planche remontées en coups |
| « étirer un peu les sprites juste avant qu'il frappe. Vite fait » | `Combat3._etire` : tassement pendant l'élan, étirement à l'image de contact (`C.etire`, 1.0 par défaut, 0 = rien) |
| « ça fait un combo et après 10 ans, après ils se rebattent » ; « rapide et pas répétitive » | celui qui encaisse retombe SUR SES PIEDS (`retablit`, `fin='pieds'`) ; briques rapides ; échanges tirés sans répétition |
| « un effet de 3D, dans le genre du 2,5D » | profondeur `a.d` : `tourne`, `evite(facon='cote')`, `croise`, `balance`, `vol(d=…)`, accessoires `banc` / `bloc` |
| « refais les sfx » (bruitages DBZ fournis) | `SONS3` remplace les groupes de sons ; les longs souffles sont supprimés |

## Démarrer

```python
C = combat3.Combat3(D, S, A, B, bornes=(-540, 540))
C.regle(A, coups_sol=[…], coups_air=[…], lanceur=…, smash=…, scheme='fire', vitesse=18,
        garde=…, touche=…, projete=…, a_terre=…, se_releve=…, course=…, saut=…, chute=…, atterrit=…, derape=…)
```
`C.inscrit` (appelé tout seul, et par `C.devient`) ajoute au catalogue du perso ses coups de planche (`COUPS3[clé]`).

## Coups de planche (`COUPS3`)

`'tango'` : `t_direct`, `t_paume`, `t_revers`, `t_pointe`, `t_pied`, `t_glissade`, `t_charge`, `t_marteau` (coups) ;
`t_vol`, `t_dash`, `t_chute`, `t_saisit`, `t_leve`, `t_nargue` (poses). `'erzo'` : `ruade` (coup de pied en arrière, sans se
retourner), `e_pique` (poing vers le bas, en chute), `e_saisit` (bras tendus : il attrape).
Pour un nouveau perso : regarder la planche agrandie, choisir des images ENTIÈRES qui s'enchaînent (élan, contact, retour),
ajouter une entrée `nom=dict(images=[ids], contact=index, fps=…)`. Jamais d'image tête en bas.

## Caméra (`C.real`)

- sans rien demander : plan à deux serré qui suit ; `C.auto(coupe=False)` change d'angle (hauteur, zoom, cadre penché) sans
  coupe, `C.auto()` avec coupe franche ;
- `C.plan('PR', A, cadre='corps', hc=8, roll=3, dur=12, pousse=0.05)` impose un plan (valeurs `PE PL PD PM PR PP GP TGP`) ;
  `dur=N` : insert de N images puis retour ;
- suivi du poing : automatique dans `C.frappe` (`suivi=False` pour l'enlever) ; `real.z_poing` (17,5) règle le zoom ;
- inserts automatiques à l'armé et à l'impact des gros coups ; `plan=None` dans `C.frappe` garde le plan imposé.

## Briques rapides (film 3)

| brique | ce qu'on voit |
|---|---|
| `C.frappe(A, V, coup, pw, res, reaction, recup, vite, garde_v=…)` | comme combat2 + étirement, suivi du poing ; `garde_v` = pose de V s'il pare |
| `C.renvoi(V, A, coup, riposte, pw)` | A frappe, V encaisse sans reculer et riposte dans la foulée |
| `C.retablit(V, A)` | V, projeté, retombe sur ses pieds en dérapant, prêt à repartir |
| `C.evite(V, A, coup, facon=…)` | V évite : `'arriere'`, `'dos'`, `'cote'` (profondeur), `'baisse'` (pose accroupie), `'saut'` |
| `C.traverse(A, V, anim, pw)` | A traverse V à toute vitesse (boule, charge), le coup porte au passage |
| `C.croise(A, B, coupA, coupB, gagne)` | ils foncent, se croisent sur deux plans voisins, un coup porte (ou étincelles) |
| `C.balance(A, V, tours, dur, pose_profil, lache)` | A tient V et le fait tourner autour de lui (derrière, devant), puis le lâche |
| `C.pousse_loin(A, V, dist)` | A pousse V devant lui en courant |
| `C.tient(A, V, dur)` | V reste tenu au bout des bras de A |
| `C.tourne(A, V)` / `C.cercle(A, B)` / `C.pas_de_cote(A)` | 2,5D : contourner, se tourner autour, s'effacer |
| `C.vol(V, x, y, d, dur, arc)` / `C.choc_decor(x, y, d, mur=True)` | projection chorégraphiée (aussi en profondeur) et choc dans le décor |
| `C.image_impact(x, y, d)` | 2 images : fond blanc, silhouettes noires (automatique à pw 5) |
| `C.banc(x, d)`, `C.bloc(x, y, d)`, `C.bouge`, `C.casse` | accessoires cassables |

## Rythme : la recette de la scène 29 (enchaînements à la Dragon Ball)

Un échange n'est jamais « combo, coup de pied, il s'envole, on recommence ». Chaque échange **commence** par `lien(A, B)`
et **finit** par une *suite* choisie par `final(G, P, coup)` / `fin2(G, P)` : le coup qui projette est aussitôt poursuivi.

1. `lien(A, B)` : aucune pause. Celui qui vole encore se rétablit en l'air (5 images), celui qui est au sol est libéré au
   bout de 3 images ; s'ils sont loin, les DEUX foncent l'un vers l'autre (caméra sur celui qui court).
2. Les suites (tables `SUITES`, `BESOIN` en tête de scène, tirées à tour de rôle, jamais deux fois de suite la même) :
   `derape` (il encaisse et dérape, debout), `pieds` (envol court, retombe sur ses pieds), `tech` (il se rétablit en l'air
   et GAGNE l'échange suivant : contre obligatoire), `meteore` (téléportation devant lui → coup vers le haut →
   téléportation au-dessus → écrasé au sol), `ricochet` (deux renvois téléportés puis planté au sol), `course` (Erzo, qui
   ne vole pas : sprint + poing plongeant) et `marteau` (uppercut, il le rejoint en l'air, l'abat). `devance(G, P, coup)`
   téléporte G là où P SERA (vitesse mesurée sur une image). Après un cratère : `releve_vite` (relevé à 24 i/s).
3. Les échanges sont des fonctions `x_…(G, P)` (G gagne, P perd) d'une à deux secondes ; `libre(m, dom)` les tire au sort
   jusqu'à l'instant `m` de la musique, sans reprendre les derniers joués ; `dom` = part gagnée par le méchant ;
   `st['lim']` empêche une suite longue de déborder sur le temps fort suivant.
4. Les coups de chacun tournent (`vif`, `fort`, `aerien`) : jamais deux fois de suite le même coup.
5. Avant un temps fort : `comble(m, A, V)` (A presse V, coups parés ; `touche=True` : vrais coups légers) puis
   `a_temps(m, A, V, coup)` qui touche pile à `m`. En l'air : `presse(m, coup)`. Jamais d'attente figée avant un accent.
6. Passages écrits à la main (ciel, mur, fin) : celui qui ne vole pas est RENVOYÉ d'un point à l'autre (`expedie`) et
   l'autre l'attend à l'arrivée ; il pare, riposte, se sert du décor (mur : `bouge_mur`, `assaut`) ; salves d'énergie
   (`boule(tx, ty, fin=…)` : elle éclate sur le mur, sur une garde, ou il la brise du poing) ; celui qui vole ne reste
   jamais planté (`plane`). Varier la fin de chaque assaut : esquive, parade, contre, encaissé.
7. Caméra des passages écrits : `C.plan('PM', E, cadre='corps', w=14, libre=True)` (suit celui qui encaisse) ; vol long ou
   en profondeur : `w=24` et coupe franche ; deux persos qui s'écartent : `'PD'` à deux sujets ; jamais de gros plan sur
   une pose recroquevillée (elle paraît tournée). Un plan avec `w` élevé fait aussi suivre le zoom (profondeur).
8. Si le combat dérive vers un bord : `change_cote(G, P)` (téléportation ou saut par-dessus).

## À ne pas faire

- pas de pantin ni de membre détaché ; pas d'image tête en bas ; pas de face-à-face qui dure entre deux échanges ;
- pas de `reaction='sol'` avec relevé dans un échange courant (c'est ce qui rendait le combat lent) : garder les chutes au
  sol pour les gros temps de l'histoire ;
- un coup paré sur un perso encore en l'air : attendre qu'il touche le sol (voir `Bq` dans la scène 29) ;
- pas d'éclat d'explosion plus gros que le perso qu'il touche (il disparaît derrière) ; pas de plan à deux sujets
  serré quand ils s'écartent de plus de 90 unités (cadre vide).
