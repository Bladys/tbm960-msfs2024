import sys,numpy as np; sys.dont_write_bytecode=True
T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src",T+"refonte/avion/src/fuselage"]
import bpy,peau as K
from mathutils.bvhtree import BVHTree; from mathutils import Vector
import pieces6_cabine as C
bpy.ops.wm.open_mainfile(filepath=T+"refonte/porte6/montage/modules/mod_cabine_parois.blend"); IN=.0254
def bv(n):
    o=bpy.data.objects[n]; me=o.data; co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3)[:,[0,2,1]]*[1,1,-1]/IN; return BVHTree.FromPolygons(co.tolist(),[tuple(p.vertices) for p in me.polygons])
t=bv("CABINE_GARNI_HAUT_D"); l,h=4.73,2.65
for a in (-182.07,):
  for x in np.arange(-11,-19.1,-.5):
    M=C.pose(C.q_toit(x,a),0.,(0,0,-1)); H=[]; mis=0
    for u in np.linspace(-.5,.5,18):
        for v in np.linspace(-.5,.5,10):
            p=M@np.array([u*l,v*h,2.5,1]); q=t.ray_cast(Vector(p[:3]),Vector(-M[:3,2]),6.0)
            if q[0] is None: mis+=1
            else: H.append(2.5-q[3])
    print("PLACE",round(x,1),a,"hors",mis,"relief",round(float(np.ptp(H)),2) if H else "","y",round(M[1,3],1))
c=K.C("plafond_d"); i=np.argmin(abs(c.q[:,1]+182)); print("PLACE plafond_d",c.q[i],"issue",[ (round(float(q[0]),1),round(float(q[1]),1)) for q in K.C("issue").q[::25]])
