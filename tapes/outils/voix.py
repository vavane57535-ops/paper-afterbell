"""Voix de la cassette 01 : synthèse neuronale hors ligne (modèles Larynx, licence MIT), puis retouche de la hauteur, du timbre et du souffle.
Voix de base : « gilles_le_blanc » (lectures LibriVox, corpus M-AILABS, libre) et « siwis » (corpus SIWIS, CC BY 4.0). Aucune personne n'est imitée.
VOIX_MODELES=<dossier larynx> python outils/voix.py [id…] → res/son/v_*.ogg et res/sons.json. Dépendances : onnxruntime, gruut[fr], pyworld, scipy, ffmpeg.
Pour remplacer une voix par un enregistrement : poser le fichier sous le même nom, puis « python outils/voix.py durees »."""
import json, os, re, subprocess, sys, warnings; warnings.filterwarnings('ignore')
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(ICI); V = os.environ.get('VOIX_MODELES', ''); SR = 22050; J = R + '/res/sons.json'
# chaque réplique : morceaux (texte, réglages) et silences (secondes). d : mot court, dit deux fois puis coupé (le modèle avale les mots isolés). [[…]] : prononciation donnée. q : la voix monte à la fin ; l : lenteur ; v : force
L = {
 'd_assiette': [('[[ʃte]] mis ta part en bas.', {}), .3, ('Celle du haut, elle est pour demain.', {'l': 1.05})],
 'd_verrou': [('Faut [[lsulve]], lui.', {'l': 1.08})],
 'd_deja': [('Ah, [[ta]] déjà fermé.', {}), .25, ("C'est bien.", {'l': 1.1})],
 'd_habitude': [("La chaise, c'est une habitude.", {}), .35, ('[[lɛsla]] là.', {'l': 1.1})],
 'd_dehors': [("Si quelqu'un passe, tu le laisses dehors.", {'l': 1.08}), .55, ('Même si tu le connais.', {'l': 1.15})],
 'd_pourquoi': [("J'aimerais bien rentrer,", {'l': 1.1}), .12, ('et te trouver encore là.', {'l': 1.12})],
 'd_passer': [('Tu [[mlɛs]] passer, [[stəplɛ]].', {'q': .7})],
 'd_autre': [('Bon.', {'l': 1.2}), .3, ('[[ʃpas]] par derrière.', {})],
 't_1': [('Les réparations avancent, rue après rue.', {}), .3, ("La plupart des toits seront couverts avant l'hiver.", {})],
 't_2': [('Le courant sera coupé par secteurs dans la soirée, le temps de changer un transformateur.', {})],
 't_3': [('Gardez une lampe à portée de main, et laissez les routes libres pour les équipes.', {})],
 'a_1': [("[[tɛ]] dans la maison.", {'q': 1})],
 'a_2': [('Va voir la porte de derrière.', {}), .3, ('Vérifie avec la main.', {'l': 1.08}), .35, ('Des fois, le verrou tourne dans le vide.', {'l': 1.05})],
 'a_3': [("S'il te parle de moi,", {'l': 1.08}), .15, ('dis-lui que je reviens.', {'l': 1.12})],
 'a_cache': [('me dis pas que [[ta]] ouvert.', {'l': 1.1, 'v': .8})],
 'r_annonce': [("C'est chez Daniel.", {'l': 1.05}), .3, ("Parlez après [[lbip]].", {})],
 'c_1': [('[[nɔa]]', {'q': .7, 'l': 1.15, 'd': 1}), .3, ("[[ʃtɑ̃tɑ̃]] mal.", {}), .25, ('Ferme tout, [[ʃfɛ]] demi-tour.', {'l': .95})],
 's_moi': [("C'est moi.", {'l': 1.2}), .7, ('Je veux juste récupérer un truc.', {'l': 1.1})],
 's_chaise': [('[[nɔa]]', {'l': 1.3, 'd': 1}), .8, ('Pourquoi [[ta mi]] la chaise là.', {'l': 1.28, 'q': .35})],
 's_assiette': [('[[nɔa]]', {'l': 1.3, 'd': 1}), .8, ('[[ta pʁi lasjɛt dy ba]].', {'l': 1.15, 'q': .5})],
 's_truc': [('Un truc à moi.', {'l': 1.12}), .6, ('[[ʃsɛ]] plus lequel.', {'l': 1.15})],
 's_nom1': [("C'est écrit sur l'assiette.", {'l': 1.15})],
 's_nom2': [("Il l'a dit tout à l'heure.", {'l': 1.1}), .5, ("J'étais là.", {'l': 1.25})],
 's_nulle': [('Pour aller où', {'l': 1.2, 'q': .6, 'd': 1})],
 's_qui': [('Qui ça', {'l': 1.2, 'q': .6, 'd': 1})],
 's_vois': [('[[ʃtə vwa]].', {'l': 1.15, 'd': 1}), .25, ('[[nɔa]]', {'l': 1.3, 'd': 1})],
 's_noa': [('[[nɔa]]', {'l': 1.3, 'd': 1, 'q': .8})],
 's_noa2': [('[[nɔa]]', {'l': 1.3, 'd': 1}), .9, ('[[tɛ u]]', {'l': 1.3, 'q': .6, 'd': 1})],
 's_la': [('Elle était là', {'l': 1.2, 'd': 1})],
 's_mal': [('[[ʃve]] pas [[tfɛʁ]] de mal.', {'l': 1.12}), 1., ('[[ʃkʁwa]] pas.', {'l': 1.3, 'v': .75})],
 's_attends': [('Attends', {'l': 1.05, 'v': 1.25, 'h': 1.12, 'd': 1})],
 's_perdu': [('[[tetɛ la]]', {'l': 1.3, 'd': 1})],
 's_avant': [("C'était ouvert, avant.", {'l': 1.2})],
 's_ouvert': [("[[ta]] ouvert.", {'l': 1.25})],
 's_porte': [('[[ʒmə ʁapɛl]] de la porte.', {'l': 1.12}), .7, ('[[ʒmə ʁapɛl pa də lɥi]].', {'l': 1.25})],
 's_non': [('Non.', {'l': 1.4}), .6, ('Pas ça.', {'l': 1.3, 'v': .8})],
 'f_moi': [('[[sɛ mwa]]. [[sɛ danjɛl]].', {'l': 1.12})],
 'f_la': [("[[tɛ]] encore là.", {'l': 1.3})],
 'n_rembobine': [('Rembobine.', {'l': 1.2}), .8, ("[[ʒetɛ]] pas encore là.", {'l': 1.2})],
}
# h : hauteur, t : timbre (>1 : gorge plus grande), p : mélodie (1 naturelle, 0 plate), s : souffle ajouté, f : filtre final
VOIX = {
 'daniel': dict(m='gilles_le_blanc', h=.98, t=1., p=.95, s=.04, f='highpass=f=70,equalizer=f=2600:t=q:w=1.1:g=5,equalizer=f=5200:t=q:w=1:g=5'),
 'simon': dict(m='siwis', h=.66, t=1.17, p=.62, s=.16, f='highpass=f=70,equalizer=f=250:t=q:w=1:g=2,equalizer=f=3400:t=q:w=1:g=-2'),
 'tele': dict(m='siwis', h=1., t=1., p=1.1, s=0, f='highpass=f=190,lowpass=f=6200,equalizer=f=1500:t=q:w=1:g=4'),
 'noa': dict(m='siwis', h=.8, t=1.07, p=.8, s=.1, f='highpass=f=130,lowpass=f=4600,vibrato=f=.9:d=.06'),
}
TEL = 'highpass=f=330,highpass=f=330,lowpass=f=3200,lowpass=f=3300,acompressor=threshold=-20dB:ratio=4:makeup=5dB,equalizer=f=1700:t=q:w=1:g=4,asoftclip=type=tanh:threshold=.8'
S = {}
def ses(f):
    import onnxruntime as o
    if f not in S: k = o.SessionOptions(); k.intra_op_num_threads = 2; k.log_severity_level = 3; S[f] = o.InferenceSession(f, k, providers=['CPUExecutionProvider'])
    return S[f]
