"""Assemble les scènes out/film/sNN.mp4 en un film livré en parties < 380 Mio.

Usage : python3 -I tools/assembler_film.py --un-fichier [--haut 720|1080] [--crf 24] [--cible-mio 370]
        python3 -I tools/assembler_film.py [--parties N] [--max-mio 370] [--verifier]

--un-fichier : LE FILM ENTIER EN UNE SEULE VIDÉO (demande de l'utilisateur) sous la limite d'envoi :
  chaque scène est réencodée en H.264 avec les mêmes réglages (cache dans work/assemblage), puis les
  scènes sont collées sans réencodage ; si le total dépasse la cible, le CRF monte et on recommence.

- Vidéo : copie sans réencodage (passage par du MPEG-TS Annex B, pour que chaque
  scène garde ses en-têtes H.264), coupes uniquement aux changements de scène.
- Son : chaque scène est décodée en PCM à la longueur exacte de sa vidéo, puis les
  scènes d'une partie sont mises bout à bout et encodées UNE fois en AAC : la musique
  continue des scènes 19-20-21 ne claque pas aux raccords.
- Écrit out/livraison/ : Le_Grand_Raid_partie_K_sur_N.mp4, chapitres.txt,
  CREDITS_Le_Grand_Raid.txt (crédits de toutes les scènes, dédoublonnés).
"""
import json, math, os, re, subprocess, sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILM = os.path.join(RACINE, 'out', 'film')
SORTIE = os.path.join(RACINE, 'out', 'livraison')
TRAVAIL = os.path.join(RACINE, 'work', 'assemblage')
FPS = 30
SR = 48000

TITRES = {}
NSC = 23                               # nombre de scènes
NOM = 'Le_Grand_Raid'                  # nom des fichiers livrés
TITRE = 'Le Grand Raid'                # titre du film (métadonnées, chapitres)
if '--film2' in sys.argv:              # film 2 : out/film2/s01…s41.mp4 -> out/livraison2/
    FILM = os.path.join(RACINE, 'out', 'film2')
    SORTIE = os.path.join(RACINE, 'out', 'livraison2')
    TRAVAIL = os.path.join(RACINE, 'work', 'assemblage2')
    NSC = 41
    NOM = 'FPE_Le_Dernier_Fondateur'
    TITRE = 'FPE : Le Dernier Fondateur — Le Grand Raid II'
    for _n in range(1, NSC + 1):
        try:
            TITRES[_n] = json.load(open(os.path.join(RACINE, 'story', 'film2', 'scenes', 's%02d.json' % _n), encoding='utf-8'))['titre']
        except Exception:
            pass


def titres():
    """Titres des scènes d'après story/structure.md (tableau du §3/§4)."""
    if TITRES:
        return TITRES
    txt = open(os.path.join(RACINE, 'story', 'structure.md'), encoding='utf-8').read()
    for m in re.finditer(r'^####\s*(\d+)\.\s*(.+?)\s+—\s+\d+\s*s\b', txt, re.M):
        TITRES.setdefault(int(m.group(1)), re.sub(r'\s*\(flash-back\)', '', m.group(2)).strip())
    return TITRES


def sh(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        sys.stderr.write(r.stderr[-3000:])
        raise SystemExit(f'échec : {" ".join(cmd[:6])} …')
    return r.stdout


def sonde(f):
    out = sh(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets',
              '-show_entries', 'stream=nb_read_packets,width,height,r_frame_rate',
              '-of', 'json', f])
    s = json.loads(out)['streams'][0]
    return int(s['nb_read_packets']), s['width'], s['height'], s['r_frame_rate']


def fichier_scene(n):
    """Fichier à monter pour la scène n (la version allégée si elle existe et est à jour)."""
    base = os.path.join(FILM, f's{n:02d}.mp4')
    leger = os.path.join(FILM, f's{n:02d}_leger.mp4')
    if os.path.exists(leger) and os.path.exists(base) and os.path.getmtime(leger) >= os.path.getmtime(base):
        return leger
    return base if os.path.exists(base) else None


def scenes():
    res = []
    for n in range(1, NSC + 1):
        f = fichier_scene(n)
        if f is None:
            continue
        images, w, h, r = sonde(f)
        if (w, h, r) != (1920, 1080, '30/1'):
            raise SystemExit(f'scène {n} : format inattendu {w}x{h} {r}')
        res.append(dict(n=n, fichier=f, images=images, duree=images / FPS,
                        octets=os.path.getsize(f)))
    return res


