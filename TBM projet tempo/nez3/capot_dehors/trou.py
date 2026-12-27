import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
def bl(p): return Vector((p[0]*IN,-p[2]*IN,p[1]*IN))
def inv(v): return (v.x/IN, v.z/IN, -v.y/IN)
o=bpy.data.objects["CAPOT_AV_INF"]; me=o.data; t=BVHTree.FromPolygons([v.co[:] for v in me.vertices],[tuple(p.vertices) for p in me.polygons])
d=np.array([-.85,-.05,.5]); d/=np.linalg.norm(d); r=np.array([.5,0,.85]); r/=np.linalg.norm(r); u=np.cross(d,r); u=u if u[1]>0 else -u; c=np.array([-18.2,-11.0,-31.6]); vu=set()
for dx in np.arange(-.20,-.06,.01):
    for dy in np.arange(-.62,-.50,.01):
        q=c+r*dx+u*dy+d*6; h=t.ray_cast(bl(q),bl(-d).normalized(),1.0)
        if h[2] is None: print("vide",round(dx,2),round(dy,2)); continue
        p=me.polygons[h[2]]; m=me.materials[p.material_index].name
        if not m.startswith("capot_ext") and h[2] not in vu:
            vu.add(h[2]); print("FACE",h[2],m,[tuple(round(x,3) for x in (*inv(me.vertices[k].co)[:2],-3.85-inv(me.vertices[k].co)[2])) for k in p.vertices])
