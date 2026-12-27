"""Regarde au fond de chaque fente de la peau : le long de tous les bords d'ouverture et des joints entre panneaux, rayons depuis le dehors, droits et inclines, decales de -.10 a +.10 po en travers du bord. Ecrit <sortie>.npz (x, y, a, profondeur, indice du nom, bord)."""
import sys; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; sys.path.insert(0,W+"fus3/peau_livree/src"); import file_attente
import bpy, math, numpy as np
from mathutils import Vector
import surface_fuselage as S, tolerie as T, cotes_fuselage as F, pieces_fus_peau as PE
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254; sc=bpy.context.scene; seul=A[2].split(",") if len(A)>2 and A[2] else None
if seul:
    for o in sc.objects:
        if o.type=="MESH" and not any(o.name.startswith(s) for s in seul): o.hide_viewport=True
dg=bpy.context.evaluated_depsgraph_get(); dg.update(); MT={}
def mat(o,i):
    m=MT.get(o.name)
    if m is None: e=o.evaluated_get(dg).data; q=np.empty(len(e.polygons),int); e.polygons.foreach_get("material_index",q); m=MT[o.name]=([x.name if x else "?" for x in e.materials] or ["?"],q)
    return m[0][m[1][i]]
B=[]                                             # (nom du bord, points (theta, a) fermes)
for n in F.NOMS:
    try: q,c=F.trou(n); B.append((n,np.stack([T.tour(q.theta(c[:,0],c[:,1])),c[:,1]],1)))
    except Exception as x: print("bord",n,repr(x)[:100])
for n,P in PE._trous_modules(): B.append((n,P))
for t in ("AV","MI","AR"):
    for c in "GDV": B.append(("PEAU_%s_%s"%(t,c),PE.contour_panneau(t,c)))
R=[]; nom=[]; ix={}; bords=[b[0] for b in B]; nr=0; h=2.0; E=np.arange(-.10,.1001,.01)
for ib,(nb,P) in enumerate(B):
    k=T.Carte(math.degrees(float(np.median(P[:,0])))); C=T.serre(T.propre(T.direct(k.de_theta(P))),.35,.35); D=T._dehors(C); t=np.roll(C,-1,0)-np.roll(C,1,0); t/=np.linalg.norm(t,axis=1,keepdims=True)
    for e in E:
        Q=C+e*D; X=k.point(Q); N=k.normale(Q); w=k.point(Q+.05*D)-X; w-=(w*N).sum(1,keepdims=True)*N; w/=np.linalg.norm(w,axis=1,keepdims=True)
        for inc in (0,-35,35):
            d=-N*math.cos(math.radians(inc))+w*math.sin(math.radians(inc)); O=X-h/math.cos(math.radians(inc))*d
            for i in range(len(X)):
                if X[i][2]>-73.75: continue
                nr+=1; o=Vector((O[i][0]*IN,-O[i][2]*IN,O[i][1]*IN)); r,loc,_,f,ob,_=sc.ray_cast(dg,o,Vector((d[i][0],-d[i][2],d[i][1])).normalized(),distance=43*IN); L=(loc-o).length/IN*math.cos(math.radians(inc))-h if r else 99
                if L>.075:
                    q=(ob.name,mat(ob,f)) if r else ("RIEN","")
                    if q not in ix: ix[q]=len(nom); nom.append("|".join(q))
                    R.append((X[i][0],X[i][1],X[i][2],L,ix[q],ib))
np.savez(A[1],R=np.array(R),nom=np.array(nom),bords=np.array(bords)); print("RAYONS",nr,"SOUS LA PEAU",len(R))
