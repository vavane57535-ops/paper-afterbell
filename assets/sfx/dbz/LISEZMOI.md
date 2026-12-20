# Bruitages DBZ (compilation fournie par l'utilisateur)

Source : `assets/sfx/_raw/dbz/dbz_source_utilisateur.mp3` (5 min 45, « Dragon Ball Z Sound Effects With Some Bonus Ones »).
Découpage par silences + creux de niveau + ruptures de spectre, vérifié sur spectrogrammes (planches `_planches/`).
Sons gardés tels quels : rognage, fondus 3 ms / 15 ms, mono 48 kHz 16 bits, crête normalisée à −3 dBFS (crête d'origine dans le catalogue).
**Personne ne les a écoutés** : le classement vient de l'analyse (durée, enveloppe, graves, balayages visibles) ; `confiance` le dit (0,3 = au jugé, 0,65 = assez sûr).
`aspirateur: true` = long souffle bruité plat et continu (ce que l'utilisateur ne veut plus en aura/rayon). `boucle: true` = début et fin de même timbre et niveau.
Groupes pour le moteur : `groupes.json` (uniquement confiance ≥ 0,5, jamais d'« aspirateur » en aura/rayon). Aucun son de téléportation, de parade ni d'atterrissage sûr : groupes absents.

| n° | fichier | durée (s) | catégorie | confiance | description |
|---|---|---|---|---|---|
| 1 | `dbz/explosion/explosion_petite_01.wav` | 1.23 | explosion | 0.50 | explosion courte : attaque nette puis décroissance de 20 dB, bruit large bande |
| 2 | `dbz/whoosh/whoosh_01.wav` | 0.47 | whoosh | 0.35 | souffle bruité bref et plat (0,5 s), petit balayage tonal au milieu ; passage rapide probable |
| 3 | `dbz/aura/aura_tenue_01.wav` | 4.83 | aura · aspirateur · boucle | 0.45 | souffle continu et plat avec une pulsation régulière (~2,4 Hz) ; aura tenue probable |
| 4 | `dbz/rayon/rayon_tenue_01.wav` | 4.75 | rayon | 0.45 | bruit dense avec balayages tonals montants lents, décroît en fin ; rayon d'énergie probable |
| 5 | `dbz/rayon/rayon_depart_01.wav` | 2.12 | rayon | 0.45 | attaque nette puis souffle dense et balayage descendant ; départ de rayon / tir puissant probable |
| 6 | `dbz/explosion/explosion_petite_02.wav` | 1.80 | explosion | 0.40 | attaque puis décroissance de 24 dB, raies métalliques aiguës au début |
| 7 | `dbz/aura/aura_tenue_02.wav` | 3.71 | aura · aspirateur · boucle | 0.40 | souffle continu plat avec une raie aiguë tenue ; aura / énergie tenue |
| 8 | `dbz/tir/tir_boule_01.wav` | 1.70 | tir | 0.45 | attaque marquée, corps bruité tenu 1 s puis extinction ; tir d'énergie probable |
| 9 | `dbz/aura/aura_balayee_01.wav` | 5.75 | aura | 0.45 | souffle dense avec motif en V de type flanger (balayages répétés) ; aura ou montée d'énergie |
| 10 | `dbz/charge/charge_montee_01.wav` | 3.47 | charge | 0.45 | glissandos tonals qui convergent puis raies tenues et grésillement régulier ; charge d'énergie (style SF) |
| 11 | `dbz/charge/charge_montee_02.wav` | 2.29 | charge | 0.55 | balayage tonal montant puis note tenue sur souffle ; montée de puissance |
| 12 | `dbz/explosion/explosion_moyenne_01.wav` | 5.82 | explosion | 0.55 | attaque puis longue décroissance (5,8 s), graves présents ; explosion moyenne |
| 13 | `dbz/aura/souffle_grave_01.wav` | 1.89 | aura · aspirateur · boucle | 0.35 | souffle plat 1,9 s riche en graves, sans attaque ni décroissance |
| 14 | `dbz/explosion/explosion_moyenne_02.wav` | 2.82 | explosion | 0.55 | attaque puis décroissance de 23 dB sur 2,8 s ; explosion moyenne |
| 15 | `dbz/rayon/rayon_tenue_02.wav` | 3.27 | rayon · aspirateur · boucle | 0.40 | souffle bruité très stable 3,3 s (écart de niveau < 1 dB) ; tenue de rayon |
| 16 | `dbz/rayon/rayon_tenue_03.wav` | 4.29 | rayon · aspirateur | 0.40 | souffle bruité très stable 4,3 s, graves moyens ; tenue de rayon |
| 17 | `dbz/rayon/rayon_depart_02.wav` | 2.02 | rayon | 0.40 | attaque puis plateau bruité 2 s coupé net ; départ de rayon (même famille que n°30) [répétition probable : n°30] |
| 18 | `dbz/charge/charge_montee_03.wav` | 3.74 | charge | 0.60 | balayage montant qui se stabilise sur une note tenue ; montée de puissance typique |
| 19 | `dbz/divers/tonal_module_01.wav` | 1.11 | divers | 0.30 | note aiguë tenue avec vibrato, faible, sans graves (répétition du n°21) [répétition probable : n°21] |
| 20 | `dbz/divers/tonal_module_02.wav` | 1.98 | divers | 0.30 | deux notes modulées en impulsions régulières, sans graves |
| 21 | `dbz/divers/tonal_module_03.wav` | 1.08 | divers | 0.30 | note aiguë tenue avec vibrato, faible (répétition du n°19) [répétition probable : n°19] |
| 22 | `dbz/divers/gazouillis_serie_01.wav` | 2.13 | divers | 0.30 | série de ~14 petits glissandos tonals rapides (~7 par seconde), sans graves |
| 23 | `dbz/divers/tonal_harmonique_01.wav` | 0.56 | divers | 0.30 | son tonal harmonique 0,5 s avec vibrato, sans graves |
| 24 | `dbz/divers/tonal_harmonique_02.wav` | 0.48 | divers | 0.30 | son tonal harmonique 0,5 s avec vibrato (répétition du n°25) [répétition probable : n°25] |
| 25 | `dbz/divers/tonal_harmonique_03.wav` | 0.50 | divers | 0.30 | son tonal harmonique 0,5 s avec vibrato (répétition du n°24) [répétition probable : n°24] |
| 26 | `dbz/divers/gazouillis_serie_02.wav` | 1.07 | divers | 0.30 | série de petits glissandos tonals irréguliers 1 s |
| 27 | `dbz/divers/tonal_court_01.wav` | 0.35 | divers | 0.30 | courte note glissée 0,35 s, faible |
| 28 | `dbz/divers/tonal_court_02.wav` | 0.26 | divers | 0.30 | courts éclats tonals 0,25 s, faibles |
| 29 | `dbz/divers/tonal_court_03.wav` | 0.21 | divers | 0.30 | courts éclats tonals 0,2 s, très faibles |
| 30 | `dbz/rayon/rayon_depart_03.wav` | 2.04 | rayon | 0.40 | attaque puis plateau bruité 2 s riche en graves (même famille que n°17) [répétition probable : n°17] |
| 31 | `dbz/tir/tir_boule_02.wav` | 2.11 | tir | 0.40 | attaque, balayages descendants puis note tenue qui s'éteint ; tir d'énergie probable |
| 32 | `dbz/rafale/rafale_coups_01.wav` | 2.67 | rafale | 0.50 | suite irrégulière de chocs bruités (2,7 s) ; échange de coups rapide |
| 33 | `dbz/envol/envol_01.wav` | 0.84 | envol | 0.40 | souffle bref 0,8 s avec balayage montant ; décollage / passage probable |
| 34 | `dbz/charge/charge_longue_01.wav` | 7.47 | charge | 0.50 | longs balayages montants qui se stabilisent (7,5 s) puis s'éteignent ; grosse montée d'énergie |
| 35 | `dbz/tir/tir_rafale_01.wav` | 1.09 | tir | 0.40 | série régulière de ~12 sifflements descendants en 1 s ; rafale de petits tirs probable |
| 36 | `dbz/divers/craquement_01.wav` | 0.26 | divers | 0.30 | courts craquements 0,26 s |
| 37 | `dbz/explosion/explosion_moyenne_03.wav` | 2.62 | explosion | 0.55 | attaque puis décroissance de 35 dB sur 2,6 s ; explosion moyenne |
| 38 | `dbz/explosion/explosion_petite_03.wav` | 1.87 | explosion | 0.50 | impact grave (58 % de graves) puis décroissance 1,9 s ; petite explosion / gros impact |
| 39 | `dbz/tir/tir_boule_03.wav` | 1.86 | tir | 0.50 | sifflement qui descend tout le spectre pendant 1 s sur souffle ; projectile qui passe / tir |
| 40 | `dbz/divers/pulsations_graves_01.wav` | 1.26 | divers | 0.30 | souffle aigu avec note grave pulsée (8 impulsions) ; 3 versions presque identiques (n°40-42) [répétition probable : n°41-42] |
| 41 | `dbz/divers/pulsations_graves_02.wav` | 1.25 | divers | 0.30 | souffle avec note grave pulsée (répétition du n°40) [répétition probable : n°40] |
| 42 | `dbz/divers/pulsations_graves_03.wav` | 1.29 | divers | 0.30 | souffle avec note grave pulsée (répétition du n°40) [répétition probable : n°40] |
| 43 | `dbz/aura/aura_pulsee_01.wav` | 8.29 | aura | 0.45 | souffle dense riche en graves, pulsé régulièrement, 8,3 s ; aura tenue |
| 44 | `dbz/explosion/explosion_moyenne_04.wav` | 3.46 | explosion | 0.50 | attaque puis décroissance de 17 dB sur 3,5 s ; explosion moyenne |
| 45 | `dbz/coups/coup_lourd_01.wav` | 0.60 | coups | 0.50 | choc bruité 0,6 s riche en graves (43 %) ; coup lourd |
| 46 | `dbz/coups/coup_lourd_02.wav` | 0.63 | coups | 0.45 | choc bruité 0,6 s en deux temps, décroissance rapide ; coup lourd |
| 47 | `dbz/tir/tir_energie_01.wav` | 0.74 | tir | 0.35 | bruit avec raies ondulées 0,7 s ; petit tir d'énergie possible |
| 48 | `dbz/divers/tonal_glisse_01.wav` | 0.70 | divers | 0.30 | glissandos harmoniques 0,7 s, sans graves |
| 49 | `dbz/divers/tonal_glisse_02.wav` | 0.83 | divers | 0.30 | glissandos harmoniques 0,8 s, sans graves |
| 50 | `dbz/divers/tonal_tenu_01.wav` | 0.70 | divers | 0.30 | son harmonique tenu 0,7 s qui monte en niveau |
| 51 | `dbz/aura/aura_electrique_01.wav` | 4.64 | aura | 0.40 | raies en zigzag rapide (oscillation de hauteur) sur souffle, 4,6 s ; aura électrique / grésillement d'énergie |
| 52 | `dbz/explosion/explosion_petite_04.wav` | 1.20 | explosion | 0.50 | attaque puis décroissance de 24 dB sur 1,2 s ; petite explosion |
| 53 | `dbz/explosion/explosion_petite_05.wav` | 0.86 | explosion | 0.50 | attaque puis décroissance de 24 dB sur 0,9 s ; petite explosion |
| 54 | `dbz/sol/grondement_01.wav` | 9.16 | sol | 0.55 | grondement très grave (95 % de graves) 9,2 s ; tremblement / onde grave |
| 55 | `dbz/explosion/explosion_moyenne_05.wav` | 4.12 | explosion | 0.60 | attaque puis décroissance de 33 dB sur 4,1 s, graves présents ; explosion moyenne |
| 56 | `dbz/explosion/explosion_moyenne_06.wav` | 2.73 | explosion | 0.55 | attaque puis décroissance de 20 dB sur 2,7 s, graves 51 % |
| 57 | `dbz/whoosh/dash_01.wav` | 0.78 | whoosh | 0.40 | souffle 0,8 s avec balayages obliques, décroissant ; passage rapide possible |
| 58 | `dbz/explosion/explosion_moyenne_07.wav` | 3.88 | explosion | 0.50 | attaque puis décroissance de 22 dB sur 3,9 s |
| 59 | `dbz/whoosh/whoosh_moyen_01.wav` | 0.49 | whoosh | 0.45 | souffle qui enfle puis retombe (0,5 s) avec balayages ; whoosh |
| 60 | `dbz/rayon/rayon_tenue_04.wav` | 4.42 | rayon · aspirateur | 0.35 | souffle bruité stable 4,4 s ; tenue de rayon |
| 61 | `dbz/tir/tir_boule_04.wav` | 1.26 | tir | 0.40 | plateau bruité 1,3 s avec balayages montants ; tir / départ d'énergie |
| 62 | `dbz/coups/coup_leger_01.wav` | 0.30 | coups | 0.35 | craquement bref 0,3 s |
| 63 | `dbz/explosion/explosion_petite_06.wav` | 0.81 | explosion | 0.40 | choc puis souffle 0,8 s |
| 64 | `dbz/coups/coup_moyen_01.wav` | 0.35 | coups | 0.40 | choc bruité bref 0,35 s |
| 65 | `dbz/coups/coup_leger_02.wav` | 0.27 | coups | 0.40 | claquement aigu bref 0,27 s |
| 66 | `dbz/coups/coup_moyen_02.wav` | 0.43 | coups | 0.40 | choc bruité 0,43 s |
| 67 | `dbz/sol/impact_sourd_01.wav` | 0.31 | sol | 0.35 | choc sourd grave 0,3 s (83 % de graves) |
| 68 | `dbz/coups/coup_tres_lourd_01.wav` | 1.08 | coups | 0.45 | impact grave (56 % de graves) puis décroissance de 25 dB sur 1,1 s |
| 69 | `dbz/explosion/explosion_enorme_01.wav` | 9.57 | explosion | 0.65 | énorme explosion : attaque, très longue décroissance de 37 dB sur 9,6 s, graves 67 % |
| 70 | `dbz/whoosh/souffle_aigu_01.wav` | 0.67 | whoosh | 0.35 | souffle aigu bref 0,7 s coupé net |
| 71 | `dbz/whoosh/dash_02.wav` | 1.07 | whoosh | 0.55 | souffle 1,1 s avec balayage en V (descend puis remonte) ; passage rapide / dash |
| 72 | `dbz/charge/charge_montee_04.wav` | 6.20 | charge | 0.50 | raies tonales montantes sur souffle 6,2 s ; montée d'énergie longue |
| 73 | `dbz/rayon/rayon_tenue_05.wav` | 5.41 | rayon | 0.45 | souffle dense avec glissandos tonals, 5,4 s, décroît en fin ; rayon |
| 74 | `dbz/tir/tir_boule_05.wav` | 1.23 | tir | 0.45 | arcs tonals sur souffle, décroissance de 26 dB sur 1,2 s ; tir d'énergie |
| 75 | `dbz/explosion/explosion_moyenne_08.wav` | 3.10 | explosion | 0.50 | grave (56 %) avec décroissance de 17 dB sur 3,1 s |
| 76 | `dbz/sol/fracas_01.wav` | 0.59 | sol | 0.45 | plusieurs craquements successifs qui s'éteignent (0,6 s) ; fracas / débris |
| 77 | `dbz/explosion/explosion_moyenne_09.wav` | 2.48 | explosion | 0.50 | attaque puis décroissance de 23 dB sur 2,5 s |
| 78 | `dbz/divers/arcs_repetes_01.wav` | 1.77 | divers | 0.30 | arcs tonals répétés de plus en plus faibles (1,8 s) ; rebonds ou écho |
| 79 | `dbz/rayon/rayon_tenue_06.wav` | 8.20 | rayon · aspirateur | 0.45 | souffle bruité très stable 8,2 s puis extinction ; tenue de rayon |
| 80 | `dbz/rayon/rayon_tenue_07.wav` | 14.31 | rayon · aspirateur | 0.45 | souffle bruité très stable 14,3 s puis extinction, graves 64 % ; long rayon |
| 81 | `dbz/rayon/rayon_tenue_08.wav` | 6.14 | rayon · aspirateur | 0.40 | souffle grave très stable 6,1 s ; tenue de rayon |
| 82 | `dbz/coups/coup_lourd_03.wav` | 0.38 | coups | 0.50 | choc bruité 0,38 s, graves 49 % ; coup lourd |
| 83 | `dbz/coups/coup_moyen_03.wav` | 0.43 | coups | 0.50 | choc bruité 0,43 s ; coup moyen |
| 84 | `dbz/divers/choc_tenu_01.wav` | 0.32 | divers | 0.30 | bande bruitée stable 0,3 s avec raie tenue ; choc bloqué ? |
| 85 | `dbz/aura/souffle_grave_02.wav` | 2.00 | aura | 0.35 | souffle 2 s riche en graves, légère décroissance |
| 86 | `dbz/coups/coup_moyen_04.wav` | 0.37 | coups | 0.55 | choc bruité 0,37 s, médium (famille n°86-88) |
| 87 | `dbz/coups/coup_moyen_05.wav` | 0.33 | coups | 0.55 | choc bruité 0,33 s, décroissance rapide (famille n°86-88) |
| 88 | `dbz/coups/coup_moyen_06.wav` | 0.43 | coups | 0.55 | choc bruité 0,43 s (famille n°86-88) |
| 89 | `dbz/rafale/rafale_coups_02.wav` | 1.71 | rafale · boucle | 0.55 | suite rapide de chocs bruités (~8 par seconde) 1,7 s ; rafale de coups |
| 90 | `dbz/rafale/rafale_coups_03.wav` | 5.42 | rafale | 0.55 | suite régulière de chocs bruités (~5 par seconde) 5,4 s ; longue rafale de coups |
| 91 | `dbz/divers/bourdon_tonal_01.wav` | 2.16 | divers | 0.30 | raies harmoniques stables 2,2 s ; bourdonnement |
| 92 | `dbz/divers/tonal_impulsions_01.wav` | 1.64 | divers | 0.30 | note tenue avec impulsions bruitées régulières 1,6 s |
| 93 | `dbz/divers/souffle_aigu_01.wav` | 3.50 | divers · aspirateur | 0.30 | souffle aigu faible et plat 3,5 s (sifflement) |
| 94 | `dbz/aura/aura_electrique_02.wav` | 5.48 | aura | 0.45 | raies en zigzag rapide (oscillation de hauteur) sur souffle, 5,5 s ; aura électrique |
| 95 | `dbz/tir/tir_energie_02.wav` | 1.12 | tir | 0.40 | raies tonales tenues qui s'éteignent sur 1,1 s |
| 96 | `dbz/rayon/rayon_tenue_09.wav` | 3.38 | rayon | 0.35 | souffle dense 3,4 s qui change de couleur à mi-parcours |
| 97 | `dbz/coups/coup_lourd_04.wav` | 0.28 | coups | 0.55 | choc bruité 0,28 s, graves 44 % (1er d'une série de 4) |
| 98 | `dbz/coups/coup_moyen_07.wav` | 0.27 | coups | 0.55 | choc bruité 0,27 s (2e d'une série de 4) |
| 99 | `dbz/coups/coup_lourd_05.wav` | 0.23 | coups | 0.55 | choc bruité 0,23 s, graves 45 % (3e d'une série de 4) [répétition probable : n°143] |
| 100 | `dbz/coups/coup_moyen_08.wav` | 0.22 | coups | 0.55 | choc bruité 0,22 s (4e d'une série de 4) |
| 101 | `dbz/rafale/rafale_coups_04.wav` | 3.61 | rafale · boucle | 0.55 | suite régulière de chocs (~4 par seconde) 3,6 s ; rafale de coups |
| 102 | `dbz/coups/coup_tres_lourd_02.wav` | 0.53 | coups | 0.55 | gros impact grave (73 % de graves) puis décroissance de 29 dB en 0,5 s |
| 103 | `dbz/explosion/explosion_petite_07.wav` | 0.79 | explosion | 0.45 | éclat aigu puis décroissance de 36 dB en 0,8 s |
| 104 | `dbz/aura/aura_tenue_03.wav` | 1.59 | aura · boucle | 0.35 | souffle plat 1,6 s avec raie aiguë tenue |
| 105 | `dbz/tir/tir_boule_06.wav` | 1.54 | tir | 0.40 | attaque, balayage puis décroissance de 15 dB en 1,5 s |
| 106 | `dbz/divers/tonal_tenu_02.wav` | 0.66 | divers | 0.30 | bruit plat 0,7 s avec raie tenue |
| 107 | `dbz/sol/grondement_02.wav` | 3.25 | sol | 0.50 | grondement grave crépitant 3,3 s (répétition du n°108) [répétition probable : n°108] |
| 108 | `dbz/sol/grondement_03.wav` | 3.31 | sol | 0.50 | grondement grave crépitant 3,3 s (répétition du n°107) [répétition probable : n°107] |
| 109 | `dbz/rafale/rafale_coups_05.wav` | 6.09 | rafale | 0.50 | suite de chocs bruités 6,1 s ; longue rafale de coups |
| 110 | `dbz/rayon/rayon_tenue_10.wav` | 1.68 | rayon · boucle | 0.35 | souffle aigu plat 1,7 s coupé net |
| 111 | `dbz/sol/grondement_04.wav` | 5.04 | sol | 0.55 | grondement très grave 5 s (97 % de graves) ; tremblement |
| 112 | `dbz/charge/charge_montee_05.wav` | 3.63 | charge | 0.65 | zigzag tonal qui monte et s'intensifie (+12 dB) sur 3,6 s ; montée de puissance |
| 113 | `dbz/divers/souffle_bref_01.wav` | 0.27 | divers | 0.30 | souffle bref 0,27 s |
| 114 | `dbz/divers/metallique_01.wav` | 1.10 | divers | 0.30 | balayages et raies métalliques 1,1 s |
| 115 | `dbz/tir/tir_energie_03.wav` | 2.06 | tir | 0.35 | souffle avec arcs descendants en fin, 2 s |
| 116 | `dbz/divers/bips_01.wav` | 0.48 | divers | 0.30 | deux bips tonals harmoniques puis échos |
| 117 | `dbz/divers/crepitement_01.wav` | 0.56 | divers | 0.35 | crépitements irréguliers 0,6 s |
| 118 | `dbz/divers/crepitement_02.wav` | 0.41 | divers | 0.35 | crépitements irréguliers 0,4 s |
| 119 | `dbz/divers/crepitement_03.wav` | 0.51 | divers | 0.35 | crépitements irréguliers 0,5 s |
| 120 | `dbz/sol/fracas_02.wav` | 0.90 | sol | 0.35 | crépitements graves 0,9 s ; débris / roche qui craque |
| 121 | `dbz/whoosh/dash_03.wav` | 0.41 | whoosh | 0.45 | souffle bref 0,4 s qui s'éteint ; passage rapide |
| 122 | `dbz/sol/grondement_05.wav` | 4.39 | sol | 0.40 | grave 4,4 s avec raies au début ; grondement |
| 123 | `dbz/divers/bourdon_tonal_02.wav` | 2.52 | divers | 0.30 | raies harmoniques stables 2,5 s |
| 124 | `dbz/sol/grondement_06.wav` | 4.25 | sol | 0.50 | grondement grave stable 4,3 s après une chute de hauteur |
| 125 | `dbz/tir/tir_energie_04.wav` | 1.55 | tir | 0.35 | arcs tonals montants et descendants 1,5 s |
| 126 | `dbz/divers/divers_01.wav` | 0.88 | divers | 0.30 | bruit médium 0,9 s avec raies |
| 127 | `dbz/explosion/explosion_petite_08.wav` | 2.23 | explosion | 0.40 | décroissance de 17 dB sur 2,2 s |
| 128 | `dbz/explosion/explosion_petite_09.wav` | 1.50 | explosion | 0.45 | attaque puis décroissance de 19 dB sur 1,5 s |
| 129 | `dbz/explosion/explosion_petite_10.wav` | 1.38 | explosion | 0.45 | attaque puis décroissance de 23 dB sur 1,4 s |
| 130 | `dbz/aura/aura_pulsee_02.wav` | 10.98 | aura · boucle | 0.55 | souffle pulsé très régulier (~2,5 Hz) 11 s ; aura tenue |
| 131 | `dbz/rayon/rayon_tenue_11.wav` | 2.60 | rayon · aspirateur | 0.35 | souffle plat 2,6 s |
| 132 | `dbz/rayon/rayon_tenue_12.wav` | 4.62 | rayon | 0.40 | souffle avec note descendante tenue 4,6 s |
| 133 | `dbz/divers/souffle_bref_02.wav` | 0.70 | divers | 0.30 | souffle dense 0,7 s |
| 134 | `dbz/coups/coup_moyen_09.wav` | 0.30 | coups | 0.40 | choc bruité bref 0,3 s |
| 135 | `dbz/charge/charge_montee_06.wav` | 4.63 | charge | 0.45 | balayage descendant puis note grave qui monte lentement, 4,6 s |
| 136 | `dbz/sol/grondement_07.wav` | 2.56 | sol · boucle | 0.50 | grondement très grave stable 2,6 s |
| 137 | `dbz/sol/atterrissage_01.wav` | 0.85 | sol | 0.35 | choc sourd puis décroissance de 25 dB en 0,85 s |
| 138 | `dbz/divers/divers_02.wav` | 0.46 | divers | 0.30 | bruit 0,5 s avec arcs |
| 139 | `dbz/explosion/explosion_petite_11.wav` | 0.81 | explosion | 0.40 | choc puis décroissance de 32 dB en 0,8 s |
| 140 | `dbz/divers/metallique_02.wav` | 0.83 | divers | 0.30 | bruit aigu 0,8 s avec raie tenue |
| 141 | `dbz/explosion/explosion_moyenne_10.wav` | 3.08 | explosion | 0.55 | attaque puis décroissance de 31 dB sur 3,1 s |
| 142 | `dbz/whoosh/dash_04.wav` | 1.00 | whoosh | 0.40 | souffle 1 s qui s'éteint |
| 143 | `dbz/coups/coup_lourd_06.wav` | 0.23 | coups | 0.50 | choc bruité 0,23 s, graves 45 % (ressemble au n°99) [répétition probable : n°99] |
| 144 | `dbz/coups/coup_moyen_10.wav` | 0.20 | coups | 0.50 | choc bruité 0,2 s |
