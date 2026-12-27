import bpy, sys, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); IN=.0254
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
from peau_ventre import y_peau
from pieces_train_soute import sol,XI,A_BAS
def geo(n):
    o=bpy.data.objects[n]; me=o.data; B=np.array(o.matrix_world); c=np.array([v.co for v in me.vertices])@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; me.calc_loop_triangles(); return c,np.array([tuple(x.vertices) for x in me.loop_triangles])
T={n:BVHTree.FromPolygons(*(q.tolist() for q in geo(n))) for n in ("VIROLE_AR","VIROLE_AR_INT","CAPOT_INF","CAPOT_INF_INT","PUITS_CAISSON","TRAPPE_POUTRE_D","TRAPPE_POUTRE_G") if n in bpy.data.objects}
print(list(T))
for a_ in (-75.1,-75.6,-76.3,-76.9,-77.2,-77.30,-77.34,-77.36,-77.45,-77.8,-78.2,-79):
    L=[]
    for x in (7.40,7.44,7.49,7.54,-7.54):
        h={n:T[n].ray_cast(Vector((x,-20,a_)),Vector((0,-1,0)))[0] for n in ("VIROLE_AR","VIROLE_AR_INT")}; h={n:(round(v[1],3) if v else None) for n,v in h.items()}
        r=T["PUITS_CAISSON"].ray_cast(Vector((x,-28,a_)),Vector((0,1,0)))[0]; L.append("x %.2f peau %.3f virole %s int %s caisson bas %s"%(x,y_peau(x,a_),h["VIROLE_AR"],h["VIROLE_AR_INT"],round(r[1],3) if r else None))
    print("a %.2f | "%a_+" | ".join(L))
