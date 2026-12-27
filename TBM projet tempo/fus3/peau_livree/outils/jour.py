"""Regarde au fond de toutes les fentes de la peau : depuis le dehors, rayons vers l'interieur sur toute la surface ; garde ceux qui passent sous la peau, avec l'objet et la finition touches. Ecrit <sortie>.npz, lu par jour2.py."""
import sys; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; sys.path.insert(0,W+"fus3/peau_livree/src"); import file_attente
import bpy, math, numpy as np
from mathutils import Vector
import surface_fuselage as S, tolerie as T
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254; sc=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get(); dg.update(); seul=A[2].split(",") if len(A)>2 else None; pa=float(A[3]) if len(A)>3 else .11
if seul:
    for o in sc.objects:
        if o.type=="MESH" and not any(o.name.startswith(s) for s in seul): o.hide_viewport=True
    dg=bpy.context.evaluated_depsgraph_get(); dg.update()
MT={}
def mat(o,i):
    m=MT.get(o.name)
    if m is None: e=o.evaluated_get(dg).data; q=np.empty(len(e.polygons),int); e.polygons.foreach_get("material_index",q); m=MT[o.name]=([x.name if x else "?" for x in e.materials] or ["?"],q)
    return m[0][m[1][i]]
R=[]; nom=[]; ix={}; nr=0
for a in np.arange(-73.9,-363.0,-pa):
    n=int(2*float(T.demi(a))/.05); t=np.linspace(-math.pi,math.pi,n,endpoint=False)[::max(1,int(round(pa/.05)))]; X=S.point(t,np.full(len(t),a)); N=S.normale(t,np.full(len(t),a))
    for i in range(len(t)):
        nr+=1; P=X[i]+3*N[i]; r,loc,_,f,ob,_=sc.ray_cast(dg,Vector((P[0]*IN,-P[2]*IN,P[1]*IN)),Vector((-N[i][0],N[i][2],-N[i][1])).normalized(),distance=43*IN)
        d=(loc-Vector((P[0]*IN,-P[2]*IN,P[1]*IN))).length/IN-3 if r else 99
        if d>.075:
            k=(ob.name,mat(ob,f)) if r else ("RIEN","")
            if k not in ix: ix[k]=len(nom); nom.append("|".join(k))
            R.append((X[i][0],X[i][1],a,d,ix[k]))
np.savez(A[1],R=np.array(R),nom=np.array(nom)); print("RAYONS",nr,"SOUS LA PEAU",len(R))
