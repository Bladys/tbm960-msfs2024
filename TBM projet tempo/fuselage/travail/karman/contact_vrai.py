# verifie un contact annonce : distance et nombre d'enroulement (angle solide) des sommets d'une piece dans l'autre, sur toute la course
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src"); import mouvement_fus as K
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); IN=.0254
def lit(n):
    o=bpy.data.objects[n]; me=o.data; c=np.array([v.co[:] for v in me.vertices]); c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; me.calc_loop_triangles(); return c,np.array([t.vertices[:] for t in me.loop_triangles]),o.get("os","FUSELAGE")
A_,TA,ga=lit(a[1]); B_,TB,gb=lit(a[2]); key=a[3]; arb=BVHTree.FromPolygons(A_.tolist(),TA.tolist()); X=A_[TA]
def enroul(p):
    R=X-p; l=np.linalg.norm(R,axis=2); d=np.einsum("ij,ij->i",R[:,0],np.cross(R[:,1],R[:,2])); e=l[:,0]*l[:,1]*l[:,2]+(R[:,0]*R[:,1]).sum(1)*l[:,2]+(R[:,1]*R[:,2]).sum(1)*l[:,0]+(R[:,2]*R[:,0]).sum(1)*l[:,1]; return float(2*np.arctan2(d,e).sum()/(4*np.pi))
for t in [float(x) for x in a[4].split(",")]:
    M=K.etat(**{key:t}); T=np.linalg.inv(M[ga])@M[gb]; P=B_@T[:3,:3].T+T[:3,3]; m=np.all((P>A_.min(0)-.05)&(P<A_.max(0)+.05),1); pire=0; ou=None; mini=9
    for p in P[m]:
        r=arb.find_nearest(Vector(p)); mini=min(mini,r[3])
        if r[3]<.6:
            w=enroul(p)
            if abs(w)>.5 and r[3]>pire: pire=r[3]; ou=p.round(3).tolist()
    print("ETAT %s %.3f : %d sommets dans la boite, distance mini %.3f, enfonce au plus %.3f %s"%(key,t,m.sum(),mini,pire,ou))
