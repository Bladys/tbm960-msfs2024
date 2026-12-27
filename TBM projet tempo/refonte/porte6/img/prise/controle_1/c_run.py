import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/prise/controle_1")
import pickle,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; D=T+"refonte/porte6/img/prise/controle_1/"
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,T+"refonte/porte6/src"); import peau as K, gl
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a,b=pickle.load(open(D+"dump.pkl","rb"))
def H(V): return np.stack([V[:,0],V[:,2],-V[:,1]],1)/.0254
g=a["PP_GARNITURE_HAUT"]; P=H(g["V"]); F=g["F"]
# zone du bossage : faces dont le centre est a l'abscisse 325..505 et pres de la courbe de la glace
C=np.array([P[f].mean(0) for f in F]); q,_=K.vers_carte(C); l,d=K.C("vitre_porte").proche(q)
sel=np.where((l>325)&(l<505)&(d<25))[0]; used=sorted({v for i in sel for v in F[i]}); idx={v:k for k,v in enumerate(used)}
BP=P[used]*25.4; BF=[[idx[v] for v in F[i]] for i in sel]
print("bossage : faces",len(BF),"sommets",len(BP))
fixes={}
FIX=("PP_CADRE","PP_CADRE_JOINT","PP_CADRE_VIS","PP_CORDON","PP_CORDON_BAS","PP_FERRURES_CADRE","PP_GACHES","PP_HABILLAGE_CLAIR","PP_HABILLAGE_GRIS","PP_SEUIL","PP_BAGUE_PICOTS","PP_CAISSON","PP_JOINT_TUBE")
for n,o in b.items():
    if n in FIX: fixes[n]=(H(o["V"])*25.4,o["F"])
for n,o in a.items():
    if o["groupe"]=="FUSELAGE": fixes[n]=(H(o["V"])*25.4,o["F"])
# piece du modele monte (cockpit) autour : hors garniture de porte
import glob
for p in ("COCKPIT","CABINE","FUSELAGE"):
    for nom,m,W,t in gl.load(gl.M+"TBM960_%s_LOD0.gltf"%p):
        h=W/.0254*25.4; u=h[np.unique(t)]; lo,hi=BP.min(0)-250,BP.max(0)+250
        s=((h[t]>lo)&(h[t]<hi)).all(2).any(1)
        if s.sum(): 
            k="%s:%s:%s"%(p,nom,m); V0,F0=fixes.get(k,(np.zeros((0,3)),[])); fixes[k]=(np.r_[V0,h],F0+[[int(i)+len(V0) for i in tt] for tt in t[s]])
def bvh(V,F): return BVHTree.FromPolygons([Vector(v) for v in V],F,epsilon=0.0)
FB={n:bvh(*v) for n,v in fixes.items()}
def ouvre(V,t): return K.ouvre(V/25.4,t)*25.4
res={}
for t in [0,.002,.005,.01,.02,.035,.05,.075,.1,.15,.2,.3,.4,.55,.7,.85,1.0]:
    V=ouvre(BP,t); bm=bvh(V,BF); lo,hi=V.min(0)-60,V.max(0)+60
    for n,bt in FB.items():
        ov=len(bm.overlap(bt))
        dm=1e9
        for v in V[::2]:
            r=bt.find_nearest(Vector(v),60)
            if r[0] is not None: dm=min(dm,r[3])
        if ov or dm<12:
            res.setdefault(n,[]).append((t,ov,round(dm,1)))
for n,v in sorted(res.items()):
    print(n," | ".join("t=%g ov=%d d=%.1f"%x for x in v[:9]), "... (%d pos)"%len(v) if len(v)>9 else "")
try:
    for t in (0,):
        print("K.degagement bossage mm",K.degagement(BP/25.4,"PORTE_PILOTE"))
except Exception as e: print("degagement",e)
# statique porte fermee : glace, joint de glace, mecanisme mobile
h,tri=pickle.load(open(D+"glace.pkl","rb")); gb=bvh(h*25.4,tri.tolist()); bm=bvh(BP,BF)
print("chevauchement bossage/glace :",len(bm.overlap(gb)),"dist mini %.1f"%min(gb.find_nearest(Vector(v))[3] for v in BP))
whole=bvh(P*25.4,F)
for src,dct in (("porte",a),("meca",b)):
    for n,o in dct.items():
        if n=="PP_GARNITURE_HAUT" or o["groupe"]=="FUSELAGE" or n in FIX: continue
        V=H(o["V"])*25.4; bt=bvh(V,o["F"]); ov=len(bm.overlap(bt))
        dm=1e9
        for v in BP:
            r=bt.find_nearest(Vector(v),60)
            if r[0] is not None: dm=min(dm,r[3])
        if ov or dm<60: print("  mobile",n,"chevauche",ov,"faces ; dist mini %.1f mm"%dm)