def mots(t):
    from gruut import sentences; o = []
    for a in re.split(r'(\[\[.*?\]\])', t):
        if a.startswith('[['): o += a[2:-2].split(); continue
        for s in sentences(a, lang='fr-fr'):
            for w in s:
                if w.phonemes: x = w.phonemes; o.append(x[0] if len(x) == 1 and x[0] in '|‖' else ''.join(q for q in x if q not in 'ˈˌ|‖#'))
    while o and o[-1] in '|‖': o.pop()
    return [m for i, m in enumerate(o) if not (m == '‖')] + ['‖']
def parle(t, m, lent, graine):
    P = {l.rstrip('\n').split(' ', 1)[1]: int(l.split(' ')[0]) for l in open(f'{V}/fr-fr/{m}-glow_tts/phonemes.txt', encoding='utf8')}; o = [3]
    for w in mots(t):
        i = 0
        while i < len(w):
            c = w[i:i + 2] if w[i:i + 2] in P else w[i]
            if c not in P: raise SystemExit(f'phonème inconnu {c!r} dans {w}')
            o.append(P[c]); i += len(c)
        o.append(3)
    o = o[:-1]; s = ses(f'{V}/fr-fr/{m}-glow_tts/generator.onnx'); a = json.load(open(f'{V}/fr-fr/{m}-glow_tts/config.json'))['audio']
    y = s.run(None, {'input': np.array([o], np.int64), 'input_lengths': np.array([len(o)], np.int64), 'scales': np.array([.45, lent], np.float32)})[0]
    k = a['max_norm']; y = (np.clip(y, -k, k) + k) * -a['min_level_db'] / (2 * k) + a['min_level_db'] + a['ref_level_db']; y = np.log(np.maximum(10. ** (y / a['spec_gain']), 1e-5)).astype(np.float32)
    w = ses(V + '/hifi_gan/universal_large/generator.onnx'); return w.run(None, {w.get_inputs()[0].name: y})[0].reshape(-1).astype('f8')
