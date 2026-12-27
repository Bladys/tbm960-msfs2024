# jeu disponible autour des sieges : abscisse du premier obstacle rencontre vers la gauche depuis x = 12 (porte et escalier fermes)
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/cabine/src")
import file_attente
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
P=[o for o in bpy.context.scene.objects if o.type=="MESH" and "os" in o]
V,F,N=[],[],[]; o_=0
for o in P:
    if o.get("module","")=="cabine" or o.name.startswith("CABINE_"): continue
    if o["os"] in ("PORTE_PILOTE","PORTE_SOUTE"): continue
    m=o.data; v=np.empty(3*len(m.vertices)); m.vertices.foreach_get("co",v); v=v.reshape(-1,3); M=np.array(o.matrix_world); v=(v@M[:3,:3].T+M[:3,3])/IN; h=np.stack([v[:,0],v[:,2],-v[:,1]],1)
    if h[:,2].max()<-245 or h[:,2].min()>-190 : 
        if not (h[:,2].min()<-190 and h[:,2].max()>-245): continue
    V.append(h); F+=[tuple(o_+i for i in p.vertices) for p in m.polygons]; N+=[o.name]*len(m.polygons); o_+=len(h)
V=np.concatenate(V); B=BVHTree.FromPolygons([Vector(p) for p in V],F,epsilon=0.0)
for c in (1,-1):
    print("cote","gauche" if c>0 else "droit")
    A_=[-212,-214,-216,-217,-218,-219,-220,-222,-224,-226,-228,-230,-232,-234,-236,-237,-238]
    print("  y\\a "+" ".join("%6d"%a for a in A_))
    for y in (2,0,-2,-4,-5,-6,-7,-8,-9,-10,-11,-12,-13,-14,-15,-15.6,-16.2):
        L=[]
        for a in A_:
            r=B.ray_cast(Vector((c*10.0,y,a)),Vector((c,0,0)),40); L.append((abs(r[0].x),N[r[2]]) if r[0] else (99,"-"))
        print("%5.1f "%y+" ".join("%6.2f"%l[0] for l in L)+"   "+",".join(sorted({l[1] for l in L})))
