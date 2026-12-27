import bpy, json, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/assemblage/fus/modules/"
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
T=[]
for m in ("peau","equipements","karman","vitrage"):
    with bpy.data.libraries.load(D+"mod_%s.blend"%m) as (s,d): d.objects=list(s.objects)
    for o in d.objects:
        if o and o.type=="MESH":
            c=np.zeros(len(o.data.vertices)*3); o.data.vertices.foreach_get("co",c); c=c.reshape(-1,3)[:,[0,2,1]]*[1,1,-1]/.0254; T.append((o.name,BVHTree.FromPolygons(c.tolist(),[tuple(p.vertices) for p in o.data.polygons])))
for m in ("equipements","peau"):
    for d in json.load(open(D+"mod_%s.json"%m,encoding="utf8"))["decors"]:
        if d["nom"].startswith("numero_"):
            print("SERIE",{k:v for k,v in d.items() if k not in("libelle","ref")}); o=Vector(d["o"]); n=Vector(d["n"]).normalized(); x=Vector(d["x"]); x=(x-n*x.dot(n)).normalized(); y=n.cross(x)
            for yy in (-.4,0,.4):
                L=[]
                for k in range(15):
                    p=o+x*((k/14-.5)*d["l"])+y*(yy*d["h"]); h=[]
                    for nom,t in T:
                        r=t.ray_cast(p+n*1.5,-n,3)
                        if r[0]: h.append((round(1.5-r[3],3),nom))
                    h.sort(reverse=True); L.append(h[:2])
                print("SERIE ligne",yy); [print("   SERIE",k,l) for k,l in enumerate(L)]
