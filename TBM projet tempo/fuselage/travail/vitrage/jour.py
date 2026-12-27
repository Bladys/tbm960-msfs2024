"""jour.py -- fichier.blend : largeur du jour entre la casquette et la collerette du pare-brise, station par station (rayons verticaux)"""
import sys, bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A=sys.argv[sys.argv.index("--")+1:]; IN=.0254; bpy.ops.wm.open_mainfile(filepath=A[0])
V=[];P=[];N=[]
for o in bpy.data.objects:
    if o.type!="MESH" or o.name.startswith("ETIQUETTE") or o.name in ("VITRE_PILOTE","VITRE_DROITE","VITRE_PB_G","VITRE_PB_D"): continue
    me=o.data; n=len(me.vertices); v=np.empty(3*n); me.vertices.foreach_get("co",v); v=v.reshape(-1,3); B=np.array(o.matrix_world); v=(v@B[:3,:3].T+B[:3,3])/IN; v=np.stack([v[:,0],v[:,2],-v[:,1]],1); k=len(V); V+=v.tolist()
    for p in me.polygons: P.append(tuple(i+k for i in p.vertices)); N.append(o.name)
b=BVHTree.FromPolygons(V,P)
for s in (1,-1):
    print("cote","gauche" if s>0 else "droit")
    for a in np.arange(-97,-124,-1.5):
        L=[]
        for x in np.arange(8,27,.1):
            # depuis le dessous de la glace : point de depart juste sous la peau (rayon vertical depuis le haut, on saute la peau)
            y=60.0; nom=None; pt=None
            for _ in range(6):
                h=b.ray_cast(Vector((s*x,y,a)),Vector((0,-1,0)),200)
                if h[0] is None: nom="RIEN"; break
                nom=N[h[2]]; pt=h[0]
                if nom.startswith(("PEAU","VITRE_PB_VIS","VITRE_PB_JOINT","VITRE_PB_MASTIC","VITRE_PB_COUVRE","PP_PEAU","VITRE_PB_DEGIVRAGE")): y=pt[1]-.002; 
                else: break
            L.append((x,nom,pt[1] if pt is not None else None))
        # suite de segments
        S=[]; 
        for x,n,y in L:
            if S and S[-1][0]==n: S[-1][2]=x; S[-1][4]=y
            else: S.append([n,x,x,y,y])
        print("a %.1f :"%a," | ".join("%s %.1f-%.1f (y %.1f..%.1f)"%(n.replace("CABINE_","C_").replace("VITRE_","V_"),x0,x1,y0 or 0,y1 or 0) for n,x0,x1,y0,y1 in S))
