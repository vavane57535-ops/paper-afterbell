# Fabrique les voix de la radio : synthèse SVOX Pico (hors ligne), puis passage au talkie. python outils/voix.py
import json,subprocess,os,re,sys,wave,concurrent.futures as cf
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T=os.environ.get('TMPV','/tmp/voix'); os.makedirs(T,exist_ok=True)
L=json.loads(subprocess.check_output(['node',R+'/outils/voix_textes.mjs']))
# comment ça se dit
PH=[('Usayuko','Oussayouko'),('Yiero','Yiéro'),('Hyuto','Youto'),('Karl','Carle'),('Ashura','Achoura'),('Shawn','Chone'),('Lysia','Lizia'),('Aiden','Aïdenne'),('Werewolf','Ouère-ouolf'),('Miss Grace','Misse Grèsse'),('Miss Locky','Misse Loki'),('Locky','Loki'),('Miss ','Misse '),('Agetha','Agéta'),('Koshi','Kochi'),('Nolan','Nolane'),('Simon','Simon'),('Daniel','Daniel'),('Abysses','Abisses'),('Fen','Fène'),('talkie-walkie','tolki-wolki'),('talkie','tolki'),('Ezyo','Ézio'),('zéro','zéro'),('blockhaus','blocausse'),('Blockhaus','blocausse')]
def dit(t):
    t=t.replace('avec la touche Tab','avec la touche tabe')
    t=re.sub(r"Maintiens \([A-Z]+\)( pour)?",lambda m:'Maintiens la touche'+(m[1] or ''),t); t=re.sub(r" avec \([A-Z]+\)",'',t); t=re.sub(r"\([A-Z]+\)",'',t)
    t=t.replace("La chambre, c'est la <n>.","Suis-la jusqu'au bout.").replace("au fond de la chambre <n>","au fond de la chambre").replace("Il te faut le <n>, pas un autre.","Il te faut celui du bracelet, pas un autre.").replace("Cherche bien le <n>.","Cherche bien celui du bracelet.").replace("Il est dans <ou>.","Il n'est plus très loin.")
    assert '<' not in t,t
    for a,b in PH: t=re.sub(r'\b'+re.escape(a)+(r'\b' if a[-1]!=' ' else ''),b,t)
    if len(t)<9: t=t+' '+t
    return t.replace('…','...').replace('«','').replace('»','').replace(' ?',' ?').strip()
TALKIE='highpass=f=300,lowpass=f=3300,acompressor=threshold=-22dB:ratio=5:attack=4:release=120:makeup=7dB,volume=1.5,asoftclip=type=tanh:threshold=0.75'
HP='highpass=f=380,lowpass=f=3000,acompressor=threshold=-20dB:ratio=4:makeup=5dB,volume=1.4,asoftclip=type=tanh:threshold=0.7'
F={'agetha':('atempo=0.89,'+TALKIE,.018),'fausse':('atempo=0.86,'+TALKIE,.03),'inconnu':('atempo=0.8,'+TALKIE,.04),'grace':('atempo=0.86,'+HP,.006),'hyuto':('asetrate=16000*0.76,aresample=16000,atempo=1.12,'+HP,.006),'poste':('asetrate=16000*0.8,aresample=16000,atempo=1.14,highpass=f=240,lowpass=f=4200,acompressor=threshold=-20dB:ratio=4:makeup=5dB',.012),'narr':('asetrate=16000*0.9,aresample=16000,atempo=0.98,highpass=f=90,acompressor=threshold=-22dB:ratio=3:makeup=4dB,aecho=0.8:0.5:60|130:0.16|0.09',0)}
def fait(x):
    n,t,de=x['n'],dit(x['t']),x['de']; w=f'{T}/{n}.wav'; o=f'{R}/res/son/{n}.ogg'; subprocess.run(['pico2wave','-l','fr-FR','-w',w,t],check=True)
    f,b=F[de]; s="silenceremove=start_periods=1:start_threshold=-46dB,areverse,silenceremove=start_periods=1:start_threshold=-46dB,areverse,"; c=f"[0:a]{s}{f},aresample=24000,apad=pad_dur=0.12[v]"
    if b: c+=f";anoisesrc=r=24000:a={b}:c=pink,highpass=f=700,lowpass=f=3600[n];[v][n]amix=inputs=2:duration=first:normalize=0[m]"
    else: c+=";[v]anull[m]"
    c+=";[m]loudnorm=I=-17:TP=-1.5:LRA=7,aresample=48000[z]"; subprocess.run(['ffmpeg','-y','-loglevel','error','-i',w,'-filter_complex',c,'-map','[z]','-ac','1','-c:a','libopus','-b:a','28k','-application','voip',o],check=True)
    d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',o])); os.remove(w); return n,round(d,2)
if __name__=='__main__':
    J=R+'/res/sons.json'; S=json.load(open(J)); V={x['n'] for x in L}
    for k in [k for k in S if k.startswith('v_')]:
        if k not in V: del S[k]
    for f in os.listdir(R+'/res/son'):
        if f.startswith('v_') and f[:-4] not in V: os.remove(R+'/res/son/'+f)
    with cf.ThreadPoolExecutor(3) as ex:
        for n,d in ex.map(fait,L): S[n]={'f':n+'.ogg','v':1,'d':d}
    json.dump(S,open(J,'w'),ensure_ascii=False,separators=(',',':')); print(len(L),'voix',round(sum(S[x['n']]['d'] for x in L)),'s')
