"""coinbas.py -- fichier.blend : ce que l'on voit du dehors a travers le coin bas exterieur du pare-brise (objets touches, points, finition)"""
import sys, bpy, numpy as np
from collections import Counter, defaultdict
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A=sys.argv[sys.argv.index("--")+1:]; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; sys.path[:0]=[W+"src"]; IN=.0254
bpy.ops.wm.open_mainfile(filepath=A[0])
V=[];P=[];N=[];M=[]
for o in bpy.data.objects:
    if o.type!="MESH" or o.name.startswith("ETIQUETTE") or o.name in ("VITRE_PILOTE","VITRE_DROITE","VITRE_PB_G","VITRE_PB_D"): continue
    me=o.data; n=len(me.vertices); v=np.empty(3*n); me.vertices.foreach_get("co",v); v=v.reshape(-1,3); B=np.array(o.matrix_world); v=(v@B[:3,:3].T+B[:3,3])/IN; v=np.stack([v[:,0],v[:,2],-v[:,1]],1); k=len(V); V+=v.tolist()
    at=me.attributes.get("finition") or None
    for p in me.polygons: P.append(tuple(i+k for i in p.vertices)); N.append(o.name)
b=BVHTree.FromPolygons(V,P)
import json
C=np.array(json.load(open("pare_brise_corrige2.json")) if isinstance(json.load(open("pare_brise_corrige2.json")),list) else list(json.load(open("pare_brise_corrige2.json")).values())[0],float)[:,:3]
print("contour",C.shape)
yeux={"face haut":(20,60,-60),"cote haut":(60,45,-80),"zpg":(70,30,-60),"zkt":(55,38,-50),"dessus":(24,80,-90)}
for cote in (1,-1):
    for nom,e in yeux.items():
        e=Vector((cote*e[0],e[1],e[2])); c=Counter(); pts=defaultdict(list)
        # points du plan de la glace pres du coin bas : melange du contour vers l'interieur
        for i in range(16,30):
            q=C[i]*(cote,1,1); q0=np.array((cote*13.5,24.5,-111.5))
            for t in np.linspace(.03,.35,14):
                z=q*(1-t)+q0*t; d=(Vector(z)-e); L=d.length; d.normalize(); h=b.ray_cast(e+d*(L-3.0),d,90)
                n="RIEN" if h[0] is None else N[h[2]]; c[n]+=1
                if h[0] is not None: pts[n].append(tuple(h[0]))
        print(cote,nom,c.most_common(7))
        for n in c:
            if n in pts and c[n]>=6: x=np.array(pts[n]); print("      ",n,"de",x.min(0).round(1).tolist(),"a",x.max(0).round(1).tolist())