def decoupe(sc, nparts, max_octets):
    """Découpage en nparts groupes contigus qui minimise la plus grosse partie."""
    tailles = [s['octets'] for s in sc]
    n = len(sc)
    pref = [0]
    for t in tailles:
        pref.append(pref[-1] + t)
    INF = float('inf')
    # best[k][i] = (pire taille, coupes) pour les i premières scènes en k parties
    best = [[(INF, None)] * (n + 1) for _ in range(nparts + 1)]
    best[0][0] = (0, [])
    for k in range(1, nparts + 1):
        for i in range(1, n + 1):
            for j in range(k - 1, i):
                prev, cuts = best[k - 1][j]
                if cuts is None:
                    continue
                pire = max(prev, pref[i] - pref[j])
                if pire < best[k][i][0]:
                    best[k][i] = (pire, cuts + [i])
    pire, cuts = best[nparts][n]
    if pire > max_octets:
        return None
    groupes, a = [], 0
    for c in cuts:
        groupes.append(sc[a:c])
        a = c
    return groupes


def fabrique_partie(k, nparts, groupe):
    os.makedirs(TRAVAIL, exist_ok=True)
    os.makedirs(SORTIE, exist_ok=True)
    ts_list, wav_list = [], []
    for s in groupe:
        ts = os.path.join(TRAVAIL, f's{s["n"]:02d}.ts')
        wav = os.path.join(TRAVAIL, f's{s["n"]:02d}.wav')
        if not (os.path.exists(ts) and os.path.getmtime(ts) >= os.path.getmtime(s['fichier'])):
            sh(['ffmpeg', '-v', 'error', '-y', '-i', s['fichier'], '-map', '0:v:0', '-c', 'copy',
                '-bsf:v', 'h264_mp4toannexb', '-f', 'mpegts', ts])
        nb = round(s['images'] * SR / FPS)
        if not (os.path.exists(wav) and os.path.getmtime(wav) >= os.path.getmtime(s['fichier'])):
            sh(['ffmpeg', '-v', 'error', '-y', '-i', s['fichier'], '-map', '0:a:0',
                '-af', f'aresample={SR},apad=whole_len={nb},atrim=end_sample={nb}',
                '-ac', '2', '-c:a', 'pcm_s16le', wav])
        ts_list.append(ts)
        wav_list.append(wav)
    nom = os.path.join(SORTIE, f'{NOM}_partie_{k}_sur_{nparts}.mp4')
    liste = os.path.join(TRAVAIL, f'partie_{k}_audio.txt')
    with open(liste, 'w') as fh:
        for w in wav_list:
            fh.write(f"file '{w}'\n")
    premiere, derniere = groupe[0]['n'], groupe[-1]['n']
    titre = f'{TITRE} — partie {k}/{nparts} (scènes {premiere} à {derniere})'
    cmd = ['ffmpeg', '-v', 'error', '-y',
           '-i', 'concat:' + '|'.join(ts_list),
           '-f', 'concat', '-safe', '0', '-i', liste,
           '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy',
           '-c:a', 'aac', '-b:a', '256k', '-ar', str(SR),
           '-metadata', f'title={titre}', '-metadata', 'language=fra',
           '-movflags', '+faststart', '-shortest', nom]
    # chapitres : un par scène
    meta = os.path.join(TRAVAIL, f'partie_{k}_chapitres.txt')
    t = 0
    with open(meta, 'w', encoding='utf-8') as fh:
        fh.write(';FFMETADATA1\n')
        for s in groupe:
            fin = t + s['images']
            fh.write(f'[CHAPTER]\nTIMEBASE=1/{FPS}\nSTART={t}\nEND={fin}\n'
                     f'title=Scène {s["n"]} — {titres().get(s["n"], "")}\n')
            t = fin
    cmd[cmd.index('-map'):cmd.index('-map')] = ['-i', meta, '-map_metadata', '2', '-map_chapters', '2']
    sh(cmd)
    return nom


