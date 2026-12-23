#!/usr/bin/env python3
"""Redessine les poses de combat de « tango0 » (Tango avant transfert) avec le look de « tango »
(après transfert) : piquants et tête verts, lunettes rouges, blouson noir à liseré orange, chaussures vertes.

    python3 -I tools/redessine_tango.py [planche_contact.jpg]

Écrit assets/sprites/tangoc/{sheet_rgba.png,boxes.json}. Mêmes ids et mêmes boîtes que tango0.

Méthode : les deux planches partagent quelques corps identiques (PAIRES). On y apprend, pixel par pixel,
comment une chaussure bleue devient une chaussure verte ; le reste suit des règles de palette
(tête, peau, blouson) puis les retouches à la main de SPECS.

Langage de SPECS (un bloc « @pose » par image, « %nom » = tampon) :
  lun T x y      lunettes du gabarit T posées en (x,y) = 1er pixel rouge ; « -T » = en miroir
  visage rects   zones où le beige reste du beige (oreilles, museau) ; ailleurs il devient manche/blouson
  tete / pastete rects   force / exclut la zone de tête (gris foncé -> vert)
  gant rects     gants : jamais traités comme de la chaussure
  pied rects     force la zone de chaussure ; trainee : traînée bleue -> verte ; tel : inchangé
  tam NOM x y    pose un tampon ; « y x lettres » : pixels à la main (« _ » = garder, « . » = effacer)
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPR = os.path.join(RACINE, 'assets', 'sprites')

# ------------------------------------------------------------ palettes (couleur -> lettre)
P0={'01be1e':'G','018f16':'g','019417':'g','016110':'d','141018':'#','383838':'H','191919':'i','0f0f0f':'j','000000':'0','f8f8f8':'W','f6f6f6':'W','b0b0b0':'w','707070':'r','7c7c7c':'q','985010':'o','974f0f':'o','f8f898':'Y','f8a850':'O','f9a84f':'O','f9f796':'Y','0258a6':'b','2177f8':'B','42936c':'z','019891':'e','014170':'n','012b49':'n','9e9e9e':'x','595959':'s'}
P1={'0ce800':'G','169800':'g','016000':'d','000000':'0','030303':'3','050505':'5','060606':'6','090909':'9','0b0b0b':'b','0a0a0a':'b','1c1c1c':'c','2c2c2c':'C','590000':'m','cb0707':'R','ff1111':'r','f71919':'t','ff8e11':'f','f7f7f7':'W','f8f8f8':'W','a9a9a9':'w','646464':'q','843b07':'o','8e440b':'O','f8a850':'P','f8f893':'Y','f7f78e':'Y','f79f44':'P','f6963a':'P','f7f794':'Y','f8f898':'Y','f8a040':'P','00ced9':'e','37f820':'V','09a800':'v','096200':'n','dc730a':'u','053300':'z','974f0f':'o','985010':'o','8c4508':'o','8f440a':'o','884008':'o','f79e42':'P','f6f685':'Y','f8f888':'Y','f7f78f':'Y','aeaeae':'w','a6a6a6':'w','28021e':'3','080808':'9','6e6e6e':'q','c3c3c3':'w','e9e9e9':'W','ca0000':'R'}
# poses r10_8+ et r11_3+ : palette plus sombre, ramenée aux mêmes lettres
PS=dict(P0); PS.update({'00ac04':'G','045e00':'g','042b00':'d','010303':'#','2c2c2c':'H','1f1f1f':'i','101010':'j','0086ac':'B','00445e':'b','00b9b9':'e','a00000':'1','800000':'2','ca0000':'1','ff0000':'1','f82020':'1','7f7f7f':'r','676767':'r','a6a6a6':'w','c3c3c3':'w','ededed':'W','00a2e8':'B','090909':'j','0b0b0b':'j'})
RGB={v:tuple(int(k[i:i+2],16) for i in (0,2,4)) for k,v in reversed(list(P1.items()))}
RGB['P']=(0xf8,0xa8,0x50);RGB['Y']=(0xf8,0xf8,0x93);RGB['o']=(0x84,0x3b,7);RGB['W']=(247,247,247);RGB['?']=(255,0,255);RGB['f']=(255,0x8e,0x11);RGB['r']=(255,0x11,0x11);RGB['R']=(0xcb,7,7)

_cache = {}


def planche(cle):
    if cle not in _cache:
        d = json.load(open(os.path.join(SPR, cle, 'boxes.json')))
        _cache[cle] = (np.array(Image.open(os.path.join(SPR, cle, 'sheet_rgba.png')).convert('RGBA')), d)
    return _cache[cle]


def sprite(cle, i):
    a, d = planche(cle)
    b = next(q for q in d['boxes'] if q['id'] == i)
    return a[b['y']:b['y'] + b['h'], b['x']:b['x'] + b['w']]


def lettres(s, P):
    return np.array([['.' if not s[y, x, 3] else P.get('%02x%02x%02x' % tuple(int(v) for v in s[y, x, :3]), '?')
                      for x in range(s.shape[1])] for y in range(s.shape[0])])


def S(i):
    return lettres(sprite('tango0', 'r' + i), PS)


def T(i):
    a = lettres(sprite('tango', 'r' + i), P1)
    a[a == 'O'] = 'o'
    for x in '0569':
        a[a == x] = '3'
    return a


# ------------------------------------------------------------ apprentissage sur les corps communs
PAIRES=[('1_6','5_5'),('1_7','5_6'),('1_8','5_7'),('1_9','5_8')]+[(f'3_{k}',f'4_{k}') for k in range(8)]+[('3_8','6_3'),('3_9','6_4'),('14_5','12_0')]
R0 = 4


def train():
    X = []; Y = []; C = []
    L = [(S(a), T(b)) for a, b in PAIRES]
    s = S('3_10')                       # trois sprites collés de tango
    for i, x0 in (('6_2', 0), ('6_1', 25), ('6_0', 49)):
        t = T(i); w = min(t.shape[1], s.shape[1] - x0); h = min(t.shape[0], s.shape[0])
        tt = np.full((s.shape[0], w), '.'); tt[:h] = t[:h, :w]
        L.append((s[:, x0:x0 + w], tt))
    for s, t in L:
        for f in (0, 1):
            if f: s, t = s[:, ::-1], t[:, ::-1]
            p = np.pad(s, R0, constant_values='.'); p[p == 'z'] = '.'
            p = np.vectorize(ord)(p).astype(np.uint8)
            for y in range(s.shape[0]):
                for x in range(s.shape[1]):
                    if s[y, x] != '.':
                        X.append(p[y:y + 2 * R0 + 1, x:x + 2 * R0 + 1].ravel()); Y.append(t[y, x]); C.append(s[y, x])
    return np.array(X), np.array(Y), np.array(C)


g=np.arange(-R0,R0+1);yy,xx=np.meshgrid(g,g,indexing='ij');W=np.exp(-(yy**2+xx**2)/(2*2.0**2)).ravel().astype(np.float32);W/=W.sum()


def img(a):
    o=np.zeros(a.shape+(4,),np.uint8)
    for c in np.unique(a):
        if c!='.': o[a==c]=RGB[c]+(255,)
    return o


# ------------------------------------------------------------ retouche d'une pose
LUN={'N':["     mmm  mmm","  mmmRRRmmRtm","mm   mmm  mm "],  # origine (5,1) : 1er rouge du grand verre
 'K':["     mmm mm","  mmmRRRmtm","mm   mmm mm"],
 'T':["         mmmm","        mRRm ","       mRRm  ","       mRm   ","      m      ","     m       ","    m        "], # tete renversee (r8_2), origine = 1er rouge
}
ORG={'N':(5,1),'K':(5,1),'T':(9,1)}
TAMPON={}
def fusion(s): 
    s=s.copy();s[s=='x']='w';s[s=='s']='r';s[(s=='q')]='q';return s
def rects(txt): return [tuple(int(v) for v in r.split(',')) for r in txt.split()]
def masque(sh,rs):
    m=np.zeros(sh,bool)
    for x0,y0,x1,y1 in rs: m[y0:y1+1,x0:x1+1]=True
    return m
def parse(spec):
    d=dict(lun=[],tam=[],visage=[],veste=[],pastete=[],tete=[],gant=[],pied=[],trainee=[],zw=[],tel=[],ov=[])
    for l in spec.strip('\n').split('\n'):
        l=l.split('#//')[0].rstrip()
        if not l.strip(): continue
        k=l.split()
        if k[0]=='lun': d['lun'].append((k[1],int(k[2]),int(k[3])))
        elif k[0]=='tam': d['tam'].append((k[1],int(k[2]),int(k[3])))
        elif k[0] in d: d[k[0]]+=rects(' '.join(k[1:]))
        else: d['ov'].append((int(k[0]),int(k[1]),k[2]))
    return d
def redessine(i,spec,TR):
    X,Y,C=TR
    s=fusion(S(i));d=parse(spec);sh=s.shape
    o=np.full(sh,'.')
    dark=np.isin(s,list('Hij'))
    lab,n=nd.label(dark,np.ones((3,3)))
    if d['tete']: head=masque(sh,d['tete'])
    else:
        best=max(range(1,n+1),key=lambda k:((lab==k)&(s=='H')).sum()) if n else 0
        head=(lab==best)
    head&=~masque(sh,d['pastete'])
    blue=np.isin(s,list('bBn'))&~masque(sh,d['trainee'])
    shoe=(nd.binary_dilation(blue,np.ones((3,3)),iterations=3)|masque(sh,d['pied']))&~masque(sh,d['gant'])
    face=masque(sh,d['visage']);veste=masque(sh,d['veste']);tr=masque(sh,d['trainee']);tel=masque(sh,d['tel']);zw=masque(sh,d['zw'])
    ok=np.isin(Y,list('VvnCcb3wq.'))
    p=np.pad(s,R0,constant_values='.');p[p=='z']='.';p=np.vectorize(ord)(p).astype(np.uint8)
    ident={'W':'W','w':'w','r':'q','q':'q','H':'C','i':'c','j':'b','#':'3','G':'G','g':'g','d':'d','Y':'Y','O':'P','o':'o','e':'e','B':'V','b':'v','n':'n','0':'3','1':'R','2':'m','?':'?'}
    for y in range(sh[0]):
        for x in range(sh[1]):
            c=s[y,x]
            if c=='z' and zw[y,x]: o[y,x]='w'
            if c in '.z': continue
            r=ident[c]
            if tel[y,x] or tr[y,x]: pass
            elif c in 'Hij' and head[y,x]: r={'H':'G','i':'g','j':'d'}[c]
            elif c in 'YOo' and not face[y,x]: r={'Y':'C','O':'c','o':'3'}[c]
            elif c in 'Ggd' and veste[y,x]: r={'G':'c','g':'b','d':'3'}[c]
            elif shoe[y,x] and c in 'bBWwrqHij':
                m=(C==c)&ok
                sc=(X[m]==p[y:y+2*R0+1,x:x+2*R0+1].ravel())@W
                top=sc>=sc.max()-0.02;v,k=np.unique(Y[m][top],return_counts=True);r=v[k.argmax()]
            o[y,x]=r
    for t,x,y in d['lun']:
        mir=t[0]=='-';t=t.lstrip('-');ox,oy=ORG[t]
        for j,l in enumerate(LUN[t]):
            for k,c in enumerate(l):
                if c!=' ':
                    dx=k-ox;dx=2-dx if mir else dx
                    yy,xx=y+j-oy,x+dx
                    if 0<=yy<sh[0] and 0<=xx<sh[1]: o[yy,xx]=c
    for t,x,y in d['tam']:
        mir=t[0]=='-';t=t.lstrip('-')
        for j,l in enumerate(TAMPON[t]):
            if mir: l=l[::-1]
            for k,c in enumerate(l):
                if c!='_': o[y+j,x+k]=c
    for y,x,t in d['ov']:
        for k,c in enumerate(t):
            if c!='_': o[y,x+k]=c
    return s,o


SP = {}

def ajoute(t,TAMPON):
    cur=None
    for l in t.strip('\n').split('\n'):
        if l.startswith('%'): cur=(TAMPON,l[1:].strip());TAMPON[cur[1]]=[]
        elif l.startswith('@'): cur=(SP,l[1:].strip());SP[cur[1]]=''
        elif cur is None or not l.strip(): continue
        elif cur[0] is TAMPON: TAMPON[cur[1]].append(l)
        else: SP[cur[1]]+=l+'\n'


# ------------------------------------------------------------ boules et copies directes
VERT = {'01be1e': '0ce800', '018f16': '169800', '019417': '169800', '016110': '016000', '32fe51': '37f820',
        '0258a6': '096200', '2177f8': '09a800', '014170': '053300', '012b49': '053300', '141018': '030303',
        '0f0f0f': '0b0b0b', '191919': '1c1c1c', '383838': '2c2c2c', 'f8f8f8': 'f7f7f7', 'b0b0b0': 'a9a9a9', '707070': '646464'}
BOULES = ('1_15 1_16 1_17 1_18 2_2 2_3 2_4 2_5 3_11 3_12 3_13 3_14 4_7 4_8 4_9 4_10 4_11 5_15 5_16 5_17 5_18').split()
COPIES = dict([(f'3_{k}', [(f'4_{k}', 0)]) for k in range(8)] + [('3_8', [('6_3', 0)]), ('3_9', [('6_4', 0)]),
              ('3_10', [('6_2', 0), ('6_1', 25), ('6_0', 49)])])


def boule(i):
    s = sprite('tango0', 'r' + i).copy()
    o = np.zeros_like(s)
    for y, x in zip(*np.nonzero(s[..., 3])):
        k = '%02x%02x%02x' % tuple(int(v) for v in s[y, x, :3])
        if k == '42936c': continue      # fond de la planche vu à travers
        k = VERT.get(k, k)
        o[y, x] = [int(k[j:j + 2], 16) for j in (0, 2, 4)] + [255]
    return o


def copie(i):
    o = np.zeros_like(sprite('tango0', 'r' + i))
    for j, x0 in COPIES[i]:
        t = sprite('tango', 'r' + j)[:o.shape[0], :o.shape[1] - x0]
        m = t[..., 3] > 127
        o[:t.shape[0], x0:x0 + t.shape[1]][m] = t[m]
        o[..., 3][o[..., 3] > 0] = 255
    return o


# ------------------------------------------------------------ retouches pose par pose
SPECS = r"""
%BOT1
.33c3v3__
3VCcvVv3_
3VCCcwVv3
3VCCCc3c3
.nvCvv3__
.3VCv3___
.3VCv3___
.3VCCv3__
.3vVVV3__
%BOT2
___3333vV3_
__3nnVCcvV3
__3zzVCCcV3
__3nnVCCcv3
__3zzVcv33_
_3nnVvv3___
3zzzVv3____
3nnVCn_____
3zzVCv3____
3nnnVV3____
_33333_____
%BOT3
__3333vV3_
_3nnVCcvV3
_3zzVCCcV3
_3nnVCCcv3
_3zzVcv33_
_3nnVvv3__
3zzVCv3___
3nnVCn____
3zzVCv3___
3nnnVV3___
_33333____
%PD
__33ccc3_
__vv3Cc3_
_3vVnCc33
3vVvnvcv3
_333vvCv3
___cVVCv3
__3CCCCV3
__3VVVVv3
%SF
__3cbbb33___
_3ccCCvvv33_
3ccCCcccccc3
3nnnnvvvvvvn
333333333333
%SF2
_3cccnn33___
3ccCCvvvv33_
3ccCCcccccc3
3nnnnvvvvvvn
333333333333
@7_0
lun N 11 7
visage 9,2,10,5 17,1,17,3 11,10,19,14
8 14 gGmmg
15 8 b
16 4 3Cc33brfP33b3
17 5 3CCc3CcY3cb3
18 5 3333cCcY33cb3
19 8 3bCcP3
20 8 33bGd
24 13 3wvc3
25 13 3cvb3
26 12 3cccnnb
27 11 3cccCCC3
28 10 3cccCCCvv33
29 10 3nnvvvvcccc3
@7_1
visage 14,2,16,3 16,11,21,14
lun N 14 7
8 8 mm33qqq3mgGmmd
15 9 3CrfP3
16 9 3cC3Y3
17 9 3cCcY3b
18 8 33bcCP3b
19 9 33G
tam BOT1 0 22
24 13 3wvc3
25 13 3vcb33
26 13 3cccCCCb33
27 12 3cccCCCvvvvn
28 12 3cccbCcccvv3
29 12 3nnvvvvvv33
@7_2
visage 21,10,25,13
7 23 mmmm
8 20 mmmRRtm
9 18 mm
9 23 mmmm
13 25 3333
14 19 33bccccCC3
15 13 3bcCfrccCCCCCCC3
16 13 3bcCcbbbbbbbbbb3
17 13 33bcCcb3333333333
18 13 3bcCcb33
19 12 33bccb3
20 12 333GG3
tam BOT2 0 22
tam SF 12 27
@7_3
visage 19,10,25,13
6 22 mmmm
7 19 mmmRRtm
8 17 mm
8 22 mmmm
13 25 33
14 19 3bccccC3
15 13 3bcfrccCCCCCC3
16 12 3bcCcbbbbbbbbb3
17 12 3bcCcb333333333
18 11 3bccCb3
19 10 d33bcb3
20 12 3Ggd
tam BOT3 0 22
tam SF2 12 27
@7_4
lun K 16 7
visage 16,1,18,3 15,10,21,13
14 12 3b33333
15 10 3bfrcb3
16 9 3bcCCcb33
17 8 3bcCcbcCCcb3
18 7 3bccb3ww3cCCC
19 8 3bb33www3bbb
20 16 3333
tam BOT1 0 21
tam SF2 10 26
@8_1
visage 10,6,13,8 5,15,14,17
10 9 mmm
11 9 RRRmmm
12 10 mmWgGmm
16 3 3
17 4 3
17 12 P3fr3
18 9 333bcCCb3
19 9 3bCb3cCb3
20 9 bCb3cCb3
21 9 bCcCCb3
22 9 bcbb33d
23 9 3333
26 6 3v333
27 6 3vCv3
28 5 3cvvn3
29 4 3cnvvb3
30 4 cCVVVv3
31 3 3cCCCCC3
32 3 3vVVVVV3
tam PD 18 24
@8_4
lun -N 9 10
visage 11,5,13,7 6,14,15,16
15 17 3
16 14 3frCb3
17 8 333P3bccCCCb33
18 9 3Y3c333bbcCCCb3
19 8 33P3
19 16 3cb3bcCC3
20 11 b
20 17 3C3cCCb3
21 18 3c3bb3
25 4 3v333
26 4 3vCCv
27 3 3cnnc3
28 3 3vvvnc3
29 2 3cVVCnc3
30 2 3CCCCcc3
31 2 3vVVVv33
tam PD 18 25
@8_6
visage 1,1,1,1
8 22 mmmm
9 19 mmmRRtm
10 17 mm
10 22 mmmm
15 25 33
16 19 3bccccC3
17 12 33bcfrccCCCCCC3
18 12 3bcCcbbbbbbbbb3
19 12 3bcCcb333333333
20 11 3bccCb3
21 10 d33bcb3
22 12 3Ggd
tam BOT3 0 24
tam SF2 12 29
@8_7
lun K 16 8
visage 16,2,18,4 14,11,21,14
15 12 3b33333
16 10 3bfrcb3
17 9 3bcCCcb33
18 8 3bcCcbcCCcb3
19 7 d3bcb3w33cCCC
20 8 3bb33www3bbb
21 16 3333
tam BOT1 0 23
tam SF2 10 27
%PD1
__vv3Cc3_
_3vVnCc33
3vVvnvcv3
_333vvCv3
___cVVCv3
__3CCCCV3
__3VVVVv3
@8_0
lun N 34 8
visage 35,3,36,4 32,12,40,15 35,16,37,16
gant 0,12,31,20 32,16,44,23
16 32 3c3
17 31 3cfr3ccc33
18 29 33bCCcb333
19 26 333bcCc3
20 26 3ddbbcb3
20 45 V
24 22 v
25 22 v
26 22 v
27 22 v
24 28 c
25 28 v
21 45 CV
22 45 Vn
23 44 zz3
24 38 cv333nnn3
25 38 v3vCVzzz3
26 38 ccvVnnn3
27 39 ccVzz3
28 39 cVnn3
29 40 Vzz3
@8_2
lun -N 9 10
visage 11,5,13,7 6,14,15,16
gant 0,13,27,24
15 17 3
16 14 3frCb3
17 8 333P3bccCCCb33
19 9 33
25 4 3v333
26 4 3vCCv
27 3 3cnnc3
28 3 3vvvnc3
29 2 3cVVCnc3
30 2 3CCCCcc3
31 2 3vVVVv33
tam PD1 18 26
@8_3
visage 38,1,40,3 42,12,43,13
gant 0,5,45,20
5 37 mmmGGmmm
6 37 RRRmmRtm
7 41 Gmmd
15 36 P3
16 32 3cC3Y3
15 24 .
18 36 3b
tam BOT1 23 22
23 36 3wvc3
24 36 3vcb33
25 36 3cccCCC
26 35 3cccCCCvv33
27 35 3cccbCcccccn
28 35 3nnvvvcccvv3
29 35 3nnvvvvvv33
@8_5
visage 1,1,1,1
tete 21,0,28,10
gant 0,8,41,21
7 24 mmmm
8 21 mmmRRtm
9 19 mm
9 24 mmmm
15 13 _
16 12 33bcCc3
17 13 33b
18 14 3bcCcb33
19 13 33bccb3
20 12 333bb3
tam BOT2 2 22
tam SF 14 27
@7_5
lun K 15 7
visage 15,1,17,3 13,10,19,13
14 11 3333333
15 9 3bfrb3
16 8 3bcCcb33
17 7 33cCcb33
18 8 3bcCCb
19 7 33bbbb3
20 8 333Gd
23 6 3v3
24 5 3vCv3d3gd3
25 3 3cCcvVv3wvc3
26 2 3CCCCc33vcb3
27 2 3VCvnvv3ccnn33
28 3 3VcvnvC3CCCvv33
29 4 3VVCCCC3Cccccc3
30 5 33VVCCC3vvvvvn
31 7 33VVV3333333
@7_6
lun N 12 7
visage 10,1,13,3 10,10,18,13
trainee 0,23,25,32 21,21,25,22
gant 0,13,8,21 14,13,18,15
14 8 33bb3333
15 8 cCrfP3
16 8 3bCcP3
17 8 3bCcY3
18 9 3bC3
19 9 33
21 16 cv3
22 14 vCCc3nn
23 14 bCvcCvv
24 9 3vc33
25 9 3vc
@7_9
lun N 13 8
visage 11,2,13,5 11,11,19,13 12,14,18,14
gant 0,13,8,21
14 9 3b3
15 8 cCrf33333
16 8 CcbCcP3
17 8 b3bCcY3
18 8 33bCcY3
19 8 33bccP3
20 9 33bGd
25 12 3v33wv3
25 22 ccc
26 12 3v3VCcnnccCCCv
27 11 3ccn3vcvvCCCCV3
28 10 3ccCC3CCvvvCCV3
29 10 3ccCC3CCvccVV3
30 10 3nnnn3VVVVVn3
@7_10
lun N 13 7
visage 13,1,15,4 11,10,18,13
14 7 33rf333333
15 5 33cCqqqbP3
16 6 bC3
16 13 Y3
24 6 3v333wvc3
25 5 3nvCv3vc3
26 4 3ccnn3ccnn33
27 4 cvvvv3cCCvvv33
28 3 3vvnVVC3CCccccc3
29 3 3vvcCCCC3nvvvvvn
30 3 333vVVVV33333333
@7_7
lun N 18 8
visage 14,4,16,5 24,2,24,3 16,12,25,13 17,14,24,14
gant 26,3,30,12 0,8,10,19
14 13 3
15 9 cCCCcbrf333333
16 10 333bccCCc3P33
17 13 3333bCc3Y3
18 16 3bCc3Y3
19 18 3bbGd
25 17 3vc33
26 16 33vvcb3
27 15 3cccnn3
28 14 3cccnCCCb
29 14 3nnvCCCvv33
30 15 333nCvvccc3
31 18 3nvvvvvn
@7_8
lun N 17 8
visage 13,4,15,5 23,1,23,3 15,12,24,13 16,14,23,14
gant 25,0,29,12 0,8,9,21
16 9 33CCCcrf3P33
17 9 cC3333bCc3Y3
18 14 3bCc3Y3
19 16 3bbGd
25 16 3vc33
26 16 3vvcb3
27 15 3ccvn3
28 14 3cccnCCb
29 13 3ccccCCCv33
30 13 3nnvvCCvvcc3
31 14 3333nvvvvvn
%PL
___3vc33_
___3nvc3_
__3vvnc3_
_3cVVvnc3
3cCCCCcc3
cCCCCcvv3
nVVVvv333
%PS
___3vCn3
__3cnvCv3
__3ccnC3_
_3cvvvn3_
3cVVvn3__
3vCCCC3__
3VvCCC3__
_3VVV3___
%PU
__333nv_________
__3vCvv3________
___3vvnc3_______
__3vvvvCc3______
_3cVVnnCc3______
_cCCCCvV33333n3_
3CCCvVn3.nvCCv3_
3VVVV3...33vv3n3
_________cCCccv3
_________nvvvnv3
_________cvvncC3
_________cVVVn3_
_________cCCCv3_
_________3VVv3__
%SA
v3vVnnn3
_CVvzzz3
cvVnnnn3
_cVzzz3z
cVnnn33_
3Vzz3___
@8_8
lun N 12 11
pastete 20,0,25,9
visage 10,5,13,8 10,16,18,18
1 19 3cv33
2 19 3ccv3
3 19 3ccv33
4 19 3cccv3
5 19 3nnnv33
6 20 3nnbv3
7 20 3cccv3
8 20 d3ccv3
9 20 333cv3
10 20 vc3cv3
11 20 nvc33
12 21 3n3
19 6 33bcCrf3YYP3
20 5 3bcCCcbc3PP3
21 4 3cCCcb33bb3
23 3 3cC3
28 17 v
29 12 3vCcvnc
30 12 3vCCcvc3
31 12 3vvCCvc33
32 12 3VvnC33
33 12 3VvnnC
34 13 3VCnc
35 13 3VCCc
36 14 3VCc
37 14 3vCc
38 15 33c
@8_9
lun N 13 17
visage 10,12,14,15 21,17,21,17 9,20,16,24 12,25,16,25
trainee 26,0,42,35 12,0,42,9
22 18 .
23 17 .
25 4 33bcbrf3
26 3 3bcCCcb3PY3
27 2 3cCCcb33c3Y3
28 1 3cCc3
28 9 33cP3
29 1 3cC3
36 9 33
tam PS 6 36
@8_12
lun N 18 15
visage 15,9,18,12 25,10,26,13 15,17,22,18 16,19,22,19 17,20,22,20 19,21,21,21
17 7 CcCcb333
18 7 cbbCCcb3
19 10 33Crf3
20 11 3bCCb3
21 10 33bcCcb33
22 11 3bcCc3P3
23 12 3bcC3Y3
24 13 3bc3Y3
25 13 3bG33
tam PS 5 33
33 13 3cnvgd3
34 13 3c3vvc3
35 13 ccc333
36 12 3CCnc3
37 11 3ccCCC3
38 11 3cccc3
39 11 3nccc3
40 12 3vvv3
@8_11
lun N 18 15
visage 15,9,18,12 25,10,26,13 15,17,22,18 16,19,22,19 17,20,22,20 19,21,21,21
trainee 12,33,30,46 0,41,12,46
17 7 CcCcb333
18 7 cbbCCcb3
19 10 33Crf3
20 11 3bCCb3
21 10 33bcCcb33
22 11 3bcCc3P3
23 12 3bcC3Y3
24 13 3bc3Y3
25 13 3bG33
tam PS 5 33
@8_10
lun N 18 15
visage 15,9,18,12 25,10,26,13 15,17,22,18 16,19,22,19 17,20,22,20 19,21,21,21
trainee 12,28,47,50 0,41,12,50
17 7 CcCcb333
18 7 cbbCCcb3
19 10 33Crf3
20 11 3bCCb3
21 10 33bcCcb33
22 11 3bcCc3P3
23 12 3bcC3Y3
24 13 3bc3Y3
25 13 3bG33
tam PS 5 33
@10_0
lun N 16 13
visage 14,8,17,10 15,16,18,16 13,17,18,17 15,18,19,18
18 10 33rf3
19 9 3bcCCcb
20 9 33bcCCcc
21 11 3bbbcbC3
22 11 GGG33Cb
tam PL 0 28
@10_1
lun N 14 6
visage 11,1,14,4 20,2,21,4 11,10,20,13 16,14,18,14
14 8 33bcrf33
15 9 bCCc3YP3b
16 12 3YP3bCccCC3
17 13 3Y3
18 13 3P3
25 3 3v333
26 2 3nvCv3
27 1 3ccnn3
28 1 cnvvv3
29 0 3vnVVCc3
30 0 3vcCCCC3
31 0 3nvVVVV3
24 15 33nv3
25 15 3vvc3
26 15 3cnvv3
27 14 3cnvVVc3
28 14 3cnCCCCc3
29 14 3vvcCCCCc
30 14 333vvVVVn
@10_5
lun N 13 10
visage 9,5,12,6 10,13,11,14 19,14,19,15 10,15,16,15 11,16,18,16 12,17,17,17
gant 18,17,27,26 0,9,9,17
18 11 3rf33333b3c
19 8 b3cCc3YP3bb33
20 8 b3bCc3P3bb3
21 11 3b3
24 15 nv
25 14 3vCcc3
26 12 33vVCCvn3
27 14 3cCvvCC3
28 15 3vvCCCc
29 16 3CCCCVv
30 14 33cCCCCVv
31 17 cCCvVv
32 18 3VVv
tam PL 8 30
@10_2
lun -N 7 11
visage 9,7,12,8 4,15,4,15 12,15,12,15 5,16,12,16 6,17,11,17 6,18,8,18
gant 17,0,23,46 1,19,8,26
10 15 3
11 14 3C
12 14 3C
13 14 3C
14 13 3cC
15 13 3cC
16 13 3cC
17 12 3bcCc
18 9 33frbcCc
19 5 33c3YP3cCcbb
20 8 3YP3bcCb3
21 8 3P3bcb33
22 10 333_33
27 4 333nv
28 4 3vCvv3
29 5 3vvnc3
30 4 3vvvvCc3
31 3 3cVVnnCc3
32 3 cCCCCvV33333n3
33 2 3CCCvVn3.nvCCv3
34 2 3VVVV3...33vv3
35 11 cCCccv
36 11 nvvvnv
37 11 cvvnc
38 11 cVVVn
39 11 cCCCv3
40 11 3VVv3
@10_3
lun -N 7 11
visage 9,7,12,8 4,15,4,15 12,15,12,15 5,16,11,16 6,17,11,17 6,18,8,18
gant 14,0,23,18 1,19,8,26
11 14 3cCC
12 14 3cCC
13 13 3cCcCc
14 13 bcCcC3
15 13 3cC3c3
16 12 3cCc_.
17 12 3bCc_.
18 9 33frc_.
19 5 33c3YP3cC3
20 8 3YP3bC3
21 8 3P3bcb3
22 10 333
tam PU 2 27
@10_4
lun -N 7 11
pastete 14,6,18,10
visage 9,7,12,8 4,15,4,15 12,15,12,15 5,16,12,16 6,17,11,17 6,18,8,18
gant 13,0,19,10 1,19,8,26
11 14 3Cc3
12 14 3Cc3
13 14 cCb3
14 13 3Cc3
15 13 3Cb3
16 13 3Cc3
17 12 3Cb3
18 9 33frb3
19 5 33c3YP3cC3
20 8 3YP3bC3
21 8 3P3bcb3
22 10 333
tam PU 2 27
@10_6
lun N 15 7
visage 13,2,17,5 24,6,25,7 12,11,19,14 14,15,17,15
gant 2,16,10,20 20,8,30,13
trainee 0,21,31,23
7 22 33
8 21 3
16 15 rf
17 12 3Ccb3YP33
18 13 3cb3YY3b3
19 12 3bcCb3YP33
20 11 cbCCb33P3
tam SA 32 20
23 39 3
tam PL 10 28
@10_7
lun N 12 7
visage 10,2,14,5 21,6,22,7 9,11,16,14 11,15,14,15
gant 0,16,8,23 17,8,27,13
7 19 33
8 18 3
16 12 rf
17 9 3Ccb3YP33
18 10 3cb3YY3b3
19 9 3bcCb3YP33
20 8 cbCCb33P3
tam SA 29 20
23 36 3
tam PL 7 28
%FL
___3vn__
___3vCv3
__33cvc3
_3nCCCc3
_3nvvCc_
3nnvvvc_
3vVVCn__
3vCCCc__
3vVCc___
_3vVn___
%SJ
___3vn_
__c3vCv
_3CcvV3
3VCCcc3
3VCvCC3
3Vvcvvn
_3Vcvvn
_3VvCCc
__3VCCc
__3VCCc
__3VCC3
___3VC3
@11_0
lun N 14 6
visage 9,2,13,5 18,1,18,2 15,9,22,10 14,11,22,12 14,13,20,13 15,14,19,14 15,15,18,15
gant 0,3,8,9
16 12 33cCcrf33
17 12 33bcCc3YP3
18 13 33bcCc3YY3
19 16 3bcC3P3
20 17 33b
22 25 3v3
23 23 33nvndv3
24 24 cvcnv3
25 24 Cvcn33
26 24 CCc3
27 24 nvc3
28 23 Vnvv3
29 23 VCCvc
30 23 3VCCc
31 23 3VCCc
32 24 3VCc
27 18 3vn
28 17 3v
29 16 3nv
30 16 3Cv
30 21 n
31 16 3Cvcvn
32 16 3cCCCc
33 16 3cCvvn
34 16 3vvvvc
35 16 3VCCCc
36 17 VCCCc
37 17 3vVVc
@11_2
lun N 16 13
visage 13,8,16,10 13,17,16,17 13,18,18,18
gant 10,25,19,31
18 10 bc3
19 9 3cCcrf33
20 8 33cCb3YP33
21 9 3cCb3Y3c3
22 9 3cCb33bC3
23 10 cCb33C3
tam FL 0 30
32 11 33nnv3
33 16 n
34 11 3Vnnnc
35 11 3VCCvc
36 12 3VCCn
37 12 3VCCc
38 13 3VCc
@11_1
lun N 16 34
tete 8,29,25,39
tel 24,37,45,39 22,40,45,61 26,0,45,36
zw 16,50,30,57
visage 13,29,16,31 13,38,16,38 13,39,18,39
gant 10,46,45,54 18,40,45,61
39 10 bc3
40 9 3cCcrf33
41 8 33cCb3YP33
42 9 3cCb3Y3c3
43 9 3cCb33b
44 10 cCb
tam FL 0 51
53 11 33nnv3
55 12 V
56 11 3VCCvc
57 12 3VCC
58 12 3VCCc
59 13 3VCc
@10_14
lun N 16 6
visage 16,1,19,4 14,10,22,12 15,13,22,13
13 8 33bc333
14 5 33bccCCbrf33333
15 5 3C3333bcCP33
16 4 3Cb3WC3C3Y3
17 4 3C3wWwcC33
18 4 3c3wwWCb33
19 5 33wwWCb3
20 6 33wWCc3
21 7 33wWC3
22 8 3333
22 1 3ccc33
23 0 3ncc3vvgg
24 0 3nvcnvnddd
25 0 3vvvnvvv3
26 0 3vCvv333
27 0 3VCCCc
28 0 3VCCCC3
29 0 3vVVVV3
23 14 3wvc3
24 14 3nvc3
25 13 3ccnncc3
26 12 3ccCCVVVvc
27 12 3ccCCCCCCCc
28 12 3nnnnvvvvvn
@10_15
lun N 12 6
visage 12,1,15,4 10,10,18,13
13 6 33333
14 5 3Cccbrf3333
15 4 3Cc3bcC333
16 3 3Cc33bc3Y33
17 2 3Cc333b3Y33
18 2 3CbcC333
19 1 3C3cC3Cc33
20 1 3Cbcc3CcCC3
21 2 33wwWWWWC3
22 3 33wwwWWW3
23 4 33wwww33
24 3 3v
25 2 3nvCv3
26 1 3ccnn33
27 0 3cnvvv3
28 0 3vnVVCc3
29 0 3vcCCCC3
30 0 33vVVVV3
24 11 3wvc3
25 11 3nvc33
26 11 3ccnnvv
27 10 3ccCCVVVvc
28 10 3ccCCCCCCCc
29 10 3nnnnvvvvvn
@5_0
visage 10,2,13,4 17,9,19,10 13,11,19,11 12,12,18,13 14,14,16,14
gant 0,0,10,9 18,0,21,8
5 12 mmmGGmm
6 10 mmRRRmmRt
7 12 mmmgdmm
14 10 3Cb3
15 9 3bCcrf3
16 9 33cCcP3
17 9 3bcC3YP3
18 8 33bcC3YP3
19 9 33bc3P33
20 11 33bGgd
tam SJ 6 27
28 13 3vc3
29 12 3nv3
30 12 3cc3
31 12 3cnn3
32 13 vCC3
33 13 vCCc3
34 13 vccc3
35 13 3vcc3
36 14 3vc3
@5_1
visage 8,2,11,4 16,9,18,10 12,11,18,11 11,12,17,12 11,13,16,13 13,14,15,14
gant 0,0,8,9 17,0,21,8
5 11 mmmGGmm
6 9 mmRRRmmRt
7 11 mmmgdmm
14 8 3Ccb3
15 8 3bCcrf3
16 8 33cCcYP3
17 8 33bcCYP3
18 8 33bc3YP3
19 8 33bc3P33
20 10 33bGgd
tam SJ 4 27
27 10 333v
28 11 33vvc3
29 10 33cnv3
30 10 3cccc3
31 10 3vccnn3
32 11 3vCCC3
33 12 3vccc3
34 12 3vccc3
35 13 3vcc3
36 14 3vc3
@7_11
lun N 17 11
visage 14,4,17,6 25,7,26,10 12,12,16,14 14,15,17,15 15,16,18,16
gant 0,12,9,20 22,10,33,21
15 12 b
16 9 ccbrf3
17 9 3bcC3Y33cc33
18 9 3bcC3Y3
19 9 3bc3P3
19 18 333
20 10 33
23 15 3vn333
24 15 3wvvc3
25 15 3nnv3
26 9 3v33v33cccnn
27 9 3vCCv3cCCCCCn
28 9 3cnnn3ccCCCVVvc
29 8 3cnvvvn3nnvvCCCCc
30 8 3vnVVCCc333nvvvvn
31 8 3vcCCCCC3
32 8 33nvVVVV3
@7_12
lun N 14 11
visage 11,3,14,6 22,8,24,10 10,12,11,12 10,13,12,13 10,14,13,14 12,15,14,15 12,16,15,16
gant 0,12,9,20 21,10,30,16
16 9 rf3
17 8 3bcC33cc
18 8 3bc3Y3
19 8 33bP3
17 20 3Vcccvn333
18 19 33cCCCc
19 20 3CCvvn
20 18 nvcCvnn3
21 17 nv3cvzzz3
22 17 v3ncvnnn3
23 15 33vcnvzzz3
24 8 3v3ccc3
24 16 33ccvnn3
25 7 3v3CvVVV3
25 17 3cvzz3
26 7 3vCVvnnn3
26 18 3vnn3
27 7 3nVvzzzz3
28 8 3vnnnn3
29 8 3zzz33
30 8 3nnnn3
@7_13
lun N 12 10
visage 9,2,14,5 21,8,21,8 9,11,11,12 9,13,12,13 11,14,16,14 12,15,15,15 12,16,16,16
gant 3,13,11,22 16,12,24,20
14 8 rf
15 7 b
21 19 ccc
22 14 n3
22 17 ccCCCc
23 12 3vwbnCCCVvn
24 4 3vCv3
24 11 3vcbnnCCVnn3
25 3 3vvc33
25 11 3vcCnnVvzz3
26 3 3cvvnCc33cccnVnnn3
27 3 cvvCCCCC3ccvVzzz3
28 2 3vvCvVVVVn3vnn333
29 2 3cvvVnnnn33zz3
30 2 3nn333333
@7_14
visage 13,13,13,14 13,15,14,15 13,16,14,16 13,17,15,17 13,18,15,18 14,19,16,19 15,20,17,20 18,13,21,15
gant 7,18,18,23
12 9 333
13 8 3ccrf
14 7 3bcC33
15 5 33bcb3C3
16 6 33b3Cc3
17 7 3b3Cb3
15 16 mm
16 17 mm
17 18 mRRm
18 19 mRRmm
19 20 mmRt
20 21 mm
tam SJ 0 23
24 10 3vc3
25 9 3nv3
26 7 3cccc3
27 6 3vcccc3
28 7 3vcnnn3
29 8 3vnnn3
30 9 nvcc3
31 9 3vccc3
32 10 3vcc3
33 11 3vc3
@7_15
visage 11,12,11,13 11,14,12,14 11,15,12,15 11,16,13,16 11,17,13,17 12,18,14,18 13,19,15,19 16,12,19,14
gant 5,17,18,21
12 7 33rf
13 6 3bc33
14 3 333bc3C3
15 4 3bc3Cc3
16 5 3b3Cb3
14 14 mm
15 15 mm
16 16 mRRm
17 17 mRRmm
18 18 mmRt
19 19 mm
tam SJ 0 22
23 7 3vvc3
24 6 3nnv3
25 6 3ccc3
26 6 3ccc3
27 7 cnnn3
28 7 vnnn3
29 7 vccc3
30 7 3vccc3
31 8 3vcc3
32 9 3vc3
@7_16
lun -N 13 9
visage 16,2,18,4 11,12,19,15
gant 0,14,8,22 21,15,32,22
16 9 3333ooo3fr3
17 10 CCCcb3Y3bcCb
18 9 CCCcb3YP3bcC
19 8 bb3
19 14 3P3b3
20 14 dG333
28 11 3v333
28 19 nvvc3
29 10 3vCCv3
29 20 3nv3
30 9 3cnnn3
30 17 3cccnnn
31 8 3cnvvv3
31 17 cCCCCVVvc
32 8 3vnVVCc33ccCCCCCCCc
33 8 3vcCCCC33nnnnvvvvvn
34 8 33vVVVV3
@8_13
lun N 17 9
visage 15,3,16,5
gant 0,12,8,20 23,13,32,20
13 13 3rfcCcccccb
14 10 3cC333bCCCC33
15 10 CCCb3bCCcb3
16 9 CCcb33bCcY3
17 8 Ccb3.3bCcP3
18 14 3bbP3
27 10 3vCCv3
28 9 3cnnn3
28 17 3cccnnn
29 8 3cnvvv3
29 17 cCCCCVVvc
30 8 3vnVVCc33ccCCCCCCCc
31 8 3vcCCCC33nnnnvvvvvn
32 8 33vVVVV3
%PG
_3vv3________________
3vvCCc33cvccnnv33____
3Vnncvv3nvvvvcccc3___
_3Vvncvn3333nvvvvn___
__3VvCCCc____________
___3VCCCc____________
____3VCCCc___________
_____3VVC3___________
@7_17
lun -N 7 9
visage 10,2,12,4 5,12,13,16
gant 10,23,19,29 19,19,29,27
17 8 3333fr33
18 9 3cCcb33
19 8 3cCc3bc33
20 8 3cCb3bc3
21 9 3Cc33
tam PG 8 30
29 18 ccb
30 16 c3ccccb
@7_18
lun -N 7 9
visage 10,2,12,4 5,12,13,16
gant 10,23,19,29 19,19,29,27
17 8 3333fr33
18 9 3cCcbcCcb33
19 8 3cCc3bcCCcb3
20 8 3cCb3bc3_3Cc3
21 9 3Cc33
tam PG 8 30
29 18 ccb
30 16 c3ccccb
@8_14
visage 4,6,5,7 14,7,17,8 14,9,16,9 13,10,16,10 11,11,16,11 11,12,13,12 12,13,13,13
gant 17,13,24,20
5 11 mm
6 10 mtRm
7 9 mRRm
8 8 mRm
9 7 mm
10 7 m
11 17 3
12 14 frcCCb
13 14 3cCCc
14 14 3Cc3
4 31 n
5 30 cv
6 30 cv
7 29 ccv
8 28 3ccv
9 28 nncv
10 26 vcnnnv
11 26 vvcnnv
12 26 vnccc
13 29 c3cCV
14 28 vcvCCV
15 28 nvvCCV
16 27 nvcvCCV
17 28 ncnncv
18 30 cnn
@8_15
lun N 20 6
visage 19,3,20,4 26,9,28,10 21,11,28,13 22,14,23,14
trainee 0,20,10,35 11,29,12,35 13,33,17,35
gant 22,20,36,30
15 21 3rfb3
16 21 3bbCc3
17 20 3bcb3Cc3
18 20 3bCbP3Cc3
19 20 3bbbP33c
11 30 G
12 30 G
12 33 G
13 36 g
14 36 g
25 15 nvv
26 12 VCCcvnvnn
27 12 VnCCcv3ncc3
28 12 VvnvC3ccn
29 12 nVnvvnnnn
30 13 VCCvnvnnb
31 13 nVCCcvccc
32 14 VCCc3vcc
33 20 vcc
@8_16
lun N 31 10
visage 33,6,34,7 27,13,33,15
gant 32,17,42,25 37,11,42,15
16 22 3bcCcrf33C33
17 23 3bcCCCcb33
18 21 3PY3333cCCc
10 9 nvz
11 9 vcnz
12 5 n3nbzbc3n
13 3 nn3vbcbz3nv33
14 2 nn3Vbcccnv
15 2 n3Vnncb3Vn
16 3 VCbnnnvn
17 1 nvcCCcz3vn
18 1 vcCCcb__n
19 0 3ccc3
20 0 333
@8_17
lun -N 8 10
visage 13,2,14,4 8,12,15,16
gant 0,12,7,23 21,15,29,24
17 11 33fr333
18 11 b3YP3cC
19 7 CCb333YP3bCc
20 11 33YP3_3c
21 14 3
21 0 .
22 0 ..
23 1 ...
27 14 vcc3n
28 14 vcccv
29 14 vcccnv
30 14 vnnc3nv
31 15 vnnb
32 15 vcnb
33 15 vcc
34 15 vccc
35 16 vcc
@8_18
visage 24,14,26,16 18,13,19,15 18,16,20,18 19,18,21,19 20,20,22,20 21,21,23,22
gant 13,22,34,29 9,24,34,29
14 13 3bcrf
15 11 33bcCc3
16 11 3bcCb3Cc
17 12 3bc3Cc
18 13 3b3Cc3
19 15 Cc3
20 15 Ccb3
15 22 mm
16 23 mm
17 24 mRRm
18 25 mRRmm
19 26 mmRt
20 27 mm
tam FC 0 16
18 8 nv
20 8 nv
21 8 nv
22 8 nvn
@8_20
visage 24,14,26,16 18,13,20,18 19,19,21,19 20,20,22,20 21,21,23,21 22,22,24,22
gant 9,21,17,29 9,23,34,29 21,23,34,29
14 13 3bcrf
15 11 33bcCc3
16 11 3bcCCcb
17 12 3bcCCb
18 13 3bcCC
19 15 Cc3
15 22 mm
16 23 mm
17 24 mRRm
18 25 mRRmm
19 26 mmRt
20 27 mm
tam FC 0 16
18 8 nv
20 8 nv
21 8 nv
22 8 nvn
@8_22
visage 24,14,26,16 18,13,20,18 19,18,21,19 20,20,22,20 21,21,23,21 22,22,24,22
gant 9,22,18,29 9,24,34,29 21,23,34,29
14 13 3bcrf
15 11 33bcCc3
16 11 3bcCCcb
17 12 3bc3Cc
18 13 33
15 22 mm
16 23 mm
17 24 mRRm
18 25 mRRmm
19 26 mmRt
20 27 mm
tam FC 0 16
18 8 nv
20 8 nv
21 8 nv
22 8 nvn
@8_19
lun N 13 9
visage 12,5,13,6 20,6,20,7 10,12,16,15
gant 0,13,8,21 21,10,30,19
16 9 C33rfoo3
17 10 c3bC3Y33
18 11 3bcP3
19 11 33b33
@8_21
lun N 12 6
visage 11,3,12,4 18,9,20,10 13,11,20,13 14,14,15,14
gant 17,14,24,21
15 13 3rfb3
16 13 3CcCb3
17 13 3CCb
18 13 33CC
19 13 3333
18 25 vn
19 25 v
20 23 nv
21 24 n
%FC
_____Vvn3
___VVnC33
_vVCv3___
_cc33Vvn_
___VVnC__
_vVCvnc__
_ccccvc__
@5_2
lun N 20 8
visage 19,5,20,6 27,6,27,7 17,13,20,13 17,14,21,14 18,15,25,15 20,16,23,16
gant 0,10,9,20 27,5,34,15
15 15 cbb
16 15 3bcrf
17 15 3bC3Y3
18 15 3bC3Y3
19 15 3bc3P3
20 15 3bb3
25 16 n
26 13 vcnv
27 13 vcn3nv
28 14 vn3nvvc3
29 14 vnn3cc3
30 14 vc3vCc3
31 14 v3CCCvnb
32 14 v3Vvnvvn
33 15 v3VvnC3
34 17 nVnCC3
35 18 VCCCc
36 19 VCCC
37 20 VVC
@5_3
lun N 20 9
visage 19,6,20,7 27,6,27,8 17,14,20,14 17,15,21,15 18,16,25,16 20,17,23,17
gant 0,9,9,20 27,3,34,14
16 14 3ccb3
17 15 3bcrf
18 15 3bC3Y3
19 15 3bC3Y3
20 15 3bc3P
21 15 3bb3
26 13 vcc
27 13 vcc
28 13 vc3nv
29 13 nv3nvvc
30 14 vn3cc
31 14 v3vCc
32 15 CCCvnb
33 15 Vvnvvn
34 16 VvnC
35 16 nVnCC
36 17 VCCCc
37 18 VCCC
38 19 VVC
@5_4
lun N 20 7
visage 21,3,22,4 16,10,20,12 17,13,23,13 18,14,23,14 19,15,22,15
gant 0,10,7,16 19,17,25,24
14 15 bb
15 14 bbrf3
16 12 3bcC3Y3cCc33
17 13 3bc3P3
18 14 333
21 7 cc
22 6 nv
23 3 vCcvn
23 11 vn
24 3 VCCcvn
24 10 nv
25 2 nVnCCvn
25 10 n
26 2 VvnCc
27 1 nVnvv
28 1 VCnvn
29 1 VCCb
30 1 VCc
31 1 vc
@5_5
lun N 21 8
visage 22,4,23,5 18,11,19,11 17,12,21,12 17,13,22,13 18,14,24,14 19,15,24,15 21,16,23,16
gant 0,10,7,16 17,18,25,24
15 16 b3
16 15 brf3Y
17 13 3bcC3Y
18 14 3bcP
19 14 3bb
23 6 nv
23 13 nv
24 3 vCcvn
24 11 c
24 13 vn
25 3 VCCcvn
25 10 ccnv
26 2 nVnCCvn
26 10 c
26 12 n
27 2 VvnCc
27 8 v
28 1 nVnvv
28 7 c
29 1 VCnvn
30 1 VCCb
31 1 VCc
32 1 vc
@5_12
lun N 14 6
visage 11,2,12,3 21,3,22,4 11,10,20,13 15,14,17,14
gant 0,16,10,25 20,10,29,20
15 13 rfYP3bbbC
16 7 3cCCc3bcYP3cCc
17 9 C3_3bc3Y33b3
18 12 3bcbP3
25 10 nn
25 19 nvvn
26 11 v
26 20 vnn
27 8 3cnvvn3
27 18 3cccnnn3
28 7 3cccnn33
28 17 3ccCCVVvc33
29 7 3cnvvv3
29 17 3ccCCCCCCCc3
30 7 3vnVVCc3
30 17 3nnnvvvvvvvn
31 7 33cCCCCc3
32 8 3vVVVVv3
@5_13
lun N 16 6
visage 13,2,14,3 23,2,24,3 13,10,21,12 14,13,21,13 17,14,21,14
gant 7,14,14,22 23,8,33,16
15 14 c3rfYP3c3
16 15 3bcYP33
17 15 3bc3Yb3
18 16 3bcPb3
25 16 v
26 13 3cnvvn3
27 12 3cccnn33
28 12 3cnvvv3
29 12 3vnVVCc3
30 12 33cCCCCc3
31 13 3vVVVVv3
22 27 nv
23 25 nvvn3nnCVVv
24 25 nvn3cnnCCCvn
25 26 cccnnCCnvn
26 26 cCCnvvvv
27 26 ccvvnn
28 26 nvv
@5_14
lun N 14 6
visage 11,2,12,3 21,2,22,3 11,10,19,12 12,13,19,13 14,14,18,14
gant 6,17,15,24 21,11,31,18
15 13 crfYP3c3
16 14 bcYP33
17 14 3bcYb3
18 15 bbPb3
24 22 nvn
25 14 v
25 22 vnn
26 11 3cnvvn3
26 21 3cccnnnb33
27 10 3cccnn33
27 20 3ccCCVVvvccn
28 10 3cnvvv3
28 20 3ccCCCCCCvv3
29 10 3vnVVCc3
29 20 3nnvvvvvvn3
30 10 33cCCCCc3
31 11 3vVVVVv3
@4_0
lun N 27 12
visage 28,8,30,9 23,14,30,16 24,17,28,17 24,18,29,18 28,19,30,19
gant 7,11,15,18
17 16 3bc3cCrf
18 16 3bcCCcb3
19 17 3bcCc3P3
20 17 3bcC3P3
21 18 3bb33
15 5 v
16 4 vc
17 3 nvnc
18 3 vnnnc
19 2 vcnnn
20 2 vccc
20 9 nv
21 1 vccc
22 1 vc
23 32 cCv
24 31 cCCV
25 30 CCCV
26 26 v
26 29 nvnCV
27 25 vvncvncV
28 24 nvvnCCncv
29 25 nvcCCCV
30 26 CCCCV
31 26 cCCV
32 27 vV
@4_3
lun N 27 12
visage 28,8,30,9 23,14,30,16 24,17,28,17 24,18,29,18 28,19,30,19
gant 7,11,15,18
17 16 3bc3cCrf
18 16 3bcCCcb3
19 17 3bcCc3P3
20 17 3bcC3P3
21 18 3bb33
16 5 V
17 4 VCC
18 3 VvnCC
19 3 VvnCCc
20 2 VCnnnc
20 9 vn
21 2 VCCC
21 9 nv
22 1 VCCc
23 1 vCc
22 33 cv
23 31 cccv
24 30 cccv
25 26 v
25 29 nnncv
26 24 nvvncnnnv
27 24 nvvcccnvn
28 25 ncccccv
29 26 ccccv
30 27 ccv
31 27 vv
@4_1
lun N 25 11
visage 26,7,28,8 21,13,24,15 22,16,26,16 22,17,27,17 26,18,28,18
gant 3,9,12,17
16 14 3bcc3Crf
17 14 3bcCCcb3
18 15 3bcCc3P3
19 15 3bcC3P3
20 16 3bb33
16 10 nv
17 9 ccc
18 4 vvvccccc
19 2 vvcnnccccn
20 1 vccccnnccnvvn
21 10 nvvn
22 10 nvn
23 11 v
26 15 vn
27 14 cvvn
28 13 CCCvvn
29 12 cCCCCCc
30 12 VCCCnnnCCVc
31 13 VVVccnCCCCc
32 16 VVVVVVvn
@4_4
lun N 25 11
visage 26,7,28,8 21,13,24,15 22,16,26,16 22,17,27,17 26,18,28,18
gant 3,9,12,16
16 14 3bcc3Crf
17 14 3bcCCcb3
18 15 3bcCc3P3
19 15 3bcC3P3
20 16 bb33
17 9 vvn
18 6 VVVCCC
19 4 VVvnCCCC
20 2 VVCnnnCCCn
21 1 vCCCCnnnCnvvn
22 10 nvvn
23 10 nvn
24 11 v
26 17 vn
27 14 cccvvn
28 13 cccccc
29 13 vccccnnc
30 14 vvvcnnCVvc
31 17 vvvvvvv
@4_2
lun N 23 11
visage 25,7,26,8 19,13,22,15 20,16,24,16 20,17,25,17 24,18,26,18
gant 1,11,10,19
16 18 rf
17 12 3bcCCcb3
18 13 3bcCc3P3
19 13 3bcC3P3
20 14 bb33
23 3 vc
23 16 v
24 3 VCCnvvn
24 15 nvn
25 2 VCCCvvn
25 14 cnvv
26 2 VnCCnvv
26 12 ccccnvv
27 2 VvnC3nv
27 12 vcccn
28 2 Vvnc
28 12 vcnnn
29 1 VCnvc
29 13 vnncc
30 1 VCCCc
30 14 vcccc
31 1 VCCCCc
31 15 vvccc
32 1 VCCCCCc
32 17 vvv
33 2 VVVVvn
@4_5
lun N 23 11
visage 25,7,26,8 19,13,22,15 20,16,24,16 20,17,25,17 24,18,26,18
gant 1,11,10,19
16 18 rf
17 12 3bcCCcb3
18 13 3bcCc3P3
19 13 3bcC3P3
20 14 bb33
22 3 vc
23 3 vcc
23 7 nvv
23 14 nv
24 2 vcccnvv
24 11 cCcvvn
25 2 vcccnvv
25 10 vCCCvvn
26 2 vccc
26 7 nv
26 10 VCCCCvvn
27 2 vnc
27 11 VCnnn
28 1 vnnn
28 11 Vnvnnc
29 1 vccc
29 12 VvnCCc
30 1 vcccc
30 13 VCCCCc
31 1 vccccc
31 14 VVCCCc
32 2 vvvvv
32 16 VVvn
"""


def contact(chemin, D, ids, e=4, larg=1900):
    can = np.full((6000, larg, 3), (108, 122, 140), np.uint8); x = y = 10; rh = 0
    from PIL import ImageDraw
    noms = []
    for i in ids:
        s = D[i].repeat(e, 0).repeat(e, 1); h, w = s.shape[:2]
        if x + max(w, 40) + 10 > larg: x = 10; y += rh + 24; rh = 0
        z = can[y:y + h, x:x + w]; m = s[..., 3] > 0; z[m] = s[m][:, :3]
        noms.append((x, y + h + 2, 'r' + i)); x += max(w, 40) + 14; rh = max(rh, h)
    im = Image.fromarray(can[:y + rh + 24]); d = ImageDraw.Draw(im)
    for a, b, t in noms: d.text((a, b), t, fill=(255, 255, 255))
    im.save(chemin, quality=95)


def main():
    ajoute(SPECS, TAMPON)
    TR = train()
    a0, d0 = planche('tango0')
    D = {i: img(redessine(i, SP[i], TR)[1]) for i in SP}
    D.update({i: boule(i) for i in BOULES}); D.update({i: copie(i) for i in COPIES})
    feuille = np.zeros_like(a0); boites = []
    for b in d0['boxes']:
        i = b['id'][1:]
        if i not in D: continue
        s = D[i]; assert s.shape[:2] == (b['h'], b['w']), i
        z = feuille[b['y']:b['y'] + b['h'], b['x']:b['x'] + b['w']]
        m = s[..., 3] > 0; z[m] = s[m]
        boites.append(dict(b, area=int(m.sum())))
    sortie = os.path.join(SPR, 'tangoc'); os.makedirs(sortie, exist_ok=True)
    Image.fromarray(feuille).save(os.path.join(sortie, 'sheet_rgba.png'))
    json.dump({'sheet': 'assets/sprites/tangoc/sheet_rgba.png', 'size': d0['size'], 'rows': d0['rows'], 'boxes': boites},
              open(os.path.join(sortie, 'boxes.json'), 'w'), ensure_ascii=False, indent=1)
    if len(sys.argv) > 1: contact(sys.argv[1], D, [b['id'][1:] for b in boites])
    print(len(boites), 'poses')


if __name__ == '__main__':
    main()
