# -*- coding: utf-8 -*-
# Le Grand Raid — all the dialogue, scene by scene (DSL of kit30.script). Staging lives in the scene files.

# ---------------- S00 cold open (Metallix alone in the data space) ----------------
S00_A = """
Metallix: encore un. {pose=idle; shot=xcu}
Metallix: des serveurs. des milliers de serveurs. {shot=close}
Metallix: des gens qui se croient chez eux parce qu'ils ont un rôle de couleur. {shot=close; push=0.05}
"""
S00_B = """
Metallix: ...un serveur RP. des gamins qui jouent à l'école en papier. {shot=close}
Metallix: mille vingt-quatre membres. un propriétaire. {shot=xcu}
Metallix: evan. {shot=xcu; push=0.08; extra=10}
Metallix: leurs salons. leurs rôles. leurs souvenirs. {shot=close}
Metallix: je vais tout supprimer. {shot=xcu; push=0.1; extra=20}
"""

# ---------------- S02 #général, the best of ----------------
S02_A = """
Darky: bon. ce soir on regarde le best of. {pose=talk/point; shot=two; to=Evan}
Darky: TRANQUILLE. sans personne qui fout le bordel. {pose=angry/point; to=Sasaki; react=Sasaki,close,surprised/idle}
Sasaki: pourquoi tu me regardes moi ? {pose=surprised/idle; to=Darky}
Darky: à ton avis. {pose=cross_arms/angry; to=Sasaki}
Erzo: j'espère que je suis plus dedans que la dernière fois {pose=talk/idle; to=Evan; shot=two}
Evan: t'es dedans 4 secondes, estime toi heureux {pose=laugh/talk/idle; to=Erzo}
Erzo: 4 SECONDES ?? {pose=angry/surprised; to=Evan}
Erzo: frérot j'ai porté ce serveur pendant deux ans moi {pose=angry/talk; to=Evan; extra=6}
Evan: ouais ouais. monsieur je sais tout faire. {pose=cross_arms/talk; to=Erzo; react=Erzo,close,angry}
Hanane: tout ça pour ça. {pose=idle; shot=close}
Ashura: par contre pourquoi y a encore l'intro avec les kiki brésiliens {pose=cross_arms/idle; to=Evan; shot=two}
Evan: bah quoi Ashura ? t'aimes pas les kiki brésiliens ? {pose=laugh/talk; to=Ashura}
Ashura: non. {pose=cross_arms/idle; to=Evan; shot=xcu; extra=4}
Ashura: et je suis staff, donc je peux te mute. {pose=cross_arms/idle; to=Evan}
Evan: et moi je suis proprio, donc je peux te retirer le staff. {pose=thumbs_up/point/talk; to=Ashura; react=Ashura,close,angry/cross_arms}
Luna: arrêtez vous deux. moi je trouve que le best of était très bien {pose=talk/idle; to=Evan; shot=two}
Erzo: t'es staff, t'es obligée de dire ça {pose=talk/idle; to=Luna}
Luna: non je le pense vraiment ! {pose=angry/talk; to=Erzo}
Luna: même si erzo est dedans que 4 secondes. {pose=laugh/talk; to=Erzo; react=Erzo,close,angry/sad}
Erzo: ...j'ai même pas de répartie là. {pose=sad/look_down/idle; shot=close}
Darky: CHUT ! ça commence ! {pose=angry/point; shot=xcu}
"""
S02_B = """
Evan: ink tu viens pas regarder ? {pose=talk/idle; to=Ink; shot=two}
Ink: je regarde les logs. {pose=back/idle; shot=close}
Evan: frère tu peux te retourner quand on te parle, c'est chelou {pose=talk/idle; to=Ink}
Ink: ...non. {pose=back/idle; shot=close; extra=6}
Hanane: il fait ça depuis qu'il est fonda. il se prend pour un mystérieux. {pose=idle; to=Evan; shot=two}
Evan: il est mystérieux comme un clavier sans touches ouais {pose=laugh/talk; to=Hanane}
"""

