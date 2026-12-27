"""vides.py fichier.blend [issue] : rayons tires du dehors et du dedans vers une bande de +-2,5 in autour de chaque ouverture ; compte ce que l'oeil touche en premier (verres transparents).
Un vide = rayon qui touche la face interieure de la peau, une piece de structure, ou rien alors qu'il passe hors du verre."""
import sys, bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter, defaultdict
A=sys.argv[sys.argv.index("--")+1:]; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; sys.path[:0]=[W+"src"]
import json, cotes_fuselage as F, tolerie as T, mouvement_fus as K
if "pbcor" in A: F.PARE_BRISE=[tuple(p) for p in json.load(open(W+"travail/vitrage/pare_brise_corrige2.json"))]
bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
VERRE=("VITRE_PB_G","VITRE_PB_D","VITRE_PILOTE","VITRE_DROITE"); V,TR,NO=[],[],[]; n=0; noms=[]
for o in bpy.data.objects:
    if o.type!="MESH" or o.name.startswith("ETIQUETTE_") or "os" not in o: continue
    me=o.data; mats=[(m.name if m else "") for m in me.materials]; v=np.empty(3*len(me.vertices)); me.vertices.foreach_get("co",v); B=np.array(o.matrix_world); v=v.reshape(-1,3)@B[:3,:3].T+B[:3,3]; v=np.stack([v[:,0],v[:,2],-v[:,1]],1)/IN; me.calc_loop_triangles()
    t=np.array([l.vertices[:] for l in me.loop_triangles],int).reshape(-1,3); mi=np.array([l.material_index for l in me.loop_triangles],int)
    if o.name in VERRE: continue
    if o.name.startswith("VITRE_HUBLOT_") and o.name.split("_")[-1] in ("F1","F2","F3","F4","R1","R2","R3","R4") and "CADRE" not in o.name and "JOINT" not in o.name: continue
    V.append(v); TR.append(t+n); n+=len(v); NO+=[len(noms)]*len(t); noms.append(o.name)
V=np.concatenate(V); TR=np.concatenate(TR); NO=np.array(NO); b=BVHTree.FromPolygons(V.tolist(),TR.tolist()); print("objets",len(noms),"triangles",len(TR))
OUV=dict(pare_brise_g=1,pare_brise_d=-1,vitre_pilote=1,vitre_droite=-1)
for x in F.HUBLOTS if hasattr(F,"HUBLOTS") else (): OUV[x]=1
def ouvertures():
    o=[]
    for n_ in ("pare_brise_g","pare_brise_d","vitre_pilote","vitre_droite","F1","F2","F3","R1","R2","R3","R4","issue"):
        try: k,c=F.contour(n_); o.append((n_,k,c))
        except Exception as e: print("pas de contour",n_,repr(e)[:80])
    return o
tot=0
for n_,k,c in ouvertures():
    c=T.serre(T.direct(c),1.5,1.5); W_=T._dehors(c); X=k.point(c); N=k.normale(c); m=X.mean(0); nm=N.mean(0); nm/=np.linalg.norm(nm); cg=X.mean(0); r=defaultdict(Counter); ex={}
    up=np.array([0,1.0,0]); lat=np.cross(up,nm); lat/=np.linalg.norm(lat); vert=np.cross(nm,lat)
    yeux=[("dehors",m+60*(nm+a*lat+b_*vert)) for a,b_ in ((0,0),(.8,0),(-.8,0),(0,.6),(0,-.6),(.9,.5),(-.9,.5),(1.6,.1),(-1.6,.1))]
    ax=np.array([0.0,20.0,cg[2]]); 
    dd=[(0,22,0),(0,30,0),(0,14,0),(0,24,16),(0,24,-16),(6,27,8),(-6,27,8),(6,18,-8),(-6,18,-8)]
    if n_.startswith("pare"): dd=[(9,24,-34),(-9,24,-34),(0,27,-40),(9,30,-26),(-9,30,-26),(14,24,-22),(-14,24,-22)]
    yeux+=[("dedans",np.array([a,y,cg[2]+z])) for a,y,z in dd]
    E=np.arange(-2.2,2.6,.2); B_=np.concatenate([k.point(c+e*W_,-.3) for e in E]); ee=np.repeat(E,len(c))
    for cote,o in yeux:
        for q,e in zip(B_,ee):
            d=q-o; L=np.linalg.norm(d); d=d/L; h=b.ray_cast(Vector(o),Vector(d),400.0); tot+=1
            if h[0] is None:
                if e>.05: r[cote]["RIEN (e %+.1f)"%round(e,1)]+=1; ex.setdefault((cote,"RIEN"),(np.round(o,1).tolist(),np.round(q,1).tolist(),round(float(e),2)))
                continue
            p=np.array(h[0]); nom=noms[NO[h[2]]]; nn=np.array(h[1]); s=float(nn@d); dist=float(np.linalg.norm(p-q))
            if s>.02: r[cote]["ENVERS "+nom]+=1; ex.setdefault((cote,"ENVERS "+nom),(np.round(o,1).tolist(),np.round(p,1).tolist(),round(float(e),2)))
            elif (nom.startswith("PEAU") or "STRUCTURE" in nom or "PEAU" in nom) and dist<9:
                ra=np.array([p[0],p[1]-18.0,0]); ra/=np.linalg.norm(ra)+1e-9
                if float(nn@ra)<-.25: r[cote]["DEDANS DE "+nom]+=1; ex.setdefault((cote,"DEDANS DE "+nom),(np.round(o,1).tolist(),np.round(p,1).tolist(),round(float(e),2)))
    print("==",n_,flush=True)
    for cote in r:
        for a_,z in r[cote].most_common(9): print("   ",cote,a_,z,ex.get((cote,a_.split(" (")[0]),""))
print("rayons",tot)
