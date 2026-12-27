# points du dessous du capot lus sur une photo : rayon du pixel coupe par la peau du modele
import sys,json,numpy as np
sys.dont_write_bytecode=True; sys.path.insert(0,"H:/TBM 980/TBM 960/source")
from unittest.mock import MagicMock
for _m in ("bpy","bmesh","mathutils","mathutils.geometry","mathutils.bvhtree","mathutils.kdtree"): sys.modules[_m]=MagicMock()
import pieces_capot as C, cotes_moteur as K
CAM=json.load(open("cameras.json")); VU=json.load(open("vues.json")); A=-3.85; memo={}
def y_bas(x,a):
    s=round((A-a)*4)/4; s=min(max(s,24),73.5)
    if s not in memo:
        Q=np.array(C.section(s,240)); m=Q[:,1]<-6; Q=Q[m]; Q=Q[np.argsort(Q[:,0])]; memo[s]=Q
    Q=memo[s]; return float(np.interp(x,Q[:,0],Q[:,1]))
def rayon(k,m):
    c=CAM[k]; R=np.array(c["R"]); t=np.array(c["t"]); o=-R.T@t; d=R.T@np.r_[(np.asarray(m,float)-c["c"])/c["f"],1.0]; return o,d/np.linalg.norm(d)
def peau(k,m):
    o,d=rayon(k,m); f=lambda t:(o+t*d)[1]-y_bas((o+t*d)[0],(o+t*d)[2]); T=np.linspace(1,200,800); v=[f(t) for t in T]
    for i in range(len(T)-1):
        if v[i]<0<=v[i+1]:
            a,b=T[i],T[i+1]
            for _ in range(40):
                c=(a+b)/2
                if f(c)<0: a=c
                else: b=c
            return o+a*d
    return None
def plan(k,m,axe,val): o,d=rayon(k,m); return o+(val-o[axe])/d[axe]*d
def px(v,X,Y): q=VU[v]; e=q["w"]/1172; return q["photo"],(q["x0"]+X*e,q["y0"]+Y*e)
if __name__=="__main__":
    v="3l95vt"
    for n,X,Y in [("coin avant droit",65,262),("coin avant gauche",937,235),("bord avant milieu",500,268),("plaque g",415,272),("plaque d",578,265),("joint capot gauche img",0,55),("joint capot milieu",500,38),("joint capot dr",880,8),("vis 17,32",17,32),("vis 27,72",27,72),("vis 895,22",895,22),
                  ("ouie1 g int haut",1008,350),("ouie1 g int bas",1008,418),("ouie1 g ext haut",1172,330),("ouie1 g ext bas",1172,395),("ouie2 g int haut",985,440),("ouie2 g int bas",985,508),("ouie2 ext haut",1172,412),("ouie2 ext bas",1172,480),("ouie3 g int haut",960,512),("ouie3 g int bas",960,580),("ouie3 ext haut",1172,498),("ouie3 ext bas",1172,562),
                  ("ovale g int",965,625),("ovale g haut",1172,575),("ovale g bas",1100,625),("ouie1 d int haut",60,383),("ouie1 d int bas",60,445),("ouie2 d int haut",100,457),("ouie2 d int bas",100,525),("ouie3 d int haut",112,520),("ouie3 d int bas",112,593),("ovale d int",135,640),("ovale d haut",0,603),("ovale d bas",0,650)]:
        r=peau("aopaA",px(v,X,Y)[1]); print("%-24s"%n,None if r is None else np.round(r,2))