def seconde(x):  # garde la deuxième fois : coupe au creux le plus calme du milieu
    e = np.convolve(np.abs(x), np.ones(900) / 900, 'same'); a, b = int(len(x) * .3), int(len(x) * .7); return x[a + int(e[a:b].argmin()):]
def retouche(x, v, o):  # hauteur, mélodie, timbre, souffle
    import pyworld as pw; f, t = pw.harvest(x, SR, f0_floor=60, f0_ceil=400, frame_period=5); sp = pw.cheaptrick(x, f, t, SR); ap = pw.d4c(x, f, t, SR); u = f > 0
    if u.any():
        g = np.exp(np.mean(np.log(f[u]))); lf = np.where(u, np.log(np.maximum(f, 1) / g), 0); lf = np.clip(lf, -.45, .45) * v['p']; n = len(f); fin = np.nonzero(u)[0][-1]
        if o.get('q'): k = min(56, fin); r = np.clip((np.arange(n) - (fin - k)) / k, 0, 1) ** 1.6; lf = lf * (1 - .6 * r) + r * .34 * o['q']
        f = np.where(u, g * v['h'] * o.get('h', 1) * np.exp(lf), 0)
    if v['t'] != 1: b = np.arange(sp.shape[1]); sp = np.stack([np.exp(np.interp(np.minimum(b * v['t'], b[-1]), b, np.log(q))) for q in sp]); ap = np.stack([np.interp(np.minimum(b * v['t'], b[-1]), b, q) for q in ap])
    if v['s']: ap = np.clip(ap + v['s'] * np.linspace(.4, 1.6, ap.shape[1])[None], 1e-6, 1)
    y = pw.synthesize(np.ascontiguousarray(f), np.ascontiguousarray(sp), np.ascontiguousarray(ap), SR, 5); return y[:len(x)]
def net(y):
    e = np.convolve(np.abs(y), np.ones(220) / 220, 'same'); on = np.nonzero(e > e.max() * .02)[0]; y = y[max(0, on[0] - 300):on[-1] + 900]; n = min(200, len(y)); y[:n] *= np.linspace(0, 1, n); m = min(700, len(y)); y[-m:] *= np.linspace(1, 0, m); return y / (np.sqrt(np.mean(y[np.abs(y) > np.abs(y).max() * .05] ** 2)) + 1e-9) * .1
def ecrit(y, f, filtre):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', filtre + ',aresample=48000,alimiter=limit=.85', '-c:a', 'libopus', '-b:a', '40k', '-application', 'voip', '-map_metadata', '-1', '-fflags', '+bitexact', f], input=y.astype('f4').tobytes(), check=True)
def duree(f): return round(float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f])), 2)
def repliques(): return json.loads(subprocess.check_output(['node', '--input-type=module', '-e', "import('" + R + "/js/bandes/ferme/textes.js').then(m=>console.log(JSON.stringify(m.REPLIQUES)))"]))
if __name__ == '__main__':
    T = json.load(open(J)) if os.path.exists(J) else {}; Q = repliques(); assert set(Q) == set(L), set(Q) ^ set(L); a = sys.argv[1:]
    if a != ['durees']:
        import onnxruntime as o; o.set_seed(4)
        for k in a or L:
            v = VOIX[Q[k]['v']]; P = []
            for z in L[k]:
                if isinstance(z, float): P.append(np.zeros(int(z * SR)))
                else: t = z[0].rstrip('.'); x = parle(f'{t} [[|]] {t}.' if z[1].get('d') else z[0], v['m'], z[1].get('l', 1), 0); P.append(net(retouche(seconde(x) if z[1].get('d') else x, v, z[1])) * z[1].get('v', 1))
            y = np.concatenate(P); g = 'volume=2.2,'; ecrit(y, f'{R}/res/son/v_{k}.ogg', g + v['f']); ecrit(y, f'{R}/res/son/v_{k}_t.ogg', g + TEL) if Q[k]['v'] in ('daniel', 'noa') else None; print(k, end=' ', flush=True)
    for k in L:
        for s in ('', '_t'):
            f = f'{R}/res/son/v_{k}{s}.ogg'
            if os.path.exists(f): T[f'v_{k}{s}'] = {'f': f'v_{k}{s}.ogg', 'v': 1, 'd': duree(f)}
    json.dump(dict(sorted(T.items())), open(J, 'w'), ensure_ascii=False, separators=(',', ':')); print(); print(' '.join(f"{k}:{T['v_' + k]['d']}" for k in L))