# ---------------- S03 the alarm, the logs, the kicks ----------------
S03_A = """
Darky: sasaki. {pose=point/angry; to=Sasaki; shot=close}
Darky: sasaki touche pas à ça. {pose=point/angry; to=Sasaki; shot=xcu}
Sasaki: mais y a marqué « appuyer ici »... {pose=talk/idle; to=Darky; shot=two}
Darky: Y A MARQUÉ APPUYER ICI PARCE QUE C'EST UNE ALARME !! {pose=angry/point; shot=xcu}
"""
S03_B = """
Darky: BORDEL SASAKI !!! {pose=angry/point; shot=xcu; extra=8}
Sasaki: pardon pardon pardon ! {pose=scared/surprised/idle; shot=close}
"""
S03_C = """
Evan: voilà. réglé. {pose=thumbs_up/idle; shot=close}
Hanane: tu viens de casser une alarme à coups de pied. {pose=idle; to=Evan; shot=two}
Evan: c'est mon serveur, je casse ce que je veux. {pose=cross_arms/talk; to=Hanane}
Ink: evan. {pose=back/idle; shot=close; extra=6}
"""
S03_D = """
Ink: y a un truc bizarre dans les logs. {pose=idle; to=Evan; shot=close}
Ink: des membres qui partent. beaucoup. et vite. {pose=idle; to=Evan}
Evan: c'est l'heure du goûter frérot, ils reviennent après {pose=laugh/talk; to=Ink}
Ink: ils partent pas. ils se font expulser. {pose=idle; to=Evan; shot=xcu}
"""
S03_E = """
Erzo: WOW WOW WOW. c'est qui le fdp qui kick tout le monde ? {pose=angry/surprised; shot=xcu}
Luna: je regarde les logs d'audit. {pose=talk/idle; shot=close}
Luna: c'est un compte que je connais pas... {pose=surprised/idle; shot=close}
Luna: « Metallix ». et il a... toutes les permissions. {pose=surprised/shocked; shot=close; push=0.06}
Ashura: toutes ? {pose=surprised/idle; to=Luna; shot=two}
Luna: toutes. même plus que nous. {pose=sad/idle; to=Ashura}
Ashura: qui lui a donné un rôle ? {pose=angry/cross_arms; shot=group}
"""
# ---------------- S04 the confession, Raven, the /ban that fails ----------------
S04_A = """
Sasaki: ... {pose=idle; shot=xcu; extra=10}
Sasaki: j'ai peut-être cliqué sur un lien « nitro gratuit » tout à l'heure {pose=sad/look_down/idle; shot=close}
Darky: BORDEL SASAKI !!! {pose=angry/point; shot=xcu; extra=6}
Sasaki: il demandait juste de se connecter avec discord ! {pose=surprised/idle; to=Darky; shot=two}
Hanane: c'est littéralement comme ça qu'on se fait voler un compte. {pose=idle; to=Sasaki; shot=close}
Sasaki: ah. {pose=sad/idle; shot=xcu; extra=4}
"""
S04_B = """
Erzo: attendez, regardez qui parle dans le salon. {pose=point/talk; shot=close}
"""
S04_C = """
Erzo: raven ! il a un skin de Metal Sonic, c'est sûrement lui ! {pose=point/angry; shot=close}
Raven: POURQUOI JE SUIS ENCORE METAL SONIC ?? {pose=angry/idle; shot=xcu}
Luna: peut-être parce que t'as un skin Metal Sonic ? {pose=talk/idle; to=Raven; shot=two}
Raven: c'est un skin GRATUIT ! {pose=angry/idle; to=Luna}
Sasaki: comme le nitro ! {pose=thumbs_up/talk/idle; shot=close}
Tous: TAIS-TOI SASAKI. {who=Darky,Erzo,Hanane,Ashura}
"""
S04_D = """
Evan: bon. je suis le proprio, je règle ça en deux secondes. {pose=cross_arms/talk; shot=close}
"""
S04_E = """
Evan: ...comment ça permission refusée ? {pose=surprised/shocked; shot=xcu}
Evan: C'EST MON SERVEUR !! {pose=angry; shot=xcu; extra=4}
Hanane: techniquement il était à moi avant. {pose=idle; to=Evan; shot=two}
Evan: PAS MAINTENANT HANANE ! {pose=angry/point; to=Hanane; shot=xcu}
"""
S04_F = """
Luna: le compteur... {pose=surprised/idle; shot=close}
Luna: il reste plus que nous. {pose=sad/surprised; shot=close; push=0.06}
"""
S04_G = """
Darky: ...on peut jamais regarder un best of tranquille. {pose=sad/idle; shot=close}
Darky: ON PEUT PAS REGARDER UN BEST OF TRANQUILLE !!! {pose=angry/point; shot=xcu; extra=6}
"""
# ---------------- S05 Metallix arrives, the scan ----------------
S05_A = """
Metallix: bonsoir, le serveur. {pose=idle; shot=close; extra=6}
Erzo: ...c'est quoi ce truc. {pose=surprised/idle; shot=close}
Darky: c'est une boîte de conserve qui parle. {pose=surprised/idle; shot=close}
Metallix: analyse. {pose=idle; shot=xcu}
"""
S05_SCAN = """
Erzo: NÉGLIGEABLE ?? {pose=angry/surprised; shot=xcu}
"""
S05_B = """
Hanane: ok. {pose=idle; shot=close; extra=-10}
"""
S05_C = """
Sasaki: de rien ? {pose=idle; shot=close}
"""
S05_D = """
Darky: POIDS EXCESSIF ?? {pose=angry/point; shot=xcu}
Darky: JE VAIS TE DÉMONTER, GRILLE-PAIN DE WISH ! {pose=angry/point; shot=xcu; extra=6}
"""
S05_E = """
Metallix: dans trente minutes, ce serveur n'existera plus. {pose=idle; shot=close}
Metallix: salon par salon. rôle par rôle. membre par membre. {pose=idle; shot=close; push=0.06}
Evan: tu sais pas sur qui t'es tombé. {pose=angry/cross_arms; to=Metallix; shot=two}
Metallix: si. j'ai lu vos messages. tous vos messages. {pose=idle; to=Evan}
Metallix: même ceux que vous avez supprimés. {pose=idle; to=Evan; shot=xcu; react=Erzo,close,surprised/shocked}
Erzo: ...même ceux de 2 heures du mat ? {pose=surprised/scared; shot=close}
Metallix: surtout ceux-là. {pose=idle; shot=close}
Ashura: assez. tant que le staff est là, tu touches à rien. {pose=angry/cross_arms; to=Metallix; shot=two}
"""
# ---------------- S06 first fight ----------------
S06_A = """
Luna: ashura ! {pose=surprised/shocked; shot=close}
"""
S06_B = """
Erzo: laissez moi faire, je suis l'ancien staff moi ! {pose=angry/talk; shot=close}
"""
S06_C = """
Erzo: ...même là je suis pas assez dans le combat. {pose=sad/down; shot=close}
Evan: ok. ça suffit. {pose=angry/guard; shot=xcu}
"""
S06_D = """
Darky: VAS-Y EVAN, DÉFONCE-LE ! {pose=angry/point; shot=close}
Evan: c'est tout ce que t'as, la boîte de conserve ? {pose=cross_arms/thumbs_up/idle; to=Metallix; shot=two}
"""
S06_E = """
Metallix: non. {pose=idle; shot=xcu}
"""
# ---------------- S07 Ink holds him, the escape, Ink banned ----------------
S07_A = """
Ink: touche pas à mon pote. {pose=psy_hold/idle; shot=close; extra=6}
Metallix: un fondateur. intéressant. {pose=idle; shot=close}
Ink: hanane. sors-les d'ici. {pose=psy_hold/idle; to=Hanane; shot=close}
Hanane: ...suivez moi. je connais un salon qu'il voit pas. {pose=talk/idle; shot=close}
Evan: ink je te laisse pas ! {pose=angry/hurt; to=Ink; shot=two}
Ink: t'es le proprio. si tu tombes, le serveur tombe. {pose=psy_hold/idle; to=Evan; shot=close}
Ink: CASSE-TOI EVAN ! {pose=psy_hold/angry; to=Evan; shot=xcu; extra=4}
"""
S07_B = """
Metallix: un fondateur sans rôle n'est qu'un membre. {pose=idle; shot=close}
Ink: ...evan... {pose=hurt/down; shot=close; extra=6}
Ink: protège le serv... {pose=hurt/down; shot=xcu; extra=14}
"""
# ---------------- S08 the archived channel ----------------
S08_A = """
Evan: PUTAIN ! {pose=angry; shot=xcu; extra=4}
Evan: il s'est sacrifié pour moi. c'est moi qui aurais dû rester. {pose=sad/look_down/angry; shot=close}
Ashura: ressaisis-toi. t'es le proprio. {pose=cross_arms/idle; to=Evan; shot=two}
Evan: le proprio d'un serveur qui se fait raid par un grille-pain ouais. {pose=sad/angry; to=Ashura}
Luna: il est banni... mais un ban c'est pas la mort. {pose=sad/talk/idle; to=Evan; shot=two}
Evan: dis ça à ink. {pose=sad/look_down; shot=close}
Darky: ... {pose=sad/idle; shot=close; extra=10}
Darky: le best of est gâché maintenant. {pose=sad/idle; shot=close; react=Hanane,close,idle}
Hanane: darky. {pose=idle; to=Darky; shot=close}
Darky: pardon. je gère mal les émotions. {pose=sad/look_down/idle; shot=close}
Erzo: on est où là d'ailleurs ? {pose=talk/idle; shot=group}
Luna: pourquoi il nous suit pas ici ? {pose=talk/idle; to=Hanane; shot=two}
Hanane: parce que c'est un salon archivé. personne l'a ouvert depuis deux ans. {pose=idle; shot=close}
Hanane: c'est ici que tout a commencé. {pose=look_up/idle; shot=close; push=0.08; extra=12}
"""
# ---------------- S09 flashback ----------------
S09_A = """
Hanane: bon... bienvenue sur mon serveur. {pose=idle; shot=close}
Hanane: y a personne mais bon. {pose=sad/idle; shot=close; extra=10}
"""
S09_B = """
Evan: salut ! c'est ici le serveur RP ? {pose=wave/talk/idle; to=Hanane; shot=two}
Hanane: ouais. t'es le premier. {pose=surprised/idle; to=Evan}
Evan: le premier ? trop bien. je peux être modo ? {pose=thumbs_up/talk; to=Hanane}
Hanane: t'es là depuis 4 secondes. {pose=idle; to=Evan; shot=close}
Evan: et alors ? {pose=laugh/talk; to=Hanane; shot=close}
"""
S09_C = """
Ink: ...c'est quoi les règles ? {pose=idle; shot=close}
Hanane: y en a pas encore. {pose=idle; to=Ink}
Ink: je vais les écrire. {pose=idle; shot=close}
Erzo: SALUT LES GARS !! je peux être staff ? {pose=wave/talk; shot=xcu}
Tous: NON. {who=Evan,Hanane,Ink}
"""
S09_D = """
Hanane: j'ai plus le temps de m'en occuper. les cours, le taf... {pose=sad/idle; to=Evan; shot=two}
Evan: tu vas pas le supprimer quand même ? {pose=surprised/sad; to=Hanane}
Hanane: non. {pose=idle; to=Evan; shot=close; extra=10}
Hanane: je te le donne. {pose=idle; to=Evan; shot=close; push=0.06}
Hanane: prends-en soin. c'est plus qu'un serveur. {pose=idle; to=Evan; shot=close}
"""
S09_E = """
Evan: t'inquiète. {pose=idle; to=Hanane; shot=close}
Evan: je le lâcherai jamais. {pose=thumbs_up/idle; to=Hanane; shot=close; push=0.05; extra=10}
"""
# ---------------- S10 back in the archive: the plan, the gadgets ----------------
S10_A = """
Evan: et je l'ai lâché. {pose=sad/look_down; shot=close; extra=10}
Hanane: tu l'as pas lâché. sasaki a cliqué sur un lien. {pose=idle; to=Evan; shot=two}
Sasaki: je pensais vraiment que c'était du nitro gratuit... {pose=sad/look_down/idle; shot=close}
Darky: bordel sasaki. {pose=idle; shot=close}
"""
S10_B = """
Erzo: moi quand j'étais staff ce genre de truc arrivait pas. {pose=cross_arms/talk; shot=close}
Luna: erzo, t'as été retiré du staff parce que tu bannissais les gens pour rien. {pose=talk/idle; to=Erzo; shot=two}
Erzo: c'était des gens chiants ! {pose=angry/talk; to=Luna}
Luna: tu as banni ta propre alt. {pose=idle; to=Erzo}
Erzo: ...elle était chiante aussi. {pose=sad/cross_arms/idle; shot=close}
Ashura: concentrez-vous. {pose=cross_arms/idle; shot=close}
Ashura: il copie nos attaques. à chaque fois qu'on le touche, il nous scanne. {pose=cross_arms/talk/idle; shot=close}
Luna: il a pris mon feu. le chaos d'ashura. la vitesse d'evan. {pose=talk/idle; shot=close}
Darky: alors faut pas qu'il nous scanne. {pose=think/idle; shot=close}
Sasaki: ou alors... qu'il scanne un truc qu'il connaît pas ? {pose=think/idle; shot=close}
Darky: ça veut rien dire ce que tu dis. {pose=idle; to=Sasaki; shot=two}
Darky: par contre... j'ai peut-être un petit truc dans mon garage. {pose=laugh/talk/idle; shot=close; push=0.05}
"""
S10_C = """
Evan: darky. pourquoi t'as ça. {pose=surprised/idle; shot=close}
Darky: POUR LES BEST OF. {pose=laugh/talk; shot=xcu}
Sasaki: et moi j'ai ça ! {pose=thumbs_up/talk/idle; shot=close}
"""
S10_D = """
Darky: BORDEL SASAKI, DEPUIS QUAND T'AS UN TRUC PAREIL ?? {pose=angry/surprised; shot=xcu}
Sasaki: depuis le dernier best of. {pose=idle; shot=close}
Luna: ok. on fait comment ? {pose=talk/idle; shot=group}
Evan: on y va tous. ensemble. {pose=cross_arms/talk; shot=close}
Evan: il a eu ink parce qu'on était séparés. {pose=angry/talk; shot=close}
Evan: cette fois on reste ensemble, et on lui rend son raid. {pose=thumbs_up/angry; shot=close; push=0.06}
"""
S10_E = """
Metallix: archivé ne veut pas dire invisible. {pose=idle; shot=xcu}
"""
# ---------------- S11 the courtyard ----------------
S11_A = """
Evan: cette fois on est tous là. {pose=guard/angry; shot=close}
Metallix: et vous allez tous tomber. {pose=idle; shot=close}
Darky: PRENDS ÇA, METAL SONIC DE WISH !!! {shot=xcu; cam=1}
"""
S11_B = """
Darky: ON L'A EU ?? {pose=surprised/laugh; shot=close}
Erzo: ON L'A EU !! {pose=victory/thumbs_up; shot=close}
Darky: ENFIN ON VA POUVOIR REGARDER LE BEST OF TRANQUILLE ! {pose=laugh/victory; shot=xcu}
"""
S11_C = """
Metallix: merci. {pose=idle; shot=close; extra=6}
Metallix: merci pour les données. {pose=idle; shot=xcu}
"""
# ---------------- S12 copied, roles removed, Darky ----------------
S12_A = """
Darky: TOUCHE PAS AU PETIT !!! {shot=xcu}
"""
S12_B = """
Sasaki: darky ? {pose=surprised/sad/idle; shot=close}
Darky: sasaki... {pose=down/hurt; shot=close; extra=6}
Darky: regarde le best of... pour moi... {pose=down/hurt; shot=xcu; extra=20}
"""
S12_C = """
Sasaki: ...darky ? {pose=sad/idle; shot=close; extra=10}
Sasaki: DARKY !!! {pose=sad/scared/surprised; shot=xcu; extra=10}
"""
S12_D = """
Evan: toi... {pose=angry/hurt; shot=close; extra=8}
Evan: TOI !!! {pose=angry; shot=xcu; extra=6}
"""
# ---------------- S13 Evan's rage ----------------
S13_A = """
Metallix: tu es fort. pour un propriétaire. {pose=idle; shot=xcu}
"""
S13_B = """
Metallix: ce serveur m'appartient. {pose=idle; shot=close; push=0.06; extra=10}
"""
# ---------------- S14 no more roles ----------------
S14_A = """
Evan: c'est fini. {pose=sad/down/look_down; shot=close; extra=10}
Evan: j'ai plus de rôle. plus de serveur. j'ai perdu ink et darky. {pose=sad/look_down; shot=close}
Luna: on a tous perdu nos rôles, evan. {pose=sad/idle; to=Evan; shot=two}
Ashura: moi je sens plus rien. plus de chaos, plus rien. {pose=sad/look_down/cross_arms; shot=close}
Sasaki: c'est de ma faute. tout est de ma faute. {pose=sad/look_down/idle; shot=close}
Erzo: ouais un peu quand même. {pose=idle; to=Sasaki; shot=two; react=Hanane,close,angry/idle}
Hanane: erzo. {pose=angry/idle; to=Erzo; shot=close}
Erzo: ...mais pas que. {pose=sad/idle; shot=close}
Hanane: et alors ? {pose=idle; shot=group; extra=6}
Hanane: vous avez perdu vos rôles. et alors ? {pose=angry/talk/idle; shot=close}
Hanane: quand j'ai créé ce serveur, j'avais aucun rôle. {pose=idle; shot=close}
Hanane: j'étais juste la meuf qui a cliqué sur « créer un serveur ». {pose=idle; shot=close}
Hanane: y avait personne. et puis y a eu evan. puis ink. puis erzo qui voulait être staff au bout de 4 secondes. {pose=laugh/idle; shot=close; extra=10}
Erzo: c'était un bon plan. {pose=cross_arms/idle; shot=close}
Hanane: le serveur c'est pas un rôle, evan. c'est les gens. {pose=idle; to=Evan; shot=two; push=0.05; extra=10}
Erzo: moi ça fait des mois que j'ai plus de rôle. {pose=cross_arms/talk/idle; shot=close}
Erzo: et je suis toujours là. à me plaindre que je suis pas assez dans la vidéo. {pose=laugh/talk/idle; shot=close}
Evan: ...t'es un idiot. {pose=laugh/idle; to=Erzo; shot=two}
Erzo: ouais mais t'as souri. {pose=thumbs_up/laugh; to=Evan}
"""
S14_B = """
Sasaki: attendez... {pose=think/idle; shot=close}
Sasaki: il copie les données des rôles. c'est ce qu'il a dit. {pose=think/talk/idle; shot=close}
Sasaki: mais erzo et hanane, ils ont plus de rôle depuis longtemps ! {pose=surprised/talk; shot=close}
Sasaki: leur force elle est pas dans les données du serveur ! {pose=thumbs_up/surprised; shot=close; push=0.05}
Luna: il peut pas copier ce qu'il peut pas scanner... {pose=surprised/talk/idle; shot=close}
Ashura: c'est vous deux. vous êtes les seuls qu'il peut pas lire. {pose=cross_arms/idle; to=Erzo; shot=two}
"""
S14_C = """
Erzo: t'es prête la fondatrice ? {pose=guard/cross_arms; to=Hanane; shot=two}
Hanane: ancienne fondatrice. {pose=idle; to=Erzo; shot=close}
Erzo: ancien staff. {pose=guard/idle; to=Hanane; shot=close}
"""
S14_D = """
Sasaki: et moi je vais réparer ma connerie. {pose=angry/talk/idle; shot=close}
Luna: comment ? {pose=talk/idle; to=Sasaki; shot=two}
Sasaki: les comptes bannis restent trente jours dans la corbeille du serveur ! {pose=thumbs_up/talk; shot=close}
Sasaki: je vais les chercher ! {pose=thumbs_up/talk; shot=close}
Evan: sasaki... {pose=idle; to=Sasaki; shot=close}
Evan: fais pas de connerie cette fois. {pose=thumbs_up/idle; to=Sasaki; shot=close}
Sasaki: promis ! {pose=thumbs_up/laugh; to=Evan; shot=close}
"""
# ---------------- S15 the recycle bin ----------------
S15_A = """
Sasaki: il fait froid ici... {pose=scared/idle; shot=close}
Sasaki: ink ? darky ? vous êtes là ? {pose=talk/idle; shot=close; extra=10}
Darky: ...sasaki ? {shot=close}
Sasaki: DARKY ! {pose=surprised/laugh; shot=xcu}
Darky: t'es mort toi aussi ? {pose=sad/idle; to=Sasaki; shot=two}
Sasaki: personne est mort ! vous êtes juste bannis ! {pose=talk/idle; to=Darky}
Darky: c'est pire. {pose=sad/idle; shot=close}
Ink: sasaki... comment t'es entré ? {pose=idle; to=Sasaki; shot=two}
Sasaki: la corbeille demandait juste de se connecter avec discord. {pose=thumbs_up/talk/idle; to=Ink; shot=close}
Darky: SASAKI. {pose=angry/point; shot=xcu}
Sasaki: je rigole ! j'ai pris les permissions d'ink dans ses logs ! {pose=laugh/talk/idle; shot=close}
Ink: ...t'as fouillé mes logs ? {pose=idle; to=Sasaki; shot=close}
Sasaki: t'es toujours de dos, je pensais que ça te dérangerait pas. {pose=idle; to=Ink; shot=close}
Ink: ... {pose=idle; shot=close; extra=8}
Ink: bien joué. {pose=thumbs_up/idle; shot=close}
Sasaki: j'ai le bouton restaurer. mais il marche qu'une fois. {pose=talk/idle; shot=group}
Darky: alors appuie, qu'est-ce que t'attends ? {pose=point/angry; to=Sasaki; shot=two}
Sasaki: y a marqué « appuyer ici »... {pose=idle; to=Darky; shot=close}
Darky: ...pour une fois. appuie. {pose=idle; to=Sasaki; shot=close; push=0.06}
"""
# ---------------- S16 the rooftop ----------------
S16_A = """
Metallix: deux membres. sérieusement ? {pose=idle; shot=close}
"""
S16_B = """
Metallix: ...quoi ? {pose=idle; shot=xcu}
Erzo: surprise fdp. {pose=guard/cross_arms; shot=close}
"""
S16_C = """
Metallix: données ou pas, vous restez des membres. {pose=idle; shot=close}
"""
# ---------------- S17 the rescue, the finale ----------------
S17_A = """
Sasaki: RESTAURÉS DE LA CORBEILLE !!! {pose=victory/thumbs_up; shot=xcu}
Darky: J'AI RATÉ QUOI ?! {pose=angry/surprised; shot=close}
Ink: je t'avais dit de protéger le serv, evan. {pose=idle; to=Evan; shot=close}
Evan: ...t'es de face. {pose=surprised/idle; to=Ink; shot=close}
Ink: c'était une occasion spéciale. {pose=idle; to=Evan; shot=close}
"""
S17_B = """
Hanane: evan ! {pose=talk/idle; to=Evan; shot=close}
Hanane: je te l'ai donné une fois... {pose=idle; to=Evan; shot=close}
Hanane: je te le redonne. {pose=idle; to=Evan; shot=close; push=0.06}
"""
S17_C = """
Evan: merci hanane. {pose=idle; shot=close}
Evan: maintenant... {pose=angry/guard; shot=xcu}
Evan: DÉGAGE DE MON SERVEUR !!! {pose=angry; shot=xcu; extra=6}
"""
S17_D = """
Metallix: ce... n'est... pas... fini... {pose=hurt/down/idle; shot=xcu; extra=20}
"""
S17_OWN = """
Hanane: ink. tiens-le bien. {pose=idle; to=Ink; shot=close}
Ink: je fais que ça. {shot=close}
Hanane: hé, le grille-pain. {pose=idle; to=Metallix; shot=two}
Hanane: tu sais ce que t'as jamais pu copier ? {pose=idle; to=Metallix; shot=close}
Metallix: ... {shot=xcu; extra=8}
Hanane: le bouton « créer un serveur ». {pose=point/idle; to=Metallix; shot=close}
Hanane: et c'est moi qui ai cliqué dessus. {pose=idle; to=Metallix; shot=xcu; push=0.05}
"""
S17_OWN2 = """
Metallix: IMPOSSIBLE !!! {shot=xcu}
"""
S17_BREAK = """
Ink: evan... je vais pas le tenir longtemps... {shot=close; extra=6}
Metallix: tu oublies un détail, ink. {shot=close}
Metallix: j'ai copié ta psychokinésie. {shot=xcu; push=0.05}
"""
S17_DUEL = """
Metallix: et j'ai copié ta vitesse, evan. {to=EvanGold; shot=close}
EvanGold: t'as copié l'ancienne. {to=Metallix; shot=close; extra=6}
"""
S17_BEAM = """
Metallix: chaos... et feu. {shot=xcu; extra=6}
"""
S17_PUSH = """
EvanGold: putain... j'arrive pas à passer... {shot=xcu; extra=6}
Ashura: chaos et feu ? {pose=clench_fist/idle; shot=close}
Luna: c'est NOTRE attaque, ça. {pose=angry/glare/idle; shot=close}
EvanGold: ashura... luna... {shot=close}
EvanGold: VOS RÔLES ! {shot=xcu}
"""
S17_COMBO = """
Ashura: chaos... {pose=power_up/clench_fist; shot=close; gap=2}
Luna: ...et feu !!! {pose=fire_hands/power_up; shot=close}
"""
# ---------------- S18 epilogue ----------------
S18_A = """
Luna: tout le monde est revenu. les salons, les membres, le best of. {pose=laugh/talk/idle; shot=group}
Ashura: même l'intro avec les kiki brésiliens. {pose=cross_arms/idle; shot=close}
Evan: évidemment. {pose=laugh/thumbs_up; to=Ashura; shot=two}
Evan: erzo. {pose=idle; to=Erzo; shot=close}
Erzo: quoi ? {pose=idle; to=Evan; shot=close}
Evan: t'es re-staff. {pose=thumbs_up/idle; to=Erzo; shot=close}
Erzo: ...SÉRIEUX ?? {pose=surprised/victory; shot=xcu}
Evan: ouais. t'étais assez dans la vidéo cette fois. {pose=laugh/talk; to=Erzo; shot=two}
Hanane: tout ça pour ça. {pose=idle; shot=close}
Luna: moi je trouve que c'était très bien. {pose=laugh/talk/idle; shot=close}
Darky: bon. {pose=idle; shot=close; extra=6}
Darky: on peut ENFIN regarder le best of TRANQUILLE ? {pose=talk/point; shot=close}
"""
S18_B = """
Sasaki: euh... les gars... {pose=idle; shot=close}
Sasaki: j'ai reçu un nouveau lien nitro gratuit {pose=thumbs_up/idle; shot=close}
Tous: SASAKI NON !!! {who=Evan,Darky,Erzo,Hanane,Luna,Ashura,Ink; shot=group}
"""
S18_C = """
Darky: BORDEL SASAKI !!! {pose=angry/point; shot=xcu; extra=10}
"""

