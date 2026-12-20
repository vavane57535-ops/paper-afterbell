# COMBAT3 — les combats du film 3 (`engine/combat3.py`)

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

## Rythme : la recette de la scène 29

1. Aucune pause entre deux échanges : la réaction de fin est `dict(kind='envol', …, fin='pieds')` ou un recul ; l'échange
   suivant commence par `pret(A, B)` (s'ils volent encore : `C.retablit`).
2. Les échanges sont des fonctions `x_…(G, P)` (G gagne, P perd) d'une à deux secondes ; `libre(m, dom)` les tire au sort
   jusqu'à l'instant `m` de la musique, sans jamais reprendre un des six derniers, `dom` = part gagnée par le méchant.
3. Les coups de chacun tournent (`vif`, `fort`, `aerien`) : jamais deux fois de suite le même coup.
4. Avant un temps fort : `comble(m, A, V)` (A presse V, coups parés) puis `a_temps(m, A, V, coup)` qui touche pile à `m`.
5. Si le combat dérive vers un bord : `change_cote(G, P)` (téléportation, saut, contournement).

## À ne pas faire

- pas de pantin ni de membre détaché ; pas d'image tête en bas ; pas de face-à-face qui dure entre deux échanges ;
- pas de `reaction='sol'` avec relevé dans un échange courant (c'est ce qui rendait le combat lent) : garder les chutes au
  sol pour les gros temps de l'histoire ;
- un coup paré sur un perso encore en l'air : attendre qu'il touche le sol (voir `Bq` dans la scène 29).
