# faces proches d'un point -> json ; dessin par fil_dessin.py
import sys, bpy, json, numpy as np
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); I=.0254; c=np.array([float(x) for x in a[2].split(",")]); r=float(a[3]); R=[]
for nom in a[1].split("+"):
    me=bpy.data.objects[nom].data; V=np.array([v.co[:] for v in me.vertices])/I; X=np.stack([V[:,0],V[:,2],-V[:,1]],1); mats=[m.name.split(".")[0] for m in me.materials]
    for p in me.polygons:
        P=X[list(p.vertices)]
        if np.linalg.norm(P-c,axis=1).min()<r: n=p.normal; R.append(dict(o=nom,v=list(p.vertices),P=P.tolist(),m=mats[p.material_index],n=[n[0],n[2],-n[1]]))
json.dump(R,open(a[4],"w"))
