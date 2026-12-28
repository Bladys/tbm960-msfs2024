# porte_np.py : toutes les pieces calculees de la porte, sans Blender -> neuf.npz (meme forme que module.npz) ; les pieces du module non recalculees gardent leur version
import sys,time; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]; import numpy as np, pieces6_porte as M; t0=time.time()
D="refonte/retours_copie8/porte/"; Q=sys.argv[1:] or None; import os; d=np.load(D+("neuf.npz" if Q and os.path.exists(D+"neuf.npz") else "module_mp.npz")); no=list(d["noms"].astype(str)); mt=list(d["mats"].astype(str)); P,N,T,O=[],[],[],[]; L=M.mailles(Q); faits=[]
# levier, bouton, bouche, platine : pieces en `formes` (polygones a n cotes), sans Blender si l'import passe
FP={}
import types      # bpy_faux : ces pieces n'ont pas besoin de Blender
class _F(types.ModuleType):
    def __getattr__(s,k):
        if k.startswith("__"): raise AttributeError(k)
        return type(k,(),{})
for x in ("bpy","bmesh","mathutils","mathutils.bvhtree","mathutils.geometry"): y=_F(x); y.__path__=[]; sys.modules.setdefault(x,y)
if Q is None or any(x in Q for x in ("PP_TIRETTE","PP_BOUCHE_AIR","PP_LEVIER_INT","PP_BOUTON","PP_BAGUE_BOUTON")):
    try:
        import geo, math
        def rot(axe,deg):
            c,z=math.cos(math.radians(deg)),math.sin(math.radians(deg)); i,j={"X":(1,2),"Y":(2,0),"Z":(0,1)}[axe]; m=np.eye(4); m[i,i]=m[j,j]=c; m[i,j]=-z; m[j,i]=z; return m
        def tra(*v): m=np.eye(4); m[:3,3]=v if len(v)==3 else v[0]; return m
        geo.rot=rot; geo.tra=tra
        def tess(B):
            pts=[(p[0],p[1]) for b in B for p in b]; o=0; R=[]
            for b in B: R.append(list(range(o,o+len(b)))); o+=len(b)
            ar=lambda r:sum(pts[r[i-1]][0]*pts[r[i]][1]-pts[r[i]][0]*pts[r[i-1]][1] for i in range(len(r)))/2
            R.sort(key=lambda r:-abs(ar(r))); e=R[0] if ar(R[0])>0 else R[0][::-1]
            for h in R[1:]:
                h=h if ar(h)<0 else h[::-1]; i,j=min(((i,j) for i in range(len(e)) for j in range(len(h))),key=lambda z:(pts[e[z[0]]][0]-pts[h[z[1]]][0])**2+(pts[e[z[0]]][1]-pts[h[z[1]]][1])**2); e=e[:i+1]+h[j:]+h[:j+1]+e[i:]
            cr=lambda a,b,c:(pts[b][0]-pts[a][0])*(pts[c][1]-pts[a][1])-(pts[b][1]-pts[a][1])*(pts[c][0]-pts[a][0]); out=[]; n=0
            while len(e)>3 and n<20000:
                n+=1; ok=False
                for i in range(len(e)):
                    a_,b_,c_=e[i-1],e[i],e[(i+1)%len(e)]
                    if cr(a_,b_,c_)<=1e-14: continue
                    if any(cr(a_,b_,p)>-1e-12 and cr(b_,c_,p)>-1e-12 and cr(c_,a_,p)>-1e-12 for p in e if pts[p] not in (pts[a_],pts[b_],pts[c_])): continue
                    out.append((a_,b_,c_)); del e[i]; ok=True; break
                if not ok: del e[0]
            return out+[tuple(e)]
        geo.tessellate_polygon=tess; geo.Vector=tuple
        import pieces_fus_porte_pilote as PO, pieces6_porte8 as P8
        for x in M.levier_bouton(PO)+[P8.bouche_air(),P8.tirette()]:
            if Q is None or x["nom"] in Q: FP[x["nom"]]=x["p"]      # formes_p
    except Exception as e: import traceback; traceback.print_exc()
for nom,p in FP.items():
    print(nom,type(p).__name__,[k for k in vars(p)][:12]) if os.environ.get("VOIR") else None
    V=np.array(p.v,float); fs=p.f; mm=np.array(p.m,object); tr,tm=[],[]
    for f,m_ in zip(fs,mm): tr+=[(f[0],f[i],f[i+1]) for i in range(1,len(f)-1)]; tm+=[m_]*(len(f)-2)
    tr=np.array(tr); fn=np.cross(V[tr[:,1]]-V[tr[:,0]],V[tr[:,2]]-V[tr[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12; C=[[] for _ in V]
    for i,q in enumerate(tr):
        for k in q: C[k].append(i)
    nn=np.array([[(lambda z:z/(np.linalg.norm(z)+1e-12))(sum(fn[j] for j in C[k] if fn[j]@fn[i]>.72)) for k in q] for i,q in enumerate(tr)])
    if nom not in no: no.append(nom)
    for x in set(tm):
        if x not in mt: mt.append(x)
    P.append(V[tr]); N.append(nn); T.append(np.array([mt.index(x) for x in tm])); O.append(np.full(len(tr),no.index(nom))); faits.append(nom)
for nom,(m,_) in L.items():
    if nom not in no: no.append(nom)
    F=m.F; tri=np.concatenate([F[:,:3],F[F[:,3]>=0][:,[0,2,3]]]); q=np.r_[np.arange(len(F)),np.flatnonzero(F[:,3]>=0)]; tt=m.T.astype(str)[q]
    for x in np.unique(tt):
        if x not in mt: mt.append(x)
    P.append(m.V[tri]); N.append(m.N[tri]); T.append(np.array([mt.index(x) for x in tt])); O.append(np.full(len(tri),no.index(nom))); faits.append(nom)
g=~np.isin(d["O"],[no.index(x) for x in faits]); P.append(d["P"][g]); N.append(d["N"][g]); T.append(d["T"][g]); O.append(d["O"][g])
np.savez(D+"neuf.npz",P=np.concatenate(P).astype(np.float32),N=np.concatenate(N).astype(np.float32),T=np.concatenate(T),O=np.concatenate(O),noms=np.array(no),mats=np.array(mt)); print(len(faits),"pieces",faits[:40],round(time.time()-t0,1),"s")
