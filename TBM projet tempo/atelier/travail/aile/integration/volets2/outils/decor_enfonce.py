"""pour chaque autocollant : hauteur mini (mm) au-dessus de la piece qu'il recouvre, sur une grille fine de chaque face ; decor_enfonce.py -- <ens.blend> <prefixe>"""
import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
P=[o for o in bpy.data.objects if o.type=="MESH" and not o.name.startswith("ETIQUETTE_") and "os" in o]
for d in bpy.data.objects:
    if not d.name.startswith("ETIQUETTE_"+A[1].upper()): continue
    W=d.matrix_world; V=[W@v.co for v in d.data.vertices]; c=sum(V,Vector())/len(V); m=[]
    for o in P:
        if o.get("cote","")!=d.get("cote",""): continue
        bb=[o.matrix_world@Vector(b) for b in o.bound_box]; lo=[min(b[i] for b in bb)-.02 for i in range(3)]; hi=[max(b[i] for b in bb)+.02 for i in range(3)]
        if all(lo[i]<=c[i]<=hi[i] for i in range(3)): m.append(o)
    for o in m:
        T=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]); mn=[]; 
        for p in d.data.polygons:
            q=[V[i] for i in p.vertices]; n=(q[1]-q[0]).cross(q[2]-q[0]).normalized()
            for a in np.linspace(0,1,6):
                for b in np.linspace(0,1,6):
                    if len(q)==4: x=(q[0]*(1-a)+q[1]*a)*(1-b)+(q[3]*(1-a)+q[2]*a)*b
                    elif a+b<=1: x=q[0]*(1-a-b)+q[1]*a+q[2]*b
                    else: continue
                    h=T.ray_cast(x+n*.003,-n,.008)
                    if h[0] is not None: mn.append((3-h[3]*1000, tuple(round(z/IN,2) for z in (x[0],x[2],-x[1]))))
        if mn and min(mn)[0]>-3:
            mn.sort(); print("DECOR",d.name,"sur",o.name,"points",len(mn),"enfonce",sum(z[0]>0 for z in mn),"max",mn[-1],"| hauteur mini -> %.2f mm"%(-mn[-1][0]))