# ---------------- additions (to reach the full length) ----------------
S02_BESTOF = """
Darky: ...ah. c'est moi là ? pourquoi j'ai la voix aiguë {pose=surprised/talk; shot=close}
Evan: t'as toujours eu cette voix frérot {pose=laugh/talk; to=Darky; shot=two}
Erzo: attendez attendez. c'est moi ! c'est mon moment ! {pose=point/surprised; shot=close}
Erzo: ...c'est fini ? {pose=surprised/shocked; shot=xcu; extra=10}
Luna: quatre secondes, comme prévu. {pose=laugh/talk/idle; to=Erzo; shot=two}
Hanane: c'est quoi ce montage de merde. {pose=idle; shot=close}
Luna: moi je le trouve très bien le montage. {pose=talk/idle; to=Hanane; shot=two}
Sasaki: je suis où moi dans le best of ? {pose=talk/idle; to=Darky; shot=two}
Darky: t'as été coupé au montage. {pose=idle; to=Sasaki}
Sasaki: pourquoi ? {pose=surprised/idle; to=Darky; shot=close}
Darky: parce que tu appuies sur tous les boutons. {pose=angry/point; to=Sasaki; shot=close}
Ashura: et voilà les kiki brésiliens. {pose=cross_arms/idle; shot=close}
Evan: LES KIKI BRÉSILIENS !!! {pose=thumbs_up/laugh; shot=xcu}
Ashura: je vous déteste tous. {pose=cross_arms/idle; shot=close; extra=6}
"""
S07_DOOR = """
Hanane: les archives ! entrez, vite ! {pose=point/talk; shot=close}
Darky: ...je passe pas. {pose=shocked/surprised; shot=close}
Erzo: comment ça tu passes pas ?? {pose=angry/surprised; to=Darky; shot=two}
Darky: LA PORTE EST TROP PETITE ! {pose=angry; shot=xcu}
Sasaki: le robot avait dit « poids excessif »... {pose=talk/idle; shot=close}
Darky: SASAKI JE VAIS T'ÉTRANGLER {pose=angry/point; to=Sasaki; shot=xcu}
Luna: poussez ! tous ensemble ! {pose=talk/point; shot=group}
"""
LAIR_A = """
Metallix: psychokinésie. {pose=scan; shot=close}
Metallix: un fondateur qui se sacrifie pour un propriétaire. touchant. {shot=close}
Metallix: inutile, mais touchant. {shot=xcu}
Metallix: tu sais ce que j'étais avant, evan ? {shot=close; push=0.05}
Metallix: un bot. le bot de bienvenue d'un petit serveur. {shot=close}
Metallix: je disais bonjour à chaque nouveau membre. pendant quatre ans. {shot=close}
Metallix: un jour, le propriétaire a trouvé un bot plus joli. {shot=close}
Metallix: « Metallix a été expulsé du serveur ». même pas un au revoir. {shot=xcu; extra=10}
Metallix: alors maintenant, c'est moi qui expulse. {shot=close; push=0.06}
Metallix: un salon archivé... vous croyez vraiment que je ne lis pas les archives ? {shot=xcu}
"""
CORB_A = """
Ink: ...trente jours. {pose=back/idle; shot=close; extra=10}
"""
CORB_B = """
Darky: AÏE AÏE AÏE. {pose=down; shot=close}
Darky: c'est où ici ? {pose=talk/idle; to=Ink; shot=two}
Ink: la corbeille du serveur. {pose=idle; to=Darky; shot=close}
Darky: ...j'ai été supprimé comme un vieux mème ? {pose=shocked/surprised; shot=close}
Ink: banni. trente jours ici. et après... {pose=idle; to=Darky; shot=close}
Darky: et après ? {pose=talk/idle; to=Ink; shot=close}
Ink: ...après plus rien. {pose=look_down/idle; shot=close; extra=10}
Darky: j'ai même pas fini le best of. {pose=sad/idle; shot=close}
Ink: personne finit jamais le best of, darky. {pose=idle; to=Darky; shot=two}
Darky: sasaki va s'en vouloir à mort. {pose=sad/look_down/idle; shot=close}
Ink: il a cliqué sur le lien. {pose=idle; to=Darky; shot=close}
Darky: c'est un gamin. c'est moi qui lui ai appris à cliquer partout. {pose=sad/idle; shot=close}
Darky: les boutons, les liens, les alarmes... {pose=laugh/idle; shot=close}
Darky: ...bordel sasaki. {pose=sad/idle; shot=close; push=0.05; extra=14}
"""
S14_HANANE = """
Evan: hanane. {pose=idle; to=Hanane; shot=two}
Evan: pourquoi tu me l'as donné à moi, le serveur ? {pose=talk/idle; to=Hanane; shot=close}
Hanane: parce que t'étais le premier. {pose=idle; to=Evan; shot=close}
Hanane: et parce que t'es resté. même quand y avait personne. {pose=idle; to=Evan; shot=close; push=0.05}
Evan: ...je suis toujours là. {pose=idle; to=Hanane; shot=close}
Hanane: je sais. {pose=idle; to=Evan; shot=close; extra=8}
"""
S11_WAVE = """
Ashura: luna. ensemble. {pose=guard/cross_arms; to=Luna; shot=two}
Luna: chaos et feu ! {pose=flame_palm/guard/idle; to=Ashura; shot=close}
"""
S11_WAVE2 = """
Metallix: chaos et feu. {pose=scan; shot=xcu}
"""
S18_BESTOF = """
Darky: et voilà. le best of. tranquille. {pose=idle; shot=close}
Erzo: regardez ! c'est moi ! le nouveau staff ! {pose=point/victory; shot=close}
Erzo: ...quatre secondes. ENCORE QUATRE SECONDES ?? {pose=angry/shocked; shot=xcu; extra=6}
Hanane: tout ça pour ça. {pose=idle; shot=close}
"""

