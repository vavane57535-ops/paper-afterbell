"""Chemins du dépôt (tout est relatif à la racine, calculée depuis ce fichier : aucun chemin en dur)."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def P(*parts):
    return os.path.join(ROOT, *parts)


SPRITES = P('assets', 'sprites')            # assets/sprites/<clé>/{sheet_rgba.png, boxes.json, contact_pNN.png}
CATALOGUE = P('catalogue')                  # catalogue/<clé>.json (écrits par d'autres agents : lecture seule ici)
FONTS = P('assets', 'fonts')                # Montserrat, Anton, Bangers, Share Tech Mono, VT323 (OFL)
SFX = P('assets', 'sfx')                    # bruitages réels : assets/sfx/<catégorie>/<fichier>.wav (+ catalog.json)
MUSIC = P('assets', 'music')                # musiques (+ cartes des temps forts)
VOICES = P('pack', 'references', 'son', 'petites_voix')   # petites voix de ses vidéos (evan_1.wav, erzo_1.wav…)
CACHE = P('work', 'engine', 'cache')        # décors peints mis en cache (.npz), ignoré par git
OUT = P('out')                              # rendus (ignoré par git)
