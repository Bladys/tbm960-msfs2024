# essai en memoire, sans ecrire : noeud du pli ajoute au bord d'axe des panneaux avant ; compte les triangles couches dans le plan d'axe
import bpy, bmesh, sys, os, numpy as np
sys.dont_write_bytecode=True; SRC=sys.argv[sys.argv.index("--")+1]; sys.path.insert(0,SRC)
bpy.ops.wm.read_factory_settings(use_empty=True)
import surface_fuselage as S, pieces_fus_peau as P
old=P._pas_a; pli=float(S.a_couture(0.0)); print("PLI a_couture(0) =",round(pli,4))
h=lambda v:(v.co.x/.0254,v.co.z/.0254,-v.co.y/.0254)
def compte(o):
    b=bmesh.new(); b.from_mesh(o.data); n=0; m=0.0
    for f in b.faces:
        Q=np.array([h(v) for v in f.verts])
        if len(Q)==3 and np.abs(Q[:,0]).max()<.01: n+=1; Q=Q[np.argsort(-Q[:,2])]; t=(Q[1,2]-Q[0,2])/(Q[2,2]-Q[0,2]); m=max(m,abs(Q[1,1]-(Q[0,1]+t*(Q[2,1]-Q[0,1]))))
    e=sum(1 for e in b.edges if len(e.link_faces)!=2); return n,round(m,3),len(b.faces),"bords ouverts",e
import inspect; src=inspect.getsource(P); i=src.index("def panneau") if "def panneau" in src else -1; print("PLI fonction", src[i:i+120].splitlines()[0])
for essai in ("avant","apres"):
    P._pas_a=(lambda a0,a1,n,pas: old(a0,a1,[pli],pas) if (not len(n) and pas==2.8) else old(a0,a1,n,pas)) if essai=="apres" else old
    for c in "DG":
        try: o=P.panneau_peau("PLI_%s_%s"%(essai,c),"AV",c); print("PLI",essai,c,compte(o))
        except Exception as x: print("PLI Error",repr(x)[:300])