MONTAGE = """
Erzo: bon. on a dix minutes avant qu'il nous trouve. on s'entraîne. {pose=guard/cross_arms; shot=close}
Sasaki: je vais tester les gants ! {pose=thumbs_up/talk; shot=close}
"""
MONTAGE_B = """
Erzo: ...AÏE. SASAKI. {pose=hurt/angry; shot=xcu}
Sasaki: pardon pardon pardon ! {pose=scared/idle; shot=close}
"""
MONTAGE_C = """
Darky: c'est bon, je maîtrise. {shot=close}
"""
MONTAGE_D = """
Hanane: tu maîtrises rien du tout. {pose=idle; shot=close}
Luna: moi je trouve qu'il progresse. {pose=talk/idle; shot=close}
Ashura: ... {pose=close_eyes@1/cross_arms/idle; shot=close; extra=10}
Evan: ashura tu fais quoi ? {pose=talk/idle; to=Ashura; shot=two}
Ashura: je médite. {pose=close_eyes@1/cross_arms/idle; to=Evan; shot=close}
Evan: t'es debout les yeux fermés. {pose=idle; to=Ashura; shot=close}
Ashura: je médite debout. {pose=close_eyes@1/cross_arms/idle; shot=close; extra=6}
"""
WALK_A = """
Darky: il nous donne rendez-vous ? genre comme dans un film ? {shot=close}
Erzo: c'est un piège. {pose=cross_arms/idle; shot=close}
Hanane: évidemment que c'est un piège, erzo. {pose=idle; to=Erzo; shot=two}
Luna: on fait quoi, evan ? {pose=talk/idle; to=Evan; shot=close}
Evan: ... {pose=look_down/idle; shot=close; extra=12}
Evan: allez. on y va. {pose=idle; shot=close}
"""
WALK_B = """
Erzo: si je meurs, je veux plus de quatre secondes dans le prochain best of.
Darky: si tu meurs, t'auras une minute de silence.
Erzo: ...une minute c'est bien.
"""
WALK_STAFF = """
Luna: tu la retrouveras, ta salle.
Erzo: j'ai rien dit.
"""
WALK_C = """
Sasaki: pourquoi ashura il marche pas comme tout le monde ?
Ashura: je marche pas. je me téléporte.
Luna: il fait ça depuis l'archive. ça me rend folle.
"""
WALK_D = """
Sasaki: evan... pour le lien... je suis désolé.
Evan: on en parle après.
"""
WALK_E = """
Evan: ce soir, ce robot de merde dégage.
"""
DELETE = """
Metallix: #memes. supprimé. {pose=scan; shot=close}
Metallix: #annonces. supprimé. {pose=scan; shot=close}
Metallix: #règles. supprimé. {pose=scan; shot=close}
Metallix: il ne reste que #général. le cœur. {shot=xcu; push=0.05}
"""
STINGER = """
Metallix: ...où suis-je ? {pose=idle; shot=close}
Raven: dans la corbeille. bienvenue. {pose=idle; to=Metallix; shot=two}
Metallix: et toi, pourquoi tu es là ? {pose=idle; to=Raven; shot=close}
Raven: ils m'ont réinvité... et banni direct. à cause de mon skin. {pose=angry/idle; to=Metallix; shot=close; extra=8}
Metallix: ... {pose=idle; shot=xcu; extra=14}
Metallix: je suis désolé. {pose=idle; shot=close; extra=10}
Raven: POURQUOI JE SUIS ENCORE METAL SONIC ?! {pose=angry/idle; shot=xcu; extra=10}
"""
