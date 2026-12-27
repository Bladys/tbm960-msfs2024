"""sens.py : pour chaque piece de mon module, ilots dont le recalcul des normales de geo.en_maillage a retourne les faces par rapport au sens ecrit par la piece"""
import sys, os, time
ICI=os.path.dirname(os.path.abspath(__file__)).replace("\\","/")
src=open(ICI+"/construire_corrige.py",encoding="utf-8").read().replace('runpy.run_path(SRC + "/construire_fus.py", run_name="__main__")',''); exec(compile(src,ICI+"/construire_corrige.py","exec"))
import pieces_fus_vitrage as M, numpy as np, geo, bpy, pickle
t=time.time(); L=M.pieces(); print("pieces faites en %.0f s"%(time.time()-t))
def tableau(me):
    n=len(me.vertices); v=np.empty(3*n); me.vertices.foreach_get("co",v); v=v.reshape(-1,3); k=len(me.polygons); no=np.empty(3*k); me.polygons.foreach_get("normal",no); c=np.empty(3*k); me.polygons.foreach_get("center",c); a=np.empty(k); me.polygons.foreach_get("area",a); return v,no.reshape(-1,3),c.reshape(-1,3),a,[tuple(p.vertices) for p in me.polygons]
def ilots(P,n):
    r=list(range(n))
    def f(i):
        while r[i]!=i: r[i]=r[r[i]]; i=r[i]
        return i
    for p in P:
        a=f(p[0])
        for q in p[1:]: r[f(q)]=a
    return np.array([f(p[0]) for p in P])
for d in L:
    p=d["p"]
    if hasattr(p,"data"): print("%-24s objet tout fait"%d["nom"]); continue
    A=geo.en_maillage(p,"a",angle=0); B=geo.en_maillage(p,"b",angle=0,recalcul=False); va,na,ca,aa,pa=tableau(A); vb,nb,cb,ab,pb=tableau(B)
    if len(na)!=len(nb): print(d["nom"],"nombre de faces different"); continue
    s=(na*nb).sum(1); g=ilots(pa,len(va)); R=[]
    for i in np.unique(g):
        m=g==i; f=(s[m]<0)
        if f.any(): x=ca[m][f].mean(0)/.0254; R.append((int(f.sum()),int(m.sum()),[round(float(x[0]),1),round(float(x[2]),1),round(float(-x[1]),1)]))
    print("%-24s ouvert %s ilots %3d ; ilots touches %3d %s"%(d["nom"],d.get("ouvert",0),len(np.unique(g)),len(R),R[:4]))
