# 04 — Analyse des vidéos de référence

Toutes les vidéos sont dans `references/videos/` (recompressées pour tenir dans le dossier ; les originaux sont chez l'utilisateur).
Les minutages renvoient à ces fichiers. Pour regarder une vidéo image par image : `outils/planche_contact.py` (voir doc 06).

| Fichier | Quoi | Durée | Sert à quoi |
|---|---|---|---|
| `ref1_video_du_serveur_0603.mp4` | **Sa vidéo à lui** (persos = PP du serveur) | 10 s | Le ton, les sous-titres, les petites voix, les gags |
| `ref2_video_du_serveur_0605.mp4` | **Sa vidéo à lui** | 1 min 13 | Idem + carton de fin |
| `ref3_munkyboi_sonic_shadow_vs_metallix.mp4` | « Sonic & Shadow VS Metallix Part One » de MunkyBoi | 13 min 05 | **Le niveau épique visé** pour l'action, Metallix, la mise en scène |
| `ref4_sprite_battle_SvK.mp4` | « Sonic VS Knuckles Sprite Battle » | 1 min 50 | Combat en sprites : caméra, rythme, effets d'impact |
| `ref5_combat_tiktok_vs_mighty.mp4` | TikTok Sonic vs Mighty (style GBA) | 26 s | Des coups qui touchent vraiment, flash + éclats + arrêt sur image |

Non inclus : « THIS 2D FANGAME IS INSANE - SONIC DEFINITIVE » (19 min), donné pour le jeu « Signal Perdu », pas pour le film.

Mesure du rythme (changements brusques d'image par minute = coupes + flashs d'impact, détecteur ffmpeg, seuil 0,3) :

| Vidéo | Changements / min | Plan moyen | Remarque |
|---|---|---|---|
| Sa vidéo 0605 | ~11 | ~5 s (médian 2,5 s) | Dialogue : peu de plans, gros plans fixes |
| SvK | ~22 | ~2,7 s | Combat : coupes + zooms brusques |
| TikTok vs Mighty | ~155 | — | Presque pas de coupes : ce sont les **flashs d'impact** qui sont comptés (un flash toutes les ~0,4 s) |
| MunkyBoi | ~27 | ~2,2 s (médian 1,3 s) | Moyenne sur 13 min, générique compris : l'action est bien plus dense |
| Ancien combat v5 | ~23 | ~2,5 s | Même rythme de coupes que SvK, mais trop peu de flashs/gros plans |
| Le Grand Raid (ancienne version) | ~13 | ~4,6 s (médian ~2,8 s) | Deux fois plus lent que les références : surtout du dialogue filmé de loin |

---

## 1. Ses vidéos à lui (0603, 0605) — le TON et la FORME des dialogues

Ce qu'on voit :
- **Persos énormes** : gros plans où un perso fait les 3/4 de la hauteur de l'image, pixels bien visibles. Souvent 2 ou 3
  persos serrés dans le cadre. Dans 0605 (0:14-0:22), Erzo et Ink en très gros plan.
- **Décors dessinés fixes**, simples : salle pastel avec étagères, télé et étoiles (0605) ; salle de classe en briques blanches
  avec télé qui grésille, extincteur, alarme « PRESS HERE », panneaux (0603).
- **Sous-titres « Nom: texte »**, gros, en couleur du perso, contour (voir doc 02), en haut ou en bas.
- **Petit bruit de voix** au début de chaque réplique.
- **Changement de pose** du perso quand il parle (Darky lève les bras sur « ON PEUT PAS REGARDER UN BEST OF TRANQUILLE ! »).
- Transitions en **neige de télé** (0603 commence dessus).
- Humour : répliques courtes, vannes entre potes, langage familier/vulgaire, gags récurrents (liste dans le doc 02).
- Fin : carton **« merci d'avoir regardé! »** sur fond bleu/vert à vagues, petit Sonic, remerciements (0605, 0:58-1:13).

À reprendre : la proximité (gros plans), le style des sous-titres, les voix, les gags, le ton.
À dépasser : c'est très statique (normal pour du dialogue) ; le remake doit garder ce ton mais avec la mise en scène de MunkyBoi.

---

## 2. MunkyBoi — « Sonic & Shadow VS Metallix Part One » — le niveau ÉPIQUE

Repères (minutage du fichier) :
- 0:05 avertissement épilepsie (à faire aussi si le film a beaucoup de flashs).
- 0:20-0:50 ouverture : **ciel de coucher de soleil peint** (violet/rose/or), collines floues, herbe avec lignes de vitesse, soleil éblouissant.
- 1:05 **boîte de dialogue** inclinée style Persona : grand portrait + étiquette du nom + texte.
- 1:20 **vue rouge du scanner de Metallix** : fond rouge sombre, lignes de balayage, forme d'onde en haut à gauche, réticule, **cadres de visée sur les héros**.
- 1:35 **révélation de Metallix** en gros plan.
- 1:50 mur de poussière/fumée plein écran.
- 2:05 Metallix tire, propulseurs, lignes de vitesse.
- 2:20 boule de spin dash dans le ciel.
- 2:35 **très gros plan** (le bras canon remplit l'écran, gros pixels).
- 2:50 anneau de feu / explosion au-dessus de la forêt.
- 3:35 « SIGNAL INTERFERENCE » dans le HUD rouge.
- 3:50 très gros plan avec **aura bleue et éclairs**.
- 4:05 attaque de Shadow avec traînées de feu ; 4:35 **explosion énorme** ; 4:50 aura rouge, lignes de fuite radiales.
- 5:05-5:20 éclats d'impact, éclairs rouges ; 5:35 **fond de traînées horizontales bleues** (vitesse) ; 5:50 nuage de poussière en forêt.
- 6:05 boîte de dialogue (Shadow) ; 6:20 sphère bleue du spin dash ; 6:35 coup de poing en très gros plan.
- 6:50 flash d'impact énorme ; **7:05 image d'impact noir et blanc** (silhouettes) ; 7:35 flash magenta plein écran.
- 7:50 montée en puissance : aura bleue + éclairs ; 8:05 fond de lave ; 8:20 visage de Metallix en très gros plan.
- 9:05 émeraudes en gros plan ; 9:20 **blanc total** (transformation) ; 9:50 Super Sonic qui brille dans la forêt sombre.
- 10:05 poing géant en gros plan ; 10:20-10:35 **plan à deux** des formes super, lumière dorée.
- 11:20 Metallix transformé + boîte de dialogue avec portrait ; 11:50 « TO BE CONTINUED… » ; 12:05-13:05 générique.

Le langage visuel (repris de mon analyse détaillée de novembre) :
- **Décors peints HD** + gros **flou de profondeur** : ciel de coucher de soleil, collines floues, rangée de sapins en pixel art
  à l'horizon, sol plat en perspective, terre brûlée, touffes d'herbe floues au premier plan.
- **Très gros plans à gros pixels**, lignes radiales, traînées horizontales, lignes de concentration verticales.
- Images d'impact façon anime : **image noire + éclat blanc dentelé (1 image)**, blancs totaux, silhouettes cyan en aplat,
  **reflet dans l'œil avant une attaque** (point + traînée anamorphique + halo rose), inserts de détails (flamme des propulseurs),
  murs de poussière, explosions (fumée grise + feu), aura bleue + éclairs, anneaux de choc au sol, rayons, **écrans partagés** avec diagonale noire.
- **L'arrivée de Metallix** : explosion au loin → fumée plein écran → silhouette sombre → les yeux rouges s'allument →
  **vue rouge du scanner** (visée sur les héros) → « ?????? » → les propulseurs soufflent la fumée → plan large sur un cratère
  brûlé → gros plan héroïque → « [DATA COPIED] » quand il copie une technique.

À reprendre : tout le langage visuel, la montée en puissance, l'arrivée du méchant, les auras, la lisibilité malgré l'action.

---

## 3. SvK — « Sonic VS Knuckles Sprite Battle » — la CAMÉRA et le RYTHME d'un combat de sprites

Repères :
- 0:01-0:16 plans vides du décor (temple en pixel art), Sonic arrive ; 0:19-0:34 Sonic marche, poussière.
- 0:37 Knuckles sort du sol (rocher) ; 0:40-0:46 face-à-face ; 0:49 Knuckles plane ; 0:52 choc en l'air.
- 0:55 plan serré à deux, échange de coups, poussière ; 0:58 attaque tourbillon (disque rouge) ; 1:01 spin dash contre Knuckles.
- 1:07 **très gros plan** sur le coup de poing ; 1:10 très gros plan sur le visage de Knuckles.
- 1:13 cratère ; 1:16 glissade avec vague de sable ; 1:19 combo aérien ; 1:22 gros flash d'impact ; 1:25 projeté.
- 1:28 **fond de traînées orange en diagonale** (piqué) ; 1:31 Knuckles au sol ; 1:34-1:43 très gros plans, face-à-face ; 1:46 flou de fin.

Le langage (analyse de novembre) :
- **La caméra ne s'arrête jamais** : poussée lente pendant les pauses, **zoom brusque sur les coups (1-2 images)**, recul quand
  les persos se séparent, coupes quand l'action part loin, panoramiques filés, roulis/plan penché, tremblements.
  Plan large (sprite ~80 px de haut) ↔ plan serré à deux (~500 px) ↔ très gros plan (le visage remplit l'image).
- Rythme : **rafales de 0,3-0,6 s** d'échanges, puis **0,3-0,8 s de pause** (garde, image vide avec poussière = anticipation).
- Impacts : flash HD (pas pixel) blanc/jaune/orange en étoile + étincelles rayonnantes, **arcs de mouvement** (croissant blanc,
  bord bleu pour Sonic, rouge pour Knuckles), 1-2 images de flash blanc, flou radial/directionnel sur les gros coups, arrêt sur image.
- Flou de mouvement sur les dashs, **nuages de poussière en pixel art** crème, fissures au sol, étincelles quand ça frotte
  (spin dash contre garde), lignes de vitesse radiales + sphère de choc transparente sur les chocs, rayons de lumière derrière
  un perso qui pose, fond qui s'assombrit pendant une charge + éclat d'étoile sur le poing, corps projetés suivis par la caméra,
  impacts contre les murs, disque tournoyant pour les attaques en toupie, sphère bleue tourbillonnante pour le spin dash,
  traînée horizontale quand un perso est projeté.

---

## 4. TikTok Sonic vs Mighty — des coups qui TOUCHENT

- Un seul décor GBA (poutrelles rouges/jaunes, ciel bleu), **caméra continue** qui suit, presque sans coupe.
- **Le coup touche toujours vraiment** (le poing entre dans le corps).
- **Flash blanc derrière les persos** (pas devant : on voit le coup), éclats orange **dans le sens du coup**, petit **arrêt sur image**, tremblement.
- Après un coup, le perso **recule sur ses pieds** en laissant une traînée de poussière.
- Variété : spin dash, tornade, attaques en l'air, contre ; vers 0:20 changement de décor (ciel) pour le final.
- Densité : un flash d'impact toutes les ~0,4 s pendant les échanges.

---

## 5. Ce qu'on en tire pour le remake du Grand Raid

Un film de ~30 min qui combine :
1. **Le ton et la forme des dialogues de ses vidéos** (gros plans, sous-titres colorés, petites voix, vannes, gags).
2. **La mise en scène et les effets de MunkyBoi** pour toute l'action et pour Metallix.
3. **La caméra et le rythme de SvK** pour les combats, avec **l'impact du TikTok** (contact réel, flash, éclats, arrêt sur image).
4. **L'interface Discord** comme signature propre au film (notifications, rôles, salons, compte à rebours).
