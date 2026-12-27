# -*- coding: utf-8 -*-
"""pointe.py ens.blend vue.json(nom) points.json : coordonnees H (dans l'etat de la vue) des points vus dans un rendu"""
import bpy,sys,json,os,math
sys.path.insert(0,'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun')
import chemin, famille as FA, numpy as np, mouvement as K
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
q=[r for r in json.load(open(A[1],encoding="utf8")) if r["nom"]==A[2]][0]; PT=json.load(open(A[3])); M=K.etat(**K.lit(q.get("etat","")))
obj=[]
for o in bpy.data.objects:
    if o.type!="MESH" or "os" not in o or o.get("cote","") not in ("","g") or o["os"] in K.CHAINES: continue
    m=np.array(o.matrix_world); c=np.zeros(3*len(o.data.vertices)); o.data.vertices.foreach_get("co",c); c=c.reshape(-1,3); c=c@m[:3,:3].T+m[:3,3]; h=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; t=np.array(M[o["os"]],float); h=h@t[:3,:3].T+t[:3,3]
    if h[:,0].max()<60 or h[:,0].min()>100: continue
    obj.append((o.name,o["os"],BVHTree.FromPolygons([tuple(p) for p in h],[tuple(p.vertices) for p in o.data.polygons])))
W=int(q.get("taille",1200)); H=int(W*q["ratio"]); foc=q.get("focale",85); ce=np.array(q["centre"],float); z=np.array(q["dir"],float); z/=np.linalg.norm(z); up=np.array([0,1.,0]); x=np.cross(up,z); x/=np.linalg.norm(x); y=np.cross(z,x); eye=ce+z*q["large"]*foc/36; R={}
for n,(u,v) in PT.items():
    dx=(u/W-.5)*36/foc; dy=-(v-H/2)/W*36/foc; d=-z+x*dx+y*dy; d/=np.linalg.norm(d); b=None
    for nm,os_,t in obj:
        h=t.ray_cast(Vector(eye),Vector(d),400)
        if h[0] is not None and (b is None or h[3]<b[0]): b=(h[3],nm,os_,[round(float(k),3) for k in h[0]])
    R[n]=b; print(n,(round(u,1),round(v,1)),b)
json.dump(R,open(A[4],"w"))
