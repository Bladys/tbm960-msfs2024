"""bords.py -- fichier.blend : la ou un joint noir perce la tole au bord d'une ouverture (vu de dehors, du bord a .17 in hors du bord)"""
import sys, os, numpy as np
ICI=os.path.dirname(os.path.abspath(__file__)).replace("\\","/")
src=open(ICI+"/construire_corrige.py",encoding="utf-8").read().replace('runpy.run_path(SRC + "/construire_fus.py", run_name="__main__")',''); exec(compile(src,ICI+"/construire_corrige.py","exec"))
import bpy, pieces_fus_vitrage as M
from mathutils.bvhtree import BVHTree
from mathutils import Vector
F,T=M.F,M.T; A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
def arbre(noms):
    V=[];P=[]
    for o in bpy.data.objects:
        if o.type=="MESH" and any(o.name==n or (n.endswith("*") and o.name.startswith(n[:-1])) or (n[0]=="*" and n[1:] in o.name) for n in noms):
            me=o.data; n=len(me.vertices); v=np.empty(3*n); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)/IN; k=len(V); V+=np.stack([v[:,0],v[:,2],-v[:,1]],1).tolist(); P+=[tuple(i+k for i in p.vertices) for p in me.polygons]
    return BVHTree.FromPolygons(V,P) if P else None
def h(b,X,N):
    r=b.ray_cast(Vector(X+N*.6),Vector(-N),1.2); return .6-r[3] if r[0] is not None else None
CAS=[("pare_brise_g","VITRE_PB_JOINT"),("pare_brise_d","VITRE_PB_JOINT"),("vitre_droite","VITRE_DROITE_JOINT"),("pilote_vitre","VITRE_PILOTE_JOINT"),("vitre_pilote","VITRE_PILOTE_JOINT")]+[(n,"VITRE_HUBLOT_JOINT*") for n in ("F1","F2","F3","R1","R2","R3","R4")]
peau=arbre(["*PEAU"])
for nom,j in CAS:
    try: k,c=F.contour(nom)
    except Exception: continue
    b=arbre([j]); D=T.serre(T.direct(c),.12,.12); D=T.au_long(D,np.arange(0,T.longueur(D)[-1],.12)); W=T._dehors(D); L=[]
    for e in (.04,.05,.06,.08,.10,.12,.15):
        Q=D+e*W; X=k.point(Q); N=k.normale(Q)
        for q,x,n in zip(Q,X,N):
            a,p=h(b,x,n),h(peau,x,n)
            if a is not None and (p is None or a>p+.0005): L.append((e,None if p is None else a-p,p,x))
    print("%-14s points %d, joint devant la tole : %d ; par ecart %s"%(nom,len(D)*7,len(L),{e:sum(l[0]==e for l in L) for e in (.04,.05,.06,.08,.10,.12,.15)}))
    G={}
    for e,d,p,x in [l for l in L if l[0]>.045]: G.setdefault((round(x[1]),round(x[2])),[]).append((e,d,p))
    for g,v in sorted(G.items(),key=lambda t:-max(x[0] for x in t[1]))[:14]: print("    vers y %d a %d : e max %.3f, depasse %s, tole a %s"%(*g,max(x[0] for x in v),"%.3f"%max((x[1] or 0) for x in v),"%.3f"%min((x[2] if x[2] is not None else 9) for x in v)))
