import sys,numpy as np,math,json
Z='H:/TBM 980/TBM 960/TBM projet tempo/refonte/barre_capot/'
sys.path.insert(0,Z+'outils'); sys.path.insert(0,Z+'travail/neuf'); 
import sans_blender
import importlib
src=[p for p in sys.path if p.endswith('src')]
sys.path.insert(0,Z+'travail/neuf'); sys.modules.pop('pieces_capot'); import pieces_capot as P
print(P.__file__)
from geo import *
import projette as PR
tri=lambda p: sum(len(f)-2 for f in p.f)
def leve(X,k,a):
    a=math.radians(a); X=X-k['point']; u=np.array(k['axe']); return X*math.cos(a)+np.cross(u,X)*math.sin(a)+np.outer(X@u,u)*(1-math.cos(a))+k['point']
L=P.loquets(); print('VIS loquets',{n:tri(p) for n,p in L.items()})
from PIL import Image,ImageDraw
im=Image.open('H:/TBM 980/TBM 960/TBM projet tempo/refonte/outils/video_moteur/v934.png').convert('RGB').crop((330,190,520,440)); im=im.resize((im.width*5,im.height*5)); D=ImageDraw.Draw(im)
vue=Image.new('RGB',(1500,900),(150,185,225))
for c in (1,-1):
    pal,A=P.palettes(c); json.dumps(A)
    for n,p in pal:
        k=A[n]; V=np.asarray(p.v); print(c,n,tri(p),'triangles',len(V),'sommets', 'x',V[:,0].min().round(2),V[:,0].max().round(2), 'det axe', np.dot(k['axe'],k['vers']).round(6), sorted(set(p.m)))
        W=leve(V,k,k['angle']); q=P.normale(k['point'][2]*-1-3.85,30,c)
        print('   depasse de la peau couche:', 'bout libre leve a x=',W[:,0].max().round(2) if c>0 else W[:,0].min().round(2))
        X=P.tourne_porte(W,c,P.OUVERTURE_PORTE); Q=np.c_[X[:,0],X[:,1],P.A_S-X[:,2]]
        if c==1 and n=='PALETTE':
            px,z=PR.projette('934',Q); px=(px-[53.9+1.15*3,-29.4]-[330,190])*5
            for f in p.f: D.polygon([tuple(px[i]) for i in f],outline=(255,60,0))
            # vue ombree simple, comme 930_7
            E=np.array([1.0,.15,.55]); E/=np.linalg.norm(E); rt=np.cross([0,1,0],E); rt/=np.linalg.norm(rt); up=np.cross(E,rt); dv=ImageDraw.Draw(vue); 
            for (dx,E) in ((380,np.array([1.0,.15,.55])),(1050,np.array([.55,.15,1.0]))):
                E=E/np.linalg.norm(E); rt=np.cross([0,1,0],E); rt/=np.linalg.norm(rt); up=np.cross(E,rt); O=X.mean(0); s=np.c_[(X-O)@rt,(X-O)@up,(X-O)@E]
                fs=sorted(range(len(p.f)),key=lambda i:s[list(p.f[i]),2].mean())
                for i in fs:
                    f=list(p.f[i]); a,b,d=X[f[0]],X[f[1]],X[f[2]]; nn=np.cross(b-a,d-a); nn/=np.linalg.norm(nn)+1e-9
                    if nn@E<0: continue
                    g=.35+.65*max(0,nn@np.array([.5,.7,.5])); col={'rouge_vif':(220,40,40),'interieur_noir':(20,20,20),'acier_usine':(150,150,155)}.get(p.m[i],(215,215,215)); dv.polygon([(dx+s[j,0]*170,450-s[j,1]*170) for j in f],fill=tuple(int(v*g) for v in col))
im.save(Z+'images/ref/palette_calee.png'); vue.save(Z+'images/ref/palette_forme.png')
print('plaques', tri(P.loquet(1,35.9,P.yd(35.9)+2.1,1)[1]), 'fond', tri(P.loquet(1,35.9,P.yd(35.9)+2.1,1)[0])-tri(P.ferrure_loquet(1,35.9,P.yd(35.9)+2.1,1)))