def credits_complets(sc):
    """Fusionne out/film/sNN_credits.txt (blocs dédoublonnés par section)."""
    sections = {}
    ordre = []
    for s in sc:
        f = os.path.join(FILM, f's{s["n"]:02d}_credits.txt')
        if not os.path.exists(f):
            continue
        cur, bloc = None, None
        for ligne in open(f, encoding='utf-8').read().splitlines()[1:]:
            if not ligne.strip():
                continue
            if not ligne.startswith(' '):
                cur = ligne.strip()
                if cur not in sections:
                    sections[cur] = {}
                    ordre.append(cur)
                bloc = None
                continue
            if cur is None:
                continue
            if ligne.startswith('  ') and not ligne.startswith('    '):
                cle = ligne.strip()
                # pour la musique, on retire le passage utilisé (propre à chaque scène)
                bloc = sections[cur].setdefault(cle, [])
                continue
            if bloc is not None and 'Passage utilisé' not in ligne and ligne.strip() not in bloc:
                bloc.append(ligne.strip())
    out = ['LE GRAND RAID — crédits complets', '',
           'Film d\'animation en sprites fait pour le serveur Discord (persos = les membres du serveur).',
           'Images, mise en scène, montage et mixage : fabriqués par programme (Python) à partir du pack fourni.',
           'Sprites : planches de jeux fournies dans le pack (voir pack/references/sprites).',
           'Aucun son synthétisé : uniquement de vrais enregistrements libres de droits, listés ci-dessous.', '']
    for sec in ordre:
        out.append(sec)
        for cle in sorted(sections[sec]):
            out.append('  ' + cle)
            for l in sections[sec][cle]:
                out.append('    ' + l)
        out.append('')
    chemin = os.path.join(SORTIE, f'CREDITS_{NOM}.txt')
    os.makedirs(SORTIE, exist_ok=True)
    open(chemin, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    return chemin


def mesure(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-map', '0:a:0',
                        '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True)
    txt = r.stderr
    i = re.findall(r'I:\s+(-?[\d.]+) LUFS', txt)
    p = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', txt)
    return (float(i[-1]) if i else None, float(p[-1]) if p else None)


def encode_scene(s, haut, crf, preset='medium'):
    """vidéo seule de la scène, réencodée avec des réglages identiques pour toutes les scènes (cache)"""
    os.makedirs(TRAVAIL, exist_ok=True)
    out = os.path.join(TRAVAIL, f'v{s["n"]:02d}_{haut}p_crf{crf}.mp4')
    if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(s['fichier']):
        return out
    vf = 'null' if haut == 1080 else f'scale=-2:{haut}:flags=lanczos'
    sh(['nice', '-n', '5', 'ffmpeg', '-v', 'error', '-y', '-i', s['fichier'], '-map', '0:v:0', '-vf', vf,
        '-c:v', 'libx264', '-preset', preset, '-crf', str(crf), '-pix_fmt', 'yuv420p', '-profile:v', 'high',
        '-g', '300', '-x264-params', 'repeat-headers=1', '-r', str(FPS), '-an', out + '.tmp.mp4'])
    os.replace(out + '.tmp.mp4', out)
    return out


def audio_film(sc):
    """son du film entier : PCM de chaque scène à la longueur exacte de sa vidéo, bout à bout"""
    wavs = []
    for s in sc:
        wav = os.path.join(TRAVAIL, f's{s["n"]:02d}.wav')
        nb = round(s['images'] * SR / FPS)
        if not (os.path.exists(wav) and os.path.getmtime(wav) >= os.path.getmtime(s['fichier'])):
            sh(['ffmpeg', '-v', 'error', '-y', '-i', s['fichier'], '-map', '0:a:0',
                '-af', f'aresample={SR},apad=whole_len={nb},atrim=end_sample={nb}',
                '-ac', '2', '-c:a', 'pcm_s16le', wav])
        wavs.append(wav)
    liste = os.path.join(TRAVAIL, 'film_audio.txt')
    open(liste, 'w').write(''.join(f"file '{w}'\n" for w in wavs))
    return liste


def film_unique(sc, haut, crf, cible_mio, preset='medium', ab=160):
    os.makedirs(SORTIE, exist_ok=True)
    duree = sum(s['duree'] for s in sc)
    budget = cible_mio * 2**20 - duree * ab * 1000 / 8 - 1.5e6          # octets pour la vidéo
    while True:
        vids = [encode_scene(s, haut, crf, preset) for s in sc]
        total = sum(os.path.getsize(v) for v in vids)
        print(f'  {haut}p crf {crf} : vidéo {total/2**20:.0f} Mio (budget {budget/2**20:.0f} Mio)', flush=True)
        if total <= budget:
            break
        # +1 de CRF ≈ -11 % de débit
        crf += max(1, math.ceil(math.log(total / budget) / math.log(1 / 0.89)))
    lv = os.path.join(TRAVAIL, 'film_video.txt')
    open(lv, 'w').write(''.join(f"file '{v}'\n" for v in vids))
    la = audio_film(sc)
    meta = os.path.join(TRAVAIL, 'film_chapitres.txt')
    t = 0
    with open(meta, 'w', encoding='utf-8') as fh:
        fh.write(f';FFMETADATA1\ntitle={TITRE}\n')
        for s in sc:
            fh.write(f'[CHAPTER]\nTIMEBASE=1/{FPS}\nSTART={t}\nEND={t + s["images"]}\n'
                     f'title=Scène {s["n"]} — {titres().get(s["n"], "")}\n')
            t += s['images']
    nom = os.path.join(SORTIE, NOM + '.mp4')
    sh(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lv,
        '-f', 'concat', '-safe', '0', '-i', la, '-i', meta,
        '-map', '0:v:0', '-map', '1:a:0', '-map_metadata', '2', '-map_chapters', '2',
        '-c:v', 'copy', '-af', 'volume=-1.2dB', '-c:a', 'aac', '-b:a', f'{ab}k', '-ar', str(SR),
        '-metadata', f'title={TITRE}', '-metadata:s:a:0', 'language=fra',
        '-movflags', '+faststart', nom])
    taille = os.path.getsize(nom) / 2**20
    images = sonde(nom)[0]
    print(f'{nom} : {taille:.0f} Mio, {images} images ({images/FPS/60:.1f} min, attendu {t} images), {haut}p crf {crf}')
    if taille >= 380:
        raise SystemExit('trop lourd pour l\'envoi')
    chap = [f'{TITRE.upper()} — {os.path.basename(nom)} ({taille:.0f} Mio, {images/FPS/60:.1f} min)', '']
    t = 0.0
    for s in sc:
        chap.append(f'  {int(t//60):02d}:{int(t%60):02d}  Scène {s["n"]} — {titres().get(s["n"], "")}')
        t += s['duree']
    open(os.path.join(SORTIE, 'chapitres.txt'), 'w', encoding='utf-8').write('\n'.join(chap) + '\n')
    print('crédits :', credits_complets(sc))
    return nom


def main():
    args = sys.argv[1:]
    if '--un-fichier' in args:
        haut = int(args[args.index('--haut') + 1]) if '--haut' in args else 1080
        crf = int(args[args.index('--crf') + 1]) if '--crf' in args else 26
        cible = float(args[args.index('--cible-mio') + 1]) if '--cible-mio' in args else 370.0
        preset = args[args.index('--preset') + 1] if '--preset' in args else 'medium'
        sc = scenes()
        manquent = sorted(set(range(1, NSC + 1)) - {s['n'] for s in sc})
        if manquent:
            print('ATTENTION, scènes absentes :', manquent)
        film_unique(sc, haut, crf, cible, preset)
        return
    max_mio = 370.0
    nparts = None
    if '--max-mio' in args:
        max_mio = float(args[args.index('--max-mio') + 1])
    if '--parties' in args:
        nparts = int(args[args.index('--parties') + 1])
    sc = scenes()
    manquent = sorted(set(range(1, NSC + 1)) - {s['n'] for s in sc})
    if manquent:
        print('ATTENTION, scènes absentes :', manquent)
    max_octets = max_mio * 1024 * 1024 * 0.97  # marge pour le son réencodé
    total = sum(s['octets'] for s in sc)
    k = nparts or max(1, math.ceil(total / max_octets))
    groupes = None
    while groupes is None:
        groupes = decoupe(sc, k, max_octets)
        if groupes is None:
            k += 1
    duree = sum(s['duree'] for s in sc)
    print(f'{len(sc)} scènes, {duree/60:.1f} min, {total/2**20:.0f} Mio -> {k} parties')
    chap = []
    for i, g in enumerate(groupes, 1):
        nom = fabrique_partie(i, k, g)
        taille = os.path.getsize(nom) / 2**20
        lufs, crete = mesure(nom) if '--verifier' in args else (None, None)
        print(f'  partie {i}: scènes {g[0]["n"]}-{g[-1]["n"]}, {sum(s["duree"] for s in g)/60:.1f} min, '
              f'{taille:.0f} Mio' + (f', {lufs} LUFS, crête {crete} dBFS' if lufs is not None else ''))
        if taille >= 380:
            raise SystemExit(f'partie {i} trop lourde ({taille:.0f} Mio)')
        chap.append(f'PARTIE {i}/{k} — {os.path.basename(nom)} ({taille:.0f} Mio)')
        t = 0.0
        for s in g:
            chap.append(f'  {int(t//60):02d}:{int(t%60):02d}  Scène {s["n"]} — {titres().get(s["n"], "")}')
            t += s['duree']
        chap.append('')
    open(os.path.join(SORTIE, 'chapitres.txt'), 'w', encoding='utf-8').write('\n'.join(chap) + '\n')
    print('crédits :', credits_complets(sc))


if __name__ == '__main__':
    main()
